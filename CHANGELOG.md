# Changelog (private, detailed)

Newest first: version, build number, date, commit; what changed and how.


## Unreleased

- 2027-01-01. (5d67ca526) shared 34074ea8a → 704011410. Recorded the Mac inspector and library revision in the common dependency manifest. No change to the Android application.

- 2027-01-01. (f3e10b084) shared 8eae34b1b → 34074ea8a. Recorded the Mac editor initial panel sizes in the common dependency manifest. No change to the Android application.

- 2027-01-01. (5cb72a764) shared 739fdfaa9 → 8eae34b1b. Updated only the Mac editor revision in the common dependency manifest. No change to the Android application.

- 2027-01-01. (`191f9aea`) twidget ab61acd58 → 0d7236dad and shared f444855ff → 739fdfaa9. Only the Apple package manifest and fork records changed. Android uses the same native sources.

- 2027-01-01. (`a6e0f86b`) TDLib host generator links let CMake remove duplicate static libraries. Android target objects keep the full reproducibility and hardening flags.

- 2026-12-31. (`31d787712`) wallet-engine 51aad35e6 → 44d6ca397, shared 2896a4285 → f444855ff. The C++ generator reads version 33 of the UniFFI contract and emits stable type order. The dav1d prebuild requires Meson 1.12.1.

- 2026-12-31. (`45284b01d`) FFmpeg 91e49163f → 68e0e1e4d and shared f05085b0b → 2896a4285. Unsupported audio frames leave the bit-rate average intact. Both wallet builds resolve UniFFI 0.33.0. OpenH264 reads version information from its actual checkout.

- 2026-12-31. (`7e91c71af`) The pre-push check resolves every fork in its own repository, including linked worktrees. The BoringSSL library build no longer configures the unused host benchmarks when cross-compiling crypto and ssl.

- 2026-12-31. (060c29db4) opus ef253f5da → 853a187fc, shared a40eebbdb → f05085b0b. Intrinsic declarations follow the configured Arm baseline. Runtime feature selection stays enabled where required.

- 2026-12-31. (63923fe25) shared fc0b226a4 → a40eebbdb. Limit the Nova bytecode compiler import to TypeScript builds.

- 2026-12-31. Shared pins (`3b0615b0a`, `c14041dd`, `803b2701`, `1eaca5c6`). MTProto a5fa83a → d8a0aa8, tgcalls fa0c16e → 74efbca, WebRTC f3fd9a2 → 67f17b7, FFmpeg 2aeca4e → 91e4916, wallet-engine 93ded81 → 51aad35 and shared 4485a10 → fc0b226. The WebRTC headers declare pointer contracts. FFmpeg selects the stack diagnostic for the compiler. The generator drops cbindgen. Android keeps its own scheduling, video renderer and official Nova revision.

- Update the common wallet to UniFFI 0.33 (`93ded813`) and QuickJS-NG to 0.19 (`eb331ce` widget-sandbox pin).
  The Kotlin binding generator built with the new wallet version.

- Pins of 31 December: twidget ab61acd5 and the shared manifest 6416cd6 (webrtc f3fd9a26 and jlatexmath 77c27f56 moved with the
  warning fixes). No behaviour change on Android.
- **First full build and unit tests of this round** (2026-12-31, arm64 debug, `ng check`), and every compiler warning it printed
  (1,102 places):
  - The call engine, tgnet and the client library are compiled with fast math that keeps infinity and NaN. Congestion control and
    statistics compare with both, and plain `-ffast-math` lets the compiler assume they never occur.
  - Two progress circles (`ContextProgressView`, `ProgressButton`) turn at the same speed at 60 and 120 Hz; the fraction of a degree was
    dropped on every frame.
  - `EncryptedFileInputStream` moves its decryption offset by the bytes read or skipped, and refuses an offset beyond the range.
  - An alert measures its row of buttons without dropping a fraction of a pixel per button before it chooses rows or a column.
  - The other lossy compound assignments (381 in all) say their cast; unchecked casts and raw types have their types or one helper with a reason.
  - `-Wno-nullability-completeness` for WebRTC's headers only, as on iOS and the Mac; `slCreateEngine` is marked at its one call.
- **Shared libraries: the pins of iOS and the Mac** (2026-12-30; nothing built for Android): mtproto-engine a5fa83a7,
  tgcalls fa0c16e0, webrtc 869d918d, twidget 7aca1394, widget-sandbox 526f1bd1, tlottie 307266d3, tinyasr d3a189ec,
  tinylid 49037cf9, wallet-engine 0eac941c, libprisma c818cc7e, libvpx c178e2fa, `shared` 8e2ad5e1; Nova stays on
  Telegram's own commit. The Rust libraries are on edition 2024 with unsafe code forbidden in pure modules and
  checked arithmetic in file readers; tgcalls has libc++'s extensive checks in signalling and message parsing. What each move brings is in the fork's own `CHANGELOG.md`. The C headers keep their functions
  and types (annotations and comments only), so the JNI code does not change. `jni/gram-wallet/Cargo.toml` names the
  wallet engine's exact versions (serde 1.0.230, serde_json 1.0.157); the lock files of `rust-bundle` and `gram-wallet`
  follow, which also clears the published advisories for serde_json, curve25519-dalek, anyhow and rustix.
  `cargo metadata --locked` accepts both.
- **Stricter checks of sticker files** (2026-12-30, `jni/lottie.cpp`): a received animated sticker is checked against
  the engine's own size limit while it is read. No sticker that opened before is refused. NDK syntax for arm64; no app
  build.
- **Stricter checks of livestream parts** (2026-12-30, `jni/voip/broadcast`): the parsers are brought in line with iOS
  and the Mac and take `std::span`. `BroadcastAudioCore`, `BroadcastAudioLevels` and `BroadcastSpscQueue` are the
  Mac's current files again: an activation is read before the command queue is drained, and the queue's last slot is
  kept for a reset. The JNI layer bounds what it copies and passes on. Checked: the iOS differential tests and the
  core's tests compiled against these files on a Mac with AddressSanitizer and UndefinedBehaviorSanitizer (core also
  with ThreadSanitizer); NDK syntax for arm64 and armv7. No app build, the device tests were not run.
- **Native code hardening** (2026-12-30): every CMake target and every prebuild script (`jni/CMakeLists.txt`,
  `jni/prebuild/common.sh`) now names stack canaries, zeroed automatic variables, `_FORTIFY_SOURCE=2`, libc++'s fast
  hardening and, on arm64, `-mbranch-protection=standard`; `-Werror=format-security` is on for C++. FFmpeg, libvpx
  and opus leave arrays over 256 bytes uninitialised (measured on the same sources on a Mac host: at most 0.4% more
  instructions). `gifvideo.cpp` logs FFmpeg's lines as plain text. The dav1d, libvpx, opus, FFmpeg and openh264
  scripts ran for arm64-v8a and their archives carry the canary and BTI marks; no app build.
- **Stricter handling of edge cases in native code** (2026-12-30; syntax check for arm64, no app build): call
  signaling data, datacenter choice, link decoding and two log lines (`org_telegram_messenger_voip_Instance.cpp`,
  `tgnet/ConnectionsManager.cpp`, `gifvideo.cpp`).
- **Widget engine wrappers: overflow checks and tighter unsafe code** (2026-12-30): `jni/twidget/rust/Cargo.toml` turns integer overflow checks on for the engine's twidget crates on 64-bit too (the 32-bit ABIs already had them), so a wrapped size stops that widget instead of going on. Measured on the renderer's benchmark (M4): 0.3 to 0.8 % more instructions, +20 KB; Nova and its parser are unchanged. Both wrappers (`rust`, `client`) now deny undocumented or multiple-operation unsafe blocks; a `tws_create` without parameters releases the host, as the header says. The engine wrapper keeps the bridge's context as a pointer instead of an address, which removes two of its four `unsafe impl`s. Its session test waits for the widget instead of a fixed half second. Host tests pass (also with AddressSanitizer and ThreadSanitizer), the wrappers type-check for all four ABIs, nothing built for Android.
- **Large conference calls: less work for every join and leave** (2026-12-30): `jni/tde2e/bridge.cpp` sets the tde2e
  library to log errors only. `ConferenceCall.java` builds its `call_describe*` and state log lines only when logs are
  on (they were computed and thrown away), and `reset()` releases the call's key together with the call. Host build of
  the pinned library on an M4, 400 broadcasts of 200 participants: the library's own log took 370 M of 534 M
  instructions. The bridge passes a syntax check for arm64, armv7 and x86-64; the Java file was not compiled here, no
  call made.
- **Wallet: integer overflow checks** (2026-12-30): `jni/rust-bundle/Cargo.toml` turns them on for gram-wallet, wallet-engine, ton, ton_core and ton-connect-core, so an amount or length from a contract or link that would wrap ends in a stop. Measured on an M4 while parsing cells and links: 0.6 to 1.0 % more instructions. The wallet's tests and 1 million fuzz runs with the checks on reach none. Not built for Android.
- **Rust network engine: integer overflow checks** (2026-12-30): `jni/rust-bundle/Cargo.toml` turns them on for
  mtproto-core, mtproto-engine and mtproto-ffi. Measured on an M4: at most 0.7% more instructions. Not built here.
- **Stricter checks of video files and livestream video** (2026-12-30): new `jni/ffmpeg_limits.h`, used by
  `gifvideo.cpp` and `ffmpeg_jni.cc`, and the same in `voip/broadcast/BroadcastVideoDecoder.cpp`: the software video
  decoders limit the picture size they accept. Thumbnails and seek previews of 8K phone recordings keep working.
  Compiled for arm64, armv7 and x86-64 (syntax only), not run.
- **Shared pins, the same day on iOS, Mac and Android** (2026-12-29, r1230; nothing built here yet): mtproto-engine 9ee72b1 (C interface 6: `mt_session_renew_temporary_key`, for hosts that sleep between syncs; `EngineHost.cpp` expects 6 and does not call it), tgcalls d1f05de (one noise suppressor in both group engines, spatial voices and call traffic priority: off, no Android switch; the rest is iOS and Mac sources), webrtc 05c888b (Opus `dred_on_demand`, a socket service type; both off unless asked for), opus ef253f5 (DRED on demand, off by default; dot product at run time on Apple only), ffmpeg 2aeca4e (VideoToolbox only), sqlite 4e34e0f (records only), tinyasr 9bd9c68 (still version 9: version 10's speedups without its interface or packs, cheaper live dictation, a 5 x 16 f32 kernel and an int4 kernel for chips without the dot product; the matrix unit is Apple only), widget-sandbox 72b4118 (one iOS build mark), tinylid 90b7530 (`tinylid_log_mel` refuses a model without 80 mel bins; weights stay 4-bit in memory: 34 to 5 MB; integer kernels picked at run time, about a third of the CPU cycles on chips with the dot product, measured on an M4 forced to them; a probability can move by up to 0.043, the top language stayed the same on 200 of 200 checks). 32-bit ARM was compiled but not run. The C headers of these three say buffer lengths, nullability and lifetimes (nothing changes for a compiler without the attributes).
- **Shared pins, the same day on iOS, Mac and Android** (2026-12-28, r1228; nanogram-deps 18b9207): tgcalls d00a2d0 (14.0.0 calls also write the quality line and the route; silent concealment is counted separately). Nothing Android-only changes.
- **Shared pins, the same day on iOS, Mac and Android** (2026-12-27, r1227; nanogram-deps 1716144; nothing built yet): mtproto-engine 606f629 (HTTP connections follow a network change, NAT64 for literal addresses, usage counting in the engine; the C interface only gains the optional `mt_engine_path_changed`, which `EngineHost.cpp` does not call: it resets the connections itself when the network type changes) and tgcalls ca86776 (system microphone mute; iOS sources only).

## 13.4.6 (202612261422) — 2026-12-26 — source 5ba9714b (since 202612231832 / 130729cb)

- **Release check**: `ng check` passed at 5ba9714b (also in the push hook); the release APK was installed over the published 13.4.4 on the API 36 emulator (16 KB pages) and started twice, signed out, as far as the phone number screen, with an empty crash log. Not checked: a signed-in account, calls, Camera2 and dictation on a real device, the refreshed news, profile and gift screens.

- **Telegram-Android 13.4.6 (7421)** (2026-12-26, r1226; snapshot e6c72a7c, previous base ff8d2918 = 13.4.4). `APP_VERSION_NAME` 13.4.6, `APP_VERSION_CODE` 7421.
  - **Widgets in Rust**: the engine end (sandbox core, validator, renderer) is upstream's Rust port, one static library `libtwidget_rust.a` from `jni/twidget/rust`, built by `prebuild/build_twidget_rust.sh` into the prebuild cache; `build_nova.sh`, the C++ core, litehtml and Nova's C interface are no longer compiled. The client's share (gesture policy, CPU filters) is `twidget_client` in `libtgrust.a`. Submodule path `jni/twidget/nova` is now `jni/twidget/nova-safe` (our pin e9676f12 stays, newer than upstream's a0d05eaa). `ng` hashes the five widget inputs into the prebuild key. Our fix: upstream's script reads Nova's commit from the old folder, so `COMMITS` said `unknown`.
  - **Widget bundles** are klaipher/widget-sandbox 0ea9f2be's `packages/android` ones (the validator decodes escaped CSS names before it checks them); `manifest.txt` is their SHA-256.
  - **Group calls**: every simulcast layer's hardware encoder binds its own EGL surface (klaipher/webrtc 235b8d5; upstream patches its in-tree copy, which we do not have). Before, only the encoder started last sent frames.
  - **Round videos**: when the active camera of a pair gives no frame for 2 s, it is reopened alone; no 60 fps for two cameras at once (upstream). Our 5 s common start timeout stays.
  - **A session waiting for its SIM to be confirmed** (`401 SIM_BIND_REQUIRED`) is no longer logged out (tgnet, and mtproto-engine for the Rust engine).
  - **Transcription** splits text into paragraphs with tinypar (`nativeLoad` takes a third model). News settings, profile and gift screens as upstream. The three experimental screens are always in the debug menu, their switch is gone.
- **Shared pins, the same day on iOS, Mac and Android** (nanogram-deps 82a6fca): tgcalls dd10fd43, webrtc 235b8d5, mtproto-engine 1194596 (upstream 21baadc; the authorization header for an HTTP proxy with a password leaves no copy in freed memory), tinyasr fb3b8733 (version 9), twidget 47522013, widget-sandbox 0ea9f2be, FFmpeg 63336f40, opus 8dfd6672 (deep PLC and DRED state resets), OpenH264 77c6eb49, libprisma 975cb63b, dav1d 1.6.0, TDLib 1.8.73 (61f2c63e), media 6114e7d7 (media3 1.11.2; `media3Version` in `TMessagesProj/build.gradle` follows).

## 13.4.4 (202612231832) — 2026-12-23 — source 130729cb (since 202611151830 / 9471adb)

- **Release check**: `ng check` passed at 130729cb; the release APK was installed over the published 13.2.2 on the API 36 emulator (16 KB pages) and started, signed out, as far as the phone number screen. Not checked: a signed-in account, calls (GroupCallEngine reference, Java audio device), Camera2 and dictation on a real device.

- **The app crashed at launch: a method name clash with androidx.activity** (2026-12-23, r1223). `androidx.biometric` 1.4.0 and `mediarouter` 1.9.0 (33f02928) pull in an `androidx.activity` whose `ComponentActivity.addOnUserLeaveHintListener(Runnable)` and its remove counterpart are final. `LaunchActivity` declared methods with the same signatures; javac compiled against the older version, and ART refused to load the class (`LinkageError ... overrides final method`). Ours are now `addUserLeaveHintCallback` and `removeUserLeaveHintCallback` (`LaunchActivity`, `PhotoViewer`, `GroupCallActivity`, `RtmpStreamActivity`, `LiveStoryPipContent`). `AndroidXOverrideTest` loads every `org.telegram` class against the runtime libraries, and fails without the rename. No published build had the crash.
- **Shared pins: nanogram-deps f85a2f3** (2026-12-23, r1223): the module table lists ReportMasking (iOS and Mac only); no Android code. Also tgcalls 114d439 since 04e49dc6 (iOS tone hand-off; no Android code).
- **Shared pins: tgcalls 1879078, nanogram-deps 0cce4f2** (1879078: the iOS tone copy on the audio thread; no Android code)
- **Shared pins: tgcalls 9cd7fb8, nanogram-deps 1c9afeb** (2026-12-21, r1219). The tgcalls fix is Darwin-only (macOS thumbnailer bitmap info and availability, sample buffer renderer enqueue); Android moves the pin the same day as iOS (27d35f4b6) and the Mac, as the shared-library rule asks. No Android code changes.

- Agent docs cleanup (2026-12-20): `AGENTS.md` is 40 lines (was 58): the layout section moved to the new `docs/nanogram/agent-notes.md`, the stale `nanogram-shared` tgcalls branch name is gone (the branch is `nanogram`), an owner-decisions block and the fresh-worktree rule (`git submodule update --init --recursive --depth 1 --jobs 8` before `ng check`; the main checkout's stores are shallow, so `--reference` fails) were added. The Android repository carries no upstream `.claude/` or `.mcp.json`; `AGENTS.md` is ours, and an upstream sync keeps our version and reviews upstream's new text.
- nova e9676f12 (2026-12-20, r1219): the HTML widget JavaScript engine moves from nova-safe `js-sandbox` a0d05eaa to the `tdesktop-perf` tip; BigInt shifts and bitwise operations keep their high bits (backport of trynova/nova a18af259). `jni/prebuild/build_nova.sh` builds it from the submodule; same pin as the Mac and the shared manifest.
- Shared native pins (2026-12-20, r1219). Same revisions as iOS and the Mac through manifest 00fdf54: tgcalls 65a1e42
  (Apple-only changes: ScreenCaptureKit Mac picker, pixel buffer release, AV1 VideoToolbox to dav1d fallback with bounded retries and full-range output; nothing Android
  compiles changes), FFmpeg 37f547c (VideoToolbox restart fix 57f10b1 plus records; VideoToolbox is not built on Android),
  WebRTC 507d7e4 (Apple deployment floor and ScreenCaptureKit sources), twidget e3f0944 (frame clock follows the host display;
  check the Android renderer host build), mtproto-engine df59a8e, widget-sandbox e97cf6e; tgcalls, twidget, mtproto-engine and
  widget-sandbox also carry manifest-only commits raising their Package.swift floors to 26 (Apple only). Not built on Android in this round.

- Shared manifest 44cf460 (a82f14b4). Follow tlottie 58e8275 and widget-sandbox 3475987. The changes affect Apple builds and leave Android rendering and the nested QuickJS revision unchanged.

- Shared native pins (2026-12-19, 95d4b668, a2c46f80). Align FFmpeg 78563a9 and tlottie 4d929a3 with both Apple clients via manifest 255cefa. The renderer defers allocation until first use and clips dashed paths as it draws.

- Shared native pins (2026-12-17). tgcalls 80c69b2 corrects the fork record for 7d58e34. Shared manifest adb8ef4.

- **tgcalls 539bdca, shared e47475d** (2026-12-16). Same-day move with iOS and the Mac: tgcalls sets SVT-AV1 4.3's key-frame size limit (`max_intra_bitrate_pct = 1000`); Android does not build AV1 (no TGCALLS_ENABLE_AV1), so no behaviour change here. The manifest now records svt-av1 4.3.1.
- **r1215 shared pins** (2026-12-16; nothing built, nothing pushed; Android has no build in this round): the shared native pins move to the r1215 manifest, the same commits as iOS and macOS. tgcalls 42040ea3, voip/webrtc 2bd3e3a5, mtproto-engine 9f73f13f (was abaf05e3; adds network reports), third_party/boringssl 29ccacfd, third_party/libprisma e5f012ea, third_party/sqlite aaaf4006 (SQLCipher 4.22.0 on SQLite 3.55.0, was 4.21.0 / 3.54.1; still built without the codec), tinyasr 99160e98, tinylid 4dd2ba3f, td b04fce43 (TDLib 1.8.71, was 1.8.69), third_party/boost-regex a640597d (1.93.0, was 1.92.0), shared (nanogram-deps) 794c7e9. Source lists checked against the old..new submodule diffs: sqlite stays the single `sqlite3.c`, tgcalls/webrtc only add a header (CallStatsLine.h) and no sources, tinyasr/tinylid/mtproto-engine are built through the Rust bundle (no Cargo.toml changes), boringssl and td are built from their own CMake; no Android file list needed a change, only the sqlite version comment in `jni/CMakeLists.txt`. Not verified: any build or test (arm64 prebuild, ndk compile of the new td/boringssl, Rust bundle).

- **13.4.4 sync: health test follows the removed Camera2 switch** (2026-12-07, test-only). The pre-push unit tests
  failed in `NanogramHealthMathTest.experimentReportIncludesHealthLinesOnlyForSupported`, which still expected a
  `HEALTH camera2` line after `NanogramPerfExperiments.Experiment.CAMERA2` was removed (owner decision 2026-12-07,
  bedf02c0). The test now checks a supported experiment (`gifFastDecode`) has its health line, and that experiments
  not available on API 33 (`adaptiveRefresh`, `progressNotifications`) have none.
- **Owner decisions 2026-12-07 recorded** (rule: always take upstream, port Nanogram fixes on top): telemetry scope kept (Android reading statistics channel-only; Mac crash reports only through Nanogram's Send Report); for the Mac side of this shared sync, Loom over-the-air updates and agent-written plugin installs are off by default with an opt-in switch, Loom developer tooling stays as upstream in both editions, and upstream's .mcp.json and .claude/commands are added to the Mac repo. Decisions by rule (WAMR and 18/19 dropped on Android, GroupCallEngine reference and Java ADM as upstream, Camera2Session trimmed, SpeechRecognizer fallback by language, destination address in wallet and gift confirmations, store-flavor Stars resale blocked) are in NANOGRAM-CHANGES.md under Owner decisions 2026-12-07.

- **13.4.4 sync: pins moved to the fork heads of the combined round** (2026-12-07; nothing built, nothing pushed; the shared gitlink is moved by the orchestrator): tgcalls 765f5ffe (Mac 13.4.0's 55fad0c0 merged), voip/webrtc f2477bfd (nested third_party/abseil-cpp is klaipher/abseil-cpp `nanogram` e1105dd0 (d9b93ccc + ABSL_OPTION_HARDENED 1 and ABSL_OPTION_USE_STD_SOURCE_LOCATION 0: abseil's hardening checks now abort in release builds; Telegram-Android 13.4.4 uses official d9b93ccc with default options), libsrtp 64e5ecf), twidget/widget-sandbox c5e6c10a, tinyasr 3554a0e8 (library version 7, 6-argument tinyasr_session_new), tinylid e6752d24 (32-bit NEON), TMessagesProj_Modules/media 6d51940c (klaipher/media `nanogram`, media3 1.11.1 series with the 4 MiB mfra cap); mtproto-engine stays at abaf05e3. `settings.gradle` matches media 6d51940c (build-logic-settings, gradlebuild.media3-settings-logic, includeMedia3). The widget bundles (`assets/WidgetSandbox/WidgetJS` renderer, sandbox, validator) are copied from widget-sandbox c5e6c10a `packages/desktop/WidgetJS` and `manifest.txt` is regenerated (SHA-256). twidget-bridge.cpp was checked against the pinned headers (QuickJSBackend, quickjsDefaultBackend, novaAvailable, WidgetSafeArea, setSafeArea, setViewportHeight, 2-argument TrustedValidator::prepare, WidgetHostOptions engine/validatorEngine/safeArea): all present; the core builds without QuickJS under TW_NO_QUICKJS. Still open: the nanogram-deps manifest (media.commit, jlatexmath path, mtproto-engine/tinyasr/tinylid Android consumers, wamr Android consumer removed, breakpad dropped, new tgcalls/webrtc/widget-sandbox/tinyasr/tinylid/media commits) and the widget seccomp thread-count and Nova memory-limit audit on a device (below Android 10 and on 10+).
- **Review fixes after the pin move** (2026-12-07): CameraView no longer assigns the removed `cameraOpenStartNanos` (compile error), unused NanogramPerfStats imports gone in CameraView and Camera2Session; OnchainGiftConfirmSheet shows the destinations of both signed variants (normal and gasless) whatever the relayer flag says, and a fresh Stars-lot quote that pays other addresses is shown first and needs another tap before signing; the speech fallback uses the language tinylid names even when it is not sure (DictationAsr.detectRoute) instead of the app language; TranscribeButton lost the route == null on-device block (upstream's order again; the fallback by language lives in onUnknownLanguage); unused org.json test dependency removed from TMessagesProj/build.gradle; the leftover untracked wamr checkout deleted from the worktree.

- Modules review fixes: wallet staking destination dialog now delivers cancel through BaseFragment.showDialog (a cancelled or refused dialog no longer leaves staking busy); News Interesting / Not interested still reach the server while feed telemetry stays off (FeedReports); gift withdraw alert and OnchainGiftConfirmSheet list every destination (batch, and the gasless variant's when it will be sent); camera flip waits for the first Camera2 session; chat reads tracking is created only in channels and the chat list's list_view tick is off with the events; the speech fallback for an unknown language uses tinylid's detected language; tinyasr_jni compares the Opus length cap in 64 bits.

- **13.4.4 sync: DRED as upstream's code with built-in weights** (2026-12-07; owner decision 'keep upstream's DRED code as shipped, wire the loader to the built-in weights, 1:1 calls take upstream's full server customParameters'; nothing built, nothing pushed): `voip/OpusDred.java` is Telegram-Android 13.4.4's file again (ff8d2918) with a `BUILT_IN_WEIGHTS` gate: no download, no join wait, `weightsForPrivateCall` null, `forGroupCall` without a weights path; the unused loader stays. VoIPService passes the server's custom parameters unchanged (the `customParametersForPrivateCall` wrap is gone). Consequence: `android_killswitch_disable_call_dred` no longer turns DRED off in 1:1 calls (upstream does that by withholding the weights, which built-in weights cannot do); group calls still honour it. `test_opus_osce_build.py` and `OpusDredTest` follow.

- **Camera numbers removed with the Camera2 switch**: the `cameraFirstFrame`, `camera2Opened`, `camera2Unavailable`, `cameraExtensionOpened` and `cameraExtensionFailed` stats and their record/count calls are gone (nothing displayed them since `CAMERA2_CAPTURE` was removed); `NanogramPerfExperimentsTest` and the tester guide (`docs/testing/android-performance-experiments.md`, now seven experiments, Test 3 marked removed) follow.
- **13.4.4 sync: owner decisions of 2026-12-07 recorded** (nothing built, nothing pushed): rule: always take upstream and port Nanogram on top. Android: WAMR and the call 18/19 engine dropped as upstream; GroupCallEngine default `reference` and the Java ADM for 1:1 as upstream (device test later); Camera2Session Enhanced-photos-only; SpeechRecognizer real fallback by language; ScreenAudioCapture ported; wallet staking and on-chain gifts show the destination; upstream's composite media3 module set (media fork branch `nanogram`, 4 MiB mfra cap accepted); live-caption detection per video as upstream; Stars resale with TON top-up stays blocked in the store flavor; tinyasr v7 on all apps; Rust MTProto engine mode as upstream; reading statistics stay channel-only (telemetry scope kept). Mac decisions, recorded here for the shared sync (applied in the nanogram-macos worktree): Loom over-the-air screen updates and agent-written plugin installs are off by default with an opt-in Nanogram setting; Loom developer tooling (Developer window, --loom-mcp server, plugin runner, Claude Desktop MCP config write, Dictator download, LoomAgentRedo autostart) is as upstream in both editions; crash reports go only through Nanogram's Send Report, not upstream's crash card; upstream's .mcp.json and .claude/commands are added to the Mac repo; Loom is taken under GPL-2.0. Pending integrator work: widget-sandbox fork commit keeping NovaContext and re-adding QuickJSBackend.

- **13.4.4 sync: review fixes (areas and new modules)** (2026-12-07; nothing built, nothing pushed; commit 0b0c6cc2):
  - Other review fixes: VoIPVideoFrameDrawer conflict markers removed; DialogsActivity folder limits read from config; OnchainGiftSale wallet Stars top-up honours StorePurchasePolicy; TranscribeButton counts on-device runs so upstream's isCloudPending ignores them, MessagesStorage.deleteLocalVoiceTranscriptions also removes on-device transcripts; wide angle disables dual-active in round video; twidget.cmake keeps the gumbo parser.c check; rust-bundle Cargo.lock refreshed (url, libz-sys) and wallet crates back on the root release profile (opt-level 3); EngineHost sets the engine log filter; voip tests restored from upstream (tests/device/run.py takes the archives from NANOGRAM_PREBUILD_DIR instead of jni/prebuild); jlatexmath .gitmodules section name matches upstream; media3 README placeholder removed; Tools/dev/ng puts CARGO_TARGET_DIR under prebuild-work.
  - Still open (needs owner pushes, no index writes by fixers): tinyasr gitlink to fb2cd203 (library version 7), tinylid to 1212a151, nothing of this is open any more except the nanogram-deps manifest: tinyasr 3554a0e8, tinylid e6752d24, media 6d51940c, tgcalls 765f5ffe and widget-sandbox c5e6c10a are pinned (see the pin-move entry above).
  - Dictation: leaving the chat (onPause) stops a running swipe-to-dictate session and releases the microphone; the text stays (ChatActivityEnterView). Models and tinylid auto-download on Wi-Fi only (DictationModels.canAutoDownload), the startup tinylid check skips push wake-ups, speech-off and non-Wi-Fi (DictationLid.ensureOnStartup). Local transcription refuses documents over 64 MB (TranscribeButton.useLocal). AI styles refuse secret chats on every path (DictationController.runStyle).
  - Reading statistics timers (NewsActivity.telemetryTick, ChatActivityMessageMetricsView.tick): a 2 s poll while nothing is visible, timed or read, instead of 400 ms; NewsActivity.onResume restarts the fast poll.
  - Broadcast parts (BroadcastNetwork.loadPart) use RequestFlagFailOnServerErrorsExceptFloodWait again: tgnet waits out a FLOOD_WAIT instead of a 100 ms retry loop.
  - Camera: Camera2Session is trimmed to an Enhanced-photos-only session (owner decision 2026-12-07): the fallbackSize overloads, getRoundVideoRotationAngle, RoundVideoEncodingPolicy (and its test) are deleted, as are the Camera2 capture switch (NanogramExperiments.CAMERA2_CAPTURE, the CAMERA2 perf experiment; the camera stats were removed afterwards, see 'Camera numbers removed'). Camera2Session closes a device that opens after destroy and on disconnect/error; its fields are volatile. CameraView builds the Camera2 session off the main thread. Round-video PiP window is FLAG_SECURE when a passcode is set and screen capture is off. Compass heading sensors use SENSOR_DELAY_UI. GiftStarsSheet is blocked in the store build.
  - tgnet engine mode: a recreated session drops its pending temporary key, a failed CDN key exchange destroys its key maker (a new CDN config is asked for), the environment no-op goes only to the main session, legacy runs delete tgnet_engine.dat.
  - Modules fix round 2 (2026-12-07, owner decisions; nothing built): CameraView builds the Camera2 session on its own `camera2Open` queue (not Utilities.globalQueue), under a per-index generation that destroy, onSurfaceTextureDestroyed, switchCamera, resetCamera and toggleDual bump, so a create that finishes after the view closed destroys its session (no leaked camera device); Camera2 is used only for the first camera and only while the dual camera is off (Camera2Session lost the short create overload, setFlash/getFlash, setNightMode). Reading statistics stay channel-only (13.2.2 scope): FeedReports reports no read of a forward's source seen in another chat, and the feed-event outbox (list_view, open_link, open_media and the like) is switched off (`EVENTS_ENABLED`); ChatActivityMessageMetricsView.resume() restarts the fast poll from ChatActivity.onResume. BroadcastNetwork.loadPart passes both RequestFlagFailOnServerErrors and ...ExceptFloodWait, so only flood waits are waited out. Model and tinylid auto-download need unmetered Wi-Fi (getAutodownloadNetworkType). tinyasr_jni.c refuses an Opus file whose real length is over the decode cap before decoding. TranscribeButton falls back to the system recognizer (Nanogram switch, API 33+) when no tinyasr model knows the chat's language. Screen sharing in group calls sends the device audio again: new ScreenAudioCapture (AudioPlaybackCapture on the share's MediaProjection, 48 kHz mono) feeds the presentation instance through the new JNI NativeInstance.addExternalAudioSamples; 1:1 screen sharing stays without device audio (dropped with upstream's legacy ADM). Staking confirms the server-prepared destination address before signing (dialog), and the on-chain gift confirmation sheet shows it. Accepted as upstream by owner decision: live-caption detection per video, engine mode (battery cost of the background connection to be measured). Kept as Nanogram store policy by owner decision: Stars resale listings cannot be paid with TON from the wallet in the store flavor (OnchainGiftSale.canPayStarsLotFromWallet, STARS_TOPUP). Accepted Nanogram hardening in klaipher/media: 4 MiB mfra cap (klaipher/media 6d51940c).

- **Merge of Telegram for Android 13.4.4 (7407), upstream snapshot ff8d2918, into nanogram/upstream-13.4.4** (2026-12-07;
  nothing built, nothing pushed). Owner rule 5: take upstream, port Nanogram on top. By area:
  - Taken from upstream: Rust MTProto engine mode in tgnet (EngineHost, ConnectionsManagerEngine; key
    `android_mtproto_engine`, on in debug, off in release; engine = klaipher/mtproto-engine abaf05e3 which contains
    Telegram's 0ba93d87), the tgrust rust-bundle (tlottie, wallet, tinyasr, tinylid, engine in one archive), AppGlobalConfig
    builders, the Java call audio device (CallAudioDevice, default java with OpenSL ES fallback) and GroupCallEngine
    (default `reference`), widget code (twidget-bridge, seccomp, runners, Nova engine, JS bundles), Dictation/tinyasr
    (local transcription, VoiceLive, StoryCaptions), round video V2 (InstantCameraView2, RoundVideoSession), GalleryStore,
    ChatAttachAlert redesign, media3 1.11.1 included build, Gradle wiring, APP_VERSION 13.4.4 / 7407.
  - Ported on top: IO-6 save-config coalescing in ConnectionsManager.cpp (legacy backend only); StorePurchasePolicy hooks in
    MessagesController (stars, premium); OpusDred built-in weights and DRED keys; DebugSettings (Nanogram items kept,
    ID_NANOGRAM_UPDATER 47 -> 92 to free 47 for upstream's call audio device item); TESTER-4 close X on the round mini
    player (FloatingHost); wide-angle, lens, mic choice in round video V2; Enhanced photos kept as a Nanogram-owned Camera2
    path (Camera2Session plus camera2 branches in CameraSessionWrapper/CameraController, restored to the 13.2.2 base);
    SpeechRecognizer on-device transcription kept as a real fallback by language when tinyasr has no model (onUnknownLanguage), and where tinyasr transcription is not in use; ML Kit translation; recent-use gate for the
    widget engine process; text_widths in twidget.cmake; Nanogram prebuild cache paths in CMake.
  - Dropped (code gone upstream): legacy ADM (jni/voip/legacy_adm, org.webrtc.voiceengine, MODE_LEGACY; the 1:1 default
    changes from legacy to the Java ADM; Nanogram carried no fixes in the legacy ADM, which was Telegram 13.4.0 verbatim. Also gone: the voiceengine statics (speaker mute, track usage and stream type, recorded-samples hook; the Java ADM covers them) and the native last-resort fallback to the legacy module, so a call gets no ADM if both Java and OpenSL ES fail, as upstream), legacy round recorder InstantCameraView and
    PipRoundVideoView (TESTER-1, TESTER-3 and the legacy hardware-codec/mic-route changes go with them), PipRoundCloseState,
    NanogramGalleryReload (TESTER-5, replaced by upstream GalleryStore), WidgetFilterDepthTest and our filter-depth patch
    (upstream has the same limit of 16), WidgetRemoteEngine.release hook, breakpad, build_tlottie.sh, committed prebuild
    archives/headers, upstream's TMessagesProj_Modules/webrtc module, jni_zero copy, generated JNI headers. Also dropped: e19f1428 app-config key patch (fixed upstream in the AppGlobalConfig builders).
  - Submodules: ours kept for tgcalls 73eaf859, boringssl, ffmpeg, libyuv, openh264, sqlite (klaipher/sqlcipher-amalgamation
    fdc3aca9), voip/webrtc c83a2b94, twidget 724c7f42, widget-sandbox 204de742, media a0b2a775 (both moved afterwards, see the pin-move entry: widget-sandbox c5e6c10a, media 6d51940c). New:
    jni/mtproto-engine abaf05e3, jni/tinyasr 95bf70ab, jni/tinylid cd5b4ae0 (klaipher, branch nanogram), jlatexmath moves to
    TMessagesProj_Modules/jlatexmath f2379d23. Upstream's top-level absl, libsrtp, sframe are not taken (nested in webrtc).
  - Built and unit tested on 2026-12-31 (see Unreleased). Still open: device smoke tests for the Rust engine mode, widget seccomp with
    Nova and the Java ADM calls.
  - WAMR and the 18/19 engine dropped on Android as upstream 13.4.4 (owner decision 2026-12-07): CMake wasm target, the 12 v2wasm sources, RegisterTagV2_Pump, build_wamr.sh, ReferenceCoreEmbedded.cpp, .gitmodules entry and PREBUILD_INPUTS/excludeDirs lines removed; the third_party/wamr gitlink is removed (0c02de4d; the .gitmodules section went in bedf02c0), and the nanogram-deps manifest drops the Android consumer of wamr (iOS keeps WAMR). The embedded core is therefore not regenerated (dropped, not rebuilt). Still to do in the next klaipher/webrtc pin move (iOS, Mac and Android the same day): klaipher/webrtc NANOGRAM-CHANGES (Android legacy ADM passage, lines 47-50) and nanogram/BUILD-FILES.md say Telegram-Android 13.4.4 dropped the legacy ADM. Decided 2026-12-07 (not questions any more): GroupCallEngine `reference` and the Java ADM as upstream (device test in the combined build); SpeechRecognizer real fallback by language. Questions for the owner: sqlite stays on the SQLCipher
    amalgamation instead of upstream's sqlite/sqlite; upstream removed ton_suggested_post_amount_min/max in 13.4.4;
    nothing reads them (not a Nanogram loss).

- **jlatexmath: klaipher/jlatexmath-android `nanogram` 919e50b2 -> f2379d23, a crafted formula can no longer hang the
  renderer** (2026-12-06 dependency round; nothing built). The fork fast-forwards to dkaraush/jlatexmath-android
  `android` 7f5bf74a plus a records commit; only `TeXParser.java` changes. Each top-level formula gets a parse work
  budget (2 Mi characters handed to `parse()` across its nested parsers): macros that parse an argument more than once,
  such as `\sideset`, nested could make the work grow exponentially without deep recursion; past the budget parsing
  stops with a `ParseException`. The nesting-depth counter (limit 64) is now per thread instead of one static counter
  that formulas rendered on several threads at once shared. `ui/iv/Latex.java`, the only caller, already catches
  `Throwable` around building the drawable, and `DepthLimitExceededException` was a `ParseException` before, so a
  formula over either limit fails as an over-deep one did.
- **twidget: klaipher/twidget `nanogram` 8a76284b -> 724c7f42, core renderer fixes from Telegram-Android 13.4.4**
  (2026-12-06 dependency round, the same commit as iOS and the Mac; nothing built). Telegram-Android 13.4.4 pins
  Telegram's twidget 21f54c1 (branch `bot-profile`); the fork took:
  - A scripted layer keeps the overflow clip it moves under (3b6c9b1): a square-cornered `overflow: hidden` was
    dropped from every scripted layer, so a column a script rolls in a one-line window showed whole.
  - Image limits (21f54c1's numbers in the fork's own mechanism): a widget keeps at most 1024 image URLs and 4 MiB of
    URL bytes over its life (was 4096 and 32 MiB); a URL past either bound is not loaded, its `<img>` gets the error
    event and the violation is reported once.
  - The bot profile page (d6eabf2): the core renderer reads the host's `surface` and `deviceSafeArea` messages
    (`--tg-safe-area-inset-*`, an uncapped content safe area and `--tg-viewport-height` on a page). Android's host sends
    neither (no bot profile page here), so every widget stays a bubble, as before.
  - Only `core/src/css.{cpp,h}`, `core/src/renderer.{cpp,h}` and `tests/core_tests.cpp` change (no file added, so
    `jni/twidget/twidget.cmake` is unchanged; the bridge calls none of the changed functions). widget-sandbox and Nova
    do not move, so the JS bundles and `manifest.txt` stay. `jni/twidget/patches/README.md` table and
    `NANOGRAM-CHANGES.md` twidget row name 724c7f42.
- **tgcalls: klaipher/tgcalls da525a7e -> 73eaf859, crash fixes from Telegram for macOS 13.4.0** (2026-12-06
  dependency round, the same commit as iOS and the Mac; nothing built). Cherry-picked from upstream's 55fad0c0 line
  (none of them is on the iOS 13.5 line the fork is based on); our DRED code is untouched.
  - 1:1 calls on `InstanceV2Impl`: `VideoSinkImpl` guards its sink list with a mutex in `OnFrame`, `OnDiscardedFrame`
    and `addSink` (port of 4d3f50e with M159 names); `addSink` on the media thread could reallocate the list while the
    decode thread walked it. This one runs on Android.
  - Compiled on Android but not reached there: `SetAudioOutputDeviceById` also stops recording and restarts it after
    playout (dae910e; Android never switches the output device by id), and `DesktopCaptureSourceHelper` drops a
    screen-share frame whose fitted size rounds to 0 px instead of aborting in `I420Buffer::Create` (55fad0c, desktop
    capture only).
  - Not compiled on Android: the HEVC encoder's Annex B rewrite fails a frame with a truncated or out-of-range NALU
    length instead of reading past the buffer (425af3e, Apple), `VideoMetalViewMac` without Metal returns instead of
    asserting (b328ce7, macOS). Build only: `Instance.h`, `GroupInstanceImpl.h` and `FakeAudioDeviceModule.h` include
    `api/scoped_refptr.h` (b676377). Not taken: f0b3358 (RTCP after group-call teardown), which the fork already has as
    upstream ffbf1c8's `_rtcpSubscriptionAlive`.
  - No file added or removed, so `jni/voip/webrtc_sources.cmake` is unchanged. `NANOGRAM-CHANGES.md` Repositories row:
    the current tgcalls pin (it still named 7afc0b25).
- **WebRTC: klaipher/webrtc `nanogram` 948b3b61 -> c83a2b94, libsrtp v2.8.2 -> v2.8.3 and two tg_owt ports**
  (2026-12-06 dependency round, the same commit as iOS and the Mac; nothing built).
  - libsrtp: the fork's nested `third_party/libsrtp` 448c27f9 -> 64e5ecf1 (cisco/libsrtp tag v2.8.3), and
    `third_party/libsrtp_config/config.h` says 2.8.3. 2.8.3 adds one fix (#857, 9838277a): `srtp_unprotect_aead`
    rejects (`srtp_err_status_parse_err`) a packet that uses cryptex while RFC 6904 header-extension encryption is on,
    instead of walking header elements past the end of the packet (an out-of-bounds read on network input). Android
    compiles libsrtp from that checkout (`srtp` in `jni/voip/CMakeLists.txt`); no file was added or removed (every
    listed path exists at 64e5ecf1), so only the comment there changes to v2.8.3. The nested checkout in this work tree
    is at 64e5ecf1; a fresh clone gets it with `git submodule update --init --recursive`.
  - `VideoDecoderFactory::ShouldParseReceiveQp()` (port of tg_owt 6b8027bb), default true: `VideoReceiveStream2`
    parses a VP8 frame's QP only when the stream's decoder factory allows it, so the Mac's sandboxed decoder can be the
    only code that parses remote VP8. No factory on Android overrides it, so Android behaves as before.
  - `AudioDeviceMac` ignores an empty input buffer instead of crashing (port of tg_owt 5f2a66e2); macOS only.
  - `NANOGRAM-CHANGES.md` WebRTC dependencies row: libsrtp v2.8.3.
- **SQLite: klaipher/sqlcipher-amalgamation `nanogram` 010c1b11 -> fdc3aca9, SQLCipher 4.20.0 -> 4.21.0 on SQLite
  3.54.1** (2026-12-06 dependency round, the same commit as iOS and the Mac; nothing built). Regenerated from SQLCipher's
  `v4.21.0` tag; SQLite stays 3.54.1, the three headers are byte-identical and only SQLCipher code in `sqlite3.c`
  changed. Android compiles the amalgamation without `SQLITE_HAS_CODEC`, so its library stays plain SQLite 3.54.1: the
  codec fixes (keyed connections still open at process exit, `ROLLBACK TO` after a schema change leaving stale cached
  pages, a plaintext header with a different page size, `PRAGMA cipher_migrate` on a read-only database) and the new
  `SQLITE_EXTRA_INIT_MUTEXED=sqlcipher_extra_init` hook are for iOS and the Mac, and the defines here do not change.
  The one change outside the codec blocks moves `xReiniter` and `pager_set_pagehash` in `pager_playback_one_page()`
  after the page-1 `dbFileVers` copy (so the codec decrypts first); without the codec the copy only reads the page, so
  journal playback behaves as before. The `jni/CMakeLists.txt` comment and the SQLite source row of
  `NANOGRAM-CHANGES.md` say 4.21.0 (its OpenSSL provider still uses `EVP_MAC`).
- **Opus: klaipher/opus `nanogram` 80d0c3d1 -> 11d5f9a6, upstream DRED, DNN and packet hardening** (2026-12-06
  dependency round, the same commit as iOS and the Mac; nothing built). Still v1.6.1 plus f1afc422 and 228a0f85, now
  with 36 commits of xiph/opus main (in no release yet) cherry-picked unchanged: since 2026-12-05 calls decode DRED from
  received packets, so the DRED parser and decoder, deep PLC and the packet-extension code run on network input. Most
  of them only reject or bound malformed input or fix error paths (DRED blob and weight checks, `activity_mem` bounds,
  decoded latents clamped to +/-1024, the FARGAN pitch period clamped, `RESTORE_STACK` in `opus_packet_pad_impl()`,
  extension length overflows, the SILK PLC no longer reading an uninitialised range decoder, `celt_assert()` instead
  of `assert()` in the DNN code). What behaves differently: `opus_dred_parse()` decodes enough chunks for the requested
  duration plus the DRED offset (some requests got too few); a decode handed an `OpusDRED` that was not processed
  returns `OPUS_BAD_ARG`; the DRED encoder no longer clips before upsampling 8, 12 and 24 kHz input, no longer skips its
  last chunk and advances stereo input by both channels; the CELT encoder no longer takes low-frequency noise for a very
  short pitch period; `opus_encode()` returns `OPUS_BAD_ARG` for a `frame_size` above the sampling rate; multi-frame
  packets size their work buffer from the packet cap (CBR at `OPUS_BITRATE_MAX` is no longer padded to the caller's
  buffer); a packet whose extensions fail to parse gives `OPUS_INVALID_PACKET`. The fork's records list every commit
  (`CHANGELOG.md` there); its host-verify.sh passed (DRED weights compiled in, link maps ok). No file added or removed,
  `CMakeLists.txt`, the `*_sources.mk` lists, `include/` and `autogen.sh` (model archive a5177ec6) unchanged, so
  `build_opus.sh` and `shared/opus/opus-options.sh` need no change; `ng prebuild` rebuilds libopus. `NANOGRAM-CHANGES.md`
  Enhance voice messages row: the new pin, and DRED for calls (it still said "no DRED").
- **FFmpeg 9.0.2 -> 9.1 (klaipher/FFmpeg `nanogram` e9e26f08 -> 2952fc32)** (2026-12-06 dependency round, the same
  commit as iOS and the Mac; nothing built). The fork is official n9.1 (74e43935) with our three patches carried over
  (`mov` resets `stsd_count` with the extradata arrays; VideoToolbox skips attachments it already set, Apple only;
  libopusdec's `osce_complexity` / `osce_bwe` options, which `NanogramOpusDecoder` sets through `ffmpeg_jni.cc`) and three
  backports from FFmpeg's release branches: HEVC drops its pending output frames on flush, so frames queued at the end
  of a stream no longer come back after a seek (2df6dab3); HEVC inverse quantization tables run through QP 75 (12-bit
  HEVC at QP 74 and 75, 4a598d84); chained Ogg Vorbis streams with headers over 64 KiB (cover art) keep their audio
  (d7643a0f). Dropped because n9.1 has the same change: the encryption_info stack exhaustion fix, the HEVC slice layer
  check and the AAC USAC element count fix. The old 9.0.2 series is merged in with `-s ours` (history only), so the
  branch moved forward without a force push.
  - Version file: since n9.1 `ffbuild/version.sh` reads the release version from `FF_VERSION`, not `VERSION` (upstream
    72e5fc4b, because `VERSION` shadowed the C++ `<version>` header on case-insensitive disks); the fork ships
    `FF_VERSION` (9.1) and no `VERSION`. `prepare_patched_source()` in `jni/prebuild/build_ffmpeg.sh` now reads the
    fork's `FF_VERSION` and writes it into the private copy (with `-tgN` when local patches apply, as before). The copy
    already carries the fork's `FF_VERSION` (the tar step copies it), so the reported version would still have been 9.1.
    Without this change, though, the `-tgN` suffix for local patches would be lost, and the script would write back the
    `VERSION` file that upstream renamed. Checked by running the function on a scratch copy: the copy's version.sh
    prints `9.1`, and `9.1-tg1` with one dummy patch.
  - New `Tools/dev/tests/test_ffmpeg_build.py`: the file `build_ffmpeg.sh` reads and writes is the one the pinned
    `ffbuild/version.sh` reads and the fork ships, and every `--enable-{decoder,encoder,parser,bsf,demuxer,muxer,protocol}=`
    name in the script is registered in the pinned FFmpeg. All are in n9.1 (decoders h264, hevc, mpeg4, mjpeg, gif,
    alac, libopus, mp3, aac, flac, libdav1d, libvpx_vp9, libvpx_vp8; the libvpx encoders; the mov, gif, ogg, matroska,
    mp3 and aac demuxers; the matroska muxer; both VP9 bitstream filters; the eight parsers; `file`). The other options
    (`--disable-unstable`, `--disable-everything`, the library, program and x86 toggles) are still in n9.1's
    `configure`; `FFMPEG_BMI1`/`FFMPEG_BMI2` name no `configure` option in 9.0.2 or 9.1 but default to `auto`, which
    passes nothing.
  - The CMake comments on the `-idirafter third_party/ffmpeg` include say the `VERSION` clash is gone with n9.1; the
    flag stays. `NANOGRAM-CHANGES.md` Native deps and FFmpeg source rows updated. `ng prebuild` keys on the submodule
    commit and on `jni/prebuild`, so FFmpeg is rebuilt.
- **Native pins: dav1d 1.5.4 -> 1.5.5, WAMR 2.4.5 -> 2.4.6, libvpx 83cecfe8 -> 7455465e, tlottie v1.0.6 -> 59164037**
  (2026-12-06 dependency round; official upstream commits, nothing built). `shared/` does not move in this commit:
  nanogram-deps' manifest still lists the four old commits, so `check_shared.py --side android` (pre-push) fails on
  these four until `shared/` moves with iOS and the Mac.
  - dav1d 6c7bee68 (tag 1.5.5, code.videolan.org): AArch64 CDEF, emu_edge and ipred_filter speedups, faster film grain,
    palette and refmvs; fixes for tile-state reallocation failures, T.35 metadata allocation failures and an x86
    AVX-512 out-of-bounds read. `include/dav1d` unchanged; the new meson option `asm_debug` defaults to off, so
    `build_dav1d.sh` needs no change.
  - WAMR 0fa42119 (tag WAMR-2.4.6): security fixes in libc-wasi (fd_readdir, a double fetch of iovecs and socket
    addresses, fd_renumber), libc-builtin (strtol/strtoul endptr), realloc and module_malloc pointer checks, thread entry
    signature checks and AOT bounds-check overflow. `core/iwasm/include` unchanged; `build_wamr.sh` options unchanged.
  - libvpx 7455465e (main, 2026-12-03; 20 commits after 83cecfe8): VP9 SVC and resize fixes (pending frame sizes
    overflow, dynamic SVC with LAST as the inter-layer reference, two-stage SVC scaling from libaom, ROI on a resized
    frame, stale scaled references, 32-bit phase overflow and plane subsampling in `scale_and_extend_frame`), two-pass
    stats validation, postproc allocation failures return -1 instead of longjmp, x86 AVX2 kernels. `configure`,
    `build/make/configure.sh` and `vpx/` are unchanged, so `build_libvpx.sh`'s options (run-time dotprod/i8mm,
    realtime-only, size limit) apply as before.
  - tlottie 59164037 (dkaraush/tlottie: v1.0.7 8f2bbb55 plus "added missing avx kernels" and "up cargo.lock to 1.0.7",
    which `cargo --locked` in `build_tlottie.sh` needs; Telegram-Android 13.4.4's pin, 7606ec2c). v1.0.7 lowers the
    render-pixel cap (64 Mi -> 16 Mi pixel visits per frame at 64x64, scaled by area) and the repeater cap (4096 -> 256
    copies per group), charges gradient fills x2 (linear), x4 (radial) and x8 (focal) and every shape at least its
    perimeter against that cap, applies the x/y rotations of 3D layers in perspective as rlottie does, and checks pointer
    alignment and size overflow in the C API. `include/tlottie.h` unchanged; `lottie.cpp` hands it bitmap or
    `std::vector` buffers, which are aligned. Effect: an animation over the new caps stops rendering where it rendered
    before, as in Telegram 13.4.4.
  - No version strings in `jni/prebuild/*.sh` or the CMake files. `ng prebuild` keys on the checked-out submodule
    commits, so the next prebuild rebuilds every library. `NANOGRAM-CHANGES.md` tlottie row updated.
- **Libraries: androidx.biometric 1.1.0 -> 1.4.0, androidx.mediarouter 1.8.1 -> 1.9.0, checker-qual 4.4.0 -> 4.5.0**
  (2026-12-06 dependency round; nothing built). `TMessagesProj/build.gradle` is the only place each is pinned (the
  media fork's own modules keep their checker-qual, not touched here). biometric 1.4.0 is the first stable release after
  1.1.0 (minSdk 24, minCompileSdk 36.1, AGP 8.9.1+). Its Gradle metadata lists biometric-compose only as a constraint,
  so no Compose comes in; its runtime dependencies are activity 1.9.0, appcompat 1.2.0, fragment 1.6.2,
  lifecycle-process 2.8.7 and kotlin-stdlib 2.2.20. The calls we make are all still there and unchanged
  (`BiometricPrompt(FragmentActivity, Executor, AuthenticationCallback)`, `PromptInfo.Builder`
  `setAllowedAuthenticators`/`setNegativeButtonText`, `BiometricManager.canAuthenticate(BIOMETRIC_STRONG)`,
  `CryptoObject(Cipher)`). The activity-hosted constructor still takes the `BiometricFragment` path, which reports an
  error through LiveData once the activity is started again, as 1.1.0 did. 1.4.0-alpha03 fixed the prompt staying up when
  Home is pressed (b/149770989). Both prompts handle the error that follows such a dismissal (checked by reading the
  code, no change needed): `PasscodeView` shows the PIN pad on any error and asks for the fingerprint again from
  `onResume`, and `BotBiometry` answers the bot's pending request once with a failure and clears it. The merged manifest keeps `USE_BIOMETRIC` and
  `USE_FINGERPRINT`, which are both still in 1.4.0's manifest. mediarouter 1.9.0 needs compileSdk 37 and AGP 9.1+
  (aar-metadata), both met; it is used by the cast button. checker-qual is compile-only annotations. Versions were
  checked in Google Maven and Maven Central first. `NANOGRAM-CHANGES.md` Biometrics row: 1.4.0.
- **Build tools: Gradle 9.9.1 -> 9.9.3, AGP 9.5.1 -> 9.5.3, Kotlin Gradle plugin 2.4.21 -> 2.5.0, Huawei agcp
  1.9.6.300 -> 1.9.6.301** (2026-12-06 dependency round; nothing built). `gradle/wrapper/gradle-wrapper.properties`
  names gradle-9.9.3-bin.zip and pins `distributionSha256Sum` 4f2135b7... (the value services.gradle.org publishes for
  that zip), so the wrapper refuses any other download; `retries=0` and `retryBackOffMs=500` as in Telegram-Android
  13.4.4 (7606ec2c, which itself is on Gradle 9.9.2 and AGP 9.5.2). `gradle-wrapper.jar` is not part of this commit (it
  is regenerated separately). AGP moves in `build.gradle` and `buildSrc/build.gradle.kts` together: buildSrc's runtime
  classpath is the parent of every build script's, so the two pins must stay equal. The Kotlin Gradle plugin is pinned
  only in the root `buildscript`; in the default build no module compiles Kotlin (AGP 9's built-in Kotlin only compiles
  `baselineprofile`'s generator, with `-Pnanogram.baselineProfile=true`), and `TMessagesProj_AppTests` keeps upstream's
  2.1.0 (not in `settings.gradle`). Kotlin's documentation lists 2.5.0 as fully tested up to Gradle 9.8.1 and AGP 9.4.1;
  newer Gradle and AGP releases are expected to work but are outside that range. agcp is applied only by the Huawei
  module, which the default build leaves out. Every version was checked against its repository first (Google Maven,
  Maven Central, the Huawei repository, services.gradle.org). `docs/nanogram/build.md` and `NANOGRAM-CHANGES.md` now
  say Kotlin 2.5.
- **Calls: Opus DRED on, Telegram-Android 13.4.0's gating, weights compiled in; tgcalls 7087cac1 -> da525a7, webrtc
  648e2a55 -> 948b3b61e, nanogram-deps a894722 -> 65546a3** (2026-12-05, the same day as iOS and the Mac). libopus builds
  with DRED from the shared options (`shared/opus/opus-options.sh`: `OPUS_DRED=ON` in the neural options, no
  `USE_WEIGHTS_FILE`); the compiled tables write Telegram's blob byte for byte (1,998,208 bytes, sha256 f4aed08a...,
  `shared/opus/dnn-blob.py`), so our DRED and Telegram's decode each other. `jni/voip/CMakeLists.txt`:
  `target_compile_definitions(tgcalls PRIVATE TGCALLS_ENABLE_OPUS_DRED=1)` as upstream. The WebRTC fork's
  `WebRtcOpus_DnnWeightsBuiltIn()` and tgcalls' `groupOpusDnnWeightsBuiltIn` use the built-in weights without a blob.
  `voip/OpusDred.java`: 13.4.0's gating without its download. `android_killswitch_disable_call_dred` turns all of it off:
  group calls get `GroupSettings.NONE`, and a 1:1 call's custom parameters get `"audio_dred": false` through
  `OpusDred.customParametersForPrivateCall` (org.json, other keys kept; only that when empty or not a JSON object, since
  tgcalls ignores such a string and defaults `audio_dred` to on), because withholding the weights no longer turns it off.
  Group senders use `group_call_dred_loss` (default 25 %, true 25, false 0, clamped 0...100; tgcalls sends 40 kbit/s fixed,
  FEC off). Group listeners rebuild unless `android_killswitch_disable_group_call_dred_receive` is set or the device is
  `PERFORMANCE_CLASS_LOW`. 1:1 calls on 10.0.0/11.0.0 follow tgcalls' `audio_dred` (default on, 48-64 kbit/s). Screen
  shares and live stories stay `NONE`. No `messages.getVoipModels`, no 2 s join wait. `AppGlobalConfig`: the three keys
  with 13.4.0's semantics in the older key types (`ConfigBoundedInt` for the loss; the kill switches reset to their
  defaults when a config comes without them, via the new `ConfigInternal.applyAbsent`; JSON nulls skipped as upstream's
  `ConfigRegistry.apply`; other keys unchanged) until the 13.4.0 sync brings upstream's builders.
  `prebuild/build_opus.sh`: comments and echo only; the prebuild key changes with `shared/opus`, so libopus is rebuilt.
  WebRTC 948b3b61e also carries Telegram's NetEq async-decoder support (tg_owt macos-m159 port) for the Mac's sandboxed
  call audio; no Android decoder returns its codes. Cost: about +0.56 MB of weights per ABI, ~78 KB per Opus encoder, and
  the DRED encoder while sending (not measured on Android). Tests: `Tools/dev/tests/test_opus_osce_build.py` (CMake
  define, no `-DOPUS_DRED` literal, no download in `OpusDred.java`, VoIPService routes the parameters) and the new JVM
  `OpusDredTest` (`testImplementation 'org.json:json:20260814'`: android.jar's org.json is stubs in JVM tests).
  `docs/nanogram/build.md` updated.
- **tgcalls 118958d5 -> 7087cac1, nanogram-deps ed7c14a -> a894722** (2026-12-05, the same day as iOS and the Mac): klaipher/tgcalls `nanogram` gains the Mac app's call-media isolation hooks (port of upstream 6301cf7), all behind `#if defined(WEBRTC_MAC) && __has_include("CallsRemote{Audio,Video}.hpp")`; Android never defines `WEBRTC_MAC`, so the files it compiles produce the same code. No behaviour change on Android. The manifest adds the "Sandboxed call video" parity row.
- **libprisma e930d3c -> c9c36128, nanogram-deps 34396b1 -> ed7c14a** (2026-12-04, the same day as iOS and the Mac): `TokenizeStats` gains `searchesFailed` and `interrupted`, which the Mac's code highlight service uses to fail an incomplete highlight; Android ignores them, no behaviour change.
- **tgcalls da3494d0 -> 118958d5, nanogram-deps 7c9dcb0 -> 34396b1** (2026-12-04, the same day as iOS and the Mac): klaipher/tgcalls `nanogram` gains Mac-only fixes for the Mac app on WebRTC M159 (`rtp_timestamp()` in the Mac renderers and desktop capturer, the Mac `Package.swift`); no file Android compiles changes.
- **nanogram-deps 770f618 -> 7c9dcb0** (2026-12-04): the manifest moves widget-sandbox to 204de742, quickjs to 2e9ba705 and twidget to 8a76284b (the pins below) and lists nova (TelegramMessenger/nova-safe a0d05eaa, `TMessagesProj/jni/twidget/nova`); iOS (8d5e25969) and the Mac move the same day.
- **Widgets on Telegram's telegram-macos 13.3.0 versions, on Nova** (bd73fc89, 7ebb44c1; 2026-12-04, the owner's decision of that day: Telegram's macOS versions merged into our `nanogram` fork branches, then iOS, the Mac and Android move to the merged commits; the fork commits are on `merge/telegram-macos-133`, not pushed; `shared/` not moved):
  - **Pins**: klaipher/widget-sandbox a779a510 -> 204de742 (3f32d2c2 merges Telegram's 914a5012), its nested klaipher/quickjs 5c5b5d89 -> 2e9ba705 (TelegramMessenger/quickjs fbc91d85, `tdesktop-fixes`); klaipher/twidget a23d9781 -> 8a76284b (f24c32ff merges Telegram's 4e91abb4). New submodule `jni/twidget/nova` = TelegramMessenger/nova-safe a0d05eaa (branch `tdesktop-perf`, its tip), the commit telegram-macos 13.3.0 and Telegram-Android 13.4 pin; `.gitmodules` entry as upstream 13.4's.
  - **Engine**: 914a5012's desktop C++ core runs JavaScript on Nova alone (`nova_context.cpp`; `quickjs_context.cpp` is gone), as the Mac does and as Telegram-Android 13.4 does; QuickJS is no longer compiled into `libtwidget.so` (the nested quickjs stays for iOS). Nova's C interface is a Rust static library: `prebuild/build_nova.sh` is upstream 13.4's file byte for byte (`cargo rustc --crate-type staticlib`, fat LTO, overflow checks on the 32-bit ABIs, `NOVA_EMBED_COMMIT`), run by `build_all.sh` with the pinned Rust 1.99.1 into the prebuild cache as `lib/<abi>/libnova_embed_ffi.a` and `include/nova/nova_engine.h`; `ng` lists `jni/twidget/nova` among the prebuild inputs (a new prebuild key: the next build re-runs the prebuild).
  - **CMake** (`jni/twidget/twidget.cmake`, now upstream 13.4's file with our differences): links the cache's `libnova_embed_ffi.a` (configure fails without it) and puts `include/nova` on widget-sandbox's sources; no QuickJS sources or include paths; `core/src/text_widths.cpp` added (`renderer.cpp` measures text in one `Backend::text_widths` batch, `twlite::LayoutWidths`; without it libtwidget.so does not link); no `TW_NOVA_ENGINE`/`TW_NO_QUICKJS` (upstream 13.4's android-dev widget-sandbox has an engine switch, 914a5012 has none). widget-sandbox's glob now compiles exactly Telegram's twidget-sandbox library (20 sources: `nova_context`, `engine_platform`, the remote/hosted ends, `sandbox_engine_{client,shared}`, `widget_host_local`; `icu_intl.cpp` still left out). litehtml (66 sources) and gumbo (11) unchanged: gumbo stays Android's parser.
  - **JNI and Java**: `WidgetSandboxNative.registerResources` takes the three bundles only (`([B[B[B[B)V`, as upstream 13.4; `SandboxResources` has no bytecode any more); `WidgetEngineService` no longer reads `.qbc`. Comments name Nova where they named QuickJS.
  - **Assets**: `assets/WidgetSandbox/WidgetJS` = Telegram's rebuilt 914a5012 bundles, taken from widget-sandbox's `packages/ios/Sources/WidgetSandboxResources/WidgetJS` (desktop and iOS build the same `webkit` bundles; the committed `packages/desktop/WidgetJS` was not rebuilt in 914a5012 and is still v0.6.5's JS: Telegram's shipped-bundles test fails for desktop there). `.qbc` removed, `manifest.txt` regenerated. Stamp unchanged (`version=0.6.5 protocol=1 profile=1 sdk=1`).
  - **Behaviour** (Telegram's code): the JS core's 914a5012 changes (profile surface, CSS sanitizer, URL policy, shim fixes) and `NOT_ALLOWED` request failures; QuickJS fbc91d85's fixes do not apply to Android any more (no QuickJS). Renderer (4e91abb4): text widths in one batch before layout (the bridge keeps the default per-text path), documents built 128 levels deep and 256 matching selectors, gumbo stops at 400 open elements and at input + 1 MiB of clones, lengths clamped to 2^25 px, generated content counts once, generated-content and `var()` budgets.
  - **Size**: Nova's code reachable from its C interface is 6.7 MB stripped for arm64 (2.7 MB gzip; a gc-sections probe link of the 17 MB LTO archive), added to libtwidget.so; QuickJS's code leaves it.
  - **Checked without building**: `build_nova.sh` run by hand for arm64-v8a (Rust 1.99.1, NDK r30, API 31; 5 min 26 s cold, 17,059,982-byte archive, `NOVA_COMMIT` a0d05eaabffd); all 21 `nova_*` functions `nova_context.cpp` calls are defined in it; its libc imports include no process, exec, socket or thread creation (the engine process's seccomp audit list). A configure-only CMake stub with the NDK toolchain including `twidget.cmake` resolves every listed file and glob and links the archive; a script compares the compiled set with Telegram's own CMake lists (widget-sandbox twidget-sandbox, twidget twidget_core and litehtml: equal) and finds no QuickJS; NDK r30 clang `-fsyntax-only` with each file's exact flags over all 115 compile commands (libtwidget, the client object library): 0 errors (one `-Wuninitialized` warning in twidget's `renderer.h` `Touch::sent_x`, pre-existing since a23d9781). widget-sandbox's desktop C++ suite at 204de742 on host Nova a0d05eaa with the bundles shipped here: 253 tests, 21,137 checks, 0 failures. `Tools/dev/tests`: 26 passed.
  - **Not run**: `ng prebuild`, `ng build`, `ng check`, any device or emulator widget. `python3 shared/check_shared.py --side android` fails until nanogram-deps names widget-sandbox 204de742, twidget 8a76284b and quickjs 2e9ba705 (and warns about `jni/twidget/nova` until the manifest has a nova entry), and until the fork commits are pushed.
- **webrtc 8d4a7d0f -> 648e2a55, nanogram-deps 4cf002e -> 770f618** (2026-12-04, the same day as iOS and the Mac): klaipher/webrtc `nanogram` gains the Mac's CMake build on M159 (source lists, SFrame library, defines, libvpx include shim, optional dav1d), files only the Mac builds; no Android build input changes. The manifest also moves mtproto-engine (iOS and Mac only).
- **nanogram-deps d33b02a -> 4cf002e** (0ad8317e; the 2026-12 perf round's review follow-ups, pushed to nanogram-deps `main` with the iOS round): records and checks only, no Android build input changes (on-device transcription parity row, host-verify probe exit codes, the RemovedLibraries test expectation, the opus BWE SNR numbers).
- **nanogram-deps 393039c -> d33b02a** (the 2026-12 perf round's one chain, with the iOS integration round/perf-2026-12): the opus commits below are cherry-picked unchanged after the iOS rust-core and speech manifest commits (238d1ca -> 61f2db3, 0fc7da4 -> 9416a1d, 393039c -> 096ba00), plus d33b02a, a CHANGELOG commit naming the chain. The manifest also moves three forks Android does not consume (mtproto-engine klaipher `nanogram` ee9ada6c, tinyasr 654ded34, tinylid cd5b4ae0; iOS/Mac only); every Android entry is unchanged. `python3 shared/check_shared.py --side android --root .`: 0 errors (12 warnings: submodules not checked out in this worktree). Push order: the forks (pushed), nanogram-deps `main` fast-forward to d33b02a, the iOS app, then this repository.
- **libopus pin 22244de5 -> 80d0c3d1** (klaipher/opus `nanogram`, owner decisions 2026-12-02 and 2026-12-03; `.gitmodules` url klaipher/opus, branch `nanogram`; `shared/` -> nanogram-deps 393039c (096ba00 on the round's chain, pinned as d33b02a above): 238d1ca makes the manifest `opus` `kind: fork`, 0fc7da4 adds the celt_sin guard, 393039c the 80d0c3d1 pin and the BBWENet-mode guard): official v1.6.1 plus the cherry-picks of upstream f1afc422 "Fix celt_sin()" (xiph/opus issue 507; 677103a4) and upstream 228a0f85 "bbwenet bugfix" (724e848c), plus the fork's CHANGELOG.md and NANOGRAM-CHANGES.md. 1.6.1's `celt_sin(x)` computed sin(pi^2/4 x); its only caller is BBWENet in dnn/osce.c, the bandwidth extension that "Enhance voice messages" runs (`NanogramOpusDecoder`: `osce_complexity=7`, `osce_bwe=1`). Effect: only that playback changes; calls (deep PLC at complexity 5), recording and every complexity-0 decode are bit-identical (host check, CMake + Ninja with the shared options: opus ctest 5/5 at both commits; SILK-only wideband speech at 48 kHz bit-identical at complexity 0, deep PLC at 15% loss and NoLACE; with the bandwidth extension the fork matches upstream main f1afc422 bit for bit and an exact-sin() reference to about 117 dB SNR). The pin move changes the `ng prebuild` key, so libopus and FFmpeg are rebuilt. Same commit on iOS (`third-party/opus/opus`); the Mac takes it with its first core pin after its 13.5 sync, not the same day (owner question). Who hears it: every voice note this app records over Bluetooth SCO. `AudioVoiceEnhancer.opusMaxBandwidth` caps the encoder at wideband on that route (unless the headset measures narrowband or super-wideband), so the note is SILK-only wideband on every packet (host encode with the recorder settings, 48 kHz, AUDIO, 30*1024 bit/s, complexity 10: TOC config 9 on 525 of 525 and 411 of 411 packets of two speech clips, also with music mixed in), and the bandwidth extension runs on every packet for a listener with the switch on; without the cap the encoder picks hybrid (configs 13 and 15), where it does not run. Guard: `NANOGRAM_REPO_ROOT=. python3 -m unittest discover -s shared/tests` (`CeltSinTest`) fails when the opus pin loses f1afc422 (v1.6.1: max error 1.99, 677103a4: 8.7e-07). Second fix, 228a0f85 (owner decision 2026-12-03; 677103a4 -> 80d0c3d1 on this branch): with the extension on, a CELT-only frame after a SILK-only wideband frame kept `OSCE_MODE_SILK_BBWE`, skipped its CELT decode and played as near silence (v1.6.1 and 677103a4); `opus_decode_frame()` now sets `OSCE_MODE_CELT_ONLY` for CELT-only frames (9 lines inside `#ifdef ENABLE_OSCE_BWE`). The Bluetooth notes above have no CELT-only packets; it matters for notes from other encoders that switch from SILK-only wideband to CELT-only. Host check: opus ctest 5/5 at 80d0c3d1 (OSCE and stock options); `shared/opus/host-verify.sh` decodes a wideband-capped stream alternating 1 s SILK-only and 1 s CELT-only at complexity 7: CELT seconds at RMS 0.006-0.008 with the extension against 0.061-0.064 without at 677103a4 (exit 1), equal at 80d0c3d1; without the extension 80d0c3d1 is bit-identical to 677103a4 on that stream. Guard: `BbwenetModeTest` (same command) fails when the pinned `src/opus_decoder.c` lacks the reset (written first; failed on 677103a4, passes on 80d0c3d1). Not run: `ng prebuild`, `ng build`.
- Calls: webrtc 62852ba3 -> 8d4a7d0f, the Opus encoder no longer aborts with our DRED-less libopus (Telegram's M159 DRED patch CHECKed `WebRtcOpus_SetDredDuration` unconditionally; libopus built with OPUS_DRED=OFF answers OPUS_UNIMPLEMENTED even for 0, so every call crashed when it created its audio encoder). tgcalls 33c4ceb1 -> da3494d0 (a test follows DRED availability). nanogram-deps 05fff2d. Same pins on iOS and macOS.
- **Shared pins for the 13.5 round, WebRTC M159 on Android** (owner decision 2026-12-02: Android moves with iOS and the Mac; no Telegram-Android sync, only what the pins need; nothing built, see "Not run"):
  - **Pins**: tgcalls b7f3eb6b -> 0feec56e (klaipher/tgcalls `sync-13.5-next`, unpushed: `sync-13.5` 6f200ed7 = Telegram 9437d612 merged into our 6c3020af, plus the merge of Telegram's `android-m159` acbf59f0, Telegram-Android 13.4's tgcalls, 9f0dfbeb, plus two M159 compile fixes in our code, 0feec56e); webrtc c0e14474 -> 62852ba3 (klaipher/webrtc `sync-13.5-next`, unpushed: `sync-13.5` 645ecea7 = Telegram's `telegram-m159` f52456fd merged into our 6107c2de, plus the Android M159 commit 62852ba3); FFmpeg e19b1c17 -> e9e26f08 (USAC config overflow fix, FFmpeg 694934cc); libprisma 581c910a -> e930d3c4 (Apple-only change); widget-sandbox e358184b -> a779a510 (bot-profile policy files from Telegram, nested quickjs 1bc6f4dc -> 5c5b5d89: class-parse heap overflow fix, `JS_SetStopped` as Telegram-iOS 13.5); twidget 96c4bbb -> a23d9781 (Telegram-iOS 13.5's litehtml edits; core's layout budget shared with edit 202, `layout_exhausted()` unchanged); wallet-engine 44ae85c7 -> 44a8b4f4 (base i582 88df18f: gasless transfer variants, explicit send modes, signData previews, `url` 2.5.9); libvpx v1.17.0 6df3ec34 -> 83cecfe8 (webmproject main 2026-11-18, 107 commits of VP8/VP9 hardening; owner tag-policy decision pending, as for iOS); `shared/` 9746aaf -> 502285a (nanogram-deps main: the deep-PLC libopus options the previous entry needs). The previous entry's tgcalls 6c3020a6 / webrtc 6107c2d6 / nanogram-deps 502285a pins were never committed (`origin/main` still had b7f3eb6b, c0e14474, 9746aaf; `check_shared.py` flagged it); this commit supersedes them.
  - **Native build** (`jni/voip/CMakeLists.txt`, `jni/voip/webrtc_sources.cmake`, `jni/CMakeLists.txt`): the source lists are Telegram-Android 13.4's (`webrtc_sources.cmake` copied unchanged: 1,325 lines; every path exists in the fork), with Nanogram's layout kept: sources and dependencies from the fork (`voip/webrtc/third_party/{abseil-cpp,libsrtp,libsrtp_config,crc32c,sframe,pffft,rnnoise,jni_zero}`), generated JNI headers from `voip/webrtc/nanogram/android-generated`, the field-trials header generated from `field_trials.py`, prebuilts from `NANOGRAM_PREBUILD_DIR`, appended (not replaced) `CMAKE_CXX_FLAGS`, ccache/ThinLTO untouched. New: `srtp` (libsrtp v2.8.2 with the fork's `config.h` plus `HAVE_NETINET_IN_H`..., `LIBSRTP_HAVE_CRYPTEX` public, -Os) and `sframe` (cisco/sframe, C++20, BoringSSL, -Os) targets; a `third_party/libvpx/source/libvpx` include shim (M159's libvpx include prefix); `tgcalls`, `tgcalls_tp`, `voipandroid` are C++20 (`CXX_STANDARD 20`); abseil is configured as C++20 with NDEBUG in every build type (Telegram's fix for a Debug-build hash-table crash), and through `ABSL_PROPAGATE_CXX_STD` everything that links abseil, `libtmessages` included, now compiles as C++20, as upstream does; Breakpad's `memory.h` takes upstream's C++20 allocator typedefs. Defines are upstream 13.4's (`WEBRTC_WITHOUT_RUST`, `WEBRTC_INCLUDE_INTERNAL_AUDIO_DEVICE`; `WEBRTC_USE_H264_DECODER` and `WEBRTC_USE_BUILTIN_ISAC_FLOAT` gone with M159); `TGCALLS_ENABLE_OPUS_DRED` and `TGCALLS_ENABLE_AV1` stay off (libopus has no DRED, no SVT-AV1), as on iOS and macOS. Removed from the build: iSAC, `audio_device/android` from the fork, the legacy engine (`InstanceImpl`, `Manager`, `MediaManager`, `NetworkManager`, `DirectNetworkingImpl`, `Signaling_4_0_0`), the tgcalls livestream player; kept: the 18/19 engine (`v2wasm`, `voip/ReferenceCoreEmbedded.cpp`, WAMR `libiwasm.a`; the reference core's sources did not change, so the embedded module is still current), the voice-enhancement core and its JNI.
  - **JNI** (`jni/voip`): `org_telegram_messenger_voip_Instance.{cpp,h}` are Telegram-Android 13.4's plus our `Register<InstanceV2PumpImpl>` (arm64); added verbatim from 13.4: `legacy_adm/` (the legacy Java/OpenSL ES audio device, ported by Telegram to M159, now app code), `broadcast/` and `GroupBroadcastCoordinator` (livestream playback, which left tgcalls), `CallAudioDeviceModule`. `wallet/WalletEngineBridge.cpp` is unchanged: `prepare_transfer({operation_id, intent})` value-initializes the new optional `gasless_messages` (None: both delivery forms carry the normal messages, as before) and only `SendAmount::kExact` is built; `gram-wallet/Cargo.toml` pins `url = "=2.5.9"` (wallet-engine's exact pin) and `Cargo.lock` follows (`cargo update -p url --precise 2.5.9`; chrono and the Windows/iana crates drop out with serde-aux's default features; `cargo metadata --locked` passes for gram-wallet and the bindgen).
  - **Java**: Gradle `srcDirs` take the fork's `sdk/android/api`, `sdk/android/src/java`, `rtc_base/java/src`, `third_party/jni_zero/java/src`, `nanogram/android-generated/java` (the `modules/audio_device/android` dir and the `EglThread.java` exclude are gone); `org.webrtc.voiceengine` (6 files) is app code from 13.4. Calls Java follows 13.4 where the new natives or the stock M159 `org.webrtc` need it: `NativeInstance` (13.4 plus an empty `onCancelRequestMediaChannelDescription(long)`, which the native code looks up and neither 13.2.2 nor 13.4 Java has), `Instance`, `VideoCapturerDevice`, new `CallAudioDevice` (fixed to "legacy", the ADM used before), `GroupCallEngine` (fixed to "custom", GroupInstanceCustomImpl as before), `CameraRotationObserver`, `OrientationHelper`, `ScreenCapturer`, `voip/render/*` (the renderers Telegram moved out of `org.webrtc`), `voip/broadcast/*`, `messenger/broadcast/*`, an inert `OpusDred` (no weights, no download); `VoIPService` merged three-way (all Nanogram hunks kept, 50 of 50 lines checked); live stories (`LivePlayer`, `LivePlayerView`, `LiveStoryPipContent`, `StoryViewer`, `StoryRecorder`, new `RtcLivePlayer`, `RtmpLivePlayer`, `LiveStreamPipOutput`, `LiveStreamTextureView`) and renderer imports in `VoIPFragment`, `VoIPPiPView` (Nanogram edits kept), `VoIPPipContent`, `VoIPTextureView`, `VoIPWindowView`, `GroupCallMiniTextureView`, `GroupCallActivity`, `LaunchActivity` (Nanogram edits kept). Not taken (unrelated to M159): live captions UI, RtmpStreamActivity, the conference plaintext-message drop in GroupCallMessagesController (security-relevant, worth its own change), debug-screen additions. `proguard-rules.pro` keeps `org.jni_zero.**`.
  - **Behaviour**: calls run on WebRTC M159 (libsrtp 2.8.2, abseil d9b93ccc); private-call screen sharing on 14.0.0 and 18/19 now sends the screen as the video track (Telegram's 5c4a940; 10/11 already did); group calls keep GroupInstanceCustomImpl, which now plays livestreams through the app-side player; 1:1 calls keep the legacy audio device; 20 ms Opus packets and deep-PLC concealment unchanged (tgcalls InstanceV2Impl/ReferenceImpl, the fork's decoder-complexity patch reads the trial through `FieldTrialsView`); no DRED.
  - **Checked without building**: NDK r30 clang `-fsyntax-only -std=c++20` (arm64, the CMake include/define set) over all 1,396 tgcalls/WebRTC/voip sources of the new lists: 0 errors after the two tgcalls fixes, with `cpu-features.h` coming from the NDK module include in the real build; libsrtp and sframe sources clean; `libtmessages`'s C++ sources at C++20 clean. `javac` (JDK 21, `-proc:none`) of the whole module (2,479 files: app Java, fork Java, the 4 generated sources from the last main-checkout build) against the cached dependency jars: 141 errors, the same 141 (missing commonmark/javax jars in the ad-hoc classpath) as the same compile of `origin/main`, so no new Java errors; the fork's Android Java alone (249 files) compiles cleanly against android.jar. `NanogramR8KeepRulesTest` 4/4. tgcalls `tests/voice_enhance/run.sh`: all passed.
  - **Not run**: `ng prebuild`, `ng build`, `ng check`, any device or emulator call. `python3 shared/check_shared.py --side android` fails until nanogram-deps names the new commits (and until the tgcalls and webrtc `sync-13.5-next` commits are pushed and moved on iOS and the Mac).
- **tgcalls pin b7f3eb6b -> 6c3020a6, webrtc pin c0e14474 -> 6107c2d6** (klaipher forks `nanogram`, fast-forwards; `shared/` -> nanogram-deps 502285a): 1:1 call audio on lossy networks, the same round as iOS and the Mac (owner-approved 2026-12-01). InstanceV2Impl (8.0.0, 9.0.0, 12.0.0, 13.0.0, which Android registers) sends 20 ms Opus packets instead of 60 ms (`audioloss::kOutgoingOpusPacketMs`), and InstanceV2Impl and InstanceV2ReferenceImpl add `WebRTC-Audio-OpusGeneratePlc/Enabled,complexity:5/` to their field trials; the WebRTC fork sets the Opus decoder complexity from it, and `prebuild/build_opus.sh` now builds libopus with deep PLC through the shared `opus-options.sh` (`-UENABLE_DEEP_PLC` dropped there), so a lost packet is concealed by libopus's neural PLC. InstanceV2PumpImpl (18/19) keeps its own trials (unchanged). CLI testbench (iOS host, PESQ wide-band, 15% loss): 8.0.0 1.65 -> 3.08, 13.0.0 1.70 -> 3.16. Cost: ~+16 kbit/s of headers each way and more packets per second during 8-13 calls; about +1.5 MB of weights in libopus. Rebuild libopus (`build_opus.sh`) before the next APK; `ng check` covers the pins. The pin also publishes the tgcalls CLI testbench (tools only).
- **tgcalls pin 35642a41 -> b7f3eb6b** (klaipher/tgcalls `nanogram`, fast-forward; `shared/` -> nanogram-deps 9746aaf): the call camera is capped at 30 fps instead of 25 (upstream 4458813; `systempolicy::kOutgoingCameraFps`, read by `VideoCaptureInterfaceImpl` for every platform, so Android calls send 30 fps too). InstanceV2Impl drops a stale outgoing video channel on every platform (upstream c6aa289); Android already did through its `WEBRTC_ANDROID` resets, which are now the shared code. tgcalls_cli p2p --video: 30 fps (was ~25.5). Same commit as iOS and the Mac.
- **tgcalls pin ab989f37 -> 35642a41** (klaipher/tgcalls `nanogram`, fast-forward; `shared/` -> nanogram-deps 0139ec7): `InstanceV2CompatImpl` (14.0.0) is Telegram's c1de088 file again plus their e245ec7, so 14.0.0 speaks 8.0.0's signaling wire (Telegram's server pairs a 14.0.0 end with an 8.0.0 end; iOS calls to official Telegram stayed on "Connecting"). Android does not register `InstanceV2CompatImpl` (`org_telegram_messenger_voip_Instance.cpp`), so it never runs 14.0.0: no behaviour change here; the pin moves with iOS (c91a84028) and the Mac the same day.
- **pre-push hook in a linked worktree**: Git exports `GIT_DIR` to hooks there, so `ng check`'s cache key ran `git -C <submodule> diff HEAD` against the superproject's repository (a 177 MB diff that failed to decode and stopped every push from `~/Projects/wt/`). The hook unsets every `GIT_*` variable before `exec ng check`, as the iOS and Mac hooks already do.
- **tgcalls pin 9f88f1d -> ab989f37** (klaipher/tgcalls `nanogram`, fast-forward; `shared/` -> nanogram-deps 782b457): outgoing video raises the transport start bitrate to 600 kbps (camera) / 700 kbps (screen) when the estimate is below it, so video no longer starts at the lowest quality after an audio-only phase (`InstanceV2Impl`, `VideoStartBitratePolicy.h`); call logs shorten IP addresses and drop the ICE password and DTLS fingerprints (`CallLogRedaction.h`, used by InstanceV2Impl, InstanceV2CompatImpl, InstanceV2ReferenceImpl, ReflectorPort, CallCoreHost). Same commit as iOS fcff00b2c and the Mac. Found in the iOS tester log report of 2026-11-25.

## 13.2.2 (202611151830) — 2026-11-15 — source 9471adb (since 202611150919 / d1321b0)

- **Release check**: `ng check` passed at 9471adb (arm64 debug build + all JVM tests, including the new `NanogramOpusSkipTest`, `NanogramOpusEnhancementTest` and `NanogramLinkHygieneTest`); this release build (R8) is the first build of the cleanup and the voice-enhancement switch. Device checks pending: voice playback with the switch on and off, Bluetooth-recorded voice messages, link cleaning.
- **Round video**: `InstantCameraView` lost the legacy `while (!avSyncFix)` audio-start search loop (9471adb); `avSyncFix` is a constant `true` since the cleanup, and javac rejected the loop as unreachable.


- **Unneeded-code cleanup** (2026-11-15, from `wt/notes/unneeded-code-audit-2026-11-15.md`; nothing built or run, JVM tests changed but not run; the combined build must validate it):
  - **System flags**: `NanogramSystemFlags` keeps only the developer-only `strictmode` key. Removed: `net_callback` (`NanogramNetworkState` + test, the `NetworkCallback` path in `ApplicationLoader`; the upstream CONNECTIVITY_ACTION receiver is back as upstream wrote it) and `power_skip_charging` (`LiteMode.charging` tracking, the `charging`/`skipWhileCharging` parameters of `NanogramPowerPolicy.shouldApply` and their test). `progress_notifications` and `photo_picker` became Debug experiments "Progress notifications" (API 36) and "System photo picker" (API 33), stored in `NanogramExperiments` (`progressNotifications`, `systemPhotoPicker`; the old `nanogram_experimental` values are not carried over, both were off for everyone), listed in `NanogramPerfExperiments` so they show in Settings > Debug and in Send Report. `round_quality_off` / `round_av_sync_off` are constants (`boosted(true, ..)`, `avSyncFix = true`); the dead non-fix branches in `InstantCameraView` stay (upstream-shaped code).
  - **Startup**: `StartupSettings` (`lazyAccountSlots`, `skipPlayBillingAtStartup`) deleted; `ApplicationLoader` start loop and billing start are upstream's again (billing still deferred by `StorePurchasePolicy` in store builds).
  - **Counters**: `NanogramExperiments.count/getCount/toggle` removed. The camera and telecom counters (`camera2Opened`, `camera2Unavailable`, `cameraExtensionOpened`, `cameraExtensionFailed`, `telecomCalls`) go through `NanogramPerfStats.count` and are listed under the Camera2 and System-call-integration experiments, so they reach the Debug screen and `performance-experiments.txt` in Send Report ("n times"; reset when the experiment is flipped).
  - **Unreferenced methods removed**: `AudioInputPreference.currentRouteState/routeState`, `NanogramMediaCapabilities.hasHardwareEncoder/isAv1HardwareDecodeAvailable/isHardwareDecoderName` (+ `av1` field), `NanogramUpdater.getApkSize`, `NanogramClipboard.copySensitive`, `NanogramExitInfo.newestProblem`, `ThermalForecast.isHot`, `RoundVideoZoomPlan.nextStop` (+ test), the 4-argument `NanogramPerfExperiments.report`. Kept on purpose: `AudioRouteSession.isOwned` and `NanogramCameraExtensions.clearBlacklist` (tests use them as fixtures).
  - **SDK guards below minSdk 31** removed in lines we added (`NanogramHealth`, `LiteMode` thermal listener, `ConnectionsManager.getInstaller`, `InstantCameraView` B-frames, `NotificationsController` summary, `AndroidUtilities` signing certificates, `RoundVideoCameraController.readMinimumZoomRatio`, `RoundVideoCodecRecorder.audioGapFrames`, `NanogramOnDeviceTranscription`). `NanogramExitInfo` API 35/36 guards stay (real).
  - **UI-5 reverted**: `EditTextBoldCursor` is upstream's file again (the blink change only ran below API 29); UI-5 row removed from `docs/nanogram/performance.md`.
  - **Gradle**: the `nanogram.allModules` switch is gone (the Huawei/HockeyApp/Standalone/Tests modules are simply not included; folders stay as upstream); `TMessagesProj_AppTests/build.gradle` is upstream's again.
  - **Shared data**: `NanogramLinkHygiene` now behaves like iOS and the Mac (owner decision): `telesco.pe` and a bare `tg:` are not Telegram links, `www.t.me`/`www.telegram.me` are, empty query items are kept, t.me links go through the same stripping, percent-encoded parameter names are decoded. The list is `NanogramLinkHygiene.RULES`, compared in `NanogramLinkHygieneTest` with nanogram-deps `data/link-tracking-params.txt`; the strip/Telegram vectors (`data/link-hygiene-vectors.json`) and the search-operator vectors (`data/search-operator-vectors.json`, `NanogramSearchOperatorsTest.sharedVectors`) run from the `shared` submodule. `shared` pinned to ec98818 (an unpushed commit on nanogram-deps `cleanup/2026-11-15`; push it before pushing this branch).
  - **Docs moved**: `docs/shared-libraries-plan.md` and `docs/nanogram/shared-swaps-ledger.md` now live in nanogram-deps (`docs/shared-libraries-plan.md`, `ledger/android-swaps.md`); CHANGELOG paths updated.

- **Enhance voice messages** (Settings > Nanogram features > Playback, off by default; same switch and the same decoder settings as iOS f9d08809 and macOS; not built or run: JVM tests `NanogramOpusSkipTest` and `NanogramOpusEnhancementTest` (17 tests, compiled and run with javac against the media3 sources), `Tools/dev/tests/test_opus_osce_build.py`, a clang `-fsyntax-only` of `ffmpeg_jni.cc`, and four NDK builds of the new libopus plus a link probe per ABI; the app, the FFmpeg prebuild and the emulator check are the main session's):
  - **Why a new decoder**: voice messages played through ExoPlayer's platform Opus decoder (`c2.android.opus.decoder`), which cannot run libopus 1.6's OSCE. Our libopus was FIXED_POINT, and OSCE does not compile in fixed point (and the old `OPUS_ENABLE_OSCE=1` path of `build_opus.sh` was broken for that reason), so the switch needed a float libopus and our own decoder in the player.
  - **libopus** (`TMessagesProj/jni/prebuild/build_opus.sh`, rewritten): opus's own CMake with the NDK toolchain for the four ABIs, sourcing the shared `shared/opus/opus-options.sh` (`OPUS_COMMON_ARGS`, `OPUS_OSCE_ARGS`, `OPUS_OSCE_C_FLAGS` = `-DENABLE_OSCE_BWE -UENABLE_DEEP_PLC`), the pinned model archive (sha256 a5177ec6...) through `shared/opus/fetch-models.sh` (cache `~/.cache/nanogram-deps/opus-models`, extracted into a COPY of the opus submodule, never into it). Floating point, NEON intrinsics (`OPUS_PRESUME_NEON=ON`, no RTCD), `-O2`, hidden visibility, no `-ffast-math` (the old explicit-source-list script used it; the float build is the one iOS and macOS ship and the models were verified against). `FIXED_POINT` is gone from `jni/CMakeLists.txt` (nothing outside opus used it). `ng prebuild`'s cache key now hashes `shared/opus/*.sh`. Needs the `shared` pin 880618f (nanogram-deps branch `osce-android` on top of osce a352ad4: manifest ffmpeg transitional Android e19b1c17 and an opus-models Android consumer) and FFmpeg e19b1c17 (branch `osce`, on top of 9.0.2 d84c50b, to be fast-forwarded onto `nanogram`; the same commit iOS and macOS pin). Both pins are unpushed fork commits until the owner pushes them.
  - **Decoder**: `NanogramOpusDecoder` (`org.telegram.messenger.nanogram`) over FFmpeg's `libopus` decoder with its private options `osce_complexity` (7 = NoLACE) and `osce_bwe` (bandwidth extension of SILK-only wideband streams), through four new natives registered in `ffmpeg_jni.cc` next to the ExoPlayer ones (`nativeCreate/Decode/Reset/Release`; the existing `ffmpegInitialize` signature `(Ljava/lang/String;[BZII)J` is unchanged; proguard keeps the natives). 16-bit PCM at 48 kHz, one or two channels. Reset (a seek) recreates the native context instead of `avcodec_flush_buffers`: flush makes libopusdec trim the pre-skip again and keeps the bandwidth-extension history across the reset (the FFmpeg fork change recreates the decoder for the same reason). FFmpeg's `AV_PKT_DATA_SKIP_SAMPLES` is never sent by ExoPlayer and FFmpeg's own pre-skip trimming is switched off (`AV_CODEC_FLAG2_SKIP_MANUAL`, otherwise the delay would be cut twice), so the pre-skip and the seek pre-roll are trimmed in Java like media3's `decoder_opus` `OpusDecoder` does (`NanogramOpusSkip`: pre-skip from the extractor's initialization data or the header, 80 ms default seek pre-roll, to the start (buffer time equal to the renderer stream offset) the pre-skip, anywhere else the pre-roll; an empty packet is skipped like a lost one).
  - **How the switch reaches the decoder**: `NanogramFeatures.enhanceVoiceMessages()` (SharedPreferences `enhance_voice_messages`, default false) -> `MediaController.playMessage` calls `audioPlayer.setEnhanceVoice(NanogramOpusEnhancement.shouldUse(switch, messageObject.isVoice()))` before the first `preparePlayer` -> `VideoPlayer`'s renderers factory adds `NanogramOpusAudioRenderer` FIRST (it wins the track-selection tie with the MediaCodec renderer for `audio/opus`; the platform renderers stay behind it) -> the decoder opens with `NanogramOpusEnhancement.options` (complexity 7, bandwidth extension). With the switch off the factory is exactly the old one and the platform decoder plays. A change of the switch applies to the next message played. Voice messages only: round videos, music, transcription, waveforms and the self-destruct voice player are not touched.
  - **Size** (libopus linked into a probe shared library with `--gc-sections`, then summed per object from the link map; the OSCE weights are 2.26 MB of it): arm64-v8a 2.45 MB (was 0.14 MB fixed point), armeabi-v7a 2.39 MB, x86_64 2.50 MB, x86 2.51 MB uncompressed in `libtmessages.so`, so about +2.3 MB per ABI before APK compression. `check-link-map.sh --osce` passes on all four probe maps (lace, nolace, bbwenet, osce linked; fargan, plc, pitchdnn not).
  - **Calls and recording share this libopus** (`libopus.a` is linked by tgcalls/WebRTC, `audio.c`'s voice encoders and opusfile): floating point instead of fixed point changes the decoded and encoded bits slightly (the iOS and macOS builds are float), each opus decoder state in a call grows by about 100 KB (OSCE state; WebRTC never raises the decoder complexity, so OSCE does not run), and the encoder runs float (complexity 10, `OPUS_SET_COMPLEXITY(10)` stays). Check on the emulator or a phone: a call connects and has sound both ways in a 1:1 call and a group call, a recorded voice message plays back clean, CPU in a call is not visibly higher.
  - **Not done**: no emulator run; the FFmpeg and nanogram-deps commits are not pushed; Android has no shared feature-parity row for the switch yet (shared/feature-parity.md); the OSCE decoder cost per second of playback on arm64 is not measured (iOS measured the complexity-7 cost for a 5 minute message at seconds of CPU, which is why only playback opens use it).

## 13.2.2 (202611150919) — 2026-11-15 — source d1321b0 (since 202611150821 / 7482da2)

- **Pins**: tgcalls 198c75f -> 9f88f1d (the shared voice enhancement core, moved from `TMessagesProj/jni/voice_enhance.*` into tgcalls `voice_enhance/`; byte-identical DSP; host test `tests/voice_enhance/run.sh`, 20 routes), nanogram-deps 7bb550d. Verified: `ng check` (debug build + all JVM tests, incl. NanogramR8KeepRulesTest 4/4, RoundAudioSourceTest 3/3, AudioRouteSessionTest 12/12) and a release build whose mapping keeps `TranslateJni`, `TextCell.textView`, `UserCell.nameTextView`, `ChatActivityEnterView.messageEditText`.

- **Two R8 (release build) keep-rule gaps closed** (not built; JVM guard `NanogramR8KeepRulesTest` added, not run; release behaviour needs `assembleAfatRelease`):
  - ML Kit translation: `-keep class com.google.mlkit.nl.translate.internal.TranslateJni { *; }` in `TMessagesProj/proguard-rules.pro`, next to the existing language-id rule. `libtranslate_jni.so` exports static `Java_..._TranslateJni_nativeInit/nativeDestroy/nativeTranslate` and calls back `newLoadingException/newTranslateException`; the AAR's own consumer rules only keep native method names and `@UsedByNative` members (read from the cached translate 17.0.3 and common 18.11.0 AARs), nothing keeps the class or lets those callbacks survive optimization. The registrar is already kept by firebase-components' rules. Low probability, crash-on-translate if wrong.
  - Theme colours: `ThemeDescription.applyReflectedFieldColor` (getDeclaredField, line 697) resolves fields by name. The old rule (`-keepclassmembernames` on `org.telegram.ui.**`) keeps names only, so a field used only through reflection can still be inlined or removed. Added one exact `-keepclassmembers` rule per (class, field) that a ThemeDescription names (36 classes, nested `FilterCell` and `TextDetailProxyCell` included); stale upstream names whose field does not exist are skipped. The test fails when a new ThemeDescription names a field without a rule.
  - Check in the release build: `mapping.txt` must list the fields unrenamed (`TextCell.textView`, `UserCell.nameTextView`, `ChatActivityEnterView.messageEditText`); switch light/dark with a chat open and Settings, every recoloured cell must refresh; translate a message with on-device translation on.

- **Round video V2 review fixes** (not built or run): the first audio open (route wait, both LE and SCO attempts, AudioRecord start) now has one 2.5 s deadline (`RoundAudioSource.OPEN_BUDGET_MS`), shared by a mic-switch reopen that happens before the first audio read, so it fits inside the 5 s common A/V start timeout (`COMMON_START_TIMEOUT_MS`, package-private, checked by `RoundAudioSourceTest`). `AudioSource.DEFAULT` is used only when the Bluetooth route is actually active (`RoundAudioSource.forSession`); a failed route records on the built-in mic with CAMCORDER. A stop landing between the wait and publishing the recorder no longer leaves the microphone recording; a failing reopen `AudioRecord` constructor releases the route session. The R8 guard test now also checks each rule's full class name resolves to a source file and sees fields declared after a comma.

- **Round video V2 no longer waits for the Bluetooth route inside `prepare()`** (not built or run; JVM tests `AudioRouteSessionTest` cancel cases and `RoundAudioSourceTest`, device check pending): `RoundVideoCodecRecorder.prepare()` only builds the encoders now. The audio thread acquires the route (`AudioInputPreference.acquireRoute(1500 ms, cancelled)`, the retry halves it), creates and starts the `AudioRecord`, then sets `timeOriginNs`; the lock is never held during the wait, so `stop()` and a reopen request no longer queue behind it. `stop()` sets `stopping`, which cancels the wait within 50 ms (`AudioRouteSession.acquire(..., BooleanSupplier cancelled)` withdraws its request); the session is kept in `audioRouteSession` and released by `release()` on every path. A stop before the input opens ends an empty segment (cutoff 0). The camera controller's common A/V start already waits for the first audio read before arming video, so sync is unchanged; its timeout is 5 s (was 3 s) because the route wait now counts inside it. D5: with a Bluetooth choice the V2 `AudioRecord` uses `AudioSource.DEFAULT`, the built-in mic keeps `CAMCORDER` (`RoundAudioSource.forChoice`, also used by the mic-switch reopen). Legacy round video (`InstantCameraView.prepareEncoder`) still blocks its recorder thread in `acquireRoute()` for up to 3 s (video frames queue meanwhile, the UI thread is free); not changed. Needs a phone with earbuds: route and first words, stop during the wait, A/V sync, and DEFAULT vs CAMCORDER on the headset mic.

- **Voice enhancement core moved to the shared tgcalls fork** (tgcalls `301abb1` on branch `voice-enhance`, later fixup commit; no behaviour change): the DSP is `voice_enhance/voice_enhance.{h,cc}` in the fork (one source for iOS, Mac and Android, host test `tests/voice_enhance/run.sh`); Android keeps only the JNI glue `jni/voice_enhance_jni.cc`; `jni/voip/CMakeLists.txt` compiles `tgcalls/voice_enhance/voice_enhance.cc`. Needs the tgcalls pin bumped (with the nanogram-deps manifest and the iOS and Mac pins). The OSCE option of `build_opus.sh` is still Android-only and the OSCE decoder control is still not wired.

## 13.2.2 (202611150821) — 2026-11-15 — source 7482da2 (since 202611150027 / 16d7f62)

- **twidget 96c4bbb** (from 477b0133; nanogram-deps 31392ab): Telegram's hostile-markup fixes, which were on twidget `main` but not on the `nanogram` branch (3e25003, 7249ce7, merged in 96c4bbb): `font-weight: bolder`/`lighter` on the root no longer reads a null parent (a crash in the widget engine, widget-sandbox `attacks/render-root-font-weight-bolder.html`); SVG path data after a closepath that is no command, or not starting with a moveto, ends the path (it looped forever until the engine ran out of memory, `attacks/render-svg-path-closepath.html`); core's CPU filter pass caps an infinite blur radius, draws no blur for NaN and clamps shadow offsets. Also in the range: e6c5922, ffbc4ba, 5ee1438, 43eab93 (fixes found by the iOS widget tests: collapsed table borders and the bidi fallback became opt-in hooks, which core opts into, so the core renderer Android uses keeps its behaviour; unresolved `var()` unsets the declaration; `dir=auto` yields to a declared direction; patch style-byte accounting; Apple-layer drawing fixes that Android does not build). Fork ctest 8/8.

## 13.2.2 (202611150027) — 2026-11-15 — source 16d7f62 (since 202611142257 / 59c6213)

- **Recording audio: Bluetooth route fixes, Opus complexity 10, Headset voice enhancement and in-recorder microphone switch** (2026-11-15, not built or run; the route state machine, read policy, silence trimmer, route formatting and the toggle/pair logic have JVM tests, the rest was checked with javac against stubs and clang `-fsyntax-only` for the native code, and reviewed by reading in three passes). The two new switches are off by default; the bug fixes are always on.
  - **Audio bug fixes (always on)**, causes:
    - **A1 V2 voice did not wait for the Bluetooth route**: the request was made on the main thread, where the wait is skipped, and `AudioCapture` opened the AudioRecord milliseconds later, before the link was up, so the first words were lost or came from the phone. Now `AudioRouteSession` (new, `messenger/`) acquires the communication device on the recorder's own thread: it listens for `OnCommunicationDeviceChanged`, waits up to 2 s, clears and retries once, and a give-up withdraws the request even when the device is not active yet (a late link no longer switches the headset to call quality with nobody to release it). The record starts only after that; leading exact-zero samples (SCO start-up) are trimmed up to 500 ms (`LeadingSilenceTrimmer`). A release clears only what the session set, so a call or another recorder keeps its route. LE Audio microphones (`TYPE_BLE_HEADSET`) are preferred when the user picked the headset and the headset offers one; if the LE device is refused or times out and classic SCO is connected, the recording falls back to SCO instead of the phone microphone.
    - **A2 a wrong route recorded silence unnoticed**: `logRoutedDevice` had no caller. `AudioRouteMonitor` now checks the routed device 300 ms after start (re-applies the preferred device once through `reapplyPreferred`, which does not re-register a released record), logs every routing change and writes route, sample rates, capture rate and measured codec class to the recording log and to Send Report (`AudioRouteReport`). The requested value follows the in-recorder choice when there is one.
    - **A3 round video (legacy) leaked the communication device**: it was released only inside `if (audioEncoder != null)`. Release now happens in every path (encoder start failure, `CameraView` encoder setup failure, stop), through the session.
    - **A4 legacy voice resume could crash the UI thread**: `new AudioRecord`/`startRecording` ran on the UI thread without a state check. It runs on `recordQueue` with the check and posts `recordStartError` on failure.
    - **A5 V2 aborted the whole recording on one read error**: 0 is now a retry, `ERROR_DEAD_OBJECT` / `ERROR_INVALID_OPERATION` reopen the AudioRecord and its route on the capture thread (3 times at most), keep the encoder and fill the gap with silence (`AudioReadPolicy`). Round video V2 uses the same reopen; its silence fill drains the encoder output between input buffers, so a gap of several seconds is no longer cut short (which had put the audio timestamps ahead and caused A/V drift).
    - **A6 fixed-point libopus never analysed the signal**: `OPUS_SET_COMPLEXITY(10)` was commented out in both encoders; at lower complexity the fixed-point build skips speech and bandwidth analysis, so a headset recording upsampled to 48 kHz was coded as fullband. Complexity is 10 in `audio.c` (legacy and V2 encoder contexts). Bug in upstream, patched here.
    - **A7** legacy buffer is 4x the minimum and the read thread runs at audio priority; **A8** legacy and V2 pause give the Bluetooth route back (the draft preview plays over A2DP, not call quality), resume acquires it again; **A9** encoder thread at audio priority and a soft queue cap; **A10** explicit AAC-LC profile in legacy round video.
    - Also: a failed legacy voice start (encoder or AudioRecord), a read failure and a `CameraView` encoder failure no longer keep the route; a `stop()` during the route wait no longer opens the microphone.
  - **Opus defaults (always on)**: complexity 10 (above); `OPUS_SET_MAX_BANDWIDTH` follows the route (SCO wideband, narrowband when measured narrow and not extending, super-wideband kept when the headset measures wider; LE Audio super-wideband unless it reports 44.1 kHz or more; everything else fullband); `OPUS_SIGNAL` stays automatic unless the enhancement changes the audio. New JNI `nSetMaxBandwidth` and `nSetVoiceSignal`. Per-recording log: routed type and rates, peak dBFS, clipped samples, DC offset, measured bandwidth class (voice and round).
  - **Headset voice enhancement (Settings > Nanogram features, off by default)**: `jni/voice_enhance.{h,cc}` (`AudioVoiceEnhancer` on the Java side), 48 kHz mono, 10 ms blocks. With the switch off, a Bluetooth recording is only measured (no audio change). With it on: Bluetooth headsets get high-pass, noise suppression (WebRTC NS, or RNNoise when that option is on), bandwidth measurement (narrow / wide / super-wide), a class-dependent EQ, narrowband-to-wideband extension for narrow links and AGC2 with a limiter; the built-in microphone gets the far-microphone chain (denoise, a Lebart-style late-reverb suppressor on a 512/256 STFT, stronger AGC) for the phone held far from the mouth; wired and USB microphones are never touched. Safety: it watches its own CPU time per 100 blocks (reduced chain, then bypass), switches to bypass on non-finite output (bit test; the library builds with `-ffast-math`, which folds `std::isfinite`), and falls back to bypass when the encoder queue backs up after it caught up. The dereverb stage's delay is 2 hops (512 samples), used for the start-up drop, the tail flush and the round-video timestamp shift. Voice drops the start-up delay and flushes the tail; round video shifts the audio timestamps instead. Opus bandwidth and signal type follow the measured class.
  - **In-recorder microphone switch (C, Settings > Nanogram features, off by default)**: a chip in the round-video button row and an icon pill at the right end of the locked voice recorder switch the live recording between the phone and the connected headset (wired, USB, LE Audio, classic Bluetooth; Bluetooth needs the permission). The choice (`sessionOverride`) wins over the stored setting while its device is connected; it ends with the recording. A live `setPreferredDevice` is tried first; when the route does not move, the recorder reopens its AudioRecord (voice V2 and round V2 keep the encoder and fill the gap with silence, capped at 2 s per switch). Pausing keeps the choice and gives the switch's Bluetooth hold back; a switch that finishes after the recording ended gives everything back (epoch counter). The switch waits on its own `micSwitch` queue, not the shared global queue. Nothing is registered or queried while the switch is off.
  - **Review fixes applied in the integration pass** (11 + 13 + 10 findings): duplicate `AudioReadPolicy` removed; legacy voice stop/cancel/read failure now end the in-recorder choice and release the route (`setBluetoothScoOn(false)` in `stopRecordingInternal`), V2 pause keeps the choice; legacy start acquires the route only after the encoder started; `CameraView` releases the route when encoder setup fails; V1 round resume no longer clears the choice; V1 chip enabled only while recording; route monitor and log use the in-recorder choice; silence also runs through the enhancement chain; first routed device read again after the first data (wired/USB mics are not processed when the route was unknown at start); super-wideband SCO headsets keep their band; RNNoise wet mix 1.0 at super-wideband; AGC2 gets float samples (no int16 clamp before the limiter); window tables built thread-safely; OSCE opt-in of `build_opus.sh` reads `lpcnet_sources.mk` and checks the model files by name.
  - **Not done**: the enhancement and the OSCE build option stay in the Android tree (spec asked for the shared native submodule; moving needs a fork commit and pin bumps); no debug PCM tap (spec 3.6); round V2 still waits for the Bluetooth route inside `prepare()`; the extra WebRTC NS delay (about 6 ms) is not measured; OSCE decoder control is not wired.

- **twidget 477b0133**: litehtml merged with upstream Telegram-iOS 13.2 (calc(), text-overflow, object-fit/position, individual transforms, tabular-nums), with the fork's features kept. Core opts into word-spacing on every separator and gets font features through `create_font(descr, features)`. nanogram-deps 9667f92c.

- **Nanogram Features: three camera and speech switches, all off by default** (2026-11-15, not built or run; pure logic is covered by JVM tests, the Android code is reviewed by reading only; the microphone switch is not part of this change):
  - **On-device transcription without Premium (D)**: with "Transcribe voice messages on this phone" on, the transcribe button shows for every account on voice messages and round videos, and a non-Premium account never reaches `messages.transcribeAudio` (the request is built only behind `NanogramOnDevice.mayCallServer`, trial included). `TranscribeButton` downloads the file first when needed (`OnDeviceVoiceLoader`, 60 s limit, observers removed on every outcome), then `NanogramOnDeviceTranscription.transcribe` decodes to 16 kHz mono PCM and feeds a segmented on-device `SpeechRecognizer` (API 33) through a pipe; recognizers run one at a time. The result is stored with id 0 and `final=true`, so `NanogramOnDevice.isLocalResult` marks it "on device" (shown in the cell and its height only: `getVoiceTranscription(true)`; copy, selection and accessibility use the plain text). Storing a local result clears any server transcription id left by a pending request. Failures never store empty text: no speech model, no microphone permission (bulletin with a Settings button) or a generic failure show a bulletin, Premium falls back to the server. A recognizer is not created after the job already finished (timeout), which used to leak its service binding. Switch off: the old behaviour; only the "on device" mark appears on results the feature produced earlier.
  - **Wide-angle round videos (A)**: the round recorder V2 (`RoundVideoSession`, `RoundVideoCameraController`, `InstantCameraView2`) starts at the camera's minimum zoom ratio (`CONTROL_ZOOM_RATIO_RANGE`, min below 1) via the pure `RoundVideoZoomPlan` (minimum ratio, lens ratio, pinch ratio, stops), and a lens button next to the flip button switches between wide and 1x with a 250 ms zoom animation to the resting ratio the session publishes (the target no longer depends on the current mid-animation ratio). The session's zoom ratio is resynced at every segment start and camera switch (a flip while paused left it stale), and the outgoing camera is no longer zoomed out before a flip (`disableCameraEffects` runs before the lens choice is reset; `resetZoom` captures its ratio when called). The standby camera of the dual-active path uses the wide ratio whenever the switch is on, and a fast flip clears `zoomResetPending`. The settings row probes cameras (`CONTROL_ZOOM_RATIO_RANGE` on front and back) and shows "This phone doesn't support it." when none zooms out below 1x. Switch off: minimum ratio 1, no lens button, same zoom maths.
  - **Enhanced photos, HDR and Night (B)**: with the switch on (and the mode picker Automatic, HDR or Night, shown only when the phone offers more than one of them), the photo cameras of the chat attach sheet and stories use `Camera2Session` with a Camera2 extension session (`NanogramCameraExtensions`: support probe per camera, cached; preview and still sizes picked from the extension's own lists, still at most 12 MP; failures are blacklisted per camera and extension for the process and retried once on a normal session). Dual camera, video recording, barcode scanning and flash switch back to a normal session while they last; the second camera of a dual toggle is closed before extensions come back. Session callbacks carry a generation number so a late callback of an old attempt neither blacklists the camera nor replaces the current session; a restart during a configuring session waits for it. A failed or aborted extension capture (including the API 35 three-argument failure callback) re-runs the shot once on a normal session. The support cache is warmed at app start and when the switch is turned on. Known gap: Camera2 photo flash is not wired, so the flash button is absent while the switch is on (the info text says so). Switch off: Camera1 as before.
  - Review fixes applied from the three reviews: the settings support probes were stubs; "on device" no longer lands in copied text; dead helpers removed (`transcribeButtonVisible`, `refreshCache`, `isEnabled(Context)`); `@RequiresApi(33)` on `startOnDevice`.

- **Fix: round videos became ordinary videos and would not play in the app (broken in 13.2.2 build 202611142111)**:
  - Root cause: commit 981373a bumped isoparser 1.0.6 -> 1.1.22. With 1.1.22 the unchanged audio code in `Track` wrote an
    empty `esds` box (12 bytes, no ES descriptor, no AudioSpecificConfig; `ESDescriptor.serialize()` returns a buffer at
    its limit, and 1.1.22 takes the audio object type from a new field). Every file written by MP4Builder (round recorders
    V1 and V2, compressed videos with sound) had an audio track with no codec config, so ExoPlayer failed ("could not play
    this video"); the round_message loss is most likely the server rejecting the unparsable file as a video note and
    storing it as a plain video (inferred, not reproduced: the client still sends round_message).
  - Fix: isoparser back to 1.0.6 (the 202611141530 behaviour); `HevcDecoderConfigurationRecord` uses `NalUnitTypes` again.
    `Track` builds the esds in a static `createAacSampleEntry` (plus `rewind()`), covered by `TrackAudioEsdsTest`
    (byte-exact 1.0.6 output). isoparser stays on the held-back list.
  - Rounds and videos sent from build 202611142111 stay broken on the server.

## 13.2.2 (202611142111) — 2026-11-14 — second Android release (source 1639f1c; 218 commits since 202611141530 / 708358a)

- **Shared pins**: twidget 4913fd0e (a SwiftPM-only folder for the Mac; no Android change) and nanogram-deps 484b22e9, so all three apps pin the same commits.

- **Send Report masks phone numbers and e-mails** (owner, 2026-11-14), as on iOS and macOS: text logs (`.txt`, `.log`) in the diagnostics zip have `+` phone numbers replaced by `[phone]` and e-mail addresses by `[email]` (`NanogramReportMasking`, same patterns as iOS; tests `NanogramReportMaskingTest`). Traces, JSON and crash records are copied unchanged.
- **Test fix**: `NanogramProfilingTest` assumed `android.os.ProfilingTrigger` is missing on the JVM; the compileSdk 37 stubs have it, so the test now checks the lookup itself (an unknown trigger name is unsupported, cold-start support follows the lookup).
- **Build fix pin**: twidget 58053871 restores litehtml's style::add_length_property (lost in the Apple-layer merge; the Android link failed); nanogram-deps e7783ff2.
- **Build fix pins**: quickjs 1bc6f4dc (forward declaration of js_set_uncatchable_pending; clang stopped on it), widget-sandbox e358184b, nanogram-deps 64a5d41e.
- **Build fix: FFmpeg include path after the system headers**: the FFmpeg submodule root has a `VERSION` file, and on a case-insensitive disk `-I third_party/ffmpeg` made libc++'s `#include <version>` open it (tgcalls `CryptoHelper.cpp` failed). The native library and tgcalls now get `-idirafter <jni>/third_party/ffmpeg` instead of `-I`.
- **Build fixes from the first combined build (2026-11-14)**: SQLite builds without the SQLCipher codec (SQLCipher 4.20 uses OpenSSL 3's EVP_MAC, which BoringSSL lacks; Android never sets a key, so the files were and stay plain SQLite; no BoringSSL link for sqlite any more); `StarsOptionsSheet.show()` had two definitions after the Play purchase policy (the policy check now opens the original method); `NanogramFeaturesActivity` implements `onLongClick`; on-device transcription passes the duration as whole seconds.
- **Play flavor review fixes** (2026-11-14, not built; ng unit tests and the policy test pass): the Stars row in Settings and the own profile now follows `MessagesController.starsEntryAvailable()` (server allows Stars, or the account has a balance or history), and every "Send a Gift" entry (Settings, profile, birthday hint, chat gift button) follows `starGiftsAvailable()` (`!premiumLocked`), so owned Stars stay viewable and spendable on star gifts; Premium tiers stay hidden in `GiftSheet`. `ng build release --store play` now runs `bundleAfatPlayRelease` plus the APK task and copies the `.aab` next to the APK (Google Play takes bundles for new apps); `ngrelease.build_tasks` is covered by a unit test. Removed the four `StorePurchasePolicy` entries nothing read (`PURCHASE_LINK`, `STARS_GIFT`, `STARS_GIVEAWAY`, `ADS_TOPUP`) and corrected `docs/nanogram/store-builds.md`: invoice links and bot invoices are not guarded, the same residual risk as iOS and Mac.
- **Final fork pins (reconciliation, 2026-11-14)**: tgcalls 198c75ff, webrtc c0e14474, twidget 07845c84, nanogram-deps c759d0f3. Fork branches renamed to `nanogram` (tgcalls was `nanogram-shared`, media `nanogram-android`, jlatexmath `android`); every klaipher fork has one branch, `nanogram`.
- **Google Play build flavor and StorePurchasePolicy** (2026-11-14, not built; `StorePurchasePolicyTest` passes on a stub JUnit runner, JDK 21; the edited Java files parse, the rest is not compiled against the app; full list in `docs/nanogram/store-builds.md`):
  - `StorePurchasePolicy` (pure, one switch, one `Entry` per purchase or kept capability) decides every entry point; `BuildConfig.STORE_FLAVOR` of the new release-only flavor `afatPlay` flips it through `ApplicationLoader.isStoreFlavor()`. `Tools/dev/ng build release --store play` builds it (`ng build` default and `ng release` stay on `afat`).
  - Policy on: `MessagesController.premiumPurchaseBlocked/premiumFeaturesBlocked/starsPurchaseAvailable` follow it, which switches on upstream's own locked mode for Premium upsells and Stars top-ups; `buyPremium` returns, the Premium preview button is hidden, the three Premium sheets do not show for non-Premium accounts, the Buy Stars sheet and the Stars screen buy/top-up/gift buttons are gone, no Premium gift tiers, no gift codes or new giveaways (prepaid ones still launch), the paid-SMS-code button at login is hidden, Play Billing never connects and its manifest permission is removed. Spending owned Stars, gifts, existing Premium features and bot payments for goods are untouched.
  - Play flavor also disables `NanogramUpdater` (no update row, check, download or install) and removes `REQUEST_INSTALL_PACKAGES` in `src/afatPlay/AndroidManifest.xml`. Same package name and release signing config as `afat`; versionCode ABI digit 9.
  - Needs the build to check: `assembleAfatPlayRelease` configures (flavor/manifest-merge), the merged manifest has neither `REQUEST_INSTALL_PACKAGES` nor `BILLING`, and the entry-point walk in `docs/nanogram/store-builds.md` shows no price or Buy button; the `afat` build is unchanged.
- **Review fixes for on-device transcription and translation** (2026-11-14, not built; `NanogramOnDeviceTest` passes on a stub JUnit runner, JDK 21; the Java changes are not compiled against the app):
  - Transcription: recognition is now a segmented session (`EXTRA_SEGMENTED_SESSION` = `EXTRA_AUDIO_SOURCE`, text collected in `onSegmentResults`, finished in `onEndOfSegmentedSession`), so a pause no longer ends it. One `finish` after any outcome (result, error, failed start, timeout) cancels and destroys the recognizer and closes our read end of the pipe, so the decoder gets EPIPE and releases the codec. Timeout is the voice duration plus 30 s, then the server transcribes. The decoder thread now downmixes to mono and averages down to 16 kHz (`Pcm16kConverter`, pure, tested) and the intent says 16000 Hz, 1 channel.
  - Translation: language "und" or a failed language detection counts as nothing to translate (text kept), not a failure, so emoji, link and number messages no longer send the batch to the server. When a message does fail, only the failed messages go to the server; the others are answered on the phone. With Wi-Fi only on and no Wi-Fi, `RemoteModelManager.isModelDownloaded` for source, target and the English pivot is checked first and a missing model fails at once. The whole on-device batch has a 30 s timeout (one answer only, `AtomicBoolean`), after which unfinished messages go to the server. Traditional Chinese targets (zh-hant, zh-tw, zh-hk, zh-mo) go to the server because the ML Kit `zh` model is Simplified. Link-only lines skip the translator. Entities (bold, links, mentions, custom emoji) are still dropped on the phone path; listed in `docs/nanogram/features-gap.md`.
  - Screen: the Wi-Fi switch shows only while on-device translation is on and reads "Download translation models on Wi-Fi only"; the transcription text names the language-pack size and says it downloads on any network. Removed a no-op assertion from the test.
  - Needs the build to check: Pixel on API 33+: a voice message with a long pause transcribes completely, and the decoder thread ends afterwards; mobile data with Wi-Fi only on and no model falls back to the server at once; a chat with emoji-only and foreign messages makes no server translate request for the emoji-only ones; transcript text is correct at 16 kHz on the target recognizer.
- **App-config values saved under the wrong preference key** (2026-11-14, not built; one-line key fixes in `MessagesController.applyAppConfig`, checked by a script that pairs every `editor.put*("k")` with `mainPreferences.get*("k")`; the only remaining unpaired keys are written or read elsewhere on purpose):
  - `channels_public_limit_default` was saved as `publicLinksLimit` but loaded as `publicLinksLimitDefault`, so the server value was lost on every restart. Now saved as `publicLinksLimitDefault`.
  - `authorization_autoconfirm_period` was saved as `authorizationAutoconfirmPeriod` but loaded as `authorization_autoconfirm_period`. Now saved under the loaded key.
  - `ton_stakedice_stake_suggested_amounts` was saved as `tonStakeddiceStakeSuggestedAmounts` (typo) but loaded as `tonStakediceStakeSuggestedAmounts`. Now saved under the loaded key. The min and max amounts already matched.
  - `pts_total_limit` (iOS reads it from app config): Android deliberately sends a fixed 5000 (Wi-Fi) or 1000 (mobile data) on the first `getDifference` and has no app-config read; left as is, see NANOGRAM-CHANGES.md.
- **On-device transcription and translation switches, tgcalls fork record** (2026-11-14, not built; JVM test `NanogramOnDeviceTest` passes on a stub JUnit runner, JDK 21; the new Java files parse and `NanogramOnDeviceTranscription` compiles against android-36 with stubs for the app classes; the rest is not compiled; spec section 10):
  - Settings > Nanogram features, section "On this phone", both default OFF, plus "Download language models on Wi-Fi only" (default ON).
  - Translation: `com.google.mlkit:translate:17.0.3` (latest on Google Maven; owner approved; no Firebase added, `language-id` was already there). When on, `TranslateController` translates message batches with `NanogramOnDeviceTranslation`: language per message by ML Kit language-id, one ML Kit translator per pair, models fetched with `downloadModelIfNeeded` (Wi-Fi condition when the Wi-Fi switch is on), line by line so blank lines stay. If one message of a batch fails (unsupported language, download failed, no Wi-Fi), the whole batch goes to Telegram's server translation, so nothing is answered twice. Turning the switch on fetches the model for the app language; the screen shows downloading, ready or failed under the switches (no percentage: ML Kit exposes none without internal APIs). Covers chat auto-translate and voice-transcript translation; the translate sheet, stories and photo translation still use the server.
  - Transcription: `NanogramOnDeviceTranscription` decodes the already-downloaded voice file (Ogg/Opus) to PCM with `MediaExtractor`/`MediaCodec` and gives it to `SpeechRecognizer.createOnDeviceSpeechRecognizer` through `EXTRA_AUDIO_SOURCE` (a pipe, with sample rate, channel count and 16-bit encoding), so nothing leaves the phone and the microphone is not used. `EXTRA_AUDIO_SOURCE` exists only from API 33 and needs `isOnDeviceRecognitionAvailable`; on API 31-32 or without an on-device recognizer the switch is not shown (the recognizer can only listen to the microphone there). The language is the app language; turning the switch on checks the language pack (`checkRecognitionSupport`) and asks the system to download it (`triggerModelDownload`, system progress UI). Not downloaded yet, a recognizer error other than "no match", or an unsupported language: Telegram's server transcription runs as before. The Premium/trial gate on the transcribe button is unchanged.
  - Needs the build to check: R8 release build with ML Kit translate (known-issues keep rule for the translate JNI is not added: add it if a release build crashes in translation); APK size delta; switch on, then a message in a foreign language translates and the model status line goes downloading to ready; Wi-Fi only on mobile data falls back to server translation; API 33+ device: voice message transcribes with airplane mode on after the language pack is installed; API 31-32 emulator shows no transcription switch.
  - tgcalls fork 4f251c4 (`nanogram` branch of klaipher/tgcalls, shared by all three apps; not yet pinned here): livestream decode guards a null audio decoder context (`AudioStreamingPartPersistentDecoder.cpp`), so a stream whose codec fails to open no longer reaches `avcodec_send_packet` with null. Same fix as Mercurygram ea4c440b6 (GPL-2.0), reimplemented. The pin moves in the tgcalls integration step.
  - Review leftovers: commit 7090e15 checked against the findings (compile blockers, grammar, `from:` paging, hostname-proxy early writes, tracking list, send-report README parts, crop off the UI thread, strings): all present; the tracking list matches `link-tracking-params.txt` entry for entry. Nothing left open.
- **Review fixes for the Android integration** (2026-11-14, not built; JVM tests `NanogramSearchOperatorsTest`, `NanogramLinkHygieneTest` pass on a stub JUnit runner, JDK 21; other changes not compiled):
  - Build blockers: `NanogramSendReport` no longer calls the protected `BaseFragment.isFinishing()`; the R8 rule for ThemeDescription fields is now `-keepclassmembernames,allowoptimization class org.telegram.ui.** { <fields>; }` (the `View+ *` form is not valid R8 syntax).
  - Search operators now follow the shared spec (ios-integration `docs/specs/search-operators.md`): `after:` starts after the named day, month or year, `before:` is the start of it, `date:` ends at the start of the next range (the last second of a day is no longer lost); `from:me`; `type:poll` and `type:pinned`; an unclosed quote stays plain text and no longer swallows the rest of the query; `date:` with `before:`/`after:` takes the tighter bound. The sender, dates and type now survive paging with the search arrows (before, the `from:` filter was dropped once the cached results ran out). Help text lists the new operators.
  - Link hygiene mirrors the shared list `docs/specs/link-tracking-params.txt` exactly: adds `__hssc`, `__hstc`, `__hsfp`, `hsctatracking`, `vero_conv`, `spm`, `scm` and the host entries (YouTube `feature`/`pp`, Amazon `ref`/`tag`/`pd_rd_*`/`pf_rd_*`, TikTok, Facebook), host entries cover subdomains; Android-only extras (`_ga`, `_gl`, `srsltid`, `pk_`, `mtm_`, `hsa_`, `piwik_`, `matomo_`, `fb_*`, `wickedid`, `rb_clickid`, `si` on x.com) are removed until they are added to the shared file. The Links help text no longer claims Telegram links are asked about by default.
  - Hostname proxies: `ConnectionSocket::isDisconnected()` stays false while the delegate lookup runs, so the first packets queue and flush once the socket exists (the Mercurygram d7f19a657 port had them dropped).
  - Send report: the chat picker's account fallback and the "sent" toast no longer use the picker's own fragment (null pointer risk, toast could never show). The README now also lists file parts whose collector failed, with the exception class.
  - Mark all as read marks muted chats read again (as upstream); only the request for already-read chats is skipped.
  - Photo viewer: confirming a crop uses the bitmap already in memory (no full-resolution decode on the UI thread); the full-resolution crop is rendered when sending (`rebuildPhoto`, off the UI thread).
  - Needs the build to check: release (R8) build parses the keep rule and theme colours refresh; `from:@x` with more than 20 results, step past result 20 with the arrows; a hostname MTProto proxy on a cold start (time to connected); send report to a chat; crop a 50 MP photo and confirm (no freeze), then send as high quality.
  - Not done: the on-device voice transcription and on-device translation switches (spec section 10). Both need new platform code in upstream files (`SpeechRecognizer.createOnDeviceSpeechRecognizer` in the transcription flow, ML Kit Translate `com.google.mlkit:translate` in `TranslateController` plus model download UI) that cannot be checked without a build. The switches are not added as dead controls. See `docs/nanogram/features-gap.md`.
- **Mercurygram bug-fix and performance port** (2026-11-14, not built; JVM tests `NanogramCropMathTest`, `NanogramLiveLocationTest`, `NanogramFolderPinsTest`, `NanogramRecountThrottleTest` pass on a stub JUnit runner, every changed file parses with javac; ported from Mercurygram Android, GPL-2.0, per commit; full table in `docs/nanogram/mercurygram-port.md`):
  - Push latch (28fda5a3c): one `CountDownLatch` per push with a 20 s bounded await; before, every push after the first dropped its wakelock before the notification was built.
  - Ten upstream crashes (1c9dcb6fd), including `folder_id` -1 wiping the folder badges; large-account slowdowns (b1274170f): no admin-list re-fire for non-admins of a community, throttled folder badge recount (`NanogramRecountThrottle`), no dialog-list rebuild per deleted message, one TTL delete loop, Mark all as read only for unread chats; memory leaks (0545efe54), minus the sponsored-message hunks.
  - Media I/O (793d5745a): parts file `rw` with one sync, iv and encrypted temp `rwd`, two decode threads with per-task header buffers, cached stripped thumbnails.
  - Notifications: Android 16 heads-up names the chat (ede78cac5), the Sound screen no longer resets and syncs Default (231015942), the permission prompt no longer returns every launch (fd3d55126).
  - Live location "until stopped" no longer reads as expired (a2d04746f, `NanogramLiveLocation`); `PermissionRequest.hasPermission` asks the application context.
  - Secret chat delete for everyone sends the flush-history message first (01230d2c1); pin limit on folder tabs uses the chats-per-folder limit (3ac8b2bd1, `NanogramFolderPins`); legacy TL empty readParams (81011faf9); dice sticker cache (acd1861de); album layout reset (b02b89bd7); save to Downloads of fresh media (b569e7725).
  - Photo editing keeps full resolution and fixes several picker/editor bugs (e7019b3e8, 0dc808924: `NanogramPhotoCrop`, `NanogramCropMath`); watched videos with quality variants can be saved and shared (d19ba21d2: `NanogramLocalMedia`).
  - Proxies: no Google DoH lookup before resolving a proxy hostname, all resolved IPs, IPv6 proxy sockets (19fee5dae, 752c41b28, d7f19a657); R8 keep rule for ThemeDescription fields (84e783f3b, narrower, not reproduced).
  - Livestream null decoder context fixed in the shared tgcalls fork (4f251c4, pin bump pending).
- **Nanogram features screen, search operators, link hygiene** (2026-11-14, not built; JVM tests `NanogramSearchOperatorsTest` and `NanogramLinkHygieneTest` pass with a stub JUnit runner on JDK 21, Android code not compiled). Settings gets a "Nanogram features" row (after Language) opening `NanogramFeaturesActivity` (upstream `UniversalFragment` cells: header, switch, button, info shadow). Sections: Search (Search operators, default ON), Links (Remove tracking from links, Ask before opening Telegram links; both default OFF), Recording (Microphone for voice messages and round videos: the same chooser as Chat settings, now `ThemeActivity.showMicrophoneDialog`, shared by both screens), Power (Follow system Battery Saver and heat: the same setting as Power Saving settings). Search operators `from: before: after: date: type:` follow `docs/nanogram/search-operators.md`; `MediaDataController.searchMessagesInChat` parses a fresh query and applies `from_id`, `min_date`, `max_date` and the message filter to the main and merge-dialog requests; unknown tokens and an unresolvable `from:` stay plain text. Link hygiene (`NanogramLinkHygiene`, list in `docs/nanogram/link-hygiene.md`) cleans `http(s)` links on open (`Browser.openUrl`) and copy (`ChatActivity` link menu, `PhotoViewer`, `CustomTabsCopyReceiver`, `EmbedBottomSheet`); Telegram links and other schemes are never changed, message text is never rewritten; the optional t.me / tg: confirm is a dialog in `Browser.openUrl`. Defaults unchanged apart from the new switches. Needs the build to check: compile (Browser lambda captures, `ThemeActivity` static dialog), the screen renders and each switch persists, `type:photo` and `from:@user after:2026-01-01` in chat search return filtered results and paging keeps the filters, a link with `?utm_source=x&id=1` opens and copies as `?id=1` only with the switch on, t.me confirm dialog opens the link on Open, microphone chooser works from both screens.
- **One "Send report" button** (2026-11-14, not built; JVM test `NanogramReportPartsTest` written, not run: no JDK in this session). Settings > Help > Send report sits right under Ask a Question and replaces "Send diagnostics"; the Debug menu has the same button as its first item (its old entry is now "Diagnostics (developer)", still holding verbose logs, system traces and clear logs). Tap shows what is included (no messages, contacts or phone numbers), then "Send to a Nanogram chat" or "Share…". The flow moved from `NanogramDiagnosticsActivity` to `NanogramSendReport`. The zip is `Nanogram-report-<build>-<time>.zip` (the chat-send allow-list in `AndroidUtilities.isInternalUri` accepts both names) and its README now ends with the folders that are missing or empty and why. Tester guide and `android-release-what-to-test.txt` point at the one button. Needs the build to check: Settings row, dialog, share sheet and chat send of a `Nanogram-report-*` zip; README missing-parts list on an emulator (no system traces, no crashes).
- **CPU and energy numbers: review fixes** (2026-11-14, not built; JVM tests added, not run): (1) Debug settings read the snapshot before it was taken, so the lines showed a span of about 0 s; the refresh moved from `fillItems` to `onResume` and `NanogramHealth.refreshAsync(Runnable)` redraws the list once when the reading is in (the redraw does not refresh again). (2) HealthStats counters only run on battery: `MEASUREMENT_REALTIME_BATTERY_MS` is read, per-minute CPU figures divide by that, and a span with less than 90% of its wall time on battery, or where it went down (reset), prints "phone was charging or the counters reset in this span: CPU numbers not comparable" instead of rates; energy keeps wall time (power monitors count plugged-in time too). Guide: keep the phone unplugged; emulator check needs `adb shell dumpsys battery unplug` (the emulator reports AC power by default). (3) `NanogramPerfExperiments.resetToAuto` now also resets the CPU and energy baseline. (4) Heat headroom text says "1.0 = severe throttling" (docs: 1.0 is the `THERMAL_STATUS_SEVERE` threshold). (5) Energy per minute and mW use the power-monitor reading time (`PowerMonitorReadings.getTimestampMillis`, max over monitors) stored as `Sample.energyElapsedMillis`, not the time taken before the stats sync. Tests in `NanogramHealthMathTest`. Docs: developer.android.com `UidHealthStats#MEASUREMENT_REALTIME_BATTERY_MS`, `PowerMonitorReadings#getConsumedEnergy` and `#getTimestampMillis(PowerMonitor)`, `PowerManager#getThermalHeadroom`.
- **twidget pin moved to 07845c84** (2026-11-14, not built): litehtml template and structure patches rebuild the render tree when it cannot be kept; Apple-only border clip fix.
- **CPU and energy numbers for the performance experiments** (2026-11-14, not built; JVM test written, not run: no JDK in this session). `NanogramHealth` (Android, one daemon thread `nanogram-health`) takes `SystemHealthManager.takeMyUidSnapshot()` at app start (`NanogramDiagnostics.onAppStart`), on every experiment switch change (`NanogramPerfExperiments.setEnabled`), when the Performance experiments screen opens (`refreshAsync`) and when the zip is built; nothing polls and nothing runs on the main thread. `NanogramHealthMath` is the pure part (delta, per-minute, formatting, SDK gate). Keys read from `UidHealthStats` (all present-checked with `hasMeasurement/hasTimer/hasTimers`, so a missing key is skipped): `MEASUREMENT_USER_CPU_TIME_MS`, `MEASUREMENT_SYSTEM_CPU_TIME_MS`, `TIMER_PROCESS_STATE_{TOP,FOREGROUND_SERVICE,TOP_SLEEPING,FOREGROUND,BACKGROUND,CACHED}_MS`, `TIMERS_WAKELOCKS_{PARTIAL,FULL,WINDOW}`, `TIMERS_JOBS`, `TIMERS_SYNCS` (summed count and time over the timer map; wakelock, job and sync names are never kept), `TIMER_MOBILE_RADIO_ACTIVE`, `MEASUREMENT_{MOBILE,WIFI}_{RX,TX}_{BYTES,PACKETS}`, and from `STATS_PROCESSES` the summed `ProcessHealthStats.MEASUREMENT_FOREGROUND_MS` and `MEASUREMENT_STARTS_COUNT`. Not used: `MEASUREMENT_CPU_POWER_MAMS` and the other `*_POWER_MAMS` (deprecated in API 26, vendor-dependent and not reliable). Energy: only when `SDK_INT >= 35` and `getSupportedPowerMonitors` (async, asked once per process) returns a non-empty list; then `getPowerMonitorReadings` gives `getConsumedEnergy` in microwatt-seconds since boot per monitor (`ENERGY_UNAVAILABLE` skipped), stored as `rail:<name>` (`POWER_MONITOR_TYPE_MEASUREMENT`) or `consumer:<name>`; deltas against the start sample and against each experiment's own baseline. The readings are whole-phone, not per app, and the report says so; rails and consumers are summed separately (they overlap). Without monitors the report says "Energy: not available" in the experiment lines and "NOT supported" in `health-energy.txt`. Battery context: `ACTION_BATTERY_CHANGED` (level, status, temperature), `BatteryManager` `CURRENT_NOW`, `CHARGE_COUNTER`, `ENERGY_COUNTER` (unsupported values printed as "not supported"), `PowerManager.getCurrentThermalStatus` (API 29) and `getThermalHeadroom(10)` (API 30), guarded by SDK checks. Wiring: new zip entry `health-energy.txt` (README line), `performance-experiments.txt` gets per-experiment CPU ms/min (also per minute on screen, from `TIMER_PROCESS_STATE_TOP_MS`) and energy per minute since the switch last changed (baseline resets on a switch change like the other stats; app restart resets everything), the same two lines show under each switch in Debug settings, tester guide has a "What the CPU and energy numbers mean" section and decision rule 3 uses CPU and energy, battery percent only as fallback. Under 30 s no per-minute figure. Test: `NanogramHealthMathTest`. Docs used: developer.android.com `SystemHealthManager`, `PowerMonitor`, `PowerMonitorReadings` (API 35), `UidHealthStats`, `ProcessHealthStats`, `HealthStats`. The `NanogramDiagnostics` hunks of this change landed in commit 92a7a2b together with the minSdk cleanup. Needs the build to check: emulator (no monitors) shows "not available" lines and a zip with `health-energy.txt` saying "NOT supported", CPU lines fill; Pixel on Android 15+ shows rail and consumer energy, numbers grow between snapshots and reset when a switch is flipped.
- **Heat forecast lowers Lite mode early during calls** (2026-11-14, not built; JVM tests written, not run, logic only checked by hand): while a call runs (`VoIPService` sets `LiteMode.setHeavyWorkActive`), `LiteMode` reads `PowerManager.getThermalHeadroom(10)` every 5 s on the global queue (the system stops sampling 10 s after the last query, so polling slower than that always reads a one-sample buffer and returns the current headroom, not a forecast; the documented limit is about one query per second). Nothing is polled while 'follow system Battery Saver and heat' is off, and turning it on during a call starts the poll. `NanogramPowerPolicy.ThermalForecast` turns it into a signal with hysteresis: on at 0.9 or more, off at 0.7 or less, held at least 30 s, NaN (no forecast on this phone) changes nothing, and the signal is released after the hold once the call ends; polling stops when the call is over and the signal is off, so no wakeups when idle. The signal joins the existing system power signals (`systemSignal(..., forecastHot)`), so it only applies when the user keeps 'follow system Battery Saver and heat' on, and it applies the same power-saver preset as severe thermal status, a step earlier. Video playback and uploads are not wired yet (only calls). Tests: `NanogramPowerPolicyTest`. Needs the build to check: Lite mode turns on during a long call on a warm phone and off after. Ref: developer.android.com/reference/android/os/PowerManager#getThermalHeadroom(int).
- **Hardware codecs and automatic experiments (ANDROID codec/GPU stream)** (2026-11-14, not built; pure decision logic has JVM tests `NanogramMediaCapabilitiesTest`, not run):
  - `NanogramMediaCapabilities`: one probe for the media performance class (`Build.VERSION.MEDIA_PERFORMANCE_CLASS`), hardware decoder/encoder lookup (`MediaCodecList` REGULAR_CODECS, `isHardwareAccelerated() && !isSoftwareOnly()`, `VideoCapabilities` size/rate check) and AV1 hardware decode; no device allowlists, unknown means false/0 (today's behaviour).
  - Video playback (B2, B4): `VideoPlayer` sets `NanogramVideoDecoderSelector` (video decoders hardware-first, software kept behind them; this also puts hardware `video/av01` decoders ahead of dav1d, which stays for devices without one and for the native GIF/sticker path) and `setEnableDecoderFallback(true)`. Asynchronous MediaCodec queueing is the media3 default on API 31+, not forced. The 4K/high-fps gate needs no extra code: media3 already filters decoders by `isFormatSupported` including performance points.
  - Encoders (B5): `MediaCodecVideoConvertor` (avc path), `InstantCameraView` and `RoundVideoCodecRecorder` keep the platform default encoder when it is already hardware (today's behaviour); only when the default is software do they take the first hardware encoder that supports the size (and frame rate) by name. If that encoder refuses `configure`, its name is dropped and the platform default is configured instead (`NanogramMediaCapabilities.configureEncoder`). Output stays H.264/AAC MP4; HEVC stays behind the `SharedConfig` probe. Log line: encoder name and hardware/default, no content. Round video already sets `KEY_MAX_B_FRAMES=0` in its quality hints; `KEY_LOW_LATENCY` was not added (no live preview encode exists to benefit).
  - Automatic experiments (B9): flags are tri-state (automatic, tester on, tester off; a stored value wins). Adaptive refresh rate is automatic only on Android 16+ (API 36) when `Display.hasArrSupport()` is true for the default display (it needs the display HAL and Android 15 QPR1+; API 35 stays tester-only); early GPU upload is automatic when the media performance class is 31 or higher and the phone is not low-RAM. Small-GIF fast decode, Camera2 and system Telecom stay off until a tester switches them (GIF: quality loss, measure first; Camera2 and Telecom depend on camera HAL and Bluetooth/car/watch behaviour, not on a performance class). Debug settings shows a Back to automatic button once a tester changed an automatic switch; the diagnostics report prints automatic or set by tester.
  - Not done in this stream: B6 (WebRTC hardware factories live in the `jni/voip/webrtc` fork submodule, not initialised in this worktree, shared with iOS/Mac), B7 (platform `BitmapFactory` already decodes AVIF/HEIC on API 31; hardware bitmaps need an audited allowlist), B8 (the remaining CPU blur callers are upstream files with existing RenderEffect branches).
- **Ongoing and outgoing calls use the system call notification** (2026-11-14, not built; JVM test written, not run): the foreground notification of `VoIPService.showNotification` (outgoing 1:1 call, active 1:1 call, group call, conference, live stream) is now `Notification.CallStyle.forOngoingCall(person, hangUp)`, same channel, same id, same content intent; on Android 12+ the system shows its call chip and status-bar call indicator, and the notification works with the system call registration experiment (ANDROID-TELECOM-1). The separate `Leave`/`End call` action is gone (CallStyle draws its own Hang up button; the group-call 'Leave' wording becomes the system's Hang up). The content text is the old label (Outgoing call, Voice chat, Live stream, Conference) and the person name is the title, so the name is no longer shown twice. Person name comes from the existing title (`NanogramCallNotification.personName` falls back to a placeholder because CallStyle rejects an empty name, as the incoming path already does); avatar is the existing round bitmap except in conferences. Incoming call and incoming group-call ring notifications unchanged. Test: `NanogramCallNotificationTest`. Needs the build to check: notification renders on Android 12, 13, 14+ and Hang up ends the call. Ref: developer.android.com/reference/android/app/Notification.CallStyle.
- **Own-code fallback cleanup for minSdk 31** (2026-11-14, not built): removed pre-API-31 branches in Nanogram-owned code: `NanogramUpdater` (`GET_SIGNING_CERTIFICATES` only, `getLongVersionCode`, no `canRequestPackageInstalls` guard, `setRequireUserAction` and `FLAG_MUTABLE` always), `NanogramDiagnostics`/`NanogramSystemInfo` (install source, WebView, SoC, thermal status and headroom, standby bucket, background restriction, exact alarms, `BLUETOOTH_CONNECT`, signing certificate; the `API n` hints stay only for 33+), `NanogramStrictMode` (unsafe-intent and content-URI checks), `NanogramFrameStats`, `NanogramExitInfo` (`isSupported` gone, history always read), `GramWalletStorageAuth` (framework BiometricPrompt only; AndroidX prompt, `onActivityStopped` and its `LaunchActivity` call removed). Upstream files and the widget painter keep their `SDK_INT` checks (merge conflicts, no cost; the painter's software-canvas path stays reachable).
- **Private invite links are copied as sensitive** (2026-11-14, not built; JVM test written, not run): `NanogramClipboard.copyLink` marks the clip with `ClipDescription.EXTRA_IS_SENSITIVE` on Android 13+ (the system clipboard preview and overlay readers show dots instead of the text; on Android 12 the extra is simply not set) when the link is a private invite (`/+` or `/joinchat/`); public links copy as before. Used by Copy link in `LinkActionView`, `ManageLinksActivity`, `GroupInviteActivity` and the Invite via link row of `InviteMembersBottomSheet` (both copies there). `NanogramClipboard.copySensitive` is there for any other secret. No code, password, 2FA or seed-phrase copy action exists in the app (the only clipboard writes are links, addresses and TonConnect text), so nothing else needed the flag. Test: `NanogramClipboardTest`. Ref: developer.android.com/privacy-and-security/risks/sensitive-clipboard.
- **Requires Android 12 or newer (minSdk 31)** (2026-11-14, owner decision; not built): `minSdk` 24 to 31 in `TMessagesProj`, `TMessagesProj_App` and `baselineprofile` (targetSdk 36, compileSdk 37 unchanged; the optional Huawei/Standalone/HockeyApp/Tests modules keep their own minSdk 23/26 and no longer build with `-Pnanogram.allModules=true`: manifest merging fails against the minSdk 31 library; they need `tools:overrideLibrary` and are not supported). Native API level 24 to 31: `prebuildApi=31` in `Tools/dev/toolchain.properties` (drives every prebuild script and the prebuild cache key, so the first build rebuilds all prebuilts), `-DANDROID_PLATFORM=android-31`, `ng` fallback and `common.sh` default 31. Packed relocations APS2 to `--pack-dyn-relocs=android+relr` (libtmessages and libtwidget, non-Debug; RELR for relative relocations, APS2 for the rest; the NDK driver already adds plain relr at API 31 for every configuration, so Debug builds get RELR without APS2). Removed `multiDexEnabled true` and `vectorDrawables.generatedDensities` (inert at API 21+). Removed the legacy `BLUETOOTH` permission (only needed to API 30; `BLUETOOTH_CONNECT` stays). `BuildVars.NO_SCOPED_STORAGE` is constant false so R8 drops the legacy-storage paths. The in-app updater already skips APKs whose update.json `minSdk` is above the device, so Android 7-11 devices are not offered this build. Build must verify: `llvm-readelf -d` shows `ANDROID_RELR*` and `ANDROID_RELA`/`ANDROID_RELASZ` tags, `llvm-readelf -S` shows `.relr.dyn` and the `.rela.dyn` size against the previous APS2 build, merged manifest minSdk 31, APK size, launch on an Android 12 device, link with no API 32+ symbol. Not done (owner decisions): `dataExtractionRules`, `gwpAsanMode`/`memtagMode`, removal of the `uses-sdk tools:overrideLibrary`, Nanogram-owned SDK_INT cleanups (another workflow edits those files).

- **Performance experiments review fixes** (2026-11-14, not built; JVM test written, not run): flipping an experiment's switch clears that experiment's numbers (`NanogramPerfStats.reset(String...)` from `NanogramPerfExperiments.setEnabled`), so the B zip no longer holds A samples for the no-restart experiments (Camera2, Telecom); UI, report, diagnostics README and guide now say "since the switch last changed". The `FrameMetrics` listener and its HandlerThread attach only after the tester opened Performance experiments once (pref `nanogramCollectFrameStats`, `LaunchActivity.attachNanogramFrameStats`), so other users pay nothing per frame. `gifFrameDecode` records only clips with a larger side of at most 320 px (`AnimatedFileNative.getVideoFrame`); codec is not visible from Java, so small VP9 stickers and emoji still count (guide says so). Guide: decision rule 2 treats `frameInterval` as an observation for adaptive refresh (B expected higher); screen is called "Debug Menu" with the section further down; full-screen photo viewer and other overlay windows are not covered by `frameTime` (the listener is on the LaunchActivity window only).
- **Fork pins moved to the repaired heads** (2026-11-14, not built; syntax-only compiles): twidget d7527b40 (merged Apple layer and litehtml compile for iOS and macOS) and webrtc c48d71d7 (jni_zero include fix; carried files checked); shared tooling 6e68c485 records both. Same pins on all three apps; the 'twidget shim/Cocoa' files can be deleted in a later change.
- **Performance experiments screen for testers** (Debug settings, open it by tapping the version line at the bottom of Settings twice): one section "Performance experiments" with the device line (`Build.MODEL`, `Build.SOC_MODEL` on API 31+, Android version), one switch per dark experiment with a plain description and how it applies (restart, next call, reopen camera), and the numbers measured since the app started. Switches (all default off, same stores as before so existing settings carry over): ANDROID-DISPLAY-1 (API 35+), ANDROID-TELECOM-1 (API 34+), ANDROID-CAMERA-1, ANDROID-IMG-1, SHARED-FFMPEG-ANDROID-GIF-1, ANDROID-DB-1 (cache_size/mmap_size and ANDROID-DB-2 statement cache; SHARED-SQLITE-2 is not listed because it was removed as having no effect on SQLite 3.39.3). The six old loose switches in the debug menu are replaced by this section. Numbers (`NanogramPerfStats`, in memory, durations only, no content or numbers): `frameTime` and `frameInterval` of the main window via `FrameMetrics` (passive listener, asks the system for nothing, so it cannot change the refresh-rate decision; frames over 16.7 / 33.4 ms counted), `gifFrameDecode` around `AnimatedFileNative.getVideoFrame` (non-preview frames), `imageUpload` around `prepareToDraw` (only when ANDROID-IMG-1 is on, so there is nothing to compare in A), `cameraFirstFrame` from `createCamera` to the first rendered preview frame, `telecomRegister` from `addCall` to its callback, `callSetup` from key exchange to established for 1:1 calls (both with the switch off and on). ANDROID-DB-1 has no number. The diagnostics zip has a new entry `performance-experiments.txt` (device, state of every switch, numbers) and the README lists it. Tester guide: `docs/testing/android-performance-experiments.md` (fixed script per experiment, A then B with restart, what to report, owner's decision rule, extra checks for calls and camera); release paragraph: `docs/testing/android-release-what-to-test.txt`. JVM tests `NanogramPerfStatsTest`, `NanogramPerfExperimentsTest` (written, not run: no JDK in this session; run with the combined build). Needs the build to check: debug menu section renders (multi-line info cells), `FrameMetrics` listener attaches in `LaunchActivity`, diagnostics zip contains the new entry.
- **Widget painter: at most 16 nested filters** (`WidgetSandboxPainter.MAX_NESTED_FILTERS`, `canNestFilter`): a FilterPush past 16 open filtered levels draws its content unfiltered; push/pop stay balanced (`State.filtered` counts levels that got a RenderNode or bitmap). widget-sandbox v0.6.5 `paint-filter-depth`: 2,000 nested RenderNodes overflowed hwui's RenderThread stack (SIGSEGV in the app). Test: `WidgetFilterDepthTest` (runs with `ng check`).
- **Push (FCM) config**: the owner's Firebase project `nanogram-3f206` (`org.klaipher.nanogram`) is in `~/.config/nanogram-android/google-services.json`. `ng` now copies it into `TMessagesProj_App/` for release builds only and removes it for debug, check and profile builds, because the file has no client for `org.klaipher.nanogram.beta` and the Google services plugin would fail those builds. Push delivery still depends on Telegram accepting our FCM credentials at my.telegram.org.
- widget-sandbox submodule 80818b2c -> 7dfed64b (not built or run by its author; widgets nested deeper than 1024 elements are refused instead of crashing the renderer): widget-sandbox 7dfed64b (fork `nanogram`, merges Telegram v0.6.5: the v0.6.4 QuickJS security release, the v0.6.5 1024 nesting-depth cap that stops a widget with elements nested deeper than 1024 before any renderer, loop-based deep-DOM walks, new validator, sandbox and renderer bundles). QuickJS does not move (Telegram's pin b526a817 is inside our 7613b6b7). `shared/` = nanogram-deps 3ada4356. Push order: klaipher/quickjs `nanogram` 7613b6b7 first (it is not on GitHub yet; without it a recursive submodule update fails, `ng setup`/`--depth 1` included), then klaipher/widget-sandbox `nanogram` 7dfed64b, then nanogram-deps `main` 3ada4356, then the app repositories. The five `assets/WidgetSandbox/WidgetJS` bundles are copied from the fork's `packages/desktop/WidgetJS` and `manifest.txt` is regenerated (the earlier note that no regeneration is needed holds no longer: v0.6.5 changes the bundles). `patches/README.md` rows updated. Build must check: the engine boots (no `bundle-mismatch`, stamp 0.6.5/1/1/1), the widget corpus and attack set (new `deep-nesting`, `paint-*` files) on the emulator.

- tgcalls pin 73cc1f8d -> 7afc0b25 (fork `nanogram-shared`): ports upstream defea4a, so a group-call incoming video description with an empty ssrc group no longer reads `ssrcs[0]` of an empty vector (possible crash). `shared/` moves to nanogram-deps a17304db. Same commit as iOS and Mac.
- Cleanup: removed the unused ndk-build `jni/Application.mk` (Gradle builds through CMake only) and the tracked, generated `jni/prebuild/build_env.txt` (now git-ignored; `ng prebuild` deletes it after the run instead of `git checkout`); dropped the stale `.gitignore` entry `jni/ffmpeg/build_android`.
- Removed the committed upstream prebuilt fallback `jni/prebuild/lib/**` (64 `.a`, 4 ABIs) and `jni/prebuild/include/**` (FFmpeg `avconfig.h`/`ffversion.h`, wallet-engine bindings; 78 files, 203.7 MiB of blobs). `Tools/dev/ng prebuild` / `build` is the only supported path: `jni/CMakeLists.txt` stops with "run Tools/dev/ng prebuild / build" when `nanogramPrebuildDir` is missing or has no `COMPLETE` marker, the stale-fallback FFmpeg/wallet checks are gone, and `ng build --upstream-prebuilts` is removed. The hand-run script output directories are git-ignored.

### Release optimization settings (AND-OPT-2, AND-OPT-3)
- AND-OPT-2: gram-wallet `[profile.release]` now `opt-level = 3`, `lto = "fat"` (was `"z"`, no LTO); codegen-units=1,
  panic=abort, debug=false, incremental=false unchanged. Rust objects are native, so the app's ThinLTO never covered them.
- AND-OPT-3: `-Wl,--pack-dyn-relocs=android` (APS2) for libtmessages and libtwidget, non-Debug builds only (generator expression, like the LTO flags); size only, API 23+ loaders, not relr.
- Prebuild key now includes `TMessagesProj/jni/gram-wallet` (Cargo.toml profile, Cargo.lock, src, patch). Before, edits
  there never rebuilt the wallet engine, so this change would have linked the old opt-level z archive. The next build
  rebuilds the prebuilts once. The committed fallback `jni/prebuild/lib/*/libwallet_engine.a` (only used by builds outside
  ng) is still opt-level z.
- AND-OPT-1 (generated baseline and startup profile) NOT done here: needs `Tools/dev/ng profile` on the emulator, a
  build/run that this change set forbids. Run it and commit `src/main/generated/baselineProfiles/`.

### Tester round (Android 13.2.2 build 202611141530)
- TESTER-2 (no easy way to choose the microphone): Settings > Chat Settings > 'Microphone for voice messages and round videos' now lists Automatic plus the inputs connected right now (phone microphone, wired, USB, Bluetooth headset, LE Audio headset). `SharedConfig.recordInputDevice` (0 = automatic, else an `AudioDeviceInfo.TYPE_*`) replaces the `record_via_sco` boolean; a stored `true` migrates to Bluetooth headset. New `AudioInputPreference`: `applyTo(AudioRecord)` calls `setPreferredDevice` right after each `new AudioRecord` (voice messages x2 in `MediaController`, legacy and experimental round recorders, `CameraView`, `AudioCapture`); Bluetooth choices use `setCommunicationDevice` on API 31+ (LE Audio works) and `startBluetoothSco` below, wait up to 300 ms off the main thread for the route before recording, and stop through one idempotent `setBluetoothRouting(false)` (both old duplicated `setBluetoothScoOn` bodies now call it). No routing while a call is active, when the chosen device is gone (falls back to automatic) or when BLUETOOTH_CONNECT is missing; Automatic changes nothing (default source). Not done: output (playback) picker and a button on the recording screen. The default V2 round recorder (`RoundVideoCodecRecorder`) now also routes Bluetooth through `setBluetoothRouting` (prepare/release); the routing wait runs outside the lock; the settings row shows a saved but disconnected device as '<name> (not connected)'. JVM test: `AudioInputPreferenceTest`.
- TESTER-3 (round video sound runs ahead of the picture), recording side, legacy recorder `InstantCameraView`: (1) camera frame timestamps are converted to the audio clock (CLOCK_MONOTONIC) when they use CLOCK_BOOTTIME, so the old '> 10 s means desync' shortcut, which started audio at the first buffer, never fires; (2) the first audio chunk is searched from the oldest held buffer, buffers captured before the first encoded video frame are dropped (they used to be written untrimmed, after the 200 ms skipped-video window), with a 500 ms safety net; (3) audio buffer stamps use `AudioRecord.getTimestamp` only when it returns SUCCESS and are corrected by the frame position, then follow the sample count and re-anchor only on a jump above 30 ms (`RoundAudioTimeline.AudioClock`); (4) after pause/resume the audio start and the stop test use the raw (unshifted) video clock, the clock offset is re-read when the camera is switched; audio PTS 0 is the first video frame time and the first encoded video frame has PTS 0 instead of one frame interval; (5) audio stops at the last video frame (the stop test compared microseconds with nanoseconds). Kill switch: pref `round_av_sync_off` in `nanogram_experimental`. Playback uses stock ExoPlayer and needs no change. JVM test: `RoundAudioTimelineTest`. Not done: AAC priming (20-40 ms constant) and sample-exact trimming of the first buffer (within 21 ms now).
- TESTER-1 (round video far worse than the camera app): the legacy round recorder (`InstantCameraView`, only used when V2 is disabled by the server flag `android_round_video_recorder_v2_disabled` or the local choice; the default recorder in 13.2.2 is V2 = `InstantCameraView2`, already 480 px / 1.2 Mbps, so this fix may not reach a tester on V2 - ask for the recorder in use and an ffprobe of a circle) encoded 384x384 at about 1 Mbps from a 640x480 Camera2 stream. New `RoundVideoEncodingPolicy`: on AVERAGE/HIGH performance class the output is max(server `round_video_encoding` size, 480) up to 640 (TDLib video-note limit; even, square; LOW keeps the server value), bitrate = max(server value, 0.2 bit/px at 30 fps) capped at 2 Mbps (480 px: 1.38 Mbps, a 60 s circle about 10 MB), the Camera2 stream is requested at about 2x the output (up to 960; sizes with more than 3x the requested area fall back to the old request, `Camera2Session.create(.., fallbackSize)`), the encoder is asked for H.264 High with no B-frames (API 29+) (lowest level >= 3.1 the codec lists) and VBR when `CodecCapabilities` supports them, and `configure()` falls back to the plain format on any failure. A trimmed circle is re-encoded at the recorded size, bitrate and 30 fps instead of 360 px / 1 Mbps / 25 fps. Kill switch: `nanogram_experimental` pref `round_quality_off` (`NanogramSystemFlags.ROUND_QUALITY_OFF`). Still square H.264 up to 720 px (official clients play it). JVM test: `RoundVideoEncodingPolicyTest`.
- TESTER-5 (new photo missing in the attach picker for 1-2 s): `MediaController.setGalleryPickerVisible` (called from `ChatAttachAlert.show/dismiss`) reloads the album at once when the picker opens and a MediaStore change was seen since the last load (no time-based rescan); while the picker is visible and the app is in the foreground both MediaStore observers debounce 200 ms instead of 2000 ms (paused app: still only a dirty flag, BATTERY-5 unchanged; closed picker: 2000 ms); overlapping scans are dropped when a newer one has started (generation counter per guid) and the picker-visible flag is tracked per attach sheet; `checkGallery()` compares the image count with the cached image album and the video count with the cached video album (it compared images plus videos with images only, so it reloaded on every resume on devices with videos) and runs without the 2 s wait. Policy in `NanogramGalleryReload`, JVM test `NanogramGalleryReloadTest`. Pending (IS_PENDING) rows stay hidden; the camera's final save notification is picked up within about 200 ms.
- TESTER-4 (PiP round video could be dragged but not closed): `PipRoundVideoView` close is idempotent (closing/closed state, `PipRoundCloseState`): an animated close without a texture parent removes the window at once, a cancelled hide animation (`showTemporary`) still finishes the removal, `show()` closes an older instance and reports an addView failure; new small close button (top-right corner) next to the edge swipe. `MediaController` gets `showPip()`/`closePip()` (one place for the 5 create blocks and the 4 close blocks; the controller field is cleared by an on-closed listener) and `cleanupPlayer(.., stopService=true)` now closes the PiP outside the notify branch (history cleared while the circle plays) and before the restore-music early return. JVM test: `PipRoundCloseStateTest`.
### Build-system modernization (prebuild caching, Rust pin, ThinLTO cache)
- ccache now also fronts FFmpeg, libvpx (make-time `CC=`/`CXX=` override, so configure output, config.h and vpx_config
  stay identical; the prebuild runs without CCACHE_BASEDIR so object bytes match a no-ccache build too) and dav1d (meson cross-file `c = ['ccache', clang]`); openh264 unchanged.
- Rust: `rust=1.99.1` in toolchain.properties drives tlottie (was floating `stable`) and wallet-engine (was 1.96.1) via
  RUSTUP_TOOLCHAIN; (rust-toolchain.toml left as upstream; RUSTUP_TOOLCHAIN overrides it); wallet cargo target dir persists in
  `<cache>/prebuild-work/<worktree hash>`; dev-profile debuginfo off for bindgen; `ng setup` installs the toolchain and Android targets.
- `ng prebuild` installs the pinned Rust and Android targets before the C phase; an empty `NANOGRAM_CCACHE` disables ccache.
- Prebuild cache key now includes cmake/ninja/meson/(nasm)/rustc/cargo versions, recorded in COMPLETE.
- Prebuild scripts default NDK/API to toolchain.properties instead of r27/API 21 (ng still passes both).
- Release ThinLTO cache moved to `<cache>/thinlto` (`NANOGRAM_THINLTO_CACHE_DIR`), shared across .cxx trees.
- Every prebuild-script change moves the prebuild key: one full prebuild, then cache hits.


### Android media, database and search (modernization review, branch nanogram/mod-media)
- SHARED-SQLITE-2 (same flag as ANDROID-DB-1, default OFF): reviewed and found to have NO effect on the bundled SQLite
  3.39.3, so removed: `PRAGMA optimize=0x10002` on open (bit 0x10000 exists only from 3.46; 3.39.3 analyzes only tables
  used by queries on that connection, none at open), the `file_paths.db` light profile (`cache_size -2048` is about the
  compiled default of -2000), and `PRAGMA optimize` before close (all callers delete the file or retry a malformed DB,
  and a bare optimize runs an unbounded ANALYZE since nothing creates sqlite_stat1). Revisit after the SQLCipher/SQLite
  3.46+ swap: run optimize at a real idle point on storageQueue with `PRAGMA analysis_limit=400` first; note that query
  plans change once sqlite_stat1 exists. `cache_size`/`mmap_size` stay the ANDROID-DB-1 settings. Deferred: opening with
  `SQLITE_OPEN_NOMUTEX` (getDatabase() has ~25 callers; needs a thread audit; `jni/sqlite` is owned by the shared-codebase
  migration). JVM test: `NanogramDbTuningTest`.
- SHARED-FFMPEG-ANDROID-GIF-1 (flag, default OFF): H.264 clips up to 320 px (small GIFs and old 240 px round videos; current 384 px round videos are NOT covered) decode with the loop
  filter skipped (`skip_loop_filter = AVDISCARD_ALL`, same policy as iOS); larger clips are untouched. The policy goes by clip size, not tile size, so it also applies to full-screen GIFs, previews and seek decoders. The 320 threshold lives only in Java (`NanogramGifDecodeFlags.nativeMaxSide`) and is passed to native (`nSetSmallTileSkipLoopFilter(int)`), so the JVM test covers the real value; the native H.264 codec check is not JVM-testable and needs a device check that the toggle reaches the decoder. The dead
  `refcounted_frames` option is dropped and `thread_count` is explicitly 1 (many tiles decode at once). Switch: Debug menu >
  "Lighter decoding for GIFs up to 320 px". MediaCodec route deferred. JVM test: `NanogramGifDecodeFlagsTest`.
- ANDROID-SEARCH-1: local dialog search (`MessagesStorage.localSearch`) tracks already-collected users, chats and secret
  chats in hash sets instead of `ArrayList.contains` (up to 600x600/2 boxed compares), and transliterates every user and
  chat name through a 4096-entry LRU (`NanogramTranslitCache`; transliteration is a pure function of the string, so no
  invalidation). The cache is cleared on storage cleanup (logout/account removal). Result order is unchanged (list order still drives it). Deferred: narrowing from the previous
  query and fixed-size IN-list chunking (pairs with ANDROID-DB-2). JVM test: `NanogramTranslitCacheTest`.
- ANDROID-DB-2 (same flag as ANDROID-DB-1, default OFF): per-connection prepared-statement LRU (64, `NanogramStatementCache`)
  behind a new `SQLiteDatabase.queryCached()`. A cached statement is reset (not finalized) on `dispose()`, a statement
  still in use is never handed out twice (nested or concurrent callers get a fresh uncached one), cursor `dispose()`
  is idempotent, and `close()` finalizes the cache before `sqlite3_close`. First users: `messages_v2 WHERE uid = ? AND
  mid = ?` and `dialogs WHERE did = ?` folder lookups. IN-list chunking and the debug prepare counter are deferred. Slow-query log lines time each use of a cached
  statement, not the time since its creation.
  JVM test: `NanogramStatementCacheTest`.
- ANDROID-DB-1 (flag, default OFF): optional cache4.db tuning after the existing PRAGMAs, also on the recovery re-open:
  `cache_size = -8192` (average/high class), `mmap_size = 64 MB` (high class, 64-bit only), explicit
  `wal_autocheckpoint = 1000`. Switch: Debug menu > "Database tuning: cache, mmap, statements (restart)" (`NanogramDbTuning`, JVM
  test `NanogramDbTuningTest`). Deferred: SQLite 3.39.3 -> current amalgamation and the compile options
  (`SQLITE_DEFAULT_MEMSTATUS=0`, `SQLITE_OMIT_*`, ...) live in `jni/CMakeLists.txt`/`jni/sqlite`, owned by the build
  stream; `SQLITE_DQS=0` needs a SQL audit first.
- ANDROID-IMG-2: the in-memory image cache scales with the device instead of a fixed 30 MB cap: performance class HIGH
  with memoryClass >= 256 and >= 6 GB RAM gets 48 MB, other AVERAGE/HIGH devices with memoryClass >= 192 and >= 4 GB get
  32 MB (both capped at memoryClass/5); low class, `isLowRamDevice()`, small RAM and memoryClass < 192 keep upstream's
  size. Thresholds compare against the RAM Android reports (3.5 GiB and 5.5 GiB), since a "4 GB" phone reports about
  3.7 GiB and a "6 GB" phone about 5.6 GiB. Deliberately below the review's 64/40 MB until the low-memory kill rate is measured (`NanogramImageCacheSize`,
  JVM test `NanogramImageCacheSizeTest`). onTrimMemory handling unchanged.
- ANDROID-IMG-1 (flag, default OFF): decoded chat/thumb bitmaps get `prepareToDraw()` on the decode thread so the first
  draw does not upload the texture on RenderThread. Only for bitmaps up to 4 MB, with a waiting receiver (no
  prefetches), never hardware bitmaps. Switch: Debug menu > "Upload decoded images to the GPU early"
  (`mainconfig.nanogramGpuPreupload`, `NanogramImageFlags`). Every ImageLoader display path (stripped, SVG, file, cache decode) ends in `CacheOutTask.run`, which is
  the one hand-off covered; `ThumbGenerateTask` bitmaps (file thumbnails, ~812) are not preuploaded because they are
  compressed to disk and shown once, and the Lottie/animated frame paths (~1110) use their own bitmaps (status: not
  needed). The ImageDecoder/hardware-bitmap and decode-pool options are
  deferred (blur/getPixels paths, shared `header` buffers). JVM test: `NanogramImageFlagsTest`.
- ANDROID-VIDEO-2: the seek-bar preview decodes into one reused bitmap per scrub session (`NanogramScratchBitmap`,
  `AnimatedFileDrawable.getFrameAtTime(ms, precise, scratch)`) instead of allocating a full-resolution ARGB_8888 bitmap
  per step; released when the preview hides and again on close. Retriever path rejected (cannot read partial streams). JVM test:
  `NanogramScratchBitmapTest`.
- ANDROID-IO-1: "Save to gallery/Downloads" copies in 4 MB `FileChannel.transferTo` chunks (`NanogramFileCopy`) instead
  of 4 KB `transferFrom` calls (about 256k map/unmap round trips per GB); cancel and the 500 ms progress throttle kept.
  JVM test: `NanogramFileCopyTest`.

### ANDROID-MEDIA-1: system Photo Picker for the "open in" entries (experimental, off)
- Flag `photo_picker` (default off), API 33+ (`ACTION_PICK_IMAGES` is always present there): the attach "open in" entry (`ChatAttachAlertPhotoLayout`) and `ChatActivity.startPhotoSelectActivity` start `ACTION_PICK_IMAGES` (image only for avatars and single-image pickers) instead of the `ACTION_PICK` chooser; the old intent stays as fallback. The result handler detects picker video URIs by MIME type (`NanogramPhotoPicker.isVideo`) because they have no "video" in the URI. Check on a device that `AndroidUtilities.getPath` copes with picker URIs before turning the flag on.
- Not done: `READ_MEDIA_VISUAL_USER_SELECTED` and the partial-grant UI ("Select more" / "Allow all"). Android 14 compatibility mode already offers partial selection, and declaring the permission ends it, so the UI needs a device pass first.
- Tests: `NanogramPhotoPickerTest` (JVM).
### ANDROID-PREFS-1: apply() instead of commit() on UI-thread callbacks
- 34 synchronous `SharedPreferences.commit()` calls became `apply()`: every single-statement `edit()...commit()` in `ChatActivity` (23 hint/pinned/dialog-bar/translate-count/join-request keys) and `DialogsActivity` (archive hints, askAboutContacts, story hint, lock-screen asks), plus `MessagesController` removeSuggestion (5634), hidePeerSettingsBar (7976, 7996) and the notification-settings update path in `processUpdateArray` (20883). None reads the result, and none of these files is read by another process (the `:widgets` engine and `NotificationsDisabledReceiver` use other keys/files). Memory is updated at once; the write flushes in the background (QueuedWork at onPause/onStop).
- Not done (about 220 sites left): other `commit()` calls in `MessagesController`, `NotificationsSettingsActivity`, `NotificationsController`, `Theme` and shared helpers. Each needs a check for cross-process readers or ordering with a following read; follow-up. `StrictMode` (ANDROID-DESIGN-4) will list the remaining main-thread writes.
### ANDROID-NOTIF-1: progress-centric notifications for story upload and video conversion (experimental, off)
- Flag `progress_notifications` (default off), API 36 only: `NanogramProgressNotification.promote` rebuilds the existing compat notification with `Notification.ProgressStyle` (one 0-100 segment, progress, indeterminate at 0), `setRequestPromotedOngoing(true)` only on API 36.1+ (`SDK_INT_FULL`; Android 16.0 gets the progress style without promotion) and a short critical text ("42%"), and uses the app's `R.drawable.notification` instead of `stat_sys_upload`. Applied in `StoryUploadingService` (id 33) and `VideoEncodingService` (id 4); with the flag off or below API 36 the notifications are what they were. Manifest: `POST_PROMOTED_NOTIFICATIONS` is added for every build (normal permission, unknown and ignored below API 36.1), so the merged manifest is not unchanged even with the flag off.
- Tests: `NanogramProgressNotificationTest` (percent helpers, JVM). Check on an Android 16 device: upload a story, see the status-bar chip and lock-screen progress.
### ANDROID-MANIFEST-1: drop dead permissions and legacy storage flags (cleartext kept)
- `READ_EXTERNAL_STORAGE` now `maxSdkVersion=32` (Android 13+ uses READ_MEDIA_*). Removed `MANAGE_ACCOUNTS`, `READ_PROFILE`, `AUTHENTICATE_ACCOUNTS` (no-ops at minSdk 24), the app's own `USE_FINGERPRINT` line (the merged APK still has it: androidx.biometric 1.1.0 declares it for API < 28, so the aapt check shows no change there) and `preserveLegacyExternalStorage`. `requestLegacyExternalStorage` stays: Android 10 (API 29) honours it whatever the target SDK, and `BuildVars.NO_SCOPED_STORAGE` (SDK <= 29) code paths depend on legacy storage there. `GET_ACCOUNTS` stays for the sync adapter.
- Owner decision: global `usesCleartextTraffic` stays as upstream (in-app http links); no network_security_config. `INSTALL_SHORTCUT` stays (not in the verified change list).
- Check: `aapt dump permissions` before/after on the release APK; smoke test contact sync, biometric unlock and gallery on API 28 and 35.
### ANDROID-LOCALE-1: system App languages entry (Android 13+)
- `res/xml/locales_config.xml` (the bundled UI languages: en, ar, de, es, it, ko, nl, pt-BR, ru, uk) and `android:localeConfig`, so Settings > System > Languages > App languages lists Nanogram. When the system locale changes on API 33+ and the user has not picked an in-app language, `LocaleController.onDeviceConfigurationChange` maps it to a language pack (`NanogramLocaleMap`: language_script_region, language_script, language_region, language, then the old locale string) and applies it without saving an override. The same lookup is used at startup (it used to try the bare language first) and the mapping on configuration change runs only when the system locale tag actually changed (not on rotation, theme or font changes), so a cold start and a later rotation pick the same pack; server language packs and the in-app choice are untouched. Downloaded packs are not listed in the system screen.
- Tests: `NanogramLocaleMapTest` (JVM).
### ANDROID-PROFILING-1: ProfilingManager system traces in diagnostics
- Nanogram diagnostics (API 35+): "Record a system trace" calls `ProfilingManager.requestProfiling(PROFILING_TYPE_SYSTEM_TRACE)`; the result is copied to `cache/ng_profiles` (6 files, 64 MB, newest kept). On API 36 a switch "Record traces on ANR" (off by default, persisted; "ANR and cold start" where the platform has `TRIGGER_TYPE_COLD_START`, which is API 37 only) registers the triggers that exist, each built on its own so a missing constant skips only that one, and stores their results the same way; results tagged `manual` are skipped by the global consumer (the manual request stores its own). The API 36 calls go through reflection so a signature change fails soft. Traces go into the diagnostics zip as `profiles/` (whole files, never truncated) only when shared by the user; Clear logs deletes them. Nothing is uploaded automatically.
- Tests: `NanogramProfilingTest` (retention rule, JVM).
### ANDROID-DESIGN-4: StrictMode thread and VM policies in debug builds
- `NanogramStrictMode.install()` runs first in `ApplicationLoader.onCreate` (after the widget-engine-process return) when `BuildVars.DEBUG_VERSION` or the `strictmode` experimental flag is on: ThreadPolicy `detectAll` + log; VmPolicy leaked closables, registrations, SQLite objects, activity leaks, file URI exposure, and (API 31+) unsafe intent launch and content URI without permission. Release builds are unchanged and do not read the flag file at startup: the `strictmode` flag only counts in debuggable builds (`FLAG_DEBUGGABLE`). No `penaltyListener`: it would run FileLog (disk) from inside a violation. Expect upstream log noise; triage into docs/nanogram/performance.md.
- No JVM test: the class only wraps framework calls.
### ANDROID-DESIGN-1: no executor per link-parse call
- `AndroidUtilities.doSafe` runs on one shared bounded daemon pool (`NanogramSafeRunner`: 0 core, 4 max threads, `SynchronousQueue`, idle timeout; when all four are stuck in uninterruptible Linkify a call gets a one-off daemon thread instead of queueing behind them) instead of a new single-thread executor per call. `addLinksSafe` parses text up to 1000 chars inline on the caller's thread (on the same working copy, so the original keeps its spans if nothing is found); longer text keeps the 200 ms timeout guard. Result semantics unchanged. Not done: the interruptible CharSequence wrapper (Linkify works on a Spannable, so a wrapper changes span handling).
- Risk: text of 1000 chars or less now runs Linkify on the UI thread with no timeout (as the spec asked). Upstream added `doSafe` for crafted payloads that backtrack badly; a short crafted text is bounded by its length but not by time.
- Tests: `NanogramSafeRunnerTest` (JVM, includes stuck workers not blocking new calls).
### ANDROID-NET-1: network state from the default NetworkCallback (experimental, off)
- Flag `net_callback` (`NanogramSystemFlags`, default off): the default `NetworkCallback` feeds `NanogramNetworkState` (internet capability, metered, roaming, transport), `isNetworkOnline*` answers from that cache after the first callback (legacy NetworkInfo path before it), and the CONNECTIVITY_ACTION receiver is not registered. Account checks (`checkConnection`, `FileLoader.onNetworkChanged`) run only when online/transport/metered/roaming changes, and a stale `onLost` of a replaced network is ignored. VALIDATED is deliberately not required (captive portals, VPN), as before.
- Not changed: `isConnectionSlow` and the Wi-Fi/roaming helpers still read `currentNetworkInfo` (refreshed once per network change instead of by every broadcast); they need the telephony subtype.
- Review fixes: the callback field is set only after `registerDefaultNetworkCallback` succeeds (a throw leaves the broadcast receiver in place); both paths call one `checkConnectionForAccounts()` helper, so a per-slot rule added to it later covers both. Not done: a cellular subtype change (2G to LTE) with the flag on does not call `FileLoader.onNetworkChanged(isSlow)` (capabilities do not carry the subtype; polling it from `onCapabilitiesChanged` would run on every bandwidth update). Flag is off by default; revisit with `TelephonyCallback` display-info events.
- Tests: `NanogramNetworkStateTest` (JVM).
### ANDROID-POWER-1: Lite mode follows system Battery Saver and thermal status
- LiteMode's power saver now also applies while the system Battery Saver is on or the thermal status is SEVERE or worse (`NanogramPowerPolicy`, fed by a POWER_SAVE_MODE_CHANGED receiver and `PowerManager.addThermalStatusListener`, API 29+). Previously only the battery percent threshold applied. On by default (owner decision); flips go through the existing `onPowerSaverApplied` path. A switch under the Power Saver slider, "Follow system Battery Saver and heat" (pref `lite_mode_follow_system`, default on), opts out and takes precedence over the system signals even when the slider is off. Hot path: `LiteMode.getValue` skips the battery query and the flag lookup when the slider is off (the charging flag is cached at preference load).
- Experimental flag `power_skip_charging` (`NanogramSystemFlags`, default off): ignore the percent trigger while charging.
- Tests: `NanogramPowerPolicyTest` (JVM).

### ANDROID-DESIGN-2, -6, -7: deferred, no code in this stream
- DESIGN-2 (CountDownLatch waits on the UI thread in ChatActivity/ProfileActivity and others): the async rewrite
  changes onFragmentCreate semantics and touches heavily merged upstream files; needs a design pass of its own.
- DESIGN-6 (SafetyNet removal, play-services-vision to ML Kit): needs owner sign-off (server-visible login reasons)
  and TMessagesProj/build.gradle (build stream); the ML Kit part belongs to the ML work.
- DESIGN-7 (JVM unit tests): needs `testImplementation` in TMessagesProj/build.gradle (build stream) and Android-free
  seams (clock injection in NanogramLog, parsers out of NanogramUpdater/ProxySettings); `ng check` runs
  `:TMessagesProj:testDebugUnitTest`, which tests nothing today.

### Narrower R8 keep for tgnet, prepared and off by default (ANDROID-R8-1)
- `TMessagesProj/proguard-rules-tgnet-narrow.pro`: `-keepnames` plus `-keepclassmembernames { <fields>; }` for
  org.telegram.tgnet.**, and a full keep for tgnet.tl.TL_wallet** (WalletEngineBridge.cpp resolves its fields by name).
  The blanket `-keep class org.telegram.tgnet.** { *; }` in proguard-rules.pro stays until a release build with the
  narrow file passes the smoke test; enabling needs a proguardFiles entry in TMessagesProj_App/build.gradle (owned by the
  build stream). TL classes are built through TLClassStore factories, so only Gson in FileLog (verbose dumps) and the
  wallet JNI need names. Tools/r8_keep_check.py and proguard-checklist.md, which the rules file cites, are not in the tree.

### Empty catches in Nanogram-owned code now log (ANDROID-DESIGN-8)
- Localization.addResLocalization logs a failed asset load, ProxySettings logs an unparsable `port` in a proxy link,
  RoundVideoCodecRecorder logs a skipped `MediaCodec.stop()` (debug level, expected on a codec that never started).
  WebProxyTransport's four close/post catches now log too. Deferred (ANDROID-DESIGN-8 remainder): NanogramCrashHandler
  (logging inside the crash path can recurse), NanogramDiagnostics, twidget/* (WidgetSandboxSession, WidgetRemoteEngine,
  WidgetEngineBackend), round-video recorders (RoundVideo*), EnumSetting: files owned by other streams or hot
  close/cleanup paths, no behaviour gain.
  The `UnsupportedEncodingException` catch for UTF-8 is left as is (cannot happen). Upstream files (about 510 empty
  catches) untouched to keep merges small.
### Explicit main Looper for Handlers (ANDROID-DESIGN-10)
- CastSync's volume ContentObserver, the two PixelCopy callbacks in BottomSheetTabsOverlay and LocationSharingService
  use `new Handler(Looper.getMainLooper())` instead of the deprecated implicit-looper constructor (same thread as
  before). CastSync keeps the broad Settings.System observer: the music volume key differs per output device
  (speaker, headset, A2DP), so narrowing it to one key would miss changes. unregisterContentObserver was already in the
  stop path. WebRTC camera sessions untouched (shared upstream fork).
### DNS lookups on the DNS executor (ANDROID-DESIGN-5, ConnectionsManager part)
- The three DNS-config launches (lines moved from AsyncTask's pool) are wrapped in try/catch: on a rejected task the
  error is logged and `currentTask` stays null so the next request retries. Three call sites changed (not four).
- The Google and Mozilla DNS-config tasks in ConnectionsManager run on the existing `DNS_THREAD_POOL_EXECUTOR` (named
  threads) instead of the deprecated `AsyncTask.THREAD_POOL_EXECUTOR`. The task classes themselves still extend
  AsyncTask. Not done: ImageLoader, WebPlayerView, ui/web and JobIntentService tasks (upstream merge conflicts, no
  measured gain; since Android 10 the shared pool no longer rejects work).
### Startup: unused account slots not constructed at start, behind a flag (ANDROID-STARTUP-1)
- `StartupSettings.lazyAccountSlots` (key `startup_lazy_account_slots`, default OFF). When on, postInitApplication
  skips slots 1..3 that have no logged-in user: no MessagesController/MessagesStorage (storage thread and empty
  cache4.db), no ContactsController or DownloadController, and the network-state receiver (sticky, fires at
  registration and on every network change) skips those slots too, so their ConnectionsManager (native network thread,
  auth-key handshake, 19 s ping) and FileLoader are not built from there. Slot 0 and activated slots start as before; Add Account still builds its slot on first
  getInstance. Not done: deferring native_init inside the ConnectionsManager constructor and auditing the ~110
  `a < MAX_ACCOUNT_COUNT` loops (any loop that calls getInstance(a) still builds the slot, e.g. NanogramSystemInfo
  diagnostics). Server-visible change
  (no handshake for empty slots), hence the flag.
### Startup: Play Billing connection skipped when purchases are unavailable, behind a flag (ANDROID-STARTUP-3)
- `StartupSettings.skipPlayBillingAtStartup` (SharedPreferences `mainconfig`, key `startup_skip_play_billing`, default
  OFF). When on and `BuildVars.IS_BILLING_UNAVAILABLE`, postInitApplication no longer calls
  `BillingController.startConnection()` (currency JSON parse plus Play Store service bind on every process start,
  push wakes included). When skipped, BillingController is put in invoice mode (`deferConnection()`), so Stars
  top-up does not wait for store prices; `whenSetuped()` starts the connection lazily (and leaves invoice mode) for
  the LoginActivity SMS-fee flow. Default off; confirm Stars top-up and the SMS-fee login with the flag on.
### Startup: per-account constants computed once (ANDROID-STARTUP-2)
- ConnectionsManager keeps the app version string, install source, package id and the measured device performance
  class in static fields instead of recomputing them for each of the 4 account slots (the sysfs scan of
  cpuinfo_max_freq and the two PackageManager calls ran 4x per start and on every push wake). The measured class is
  cached separately from SharedConfig.getDevicePerformanceClass(), which applies the user override.
- AndroidUtilities.getCertificateSHA256Fingerprint() caches its result and reads signers through
  GET_SIGNING_CERTIFICATES on API 28+ (GET_SIGNATURES below), mirroring the legacy field: single-signer APKs use the
  oldest certificate of the signing history, which is what `PackageInfo.signatures` returned, so the value sent to the
  server is unchanged even with a v3 key-rotation lineage.

### ANDROID-TELECOM-1: system call integration (experiment, off by default) [a53d7a0, review fixes 47b014e..f8a6536]
- Debug settings > "Nanogram: system call integration (Telecom)" (`NanogramExperiments.selfManagedTelecom`, default OFF).
  On API 34+, for 1:1 calls only, `NanogramTelecomCall` registers a transactional self-managed Telecom call with the
  platform `TelecomManager.addCall` (no new dependency: core-telecom is a Kotlin/coroutines API, the platform call is
  what it wraps on 34+). `VoIPService.dispatchStateChanged` drives it: ringing/requesting -> addCall, key exchange on an
  incoming call -> answer, established -> setActive, ended/failed/busy -> disconnect with the matching cause. System
  answer/disconnect (Bluetooth, car, watch) call acceptIncomingCall()/hangUp(). Hold is refused.
- tgcalls keeps audio routing and the existing call notification; endpoint callbacks are ignored on purpose (one owner of
  state). The old ConnectionService path stays off (`USE_CONNECTION_SERVICE`), and the experiment does nothing if it is
  ever turned on. Group calls and API < 34 are unchanged.
- Review fixes: outgoing calls now register at STATE_REQUESTING (1:1 is decided by "no group call and a user", video from
  `videoCall`); disconnect causes are limited to LOCAL/REMOTE/MISSED/REJECTED (failed -> LOCAL, busy -> REMOTE; the
  platform throws on ERROR/BUSY); `onDestroy` ends the system call; answer/setActive are sent once. The call address is
  now an opaque `sip:nanogram-call`, so no Telegram user id reaches car/watch call logs.
- Counter `telecomCalls` in the `nanogram_experiments` preferences for the beta.
- Needs the device matrix before any default-on: Bluetooth headset, car head unit, watch, DnD with call exceptions, call
  while another app plays media; count audio-route glitches and missed rings. Tests: `NanogramTelecomCallTest`.

### ANDROID-CAMERA-1: Camera2 capture (experiment, off by default) [bc6e237, 8dedc68]
- Debug settings > "Nanogram: Camera2 for stories and chat camera" (`NanogramExperiments.camera2Capture`, default OFF)
  turns on the existing Camera2Session in `CameraView` (story recorder, chat camera, round video), which upstream had
  hard-disabled (`false && ...`). The QR/barcode scanners keep Camera1 (they read NV21 preview frames). If
  `Camera2Session.create` returns null the view falls back to Camera1 instead of a black preview.
- Video recording on Camera2 turns on video stabilization when the camera advertises it (recording request only: on EIS
  devices the field of view can crop when recording starts; compare preview vs recorded framing in the measure plan).
  The old "Use Camera 2 API" debug entry is relabelled "(round video only)" and the new one "(CameraView)".
- Counters `camera2Opened` / `camera2Unavailable` in the `nanogram_experiments` preferences for the beta.
- Not done: 10-bit HLG output, flipping the default (needs the device matrix); Camera2 for InstantCameraView stays on
  the old "Use Camera 2 API" switch.
- Measure: 1 minute 1080p30 story on a Pixel and a Samsung, flag off vs on: preview latency, dropped frames
  (`dumpsys media.camera`), battery, image quality. Tests: `NanogramCameraSupportTest`.

### ANDROID-DISPLAY-1: adaptive refresh rate hints (experiment, off by default) [03df1bc, 47b014e]
- Debug settings > "Nanogram: adaptive refresh rate hints (Android 15+)" (`NanogramExperiments.adaptiveRefreshRate`,
  default OFF). When on, on API 35+: views and drawables invalidated by the shared 60 fps clock vote
  `setRequestedFrameRate(60)`; overlay windows (story viewer/recorder, reactions, PiP-style windows) no longer pin
  `preferredRefreshRate` to the panel maximum (the system decides); the RecyclerView fork reports
  `setFrameContentVelocity` every fling frame (API 35+, like all the other hints). With the flag off nothing changes.
- Removed the unused `RefreshRateController` (commented out in LaunchActivity since before the fork).
- Not done: `Surface.setFrameRate` for the story video surface (needs a device to judge).
- Measure: `adb shell dumpsys SurfaceFlinger | grep -i 'refresh\|render rate'` with a sticker pack open (idle) on an
  LTPO phone, flag off vs on; test fling and story swipe on a 120 Hz panel. Tests: `NanogramDisplayTest`.

### ANDROID-ML-1: ML Kit replaces Mobile Vision [5ed14d0, f2e37a2, 5f72732]
- QR scan (camera scanner, QR overlay, story QR hint), document barcodes (MrzRecognizer driver licences) and face
  detection (photo viewer, paint, story paint) use ML Kit unbundled `play-services-mlkit-barcode-scanning` and
  `-face-detection` through one synchronous wrapper, `NanogramVision` (Tasks.await on the existing background threads).
  `play-services-vision` and its manifest meta-data are gone; the `com.google.mlkit.vision.DEPENDENCIES` meta-data
  pre-downloads the barcode and face models next to the subject segmentation one.
- If a model is missing (no Play services, de-Googled device) the wrapper reports not operational after the first failure
  and the existing ZXing path (QR) or the no-face result keeps working.
- Review fixes: the `com.google.mlkit.vision.DEPENDENCIES` meta-data now sits under `<application>` (ML Kit ignores it
  inside an activity). A detector that fails during a call hands the same bitmap/frame to ZXing. Transient failures
  (UNAVAILABLE while the model downloads, timeouts) pause ML Kit for 30 s process-wide and log once instead of marking
  the detector broken for the session. Tests: `NanogramVisionTest` (fallback decision, back-off window).
- Face rotation is now passed in degrees (the old code passed degrees where Mobile Vision expected 0..3).
- Test: `NanogramVisionTest` (rotation normalization). Needs a device check: scan one QR at 3 distances and in dim
  light, avatar face hint, driver licence PDF417.

### BoringSSL: klaipher/boringssl nanogram (shared with iOS)
- `.gitmodules`: `jni/third_party/boringssl` now points at klaipher/boringssl `nanogram` (shallow), gitlink 1c764cec = official 0.20261105.0 (3dc4b638, the old pin) plus two commits: the upstream Bazel files are removed (iOS builds the same tree under Bazel) and the records. Source files are byte-identical, so the prebuilt libs do not change. `prebuild/build_boringssl.sh` and `build_tdlib.sh` use only `CMakeLists.txt` and `include/`, no deleted file. Shared pin: iOS uses the same commit.

### Review fixes for the shared-source swaps
- `TMessagesProj/build.gradle`: `java.exclude '**/org/webrtc/EglThread.java'`. The fork's `sdk/android/api` holds upstream
  `EglThread.java` (73323d59), which the app never carried and which needs `EglBase.EglConnection`; the fork's Telegram `EglBase.java`
  has no such type, so javac would fail. The compiled `org.webrtc` set is again exactly the old 173 files (all blob-identical).
  The 173-files proof above never covered the 174th file; now it is excluded and recorded. Combined-build check: dex class list of `org.webrtc` equals fdd4407.
- Recipient key: reversed the earlier bridge choice. `nativePrepareSend` and `nativeSend` take a `boolean trust_recipient_public_key`
  that goes into `create_encrypted_comment`; `WalletEngine2` passes `TRUST_RECIPIENT_PUBLIC_KEY = false`, so Android verifies the
  key like iOS (owner decision: check on by default, opt-in only for a confirmed rotation). The server supplies the key for every
  recipient, so "always true" was the old no-check behaviour on every send, not a rotation path. No rotation-confirmation path exists in
  the host yet; until one sets the flag, a recipient whose key rotated fails the check instead of being trusted. Explicit deviation from the previous Android behaviour; owner to confirm.
- `jni/CMakeLists.txt`: the fallback to the committed `jni/prebuild` (no `nanogramPrebuildDir`, e.g. plain Gradle or Android Studio) now stops
  with a clear error when the wallet bindings lack `trust_recipient_public_key`, instead of failing in the compiler or linking the old cisco `libopenh264.a`. Refresh `jni/prebuild` after the combined prebuild to re-enable that path.
- `.gitmodules`: `shallow = true` on the rnnoise and sqlcipher-amalgamation entries (plan principle 8).
- Open items, no code change: (1) libevent to stdlib task queue (b2ab0f4) deviates from plan W5.1 and changes the threading of every call thread; owner awareness needed, and the emulator call matrix must measure call start latency and CPU in a long call and a group call; the fork's unused libevent snapshot stays until then.
  (2) `ReferenceCoreEmbedded.cpp` regeneration (W4.4, wasi-sdk plus the fork's `tools/build_wasm_core.sh`, sha256 against the iOS genrule) is a documented one-off with no tooling in `ng`; the v2wasm sources and json11 are unchanged from 545f5ae to 73cc1f8d, so the committed blob stays ABI compatible.
  (3) Push gate: the `shared/` gitlink is still 7d5bd332 and must move to a nanogram-deps commit that sets the tgcalls commit to 73cc1f8d; `forks/android-A-manifest.patch` is obsolete (0e3f132 already carries the Android consumer paths).

### tgcalls pin moved to 73cc1f8d
- `TMessagesProj/jni/tgcalls` 2a5daa0f -> 73cc1f8d (fork `nanogram-shared`, fast-forward of 9bfb76f8). Over 2a5daa0f the fork adds only the macOS SwiftPM `ios/` exclude in `Package.swift`, host-test path defaults and doc fixes; no source Android compiles changes (`tools/check_android_cmake.sh` file set is untouched). The three apps pin one commit.

### Cleanup after the tgcalls and WebRTC swaps (W6)
- Dead-name grep over the repository (tg_owt, nanogram-security-fixes, nanogram-mac, telegram-ios-dev, tgcalls-port,
  usrsctp, libevent, jni_zero, `voip/rnnoise`, `voip/third_party`, `third_party/{absl,libsrtp,pffft,rnnoise}`): the only hits
  left are history (this file, the bootstrap plan, `shared/ledger/android-swaps.md`) and the live paths under `jni/voip/webrtc/third_party`
  and `jni/third_party/xiph/rnnoise`. The tgcalls fork branch `nanogram-android` appears only as the historical source of 545f5ae.
- `NANOGRAM-CHANGES.md`: the old "WebRTC" row (`Candidate::set_type`) became "WebRTC source" and "WebRTC dependencies"; the rnnoise
  row no longer says `jni/third_party/rnnoise` is kept. `AGENTS.md` layout names the WebRTC submodule. The shared manifest
  (`shared/shared-libraries.json`) must list webrtc fa0b3c5f once, with abseil, libsrtp and crc32c as its nested pins and the
  Android `absl` path removed; `shared/` is not checked out here, the main session updates nanogram-deps.

### WebRTC Java: org.webrtc from the fork, in-app copy deleted (W5.5)
- Deleted `TMessagesProj/src/main/java/org/webrtc` (173 files). `TMessagesProj/build.gradle` adds the fork's Java directories
  as `java.srcDirs` of the `main` source set: `jni/voip/webrtc/sdk/android/api`, `sdk/android/src/java`,
  `modules/audio_device/android/java/src` (the `org.webrtc.voiceengine` classes) and `rtc_base/java/src`. No tests are
  on those paths. The IDE exclusion `jni/voip/webrtc` became `jni/voip/webrtc/third_party`; the `jni/third_party/absl`
  exclusion went with the submodule.
- Proof: all 173 deleted files map by `org/webrtc/...` path onto the four fork directories and are blob-identical there
  (173 of 173, none missing, none different; the 28 Telegram-modified and 9 Android-only files are in the fork's
  commit 8cf9fad2). The fork has one more class, `sdk/android/api/org/webrtc/EglThread.java` (upstream, unused by the app),
  so the dex class list grows by exactly that class and is otherwise the same.
- Build steps (main session): `ng check` compiles the Java (the Telegram-modified classes import `org.telegram.*`); compare
  the class list of `org.webrtc.*` in the dex before and after (expect +1: EglThread); R8 keep rules in
  `proguard-rules.pro` (`org.webrtc.*`, `.audio.*`, `.voiceengine.*`) are unchanged. Emulator: calls and screen-share audio.

### WebRTC C++: klaipher/webrtc nanogram (fa0b3c5f) replaces the in-tree copy and its dependencies (W5.5)
- Deleted `TMessagesProj/jni/voip/webrtc` (4,267 files), `jni/voip/third_party/{crc32c,jni_zero}` (libevent went in the step
  above), `jni/third_party/{libsrtp,usrsctplib,pffft,rnnoise}` and the `jni/third_party/absl` submodule. Added the submodule
  `jni/voip/webrtc` = klaipher/webrtc branch `nanogram` at fa0b3c5f69209ab4eb1b1976bc31b5818bbae687 (shallow; same commit
  as iOS and macOS). Its nested submodules arrive with `git submodule update --init --recursive`, which `ng setup` already runs:
  abseil 2065f4de (20260817.0, the commit Android pinned itself), libsrtp a566a9cf (v2.5.0), crc32c 21fc8ef3.
- Nothing lost (blob proofs against the fork head): of the 4,267 in-tree files 4,090 are identical, 92 generated JNI headers
  live in the fork under `nanogram/android-generated` (identical), 7 are not carried (the generated
  `registered_field_trials.h`, now produced at build time, and six protobuf outputs no compiled source needs), and 78 differ
  row by row in the fork ledger (ledger-webrtc-fork.md section 5): about 30 files where Android takes the fork or Mac
  version (older Android form, security and crash fixes it lacked), about 35 where the fork's newer or include-prefix form is
  kept, 6 AVX2-dispatch edits that become compiler flags, 2 folded into the fork's Android commits and 4 FileLog
  debug-counter files dropped by design (tgnet cannot be called from a shared fork). The
  fork also carries the Android-only trees (`modules/audio_device/android`, iSAC, `common_types.h`). pffft (11), rnnoise-vad
  (7) and jni_zero (30 files) are blob-identical to the fork's `third_party/` copies.
- `voip/CMakeLists.txt`: every `voip/webrtc/...` source keeps its path (the submodule is mounted where the copy was), so only
  the dependency entries moved. `gen_build_lists.py android` against the new file differs from the fork's committed Android list
  only by the libevent to stdlib swap, the eight x86 AVX2 files and pffft/rnnoise-vad now being tracked paths.
  - libsrtp: v2.5.0 file list (adds `cipher_test_cases.c`, `auth_test_cases.c`; no `ekt.c`, `stat.c`, `ut_sim.c`), the fork's one
    `third_party/libsrtp_config/config.h` (`GCM`, `OPENSSL`, `CPU_CISC`, `PACKAGE_VERSION`) first on the include path with
    `-DHAVE_CONFIG_H`. Behaviour: SRTP 2.2.0 to 2.5.0, GCM ciphers now compiled in (the old Android config never defined `GCM`).
  - crc32c: `src/src/crc32c.cc` and `crc32c_portable.cc` from the nested submodule; the app owns `voip/crc32c_config/crc32c/
    crc32c_config.h` (same content as before: portable code only, no SSE4.2 or ARMv8 intrinsics).
  - usrsctp is gone and `WEBRTC_HAVE_USRSCTP`, `__Userspace__`, `SCTP_*` are no longer defined (nothing included usrsctp).
  - `WEBRTC_USE_H264_DECODER` is defined next to `WEBRTC_USE_H264` (the fork gates the FFmpeg H.264 decoder on it).
  - Include shims in the build tree (`<build>/nanogram_shims`, symlinks): `third_party/openh264/src` to the openh264
    submodule and `third_party/opus/src` to `third_party/xiph/opus`, because the fork's sources use the Bazel/GN prefixes.
    `voip/webrtc/nanogram/android-generated` is an include root for the generated JNI headers.
  - `experiments/registered_field_trials.h` is generated at build time with `python3 voip/webrtc/experiments/field_trials.py
    header` into `<build>/nanogram_gen` (custom command attached to the `tgcalls` target).
  - x86 and x86_64: eight `*_avx2.cc` files compile with `-mavx2 -mfma` (the app had commented the AVX2 dispatch out of six
    sources); arm64-v8a and armeabi-v7a are unaffected.
  - `tgcalls` include path: `voip/rnnoise/include` (deleted earlier with the 2018 copy, leftover) became
    `third_party/xiph/rnnoise/include`, where `GroupAudioCapturePostProcessor.cpp` finds `rnnoise.h`.
  - `jni/CMakeLists.txt`: `add_subdirectory` for abseil and the abseil include path point at `voip/webrtc/third_party/abseil-cpp`.
- C++ standard stays `-std=c++17` (see the tgcalls entry).
- Build steps (main session): `git submodule sync --recursive && git submodule update --init --recursive --depth 1`, then
  `Tools/dev/ng check` (arm64, NDK r30). Things only a build can show: BoringSSL accepts libsrtp v2.5.0's `aes_gcm_ossl.c`
  and `hmac_ossl.c`; BoringSSL builds `openssl_stream_adapter.cc` with permute extensions on (guard it if not); `-Wundef`
  style warnings from `WEBRTC_ENABLE_PROTOBUF`; `field_trials.py` runs on the build host (python3 required); every
  `third_party/...` include in the fork resolves (openh264, opus, ffmpeg, libyuv, vpx). Emulator: 1:1 call (SRTP, with an
  iOS or Mac peer), group call, screen-share audio, video call H.264 and VP8 fallback.

### WebRTC task queue: stdlib instead of libevent (W5.5, step 1)
- `voip/CMakeLists.txt` compiles `api/task_queue/default_task_queue_factory_stdlib.cc` instead of
  `default_task_queue_factory_libevent.cc` and no longer compiles `rtc_base/task_queue_libevent.cc` or any libevent file;
  `jni/voip/third_party/libevent` (Chromium libevent 1.4.15 snapshot, 40 files) is deleted. `rtc_base/task_queue_stdlib.cc`
  was already in the build, so the swap is one factory file. Decision: stdlib removes libevent cleanly (libevent had no
  other user in the voip build; PhysicalSocketServer uses epoll directly), it is what iOS (stdlib) and the desktop
  clients ship, and upstream WebRTC is moving to it (field trial `WebRTC-TaskQueue-ReplaceLibeventWithStdlib`).
  The fork keeps its `third_party/libevent` snapshot for now (no app compiles it any more); dropping it from the fork
  is a follow-up there.
- Behaviour: every WebRTC task queue thread is now a `std::condition_variable` loop instead of a libevent loop. Delayed
  task precision and ordering are the same by contract; watch call audio/video start latency and CPU in a long call.
- Build steps (main session): `Tools/dev/ng check`; emulator: a 1:1 call and a group call of several minutes.

### tgcalls: klaipher/tgcalls branch nanogram-shared at 2a5daa0f, the one call engine for iOS, macOS and Android (W4.4)
- `TMessagesProj/jni/tgcalls` moves from branch `nanogram-android` (545f5ae) to `nanogram-shared` at 2a5daa0f
  (`.gitmodules` branch). The shared head is the merge of 545f5ae into the iOS/macOS line, so every Android engine
  commit is in it; Android gains the 63 Nanogram engine commits that iOS/macOS carry (LogSinkImpl, MediaManager, group
  audio, V2 negotiation changes).
- `voip/CMakeLists.txt` needs no source-list change: `tools/check_android_cmake.sh` (fork) against it lists only
  `v2/ContentNegotiationTest.cpp`, `v2/MtProtoDtlsTransportTest.cpp` and `v2/SignalingSctpOptionsTest.cpp`, the three host
  tests that stay out. The four `platform/android/*.cpp` files exist at the same paths. The fork adds no new `#include`
  outside what the old tree already included (checked by diffing the include sets 545f5ae..2a5daa0).
- C++ standard stays `-std=c++17`: the shared code uses no C++20 library or language feature (grep over `tgcalls/`
  except platform/darwin), WebRTC's own style guide is C++17, and abseil is configured at C++17, so a switch would
  also have to move abseil (ODR of `absl::` ordering types). Revisit only if `ng check` reports a C++20 construct.
- Interface changes that reach `org_telegram_messenger_voip_Instance.cpp` are source compatible, so the file is
  unchanged: `EncryptionKey::value` is now `shared_ptr<const array>` (the JNI code builds a non-const array and moves it
  in), `Descriptor` keeps `audioLevelsUpdated(float,float)` that Android sets, and the new `audioLevelUpdated`,
  `onPlayoutFrame` and `supportsHardwareVideoDecoding` hooks default to off.
- Build steps (main session): regenerate `voip/ReferenceCoreEmbedded.cpp` with the fork script
  (`tgcalls/tools/build_wasm_core.sh <wasi-sdk> <out>`, wasi-sdk installed by prebuild); the wasm sha256 must equal the
  iOS genrule output; commit the regenerated file. A stale blob against the new host code breaks v18/v19 calls.
  Then `Tools/dev/ng check` and the emulator calls (1:1 to iOS and Mac, a group call, a livestream).

### twidget and widget-sandbox: klaipher forks on branch nanogram (a4f5391c, 1b21a48e), shared with iOS and macOS (W3.6)
- `TMessagesProj/jni/twidget/twidget` moves from 4769d72 to klaipher/twidget `nanogram` at a4f5391c and
  `TMessagesProj/jni/twidget/widget-sandbox` from c498cef to klaipher/widget-sandbox `nanogram` at 1b21a48e
  (`.gitmodules` branch `nanogram` for both). Android's old pins are the bases of both branches, so nothing is lost.
- twidget gains (behaviour change for Android widgets): the gumbo parse limits (linear time, bounded memory: 100,000 nodes,
  depth 512), the iOS litehtml edits (caps, budgets, external-DOM builder, host profile hooks, SVG `<use>` budget, many
  fidelity fixes), the macOS canvas-size and percent-height fixes, and `core/src/renderer.cpp` changes that go with them.
  `twidget.cmake` is unchanged: its `litehtml/src/*.cpp` glob now also compiles `telegram_external.cpp` and
  `telegram_master_css.cpp` (portable C++, unused by the Android renderer), and `core/src` lists the same ten files.
  Open follow-ups in the fork records: `calc()` ceiling (4,096 expressions per process), `:lang()`/`:empty` rule changes.
- widget-sandbox: only the iOS Swift package, docs and the nested quickjs change. The nested quickjs
  (`packages/ios/Sources/CQuickJS/quickjs`) becomes klaipher/quickjs `nanogram` f6fc68b9 = TelegramMessenger b526a817
  (contains Android's ca3594da) + the iOS host API commits (inert unless called) and `TELEGRAM_QJS_ENABLE_DUMPS` (dumps
  off unless defined; the Android build does not use them). Run `git submodule sync --recursive` so the nested url follows.
- `assets/WidgetSandbox/*` and `manifest.txt` need no regeneration: the desktop bundles in widget-sandbox are unchanged
  and equal the committed assets (proof in shared/ledger/android-swaps.md); QuickJS bytecode version stays 29.
- `check_shared` note: the manifest of nanogram-deps 7d5bd332 still says `pending` for twidget, widget-sandbox and quickjs
  with the old Android pins as transitional; the main session sets their commits to the pushed shas (a4f5391c, 1b21a48e,
  f6fc68b9) in nanogram-deps and moves `shared/` in all three apps.
- Build steps (main session): `Tools/dev/ng check`; emulator: widget corpus, attack and render sets.

### wallet-engine: klaipher/wallet-engine nanogram (44ae85c7), the single source for iOS and Android (W2.I3)
- `TMessagesProj/jni/wallet-engine` moves from klaipher master 5c65e47c to klaipher/wallet-engine branch `nanogram` at
  44ae85c7 (`.gitmodules` branch). The fork is the iOS pin (i582 e59e0d89) plus Android's features (key rotation preparation
  and preview, NFT transfer preparation, TON Connect envelope encrypt/decrypt), blob-identical to 5c65e47c for those files.
- Deleted `jni/gram-wallet/wallet-engine.patch` (a reference copy of Android's delta; proof in
  shared/ledger/android-swaps.md: it applies to i582 38147c2 and reproduces 5c65e47c, which the fork carries).
- Recipient key (owner decision): the fork verifies a supplied comment recipient key by default (iOS behaviour). Android
  supplies the key it got from the server for rotated recipients, so `WalletEngineBridge.cpp` passes
  `trust_recipient_public_key = true` in `nativePrepareSend` and `nativeSend` (`create_encrypted_comment({..., recipient_key, true})`),
  which keeps today's Android behaviour exactly.
- `gram-wallet/Cargo.lock` is unchanged: `cargo metadata` against the fork tree (Rust 1.99.1, scratch copy) needs no lock edit.
- Build steps (main session): `Tools/dev/ng prebuild` (regenerates the C++ bindings, which gain the new
  `trust_recipient_public_key` record field, and builds with `--locked`; if the lock is rejected run `cargo update -w` in
  `jni/gram-wallet` with Rust 1.99.1 and commit it) then `ng check`; emulator: wallet send with an encrypted comment to a
  contact, preview/emulate, key rotation, NFT transfer, TON Connect.

### SQLite: klaipher/sqlcipher-amalgamation nanogram (9948d5af, SQLCipher 4.20.0 / SQLite 3.54.1), shared with iOS and macOS (W2.I3)
- Deleted `TMessagesProj/jni/sqlite/sqlite3.{c,h}` (SQLite 3.39.3, byte-identical to the pristine sqlite.org amalgamation,
  see shared/ledger/android-swaps.md) and added the submodule `TMessagesProj/jni/third_party/sqlite` =
  klaipher/sqlcipher-amalgamation branch `nanogram` at 9948d5af, the amalgamation iOS ships. Android moves from SQLite
  3.39.3 to 3.54.1 (accepted behaviour jump; includes the 3.51.3 WAL-reset corruption fix).
- `jni/CMakeLists.txt` `sqlite` target: compiles `third_party/sqlite/sqlite3.c` with the SQLCipher codec enabled against
  the BoringSSL already linked (`SQLITE_HAS_CODEC=1`, `SQLCIPHER_CRYPTO_OPENSSL`, `SQLITE_EXTRA_INIT/SHUTDOWN`,
  `SQLITE_THREADSAFE=1`, `SQLITE_TEMP_STORE=2`; BoringSSL include path; links `crypto`). No key is ever set
  (`sqlite3_key` is never called), so cache4.db and the other databases stay plain SQLite and a 3.39 database opens
  as before. Also `SQLITE_OMIT_LOAD_EXTENSION`, `HAVE_USLEEP=1` (busy waits in microseconds, not whole seconds) and
  `NDEBUG=1`. Not set: `SQLITE_DQS=0`, `SQLITE_OMIT_DEPRECATED`, FTS5.
- `SqliteWrapper.cpp` includes `<sqlcipher/sqlite3.h>` (the fork's header layout, include dir `third_party/sqlite/headers`);
  `TMessagesProj/build.gradle` idea exclude follows the new path.
- Build steps (main session): `Tools/dev/ng check`; emulator: open an existing cache4.db written by the 3.39 build (WAL
  files included), chat list, search, message history, `PRAGMA temp_store = FILE` path (database clear), group-call noise
  suppression unaffected.

### libprisma: klaipher/libprisma nanogram (c061944d), the single source for iOS, macOS and Android (W2.I3)
- `TMessagesProj/jni/third_party/libprisma` moves from Telegram's 94640c63 to klaipher/libprisma branch `nanogram` at
  c061944d (`.gitmodules` url and branch). The fork carries Android's regex budget (`BudgetedPosition`, `weak_ptr` guard,
  `search()`/`searchesToGiveUp`) reconciled with upstream's per-byte budget and with iOS's `TokenizeStats`/`TokenizeLimits`.
- Deleted `jni/prisma/libprisma/*` (the four override files) and `jni/prisma/generate.js`. `prisma/CMakeLists.txt` no
  longer copies sources into the build dir with `configure_file`; the `prisma` target compiles the submodule's
  `libprisma/{Highlight,LanguageTree,SyntaxHighlighter,TokenList}.cpp` directly. `BOOST_REGEX_MAX_BLOCKS=1536`, the
  `PrismaIncludes.h` force-include, `-O2` and the JNI bridge are unchanged.
- `prisma/generate_prisma_grammars.sh` runs the submodule's `generate.js` with `PRISMA_JOIN_ALIASES=1` (every Prism CSS
  class stays in the alias field; plain `npm start` would give the iOS grammars.dat and drop them).
- Build steps (main session): `Tools/dev/ng check`; regenerate the asset with `TMessagesProj/jni/prisma/generate_prisma_grammars.sh`
  (needs npm and network for `npm ci`) and check that `src/main/assets/grammars.dat` is unchanged (the committed file is
  the output of the old Android generator at the same grammar version; a diff means the pin brought newer grammar
  components, in which case commit the regenerated file). Emulator: code blocks incl. the regex-budget and HTML-tag attack cases.

### rnnoise: klaipher/rnnoise nanogram (d2d79970), the single source for iOS, macOS and Android (W2.I3)
- Deleted the in-tree 2018 copy `TMessagesProj/jni/voip/rnnoise` (22 files, all unmodified xiph blobs, see
  shared/ledger/android-swaps.md) and added the submodule `TMessagesProj/jni/third_party/xiph/rnnoise` =
  klaipher/rnnoise branch `nanogram` at d2d79970 (xiph v0.2 + portability headers + `denoise.c` hardening + trimmed model).
  Not `jni/third_party/rnnoise`: that directory is Chromium's rnnoise-vad (`rnn_vad_weights`), a different library.
- `voip/CMakeLists.txt` `rnnoise` target: sources are now the ten v0.2 files iOS builds (celt_lpc, denoise, kiss_fft, nnet,
  nnet_default, parse_lpcnet_weights, pitch, rnn, rnnoise_data, rnnoise_tables; the dump/write tools with their own
  `main()` are not built); the long `_celt_*`/`opus_fft_*` rename list and the Opus-style definitions
  (`USE_KISS_FFT`, `NULL=0`, `restrict=`, `__EMX__`, ...) are gone, replaced by the three iOS renames `compute_rnn`,
  `eband20ms`, `init_rnnoise`. PUBLIC compile options/definitions and ARM mode are unchanged.
- Behaviour change (accepted): voice-message noise suppression uses the v0.2 built-in model (`audio.c` API unchanged).
- Build step (main session): `ng check`; emulator: record a voice message with noise suppression on.

### OpenH264: klaipher/openh264 nanogram (3583f617), the single source for iOS, macOS and Android (W2.I3)
- `TMessagesProj/jni/third_party/openh264` moves from cisco/openh264 v2.7.0 (1bca6231) to klaipher/openh264 branch `nanogram`
  at 3583f617 (`.gitmodules` url and branch): v2.7.0 plus the two commits iOS already ships, H.264 levels 6.0-6.2 and the
  subcodec sprite mode (`bSubcodecMode`, default off, so normal video calls encode exactly as before).
- No script change: `build_openh264.sh` still builds the tree with its Makefile. The submodule commit is part of the
  `ng prebuild` key, so `jni/prebuild/lib/*/libopenh264.a` is rebuilt (build step for the main session).

### libyuv: klaipher/libyuv nanogram (947f5326), the single source for iOS, macOS and Android (W1/W2)
- `TMessagesProj/jni/third_party/libyuv` moves from chromium.googlesource.com 28ce69c2 to klaipher/libyuv branch `nanogram`
  at 947f5326 (`.gitmodules` url and branch). The fork is upstream 0b8dd231 (version 1977, the version iOS ships) minus
  `BUILD.bazel`, `WORKSPACE.bazel` and `libyuv.bzl`; every source file is byte-identical to upstream, so nothing local is lost.
- No CMake change: `jni/CMakeLists.txt` still `add_subdirectory`s the upstream `CMakeLists.txt` and keeps
  `CAN_COMPILE_SME FALSE`. Android gains the libyuv commits between 28ce69c2 and 0b8dd231 (scaling and ARM kernels).
- Not built (agent rule): the main session's `ng check` confirms the new libyuv compiles with NDK r30 and the SME switch.

### Shared libraries: one manifest, one checker, one source per library (W0.4)
- New submodule `shared/` = klaipher/nanogram-deps (branch main, shallow), pinned at 7d5bd332, the same commit as Nanogram
  iOS and macOS. It holds `shared-libraries.json` (every shared library with its single source and commit) and
  `check_shared.py`. Android keeps no copy of either.
- `Tools/git-hooks/pre-push` runs `python3 shared/check_shared.py --side android --quiet` before anything else and stops the
  push when a pin differs from the manifest or when `shared/` is not checked out (`NG_PRE_PUSH_SHARED=0` skips it for one
  push; `--no-verify` stays forbidden). Verified on a scratch repo: a correct gitlink passes, a skewed gitlink exits 1.
- AGENTS.md: the shared-code rule now says one source per library and that all three pins move the same day; the
  `tgcalls-port` and per-platform tgcalls branch wording is gone (tgcalls is one branch, `nanogram-shared`, for all apps;
  the Android pin and `.gitmodules` branch move with the tgcalls integration step).

### Shared-library sources, no new repos (W1.3)
- `.gitmodules`: dav1d url -> https://code.videolan.org/videolan/dav1d.git (pin 54706fc, tag 1.5.4) and wamr url ->
  https://github.com/bytecodealliance/wasm-micro-runtime.git (pin 25bd7eb); same commits, so no rebuild. Both match the
  canonical upstream homes used by iOS and macOS.
- Removed the dead `rlottie/src/lottie` include from voipandroid (no rlottie directory exists in this tree).
- Rust toolchain pinned: `toolchain.properties` `rust=1.99.1` (the channel in Mac's `core-xprojects/rust-toolchain.toml`).
  `ng prebuild` exports it as `TLOTTIE_RUST_TOOLCHAIN` and `RUSTUP_TOOLCHAIN` (tlottie defaulted to `stable` and
  wallet-engine to its own rust-toolchain.toml, so each could build with a different compiler) and the value is part of the prebuild cache key. `ng doctor` reports it.
  Install once: `rustup toolchain install 1.99.1 --profile minimal` and `rustup target add --toolchain 1.99.1
  aarch64-linux-android` (the build script already prints that command when a target is missing).

### Shared tlottie (dkaraush/tlottie v1.0.6, same as iOS and macOS)
- `TMessagesProj/jni/tlottie` now points at the official dkaraush/tlottie v1.0.6 (92df98dc) instead of klaipher/tlottie
  31f1b542 (v1.0.4 line); `.gitmodules` url changed. klaipher/tlottie carried no local commits of ours, and 31f1b542 is
  an ancestor of 92df98dc, so nothing is lost. Android gains 6 commits: 8386793 limits overhaul (2000 px canvas, NFT
  model sticker fix, rlottie_2019 NFT pattern compatibility, faster asset id parsing), b8ed399 v1.0.5, 0e82666 merge,
  4ad34f6 empty JSON arrays for vectors (rlottie compatibility), a9164a0 v1.0.6, 92df98d v1.0.6 follow-up. The C API
  header is unchanged; the prebuilt rebuilds because the submodule commit is part of the `ng prebuild` key.
- Behaviour change on hostile input (same as iOS and macOS): v1.0.6 removes the cumulative parse and render work budgets
  (`max_parse_work`, `max_render_work`; `Limit::ParseWork` removed, `RenderWork` -> `RenderPixels`) and raises the memory
  caps (`max_parse_bytes` 13.0 MB -> 43.7 MB; `max_render_bytes` 36 MiB fixed -> 116 MB at 720x720, now scaled with output
  area); most per-layer caps rise 1.2x to 8x. A crafted sticker from any chat can use more CPU and memory per frame.
  Deferred: timing and peak-memory check of the heaviest corpus stickers in the emulator corpus run.

### Native speed flags (-O2 for hot code, ARMv8.2 kernels in libvpx, FFmpeg/opus for speed)
- `-Oz` -> `-O2` for tgnet (MTProto, per-message/per-chunk AES-IGE glue), sqlite (message database, every chat load),
  and the main library sources (image/blur, gifvideo, lottie glue, ffmpeg_jni, opusfile/ogg, audio), which were -Os, not
  -Oz: tgcalls_tp's PUBLIC -Os (and rnnoise's PUBLIC -O3) was appended last to their command line and won over the
  target's -O2, so -O2 is now also set per source (set_property SOURCE ... COMPILE_OPTIONS, which comes last). voip,
  rnnoise and twidget were already -O2/-O3; tgcalls_tp itself stays -Os (usrsctp, cold). No -O3: no loop kernel of ours is large enough
  to pay for the growth. `-ffast-math` stays exactly where upstream had it; ThinLTO + gc-sections + icf stay on.
- Prebuilts: opus `-Oz` -> `-O2` (voice messages and calls); FFmpeg `ENABLE_SMALL` 1 -> 0 with `--optflags=-O2`
  (--enable-small forces -Os and size-first paths); libvpx `LIBVPX_SMALL` 1 -> 0 (-O3 flags unchanged). Any script
  change changes the `ng prebuild` cache key, so prebuilts rebuild once.
- libvpx arm64: run-time CPU detection on and `neon_dotprod`/`neon_i8mm` kernels built next to the ARMv8.0 ones
  (picked through getauxval, so ARMv8.0 phones run the baseline code). SVE/SVE2 stay off (`LIBVPX_ARM_SVE=1` to try).
- Already covered, nothing added: BoringSSL (AES/SHA/PMULL by getauxval), libyuv (NEON dotprod/i8mm dispatch), dav1d and
  FFmpeg aarch64 asm (dotprod/i8mm via cpu flags), webrtc and opus (NEON intrinsics, baseline), outline atomics (NDK r30
  clang enables `+outline-atomics` by default; LSE chosen at run time). Global `-march` stays ARMv8.0-A and no
  `-mtune` is added: little cores are in-order, a big-core schedule can slow them.
- Measure: see docs/nanogram/build.md "Native speed flags".
### Shared FFmpeg fork (klaipher/FFmpeg, branch nanogram)
- One FFmpeg source for Android, iOS and macOS: official n9.0.2 plus our commits — mov stsd_count reset and
  VideoToolbox attachment skip (from the iOS copy), encryption_info stack exhaustion and HEVC slice layer check
  (Telegram Android's former patches), VERSION 9.0.2. Android's submodule points at it (d84c50b); the two patch files
  moved into the fork; build_ffmpeg.sh reads the fork's VERSION, so the library reports 9.0.2.
- Android gains the mov.c security fix that iOS already had.

### FFmpeg 8.1 (release/8.1 @ 8dca158) -> 9.0.2 (f927fb8 submodule, 6ee351a build_ffmpeg.sh)
- Submodule `third_party/ffmpeg` moved to tag n9.0.2 (libavcodec 63, libavformat 63, libavutil 61, libswscale 10,
  libswresample 7), the version iOS and macOS already ship. Not built or run yet.
- Component set unchanged: every `--enable-*` name in build_ffmpeg.sh exists in 9.0.2 (decoders, demuxers, parsers,
  bsfs, libvpx/libdav1d/libopus detection unchanged); both local patches (encryption_info recursion, HEVC layer
  index) still apply to 9.0.2 and are not in it.
- The committed fallback prebuilts in jni/prebuild are still FFmpeg 8.1 (ABI differs from the 9.0.2 headers). CMake now
  stops with an error when NANOGRAM_PREBUILD_DIR is empty and the committed ffversion.h does not match the submodule's
  RELEASE, so only the ng path (own prebuild cache) builds until the prebuilts are refreshed from an ng prebuild.
- Added `--disable-unstable`: 9.0 builds a new opt-in swscale backend (generated AArch64 kernels from a host tool,
  selected only with SWS_UNSTABLE, which we never pass). Output of sws_scale is unchanged.
- Call sites (ffmpeg_jni.cc, gifvideo.cpp, audio.c, webm_encoder.c, WebRTC h264 decoder) use no API removed in 9.0
  (checked with -fsyntax-only against the 9.0.2 headers); av_init_packet in webm_encoder.c stays deprecated until 64.
### ART baseline profile and startup profile for sideloaded installs
- Sideloaded APKs get no Play cloud profile, so installs ran interpreted until background dexopt. The release APK now
  carries `assets/dexopt/baseline.prof` and the app depends on `androidx.profileinstaller` 1.4.1, which installs it on
  first launch (API 24+). ART compiles it at the next background dexopt (idle and charging), not at install; the gain is a
  better-chosen method set there, and no `.dm` is shipped (the in-app updater and `adb install` carry only the APK).
- `androidx.baselineprofile` 1.5.0 plugin in the app (`mergeIntoMain`, `saveInSrc`, no generation during builds,
  `dexLayoutOptimization` = R8 startup-profile dex layout). New `:baselineprofile` module (macrobenchmark 1.5.0,
  uiautomator 2.4.1) with `BaselineProfileGenerator`: startup test (also the startup profile) and a logged-out flow test
  (intro swipes, Start Messaging, "Don't allow" on permission dialogs, phone login, country picker, diagnostics screen).
  The module is included only with `-Pnanogram.baselineProfile=true`; then only the afat release, nonMinifiedRelease and
  benchmarkRelease variants are enabled (`beforeVariants`), and the nonMinified/benchmark source sets use the release
  manifest.
- Hand-written `src/main/baselineProfiles/startup-prof.txt` lists the logged-in cold-start classes (LaunchActivity,
  MainTabsActivity, DialogsActivity, DialogCell, DialogsAdapter, storage and image core) explicitly, because the
  generated startup profile only covers the logged-out start and R8 reads only `startup-prof.txt` files.
- Profile-only variants (nonMinifiedRelease, benchmarkRelease) are disabled unless `-Pnanogram.baselineProfile=true`.
  `ng build` takes the APK and mapping only from its own variant directory.
- `TMessagesProj_App/src/main/baseline-prof.txt`: hand-written wildcard rules for post-login paths (chat list and cells,
  chat and message cells, ImageReceiver/ImageLoader, MessagesController/MessagesStorage reads, SQLite wrapper,
  ConnectionsManager callbacks, NotificationCenter, RecyclerListView, emoji/theme drawing, TL (de)serialization only, MainTabsActivity, narrowed AndroidUtilities).
- `Tools/dev/ng profile` runs `:TMessagesProj_App:generateBaselineProfile` on the running emulator and prints line counts;
  docs in docs/nanogram/build.md (Profiles). Not yet built or measured. Commit: see git log of nanogram/profiles.
### Performance: UI (branch nanogram/perf-ui)
- UI-1: Choreographer60FpsContent no longer posts a frame callback on every vsync from creation. It schedules on the first
  subscription/invalidation and stops when no group, once-list or invalidation list has work (`hasWork()`); a restart
  keeps the timing accumulators unless the last tick is older than two frame intervals, so callers that re-post a
  one-shot invalidation from draw() (spoilers, typing/recording status drawables) keep their old rate.
- UI-5: EditTextBoldCursor (API 24-28) registers its 2 fps blink invalidation only while focused and attached.
- UI-3: removed setPreferredMaxRefreshRate from LaunchActivity.onConfigurationChanged and from the long-lived PiP windows
  (VoIPPiPView x2, PipRoundVideoView, FloatingHost). Short-lived overlays keep it.
- UI-6: kbd_height/kbd_height_land3 (all 8 sites) and MediaDataController draft save/clear use apply() instead of commit().
- UI-8: Nanogram wordmark computes its baseline offset once, no FontMetrics allocation per draw.
- BATTERY-7: Theme.onAppPaused()/onAppResumed() release and re-register the ambient light sensor (Automatic night mode)
  from LaunchActivity.onPause/onResume; lastBrightnessValue is kept to avoid a flicker. Re-registration is direct, not via
  checkAutoNightThemeConditions, so no theme change is evaluated on resume.
### Performance: core pass (branch nanogram/perf-core)
Commit ids are in `git log nanogram/perf-core`; each message starts with the finding id. Details and how to measure:
docs/nanogram/performance.md.
- UI-2: FileLog opens and prunes its files on `logQueue`; the start line and the app label (binder call) leave the main
  thread; the crash handler resolves the label when it writes.
- UI-4, MEMORY-2: the `:widgets` process is prewarmed only for users with a widget session in the last 14 days, and its
  hold is released in the background (30 s idle unbind), taken again in the foreground.
- BATTERY-1: `updateTimerProc` at most every 250 ms per account instead of every network loop wake-up.
- BATTERY-2, BATTERY-6: audio-only progress ticks 1/s with the screen off; long-audio position saved with `apply()`
  every 5 s and on pause/stop.
- BATTERY-3: a closed poll is applied to the queued message, so expired polls stop being re-fetched.
- BATTERY-5: MediaStore observers do nothing in the background; one reload in `checkGallery()` on return.
- MEMORY-1: `ImageLoader.onTrimMemory` frees caches by level. MEMORY-3: `VACUUM` uses a temp file.
- IO-1: plain downloads without O_SYNC per chunk (ranges recorded after `force(false)`, one sync before the rename).
  IO-2: `synchronous=NORMAL` for cache4.db. IO-3: files database in WAL, one transaction in `putPath`. IO-4: MP4 muxer
  syncs once. IO-5: streaming reads cache the available window. IO-6: tgnet.dat writes coalesced (1 s). IO-7: no fsync
  for the usage counters. IO-8: 128 KB copy buffers. IO-9: `sharing/` copies deleted after 30 days.
- Review fixes: no engine hold in a background or push-woken process; `cleanup()` forces the data file before closing so
  the newest ranges are recorded on pause; `clearAll` waits for log deletion (`FileLog.cleanupLogsSync`); the start line
  is queued first again (the label follows as `build ...`); `fatal` exits in debug-private even if the log did not
  open; docs list the power-loss trade-offs of IO-1 and IO-2 and the right file name for IO-3.
- Not done: BATTERY-4 (port of tgcalls ad9aa93, b483fca, abbdaed, 67e8982 with `tools/dev/tgcalls-port` from the iOS
  repo plus a pin bump) needs the shared fork and a native build; left for the main session.

### Native LTO for all code (ThinLTO)
- voip/CMakeLists.txt replaced CMAKE_CXX_FLAGS instead of appending. It is included into the main directory, whose
  final flags apply to every C++ target there, so upstream builds all C++ (tgnet, tgcalls, WebRTC, the main library)
  without LTO, -ffunction-sections and hidden visibility; only the 417 C files had them. Now it appends.
- Release native code uses ThinLTO (`-flto=thin`, cache in the build dir, 2 GB cap) instead of full LTO, now on all
  1867 files; debug keeps no LTO. Exported symbols unchanged (403 JNI functions + JNI_OnLoad/OnUnload).
- Measured (release arm64): libtmessages 22.24 -> 20.90 MB (-6%), libtwidget 5.31 -> 4.95 MB (-7%), APK 56.9 -> 55.2 MB;
  release build 389 s cold. Emulator: launches, login screen, MTProto connection to DC 149.154.167.41:443.

### isoparser 1.0.6 -> 1.1.22
- The last release of com.googlecode.mp4parser (2017); 1.1 renamed NalUnitTypes to H265NalUnitTypes (same constants)
  and no longer brings aspectj. HevcDecoderConfigurationRecord uses the new name; two unused imports removed.
- REVERTED after release: 1.1.22 writes an empty esds for AAC audio (rounds/videos unplayable, see Unreleased).

## 13.2.2 (202611141530) — 2026-11-14 — first Android release (source 672347f)

### Biometrics on the modern API
- Removed the API 36 FingerprintManager stub jar, the compileOnly line and the R8 `-dontwarn`; deleted
  `org.telegram.messenger.support.fingerprint` (only `PasscodeView.hasFingerprint` and `FingerprintController` used it).
- `FingerprintController.isBiometricAvailable()` = `BiometricManager.canAuthenticate(BIOMETRIC_STRONG)`, replaces
  isHardwareDetected + hasEnrolledFingerprints. The passcode keystore key (RSA, user-auth-required, invalidated on new
  enrolment) is unchanged, so stored settings and keys stay valid. BIOMETRIC_STRONG kept for passcode, bot biometry
  and wallet: Class 3 face/iris now qualify (Android 11+), weak face does not.
- Wallet unlock (`GramWalletStorageAuth`): R+ framework BiometricPrompt (device credential inside); Android 6-10
  AndroidX BiometricPrompt (BIOMETRIC_STRONG, so P-Q stay fingerprint/strong-only) with a "Use device PIN" button. The hand-rolled FingerprintManager
  dialog is gone.
- `androidx.biometric` stays at 1.1.0 (newest stable, Jan 2021; 1.4 is still beta).
- `BotBiometry` creates a new AndroidX prompt per request (AndroidX keeps one client callback per activity).
- Removed unused strings WalletTouchFingerprint and WalletFingerprintRetry.
### Diagnostics and log collection
- New `org.telegram.messenger.nanogram` package and `NanogramDiagnosticsActivity` (Settings > Help > Send diagnostics,
  also Debug menu): builds `Nanogram-diagnostics-<versionCode>-<time>.zip` (device/power/network/permission/memory report,
  process exit history with ANR traces and native tombstones, own crash records, logs, call logs) and shares it through
  the system share sheet (FileProvider `cache-path`) or Nanogram's own chat picker (`DialogsActivity` select mode,
  `SendMessagesHelper.prepareSendingDocuments`); verbose-log switch, clear logs, "closed unexpectedly" list.
- Release builds keep a rolling quiet log: `FileLog.e/w/fatal` and new `FileLog.i` write without `LOGS_ENABLED`
  (5 MB, 3 days, 30 files, 1 MB per file, 40 lines per 10 s burst cap); `FileLog.d` and heap dumps stay verbose-only;
  the TL dump file is created only in verbose mode. Key events logged: start, foreground/background, push received,
  call state, connection state, memory trim, and exits/crashes of the previous run on the next start.
- Uncaught exceptions are recorded synchronously by `NanogramCrashHandler` (chained before upstream's handler).
- Collected through `ActivityManager.getHistoricalProcessExitReasons` (API 30+), `getHistoricalProcessStartReasons`
  (API 35+), thermal status/headroom, standby bucket, background restriction, data saver, exact-alarm and
  full-screen-intent state, notification channel states (per-chat channels only counted), `/proc/self` memory and fds.
- Docs: `docs/nanogram/diagnostics.md`.
- Commits: 00a159d (quiet log, crash records, exit history, system report), 5a4c01a (screen), c1efa35 (key events),
  389cfcc and 955b4d4 (docs); review fixes in the commits after them: send-to-chat path exception in `isInternalUri`,
  `getStartComponent` only on API 36, default notification channel matching, update owner API 34, LOW_MEMORY/FREEZER only
  when not cached, separate budget for `FileLog.i`, synchronized `FileLog.init`, quiet file reuse, zips kept for an hour,
  verbose logs retained 3 days after switch-off with a privacy warning in README and screen.
### In-app updates and release tooling
- Updates come from GitHub: the app fetches `update.json` from `klaipher/nanogram-android-releases` (HTTPS, at most
  every 6 hours, or from Settings > Check for updates), downloads the APK to its cache with progress, verifies SHA-256,
  package name, versionCode and that the signing certificate equals the installed app's, then installs through a
  PackageInstaller session (asks for "install unknown apps" first). `NanogramUpdater` plus copies of the beta update UI
  (`NanogramUpdateLayout`, `NanogramUpdateAlertDialog`) are wired through upstream's custom-update hooks in
  `ApplicationLoaderImpl`, so the existing "Update" bar and sheet are reused and `help.getAppUpdate` is never sent.
  Off in debug builds unless the debug-menu toggle is on.
- `ng release`: release build, `update.json` (versionCode from aapt2), private release (APK, mapping, native symbols,
  CHANGELOG section) then public release marked latest; refuses dirty or unpushed trees; `--dry-run`. Helpers and tests in
  `Tools/dev/ngrelease.py`, `Tools/dev/tests`. Guide: `docs/nanogram/releases.md`.
- Review fixes: update download uses `getContentLength` (the Long variant needs API 24); archive signers are read with
  GET_SIGNATURES as well on Android 9; the installing state always ends (missing confirm intent, 10 minute timeout);
  Settings status clears stale errors and throttles progress refresh; `ng release` requires package, versionCode,
  versionName and minSdk in aapt2 output, zips release-variant native symbols (newest), and resumes when the private
  release already exists.

### Infrastructure
- Repository `klaipher/nanogram-android` created from a history-free import of upstream release 13.2.2 (7303),
  DrKLO/Telegram 21f7d109 (commit 406cbeb).
- Telegram-specific submodules now come from klaipher forks (tlottie, wallet-engine, media, jlatexmath-android,
  libprisma, twidget, widget-sandbox); tgcalls reuses the shared `klaipher/tgcalls` fork, branch `nanogram-android`.
- `Tools/dev/ng` developer tool, pinned toolchain (`Tools/dev/toolchain.properties`), pre-push gate, agent guide.

### Identity (2ea238e)
- applicationId `org.klaipher.nanogram`, app name Nanogram; own api_id/api_hash through BuildConfig (ng passes them
  through the environment); own release key when present; Firebase only from our own config in the app module.
- Fork flags: Play billing unavailable, passkeys off, no Play Store URL.

### Build speed and size (2ea238e)
- arm64-v8a only by default; ccache for native compiles; no LTO in debug native builds; Gradle configuration cache
  (parallel) and build cache; non-transitive R; Jetifier off; upstream's extra app modules only on request;
  16 KB flexible page sizes; uncompressed native libraries.
- Measured (arm64 debug): upstream cold 306 s; ours no-op 3 s, clean rebuild with warm caches 54 s.

### Toolchain and dependencies (25fadc9)
- Gradle 9.9.1, AGP 9.5.1 (new DSL + androidComponents API), Kotlin 2.4.21, NDK r30, CMake 4.1.2, build-tools 37,
  compileSdk 37, Java 17; minSdk 23 and targetSdk 36 as upstream.
- versionCode = minutes since 2020-01-01 of the build number × 10 + ABI digit.
- Only the 11 androidx/media modules in use; media fork on branch `nanogram-android` (klaipher/media 07b5247).
- Libraries updated to the newest releases that still support minSdk 23 (list in the commit); kept: palette 1.0.0,
  isoparser 1.0.6, stripe 2.0.2, Firebase BoM 34.19.0, wallet 19.5.0 (each blocked by minSdk 24 or an API rewrite).
- SDK 37 dropped FingerprintManager: compile-only API 36 stubs, behaviour unchanged.
- WebRTC `Candidate::set_type` lifetimebound removed for NDK r30 clang (same as Mac tg_owt).
- Emulator smoke test (arm64, Android 16, 16 KB pages): launches, native libs load, MTProto handshakes complete.

### Native dependencies (93d06ca)
- TDLib = iOS pin 0e88653d (1.8.69); abseil LTS 20260817.0 (WebRTC moved to absl_nonnull/absl_nullable, 80 uses);
  BoringSSL 0.20261105.0 (archive paths fixed in build_boringssl.sh); OpenH264 2.7.0; boost-regex 1.92.0.
- ng prebuild keys on checked-out submodule commits, uses ccache, removes its scratch tree.

### Build fixes (d972313)
- CMake 4.1.2 now really used (version set where AGP reads it); R8 rule for framework fingerprint classes;
  v1+v2+v3 release signing; ng prune removes failed prebuilds.

### Branding (91e91be)
- Comet launcher icon (adaptive, themed, legacy, round), alternate icons = iOS Nanogram designs (Light, Orbit, Glass,
  Speed, Night), Comet notification and caller icons, intro Comet on navy + "Nanogram" title, Nanogram wordmark in
  the chat list and stories header, ~50 app-name strings say Nanogram in every language (NanogramBranding).

### Default icon = Sphere, like iOS/Mac
- The launcher default is now the Sphere (the iOS/Mac default since 2026-11-04), built from the same layers as the
  iOS Liquid Glass icon: starry background as the adaptive background, light/sphere/sparkle as the foreground
  (launcher parallax), the iOS mono layers as the themed icon. Comet moves to the alternates (Vintage slot); intro and
  caller icon use the Sphere. The renderer now draws SVGs with AppKit (keeps transparency).

### minSdk 24 and the held-back libraries
- minSdk 23 -> 24 (owner decision), native API level 24 (CMake and prebuilts).
- cast 23.0.0, maps 20.1.0, auth 22.0.0, webkit 1.18.0, palette 1.1.0, reCAPTCHA 18.9.4, Firebase BoM 35.2.0.
- play-services-auth 22 removed GoogleSignIn: e-mail login uses Credential Manager "Sign in with Google"
  (NanogramGoogleSignIn, googleid 1.2.1); same e-mail + ID token to the server.
- Emulator: launches, MTProto handshakes complete.

### Integration fixes (main session)
- Login screen: a diagnostics button (top right) opens Nanogram diagnostics before sign-in; the diagnostics screen has
  "Check for updates" too, so testers who cannot sign in can still send logs and update.
- Exit history counts problems only for the main process (the isolated widget engine is reclaimed routinely and was
  reported as "closed unexpectedly").
- Settings: diagnostics (id 28) and update check (id 29) rows no longer share an id; update status text lives in
  NanogramUpdater.statusText().

### Measurements
- Release arm64: 57.5 MB APK (R8 full mode, full LTO), 182 s; debug 98.7 MB. Details in docs/nanogram/build.md.
