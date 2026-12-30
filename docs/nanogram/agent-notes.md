# Agent notes

Detail behind `AGENTS.md`. Build design and measurements: [build.md](build.md).

## Layout

- `TMessagesProj/` is the app library: Java UI and logic (`src/main/java/org/telegram`) and native code (`jni/`: tgnet, voip/tgcalls, tlottie, sqlite, wallet). Prebuilt static libraries are built by `ng prebuild` from `jni/prebuild` into `~/.cache/nanogram-android/prebuild/<key>`; nothing is committed, and CMake fails without `nanogramPrebuildDir`.
- WebRTC (C++, `org.webrtc` and `org.jni_zero` Java, generated JNI glue) is the submodule `jni/voip/webrtc` (klaipher/webrtc, shared with iOS and macOS); its nested abseil, libsrtp, crc32c and sframe are the only copies of those libraries. Telegram's Android-only call code is app code as upstream keeps it (`jni/voip/CallAudioDeviceModule`, `jni/voip/broadcast`, `jni/voip/webrtc_sources.cmake`).
- `TMessagesProj_App/` is the application module we ship (`afat` flavor, arm64 by default). `TMessagesProj_Modules/media` is the androidx/media fork (submodule). `buildSrc/` holds the Gradle plugins that generate strings, TL schema code and assets.
- Upstream's Huawei, HockeyApp, Standalone and instrumentation-test modules stay in the tree but are not in `settings.gradle` (minSdk 23/26 against the minSdk 31 library).

## Fresh worktree

A worktree needs `git submodule update --init --recursive --depth 1 --jobs 8` before the pre-push hook (`ng check`) can build. The main checkout's submodule stores are shallow, so `--reference` fails; `ng setup` does the same for the main checkout.

## Shared native code

`shared/` is klaipher/nanogram-deps (the same commit as iOS and macOS). `shared/shared-libraries.json` lists each shared library's single source and commit; a fix lands there first, then all three pins move the same day. The pre-push hook runs `python3 shared/check_shared.py --side android`. `shared/tools/branch_audit.py` lists unmerged branches and worktrees.

## Lint and the pre-push hook

`ng lint` (`Tools/dev/nglint.py`) judges every line of ours in a changed file, `ng lint --all` every file that differs from the last `Import upstream release` commit; an exception is an `ignored: <why>` comment at the place. The hook lints the pushed files, needs `CHANGELOG.md` or `NANOGRAM-CHANGES.md` in a product push (a `No-changelog: <why>` commit trailer excepts it) and needs the pushed files checked out unchanged. `ng check` also fails on javac, kotlinc and clang warnings in our lines. They are kept by file content in `~/.cache/nanogram-android/compiler-warnings.json`, because Gradle prints them only when it compiles. C files get upstream's `-w` except the ones named in `jni/CMakeLists.txt` (`NATIVE_LIB_UPSTREAM_C`): add a C file there when it gets a line of ours.

## Upstream's agent files

`AGENTS.md` is ours, edited since 2026-12-20; the Android repository has no upstream `.claude/` or `.mcp.json`. If an upstream sync brings agent files, keep ours and review the new text.
