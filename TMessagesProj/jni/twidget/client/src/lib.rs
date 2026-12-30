//! What the client process runs of the widget engine's code, behind the C ABI twidget-client.cpp calls
//! (include/twidget_client.h): widget-sandbox's gesture policy for the chat's recognizers over a widget, and twidget's
//! CPU filter pass where the client draws CSS filters itself. Neither reads widget code. The client library links it
//! through its Rust bundle (libtgrust.a), whose panics abort: nothing here may unwind into C++ anyway.
//!
//! Arbiters are numbered: the caller holds ids, never a Rust pointer, so a stale or doubled id finds nothing. The
//! only `unsafe` is reading the caller's buffers in [`twc_filter_pixels`] and the exported symbols.

#![deny(unsafe_op_in_unsafe_fn, clippy::undocumented_unsafe_blocks, clippy::multiple_unsafe_ops_per_block)]
// This runs in the app's own process, where a panic ends the app.
#![cfg_attr(not(test), deny(clippy::indexing_slicing, clippy::unwrap_used, clippy::panic))]

use std::collections::BTreeMap;
use std::sync::Mutex;
use std::sync::atomic::{AtomicI64, Ordering};

use twidget_filters::try_filter_pixels;
use twidget_gesture::{GestureArbiter, GestureVerdict, PointerKind, WidgetGestureClaim};
use twidget_wire::{Color, Filter, FilterKind};

static ARBITERS: Mutex<BTreeMap<i64, GestureArbiter>> = Mutex::new(BTreeMap::new());
static NEXT_ARBITER: AtomicI64 = AtomicI64::new(1);

/// A verdict as bits: owner (0-1), gesture (2-4), cancel (5), the bubble's action + 1 (6-8), the widget's event + 1
/// (9-10), edge (11). WidgetGestureArbiter reads them.
fn verdict_bits(v: GestureVerdict) -> i32 {
    v.owner as i32
        | (v.gesture as i32) << 2
        | i32::from(v.cancel) << 5
        | v.action.map_or(0, |a| a as i32 + 1) << 6
        | v.event.map_or(0, |e| e as i32 + 1) << 9
        | i32::from(v.edge) << 11
}

/// `-1` for no press.
fn maybe_bits(v: Option<GestureVerdict>) -> i32 {
    v.map_or(-1, verdict_bits)
}

fn with_arbiter<T>(id: i64, failed: T, body: impl FnOnce(&mut GestureArbiter) -> T) -> T {
    let mut arbiters = ARBITERS.lock().unwrap_or_else(|poisoned| poisoned.into_inner());
    arbiters.get_mut(&id).map_or(failed, body)
}

/// A new arbiter: its id (> 0).
#[unsafe(no_mangle)]
pub extern "C" fn twc_arbiter_create() -> i64 {
    let id = NEXT_ARBITER.fetch_add(1, Ordering::Relaxed);
    ARBITERS.lock().unwrap_or_else(|poisoned| poisoned.into_inner()).insert(id, GestureArbiter::new());
    id
}

#[unsafe(no_mangle)]
pub extern "C" fn twc_arbiter_destroy(id: i64) {
    ARBITERS.lock().unwrap_or_else(|poisoned| poisoned.into_inner()).remove(&id);
}

/// A pointer goes down at `t` ms, (`x`, `y`) CSS px from the widget's leading edge and top, with the widget's claim
/// (non-zero is true). The verdict's bits, or -1 for no arbiter.
#[unsafe(no_mangle)]
#[allow(clippy::too_many_arguments)]
pub extern "C" fn twc_arbiter_down(id: i64, t: f64, x: f64, y: f64, claim_x: i32, claim_y: i32, hold: i32, mouse: i32, button: i32) -> i32 {
    let claim = WidgetGestureClaim { x: claim_x != 0, y: claim_y != 0, hold: hold != 0 };
    let pointer = if mouse != 0 { PointerKind::Mouse } else { PointerKind::Touch };
    with_arbiter(id, -1, |a| verdict_bits(a.down(t, x, y, claim, pointer, button)))
}

#[unsafe(no_mangle)]
pub extern "C" fn twc_arbiter_move(id: i64, t: f64, x: f64, y: f64) -> i32 {
    with_arbiter(id, -1, |a| maybe_bits(a.move_to(t, x, y)))
}

#[unsafe(no_mangle)]
pub extern "C" fn twc_arbiter_tick(id: i64, t: f64) -> i32 {
    with_arbiter(id, -1, |a| maybe_bits(a.tick(t)))
}

#[unsafe(no_mangle)]
pub extern "C" fn twc_arbiter_up(id: i64, t: f64, x: f64, y: f64) -> i32 {
    with_arbiter(id, -1, |a| maybe_bits(a.up(t, x, y)))
}

#[unsafe(no_mangle)]
pub extern "C" fn twc_arbiter_cancel(id: i64) {
    with_arbiter(id, (), |a| a.cancel());
}

/// When the press becomes a hold, in ms on the arbiter's clock; -1 for none.
#[unsafe(no_mangle)]
pub extern "C" fn twc_arbiter_hold_deadline(id: i64) -> f64 {
    with_arbiter(id, -1.0, |a| a.hold_deadline().unwrap_or(-1.0))
}

/// A FilterPush's filters (display_list.h's Filter as parallel arrays: kind, amount, x, y, ARGB) over premultiplied
/// R, G, B, A bytes, in place; a kind out of range is skipped. False when the memory for the pass was not there (the
/// pixels as they were).
fn filter(pixels: &mut [u8], w: i32, h: i32, stride: usize, steps: (&[i32], &[f32], &[f32], &[f32], &[i32]), scale: f32) -> bool {
    let (kinds, amounts, xs, ys, colors) = steps;
    let mut filters = Vec::new();
    if filters.try_reserve_exact(kinds.len()).is_err() {
        return false;
    }
    for ((((&kind, &amount), &x), &y), &argb) in kinds.iter().zip(amounts).zip(xs).zip(ys).zip(colors) {
        let Some(kind) = u8::try_from(kind).ok().and_then(FilterKind::from_u8) else {
            continue;
        };
        let argb = argb as u32;
        let color = Color { r: (argb >> 16) as u8, g: (argb >> 8) as u8, b: argb as u8, a: (argb >> 24) as u8 };
        filters.push(Filter { kind, amount, x, y, color });
    }
    filters.is_empty() || try_filter_pixels(pixels, w, h, stride, false, &filters, scale)
}

/// CSS filters over a bitmap's premultiplied R, G, B, A pixels, in place: `height` rows of `width` pixels, `stride`
/// bytes apart; the filters as `count` entries of five parallel arrays; `scale` px per CSS px. Returns 0 when the
/// memory for the pass was not there (the pixels as they were), else 1.
///
/// # Safety
/// `pixels` is `stride * height` writable bytes, and each array `count` readable entries, aligned for its type (any
/// may be null when `count` is 0); no array overlaps `pixels`, and nothing else changes any of them during the call.
/// Any thread may call it, at the same time as others on other buffers.
#[unsafe(no_mangle)]
#[allow(clippy::too_many_arguments)]
pub unsafe extern "C" fn twc_filter_pixels(
    pixels: *mut u8,
    width: i32,
    height: i32,
    stride: usize,
    kinds: *const i32,
    amounts: *const f32,
    xs: *const f32,
    ys: *const f32,
    colors: *const i32,
    count: usize,
    scale: f32,
) -> i32 {
    if pixels.is_null() || width <= 0 || height <= 0 || count == 0 {
        return 1;
    }
    if kinds.is_null() || amounts.is_null() || xs.is_null() || ys.is_null() || colors.is_null() {
        return 1;
    }
    // No allocation is longer than `isize::MAX` bytes (on a 32-bit ABI a `usize` size can be).
    let Some(size) = stride.checked_mul(height as usize).filter(|&size| size <= isize::MAX as usize) else {
        return 1;
    };
    // SAFETY: the caller's contract: `size` writable bytes at `pixels`, alive, not otherwise used for the call and
    // no part of any of the arrays.
    let pixels = unsafe { std::slice::from_raw_parts_mut(pixels, size) };
    // SAFETY: the caller's contract: `count` entries at `kinds`, aligned, alive and unchanged for the call; so for
    // the four arrays below.
    let kinds = unsafe { std::slice::from_raw_parts(kinds, count) };
    // SAFETY: as for `kinds`.
    let amounts = unsafe { std::slice::from_raw_parts(amounts, count) };
    // SAFETY: as for `kinds`.
    let xs = unsafe { std::slice::from_raw_parts(xs, count) };
    // SAFETY: as for `kinds`.
    let ys = unsafe { std::slice::from_raw_parts(ys, count) };
    // SAFETY: as for `kinds`.
    let colors = unsafe { std::slice::from_raw_parts(colors, count) };
    let steps = (kinds, amounts, xs, ys, colors);
    i32::from(filter(pixels, width, height, stride, steps, scale))
}

#[cfg(test)]
mod tests {
    use super::*;
    use twidget_gesture::{BubbleAction, Gesture, GestureEvent, GestureOwner};

    #[test]
    fn verdict_bits_are_the_layout_the_java_reads() {
        let v = GestureVerdict {
            owner: GestureOwner::Bubble,
            gesture: Gesture::MenuClick,
            cancel: true,
            action: Some(BubbleAction::Back),
            event: Some(GestureEvent::ContextMenu),
            edge: true,
        };
        assert_eq!(verdict_bits(v), 2 | 6 << 2 | 1 << 5 | 4 << 6 | 2 << 9 | 1 << 11);
        assert_eq!(verdict_bits(GestureVerdict::default()), 0);
        assert_eq!(maybe_bits(None), -1);
    }

    #[test]
    fn an_arbiter_lives_by_its_id() {
        let id = twc_arbiter_create();
        assert!(id > 0);
        // A tap: the widget's.
        let down = twc_arbiter_down(id, 0.0, 100.0, 20.0, 0, 0, 0, 0, 0);
        assert_ne!(down, -1);
        assert_eq!(twc_arbiter_hold_deadline(id), 500.0);
        let up = twc_arbiter_up(id, 50.0, 100.0, 20.0);
        assert_eq!(up & 3, GestureOwner::Widget as i32);
        assert_eq!((up >> 2) & 7, Gesture::Tap as i32);
        twc_arbiter_destroy(id);
        // Gone: every call answers as for no arbiter, a second destroy too.
        assert_eq!(twc_arbiter_down(id, 0.0, 1.0, 1.0, 0, 0, 0, 0, 0), -1);
        assert_eq!(twc_arbiter_move(id, 0.0, 1.0, 1.0), -1);
        assert_eq!(twc_arbiter_hold_deadline(id), -1.0);
        twc_arbiter_cancel(id);
        twc_arbiter_destroy(id);
        assert_eq!(twc_arbiter_tick(0, 0.0), -1);
    }

    #[test]
    fn filters_go_through_as_the_cpp_passed_them() {
        // One opaque red pixel, inverted: cyan; an unknown kind is skipped.
        let mut pixels = [255u8, 0, 0, 255];
        let (kinds, amounts, zeros, colors) = ([5, 99, -1], [1.0f32; 3], [0.0f32; 3], [0i32; 3]);
        // SAFETY: the pixel and the three-entry arrays outlive the call.
        let done = unsafe {
            twc_filter_pixels(
                pixels.as_mut_ptr(),
                1,
                1,
                4,
                kinds.as_ptr(),
                amounts.as_ptr(),
                zeros.as_ptr(),
                zeros.as_ptr(),
                colors.as_ptr(),
                3,
                1.0,
            )
        };
        assert_eq!(done, 1);
        assert_eq!(pixels, [0, 255, 255, 255]);

        // Only unknown kinds: nothing to do.
        let mut same = [10u8, 20, 30, 255];
        // SAFETY: the pixel and the one-entry arrays outlive the call.
        let done = unsafe {
            twc_filter_pixels(
                same.as_mut_ptr(),
                1,
                1,
                4,
                [42].as_ptr(),
                [1.0].as_ptr(),
                [0.0].as_ptr(),
                [0.0].as_ptr(),
                [0].as_ptr(),
                1,
                1.0,
            )
        };
        assert_eq!((done, same), (1, [10, 20, 30, 255]));

        // A drop shadow's colour is ARGB: an opaque blue shadow under a transparent pixel.
        let mut clear = [0u8; 4];
        let blue = 0xff0000ffu32 as i32;
        // SAFETY: as above.
        unsafe {
            twc_filter_pixels(
                clear.as_mut_ptr(),
                1,
                1,
                4,
                [9].as_ptr(),
                [0.0].as_ptr(),
                [0.0].as_ptr(),
                [0.0].as_ptr(),
                [blue].as_ptr(),
                1,
                1.0,
            )
        };
        assert_eq!(clear, [0, 0, 0, 0], "the shadow is the image's alpha, none here");

        // Null buffers and empty sizes leave everything alone.
        assert_eq!(
            // SAFETY: a null buffer is accepted.
            unsafe {
                twc_filter_pixels(
                    std::ptr::null_mut(),
                    1,
                    1,
                    4,
                    kinds.as_ptr(),
                    amounts.as_ptr(),
                    zeros.as_ptr(),
                    zeros.as_ptr(),
                    colors.as_ptr(),
                    3,
                    1.0,
                )
            },
            1
        );
        assert_eq!(
            // SAFETY: a null array is accepted.
            unsafe {
                twc_filter_pixels(
                    pixels.as_mut_ptr(),
                    1,
                    1,
                    4,
                    std::ptr::null(),
                    amounts.as_ptr(),
                    zeros.as_ptr(),
                    zeros.as_ptr(),
                    colors.as_ptr(),
                    3,
                    1.0,
                )
            },
            1
        );
    }
}
