# Building Nanogram for Android

Everything goes through `Tools/dev/ng`. First time on a Mac:

```sh
brew install openjdk@21 ccache rustup meson nasm pkg-config
brew install --cask android-commandlinetools
rustup toolchain install 1.99.1 --profile minimal
rustup target add --toolchain 1.99.1 aarch64-linux-android
Tools/dev/ng setup       # pinned SDK/NDK/CMake, local.properties, hooks, shallow submodules
Tools/dev/ng prebuild    # native static libraries into ~/.cache/nanogram-android/prebuild/<key>
Tools/dev/ng build       # arm64 debug APK into build-output/<build>/
Tools/dev/ng install     # adb install -r
```

Release: `Tools/dev/ng signing init` once (keystore in `~/.config/nanogram-android/signing`, back it up),
then `Tools/dev/ng build release`. Push notifications need our Firebase config at
`~/.config/nanogram-android/google-services.json` (Firebase project `nanogram-3f206`, app `org.klaipher.nanogram`).
`ng` copies it into the app for release builds only: debug builds (`.beta`) have no Firebase app, so they build without push.

## What makes it fast and small

| Technique | Where | Effect |
|---|---|---|
| Pinned, current toolchain | `Tools/dev/toolchain.properties` (read by ng and Gradle) | JDK 21, Gradle 9.9, AGP 9.5, Kotlin 2.5, NDK r30, CMake 4.1, build-tools 37, Rust 1.99.1 |
| arm64-v8a only | root `build.gradle` `nanogramAbiFilters` | one native build instead of four; `-PnanogramAbis=all` for all ABIs |
| ccache for every native compile, including the FFmpeg, libvpx and dav1d prebuilds | `jni/CMakeLists.txt` `NANOGRAM_CCACHE`; `prebuild/common.sh` `CCACHE_LAUNCHER` (make-time `CC=`, meson cross-file list), cap 8 GB | clean native rebuilds become cache hits; shared across worktrees (`CCACHE_BASEDIR`) |
| Shared ThinLTO cache for release links | `NANOGRAM_THINLTO_CACHE_DIR` = `~/.cache/nanogram-android/thinlto`, `jni/CMakeLists.txt` | the lld cache (2 GB, self-pruning) survives new `.cxx/<hash>` trees, prebuild-key changes and worktrees |
| One Rust 1.99.1 for the Rust bundle `libtgrust.a` (tlottie, tinyasr, tinylid, gram-wallet/wallet-engine, mtproto-ffi) and the widgets' Rust half with Nova (`prebuild/build_twidget_rust.sh`, the widgets' JavaScript engine); cargo target dirs under prebuild-work | `toolchain.properties` `rust=`, `ng prebuild` (`RUSTUP_TOOLCHAIN`, `CARGO_TARGET_DIR`) | same compiler as iOS/macOS; cargo skips unchanged crates (`~/.cache/nanogram-android/prebuild-work/<worktree hash>`), and the target dirs stay under the prebuild-work cap |
| Host tool versions in the prebuild key | `ng` `build_tool_versions` | a Homebrew or `rustup` upgrade rebuilds the prebuilts instead of reusing stale archives; the values are recorded in the cache entry's `COMPLETE` |
| Wallet engine release profile: `opt-level = 3`, fat LTO (the bundle's root profile applies to the wallet crates; no per-package `opt-level = "z"`) | `jni/rust-bundle/Cargo.toml` | speed over size for PBKDF2/mnemonic work. Verify: `CARGO_TERM_VERBOSE=true Tools/dev/ng prebuild --force` logs `-C opt-level=3` (never `opt-level=z`) for gram_wallet, wallet_engine, ton, ton_connect_core, ton_connect_client and uniffi_core, and `-C lto=fat` for tgrust; `$BUILD_DIR/bindings` unchanged; `llvm-nm --defined-only --extern-only libtgrust.a` shows only `tlottie_`/`tinyasr_`/`tinylid_`/`mt_`/`uniffi_`/`UNIFFI_`/`ffi_wallet_`/`ffi_gram_` symbols; libtmessages links |
| RELR plus APS2 packed relocations for libtmessages and libtwidget (non-Debug; the NDK driver already adds plain relr at API 31 for every configuration) | `jni/CMakeLists.txt` `-Wl,--pack-dyn-relocs=android+relr` | RELR packs relative relocations, APS2 packs the rest; loader support since API 30, so only valid at minSdk 31. Verify: `llvm-readelf -d` shows `ANDROID_RELR`/`ANDROID_RELRSZ`/`ANDROID_RELRENT` and `ANDROID_RELA`/`ANDROID_RELASZ`; `llvm-readelf -S` shows `.relr.dyn` and compare `.rela.dyn` with the previous APS2 build; cold start on an Android 12 device |
| minSdk 31, native API level 31 | `TMessagesProj/build.gradle`, `TMessagesProj_App/build.gradle`, `Tools/dev/toolchain.properties` `prebuildApi=31` | one property drives CMake (`ANDROID_PLATFORM`) and every prebuild script; changing it changes the prebuild cache key (full rebuild). Verify: merged manifest `minSdkVersion=31`, `aapt2 dump badging` sdkVersion:'31', link succeeds |
| Debug native without LTO | `jni/CMakeLists.txt` | fast links in debug; release uses ThinLTO (see the shared ThinLTO cache above) |
| Native prebuilts from source, cached by content | `ng prebuild` | rebuilt with our NDK/flags only when a submodule, script or the NDK changes; no binaries in git: upstream's committed `jni/prebuild/lib` and `include` (4 ABIs, 78 files, 203.7 MiB of blobs) were deleted, so `Tools/dev/ng` is the only supported build path (CMake fails with "run Tools/dev/ng prebuild / build" when `nanogramPrebuildDir` is missing; `ng build --upstream-prebuilts` is gone; plain Gradle or Android Studio must pass `-PnanogramPrebuildDir=<cache dir from ng prebuild>`) |
| Configuration cache (parallel) + build cache | `gradle.properties` | no-op builds in seconds; tasks restored from cache after `clean` |
| Only the shipped modules | `settings.gradle` | 11 of 40 androidx/media modules; upstream's Huawei/HockeyApp/Standalone/test apps are not included (folders stay as upstream); they keep minSdk 23/26 and fail manifest merging against the minSdk 31 library (need `tools:overrideLibrary`, unsupported) |
| Non-transitive R, no Jetifier | `gradle.properties` | smaller R classes, no bytecode rewriting of dependencies |
| Uncompressed, 16 KB-aligned native libraries | app `packaging.jniLibs`, `ANDROID_SUPPORT_FLEXIBLE_PAGE_SIZES` | no extracted copy on the device, ready for 16 KB-page devices |
| Shallow submodules | `ng setup` | pinned commits only |

## libopus (float, with OSCE, deep PLC and DRED)

`prebuild/build_opus.sh` builds libopus 1.6.1 with opus's own CMake and the options of the shared `shared/opus/opus-options.sh`
(floating point, NEON intrinsics, OSCE LACE + NoLACE + bandwidth extension, deep PLC, and DRED; every model's weights compiled
in, no `USE_WEIGHTS_FILE`, so nothing is downloaded at run time). The model weights are
fetched by `shared/opus/fetch-models.sh` (pinned sha256, cache `~/.cache/nanogram-deps/opus-models`, first prebuild needs the
network for about 135 MB) into a copy of the opus submodule. The decoder only runs OSCE when a caller raises its complexity:
the "Enhance voice messages" switch does (`NanogramOpusDecoder`, voice-message playback only); deep PLC runs in calls (tgcalls
raises the decoder complexity to 5); DRED is sent and rebuilt only where tgcalls asks for it (`voip.OpusDred`'s server keys, a
1:1 call's `audio_dred`); recording stays at complexity 0. After a release build check the link map: `sh
shared/opus/check-link-map.sh --osce <TMessagesProj/.cxx/.../<ABI>/tmessages.49.map>` (the OSCE, deep-PLC and DRED objects
linked). Before deep PLC and DRED the libopus part of `libtmessages.so` was about 2.4 to 2.5 MB per ABI (0.14 MB fixed
point), 2.26 MB of it weights; deep PLC adds about 1.5 MB and DRED about 0.56 MB of weights (estimates from
`opus-options.sh`, not yet measured on Android).

## Native speed flags

Hot code (tgnet, sqlite, image/gif/lottie glue, opus, FFmpeg, libvpx) is built for speed (-O2, no `--enable-small`);
cold code (libsrtp, sframe, tgcalls_tp: pffft, rnnoise-vad weights) stays -Os. libvpx arm64 adds dotprod/i8mm kernels chosen at run time. Compare before and
after with `ng build release` on both commits: `ls -l` of `libtmessages.49.so` and APK size, and
`unzip -l` for per-library sizes. Quick speed check on a device or emulator: `adb shell am start -W` cold start and
`dumpsys gfxinfo` jank on a long chat list (sqlite), voice-message playback CPU (`top -H`), a VP9 .webm sticker
(libvpx). Verify with `compile_commands.json` that tgnet/sqlite sources, `jni.c` and `image.cpp` end with `-O2` (the last `-O` on
the line wins; a trailing `-Os` or `-O3` means an interface option of a linked target overrode it).
## Profiles (ART baseline profile, startup profile)

Sideloaded APKs get no Play cloud profile, so without help ART compiles nothing ahead of time and picks methods only
from what it sees at runtime. The APK therefore carries its own profile and hands it to ART itself. This does not make
first runs fast: ART compiles the profile at the next background dexopt (device idle and charging), so the gain is a
better-chosen set of methods at that first dexopt. Install-time compilation would need a `.dm` dex-metadata file in the
install session (not done: the in-app updater and `adb install` ship only the APK). To test the effect right away:
`adb shell cmd package compile -m speed-profile -f org.klaipher.nanogram`.

| Piece | Where | Effect |
|---|---|---|
| Profile in the APK | AGP packs `assets/dexopt/baseline.prof` (+ `.profm`) from `TMessagesProj_App/src/main/baseline-prof.txt` and `src/main/generated/baselineProfiles/baseline-prof.txt` in release builds; R8 rewrites it to the obfuscated names | known-hot classes and methods are compiled ahead of time at the next background dexopt |
| `androidx.profileinstaller` 1.4.1 | app dependency | writes the profile to ART's profile location on first launch (API 24+), no Play Store needed |
| Startup profile | `src/main/generated/baselineProfiles/startup-prof.txt` (logged-out start) plus hand-written `src/main/baselineProfiles/startup-prof.txt` (logged-in start: LaunchActivity, MainTabsActivity, DialogsActivity, chat list, storage), `dexLayoutOptimization = true` | R8 groups startup classes at the front of the dex files: fewer page faults on cold start. Only files named `startup-prof.txt` feed it; the S flags in `baseline-prof.txt` do not |
| Hand-written rules | `TMessagesProj_App/src/main/baseline-prof.txt` (wildcards) | post-login paths the emulator cannot reach: chat list, open chat, images, storage, connection callbacks, emoji and theme drawing |
| Generator | `:baselineprofile` (macrobenchmark `BaselineProfileRule`) | records the logged-out start: cold start, intro swipes, Start Messaging, permission dialogs ("Don't allow"), phone login, country picker, diagnostics screen |

Note: the generated profiles (`src/main/generated/baselineProfiles/baseline-prof.txt` and `startup-prof.txt`) are not committed yet, so only the hand-written `baseline-prof.txt` and the logged-in `src/main/baselineProfiles/startup-prof.txt` are in effect until `Tools/dev/ng profile` is run on `nanogram-api36-16k` and its output committed (AND-OPT-1).

Regenerate with the AVD `nanogram-api36-16k` running (API 36, not logged in):

```sh
Tools/dev/ng profile            # -> TMessagesProj_App/src/main/generated/baselineProfiles/, prints the line counts
git add TMessagesProj_App/src/main/generated   # review the diff first, then commit
```

`ng profile` builds the app's `nonMinifiedRelease` variant (arm64, release native code), installs it on the emulator,
runs the generator and merges the result into `src/main`. The `:baselineprofile` module is only part of the build with
`-Pnanogram.baselineProfile=true`, which `ng profile` sets, so normal builds do not include it. While it is
set only the `afat` release family exists; without it the profile-only `nonMinifiedRelease` and `benchmarkRelease`
variants are disabled. Regenerate after large UI or startup changes and at upstream release syncs
(class and method names move); the committed profile keeps working in between, stale rules are ignored. Check a release
APK with `unzip -l <apk> | grep dexopt` (expect `baseline.prof` and `baseline.profm`).

## Measurements

Apple M-series, 10 cores; arm64 debug unless noted. Recorded by `ng metrics` (`~/.cache/nanogram-android/logs/metrics.tsv`).

| Build | Time | APK | Notes |
|---|---|---|---|
| Upstream 13.2.2, AGP 8.13, NDK 27 (cold) | 306 s | 72 MB | native full LTO, compressed native libs |
| Nanogram, first build (empty ccache) | 323 s | 101 MB | uncompressed native libs, no LTO in debug |
| Nanogram, no-op rebuild | 3 s | | configuration cache |
| Nanogram, `clean` rebuild, warm caches | 54 s | | 100 % ccache hits, 83 tasks from build cache |
| Nanogram on Gradle 9.9/AGP 9.5/NDK r30, native rebuilt (new abseil/BoringSSL) | 333 s | 98.7 MB | libtmessages 39 MB (upstream debug 43 MB) |
| Native prebuilts from source, arm64 (`ng prebuild`) | 282 s cold, 234 s after a pin change | 56 MB cache | upstream commits 204 MB of prebuilts for 4 ABIs |
| Release arm64 (R8 full mode, resource shrinking, full LTO, v1+v2+v3 signed) | 182 s; 100 s after a resource change | 57.5 MB | 16 KB-aligned, uncompressed native libs |

Disk: one native configuration tree (`TMessagesProj/.cxx/<type>/<hash>`) is about 2.5 GB; `ng prune` keeps only the
newest per build type. ccache is capped at 8 GB (0.9 GB after a full arm64 build).

## Measuring the build-system changes

- Reproducibility gate (ccache must not change bytes): `NANOGRAM_CCACHE= Tools/dev/ng prebuild --force` (an explicitly empty value turns ccache off in ng; `CCACHE_DISABLE=1` also works), save
  `shasum -a 256 ~/.cache/nanogram-android/prebuild/<key>/lib/arm64-v8a/*.a`; then `ccache -z` and run
  `Tools/dev/ng prebuild --force` twice with ccache. The sha lists must be identical; the second ccache run should show
  high hit rates in `ccache -s` and a much shorter time in `Tools/dev/ng metrics`.
- Rust: `strings <lib>.a | grep 'rustc version'` on libtgrust.a shows 1.99.1; after touching a
  prebuild script, the wallet crates log as `Fresh` in the prebuild log.
- ThinLTO cache: `ng build release` twice with `rm -rf TMessagesProj/.cxx/RelWithDebInfo*` in between; the second link
  of libtmessages is much shorter and `ls ~/.cache/nanogram-android/thinlto` holds entries.
- The prebuild runs without `CCACHE_BASEDIR` (ccache would rewrite absolute paths and change `__FILE__` in FFmpeg objects), so
  ccache output is byte-identical to a build without it; hits are shared within one worktree path, not across worktrees.
  `ng prebuild` also installs the pinned Rust toolchain and the Android targets for the selected ABIs up front.
- Running a prebuild script by hand writes into `jni/prebuild/{lib,include,pkgconfig}` (git-ignored); point `LIB_DIR`/`INCLUDE_DIR`/`PKGCONFIG_DIR` at a cache-shaped directory with a `COMPLETE` file to build against it. It now defaults to the NDK and API pinned in `toolchain.properties` (env still wins).

## Google Play flavor

`Tools/dev/ng build release --store play` builds the `afatPlay` flavor (purchases of Telegram products off, GitHub updater off, same package and key). See `docs/nanogram/store-builds.md`.

## Native and upstream build diagnostics

- The standalone ARM64 build uses Meson 1.12.1. The host TDLib generators use the Apple linker’s library ordering. Device archives keep the full object flags.
- The Android widget engine is the official Nova revision `e9676f1220` selected in the shared manifest. Its `nova_vm` crate emits 12 diagnostics with the pinned Rust toolchain, covering unused declarations, unreachable patterns, visibility, a renamed atomic operation and a stale lint expectation. A clean checkout of the public app needs publicly reachable sources. Keep these diagnostics visible and recheck at the next official source update. Do not substitute a private repository or patch the local checkout.
- The baseline profile plugin reports disabled benchmark and non-minified variants. The app intentionally builds only the selected release family when generating profiles. Check the variant filter and the profile task together whenever this plugin changes.
- D8 reports missing Kotlin companion metadata in the precompiled Google `play-services-recaptchabase:16.1.0` artifact. This dependency comes from the upstream sign-in stack. Verify the artifact again when that dependency changes. The app does not rewrite the downloaded bytecode.
- The upstream Media3 decoder and Java sources use deprecated APIs. Compiler summaries for those dependencies remain visible. The hook checks individual warnings on changed lines.
