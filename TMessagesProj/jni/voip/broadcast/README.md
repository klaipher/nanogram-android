# Broadcast audio (listener format)

Copied from tgcalls `macos/Sources/BroadcastAudio` and `macos/Sources/BroadcastMedia`
(state of 60015b5). Keep them byte-identical to the macOS copies so they can move into a shared
tgcalls directory later; Android-only code goes in separate files.

Exceptions: BroadcastListenerAudio.{h,cpp} is the iOS tree's copy (`submodules/TgVoipWebrtc/BroadcastMedia`), which
decodes through FFmpeg's libopus, plus the lax base64 of the channel map; BroadcastVideoDecoder.{h,cpp} carry `#if defined(__APPLE__)` guards around CoreVideo
(hardware frames); everything else in them is the macOS code. The guards are worth sending back
to tgcalls when the files move into a shared directory.
