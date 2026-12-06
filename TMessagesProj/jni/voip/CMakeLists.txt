cmake_minimum_required(VERSION 3.6.0)

# Nanogram: append instead of replacing the main flags. This file is included into the main directory, whose final
# CMAKE_CXX_FLAGS apply to every C++ target there; replacing them dropped LTO, -ffunction-sections and hidden
# visibility for all C++ code (tgnet, tgcalls, WebRTC, the main library). The voip targets get C++20 from their
# CXX_STANDARD (end of file), which comes after these flags on the command line.
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -std=c++17 -DANDROID -g")

# WebRTC is the shared klaipher/webrtc fork (submodule voip/webrtc), the same commit iOS and macOS build: Telegram's
# telegram-m159 (WebRTC M159) plus our patches. Its dependencies come from the fork's own nested submodules (abseil,
# libsrtp, crc32c, sframe) and snapshots (pffft, rnnoise-vad, jni_zero under third_party/); its generated Android JNI
# glue is voip/webrtc/nanogram/android-generated. The source lists are Telegram-Android 13.4's (webrtc_sources.cmake,
# kept identical to upstream's file so release syncs stay a copy); Nanogram's additions are listed below.
set(NANOGRAM_WEBRTC_DIR ${CMAKE_CURRENT_SOURCE_DIR}/voip/webrtc)
include(${CMAKE_CURRENT_LIST_DIR}/webrtc_sources.cmake)

# Include shims: the fork's sources keep the Chromium include prefixes; Android's submodules have other layouts.
# Symbolic links in the build tree (never in the source tree), put on the include path of the WebRTC targets.
#   third_party/openh264/src/codec/api/wels/*.h  <- third_party/openh264 (codec/ at its root)
#   third_party/opus/src/include/opus.h          <- third_party/xiph/opus
#   third_party/libvpx/source/libvpx/vpx/*.h     <- third_party/libvpx
# libyuv resolves from jni/ (third_party/libyuv/include); abseil, libsrtp, crc32c, sframe, pffft, rnnoise and jni_zero
# from the fork's root (voip/webrtc/third_party/...).
set(NANOGRAM_SHIM_DIR ${CMAKE_CURRENT_BINARY_DIR}/nanogram_shims)
file(MAKE_DIRECTORY ${NANOGRAM_SHIM_DIR}/third_party/openh264 ${NANOGRAM_SHIM_DIR}/third_party/opus ${NANOGRAM_SHIM_DIR}/third_party/libvpx/source)
file(REMOVE ${NANOGRAM_SHIM_DIR}/third_party/openh264/src ${NANOGRAM_SHIM_DIR}/third_party/opus/src ${NANOGRAM_SHIM_DIR}/third_party/libvpx/source/libvpx)
file(CREATE_LINK ${CMAKE_CURRENT_SOURCE_DIR}/third_party/openh264 ${NANOGRAM_SHIM_DIR}/third_party/openh264/src SYMBOLIC)
file(CREATE_LINK ${CMAKE_CURRENT_SOURCE_DIR}/third_party/xiph/opus ${NANOGRAM_SHIM_DIR}/third_party/opus/src SYMBOLIC)
file(CREATE_LINK ${CMAKE_CURRENT_SOURCE_DIR}/third_party/libvpx ${NANOGRAM_SHIM_DIR}/third_party/libvpx/source/libvpx SYMBOLIC)

# experiments/registered_field_trials.h is generated from the fork's field_trials.py (Telegram-Android commits a copy,
# webrtc_generated/; generating it keeps it in step with the fork).
find_program(NANOGRAM_PYTHON NAMES python3 python REQUIRED)
set(NANOGRAM_GEN_DIR ${CMAKE_CURRENT_BINARY_DIR}/nanogram_gen)
set(NANOGRAM_FIELD_TRIALS_HEADER ${NANOGRAM_GEN_DIR}/experiments/registered_field_trials.h)
add_custom_command(
        OUTPUT ${NANOGRAM_FIELD_TRIALS_HEADER}
        COMMAND ${CMAKE_COMMAND} -E make_directory ${NANOGRAM_GEN_DIR}/experiments
        COMMAND ${NANOGRAM_PYTHON} ${NANOGRAM_WEBRTC_DIR}/experiments/field_trials.py header --output ${NANOGRAM_FIELD_TRIALS_HEADER}
        DEPENDS ${NANOGRAM_WEBRTC_DIR}/experiments/field_trials.py
        COMMENT "Generating WebRTC field trials header"
        VERBATIM)

# crc32c: consumer-owned crc32c_config.h (SSE4.2 and ARMv8 CRC32C intrinsics off, portable code only).
set(NANOGRAM_CRC32C_CONFIG_DIR voip/crc32c_config)

# Defines of the WebRTC/tgcalls targets (Telegram-Android 13.4's set). TGCALLS_ENABLE_OPUS_DRED is the tgcalls target's
# own, as upstream (below its PUBLIC defines). Not defined, on purpose: TGCALLS_ENABLE_AV1 (no SVT-AV1 on Android, as
# upstream).
set(NANOGRAM_WEBRTC_DEFINES
        WEBRTC_HAVE_DCSCTP RTC_DISABLE_TRACE_EVENTS WEBRTC_OPUS_SUPPORT_120MS_PTIME=1 BWE_TEST_LOGGING_COMPILE_TIME_ENABLE=0 ABSL_ALLOCATOR_NOTHROW=1 WEBRTC_NS_FLOAT WEBRTC_WITHOUT_RUST WEBRTC_INCLUDE_INTERNAL_AUDIO_DEVICE HAVE_PTHREAD RTC_ENABLE_VP9 RTC_ENABLE_H265 WEBRTC_POSIX WEBRTC_LINUX WEBRTC_ANDROID WEBRTC_USE_H264 NDEBUG WEBRTC_HAVE_SCTP WEBRTC_APM_DEBUG_DUMP=0 WEBRTC_OPUS_VARIABLE_COMPLEXITY=0 HAVE_NETINET_IN_H HAVE_WEBRTC_VIDEO)

#openh264 (prebuilt static library)
add_library(openh264 STATIC IMPORTED)
set_target_properties(openh264 PROPERTIES
        IMPORTED_LOCATION ${NANOGRAM_PREBUILD_DIR}/lib/${ANDROID_ABI}/libopenh264.a)

#wasm (prebuilt static library; WAMR for the 18/19 engine, tgcalls v2wasm)
add_library(wasm STATIC IMPORTED)
set_target_properties(wasm PROPERTIES
        IMPORTED_LOCATION ${NANOGRAM_PREBUILD_DIR}/lib/${ANDROID_ABI}/libiwasm.a)

#rnnoise (klaipher/rnnoise, xiph 0.2 + Nanogram changes; same source and renames as iOS and macOS)
add_library(rnnoise STATIC
        third_party/xiph/rnnoise/src/celt_lpc.c
        third_party/xiph/rnnoise/src/denoise.c
        third_party/xiph/rnnoise/src/kiss_fft.c
        third_party/xiph/rnnoise/src/nnet.c
        third_party/xiph/rnnoise/src/nnet_default.c
        third_party/xiph/rnnoise/src/parse_lpcnet_weights.c
        third_party/xiph/rnnoise/src/pitch.c
        third_party/xiph/rnnoise/src/rnn.c
        third_party/xiph/rnnoise/src/rnnoise_data.c
        third_party/xiph/rnnoise/src/rnnoise_tables.c)
target_compile_options(rnnoise PUBLIC
        -Wall -finline-functions -fno-strict-aliasing -O3 -frtti -Wno-unknown-pragmas -funroll-loops -fexceptions -fno-math-errno)
set_target_properties(rnnoise PROPERTIES
        ANDROID_ARM_MODE arm)
target_compile_definitions(rnnoise PRIVATE
        compute_rnn=rnnoise_compute_rnn
        eband20ms=rnnoise_eband20ms
        init_rnnoise=rnnoise_init_rnnoise)
target_compile_definitions(rnnoise PUBLIC
        WEBRTC_HAVE_DCSCTP RTC_DISABLE_TRACE_EVENTS WEBRTC_OPUS_SUPPORT_120MS_PTIME=1 BWE_TEST_LOGGING_COMPILE_TIME_ENABLE=0 ABSL_ALLOCATOR_NOTHROW=1 RTC_ENABLE_VP9 RTC_ENABLE_H265 WEBRTC_POSIX WEBRTC_LINUX WEBRTC_ANDROID WEBRTC_USE_H264 NDEBUG WEBRTC_HAVE_SCTP WEBRTC_APM_DEBUG_DUMP=0 WEBRTC_OPUS_VARIABLE_COMPLEXITY=0 HAVE_NETINET_IN_H WEBRTC_INCLUDE_INTERNAL_AUDIO_DEVICE)
target_include_directories(rnnoise PUBLIC
        third_party/xiph/rnnoise/include)

#libsrtp (the fork's nested cisco/libsrtp v2.8.3 with its one config.h, voip/webrtc/third_party/libsrtp_config: GCM,
#OPENSSL, CPU_CISC, PACKAGE_VERSION). Cold code: -Os.
add_library(srtp STATIC
        voip/webrtc/third_party/libsrtp/crypto/cipher/aes_gcm_ossl.c
        voip/webrtc/third_party/libsrtp/crypto/cipher/aes_icm_ossl.c
        voip/webrtc/third_party/libsrtp/crypto/cipher/cipher.c
        voip/webrtc/third_party/libsrtp/crypto/cipher/cipher_test_cases.c
        voip/webrtc/third_party/libsrtp/crypto/cipher/null_cipher.c
        voip/webrtc/third_party/libsrtp/crypto/hash/auth.c
        voip/webrtc/third_party/libsrtp/crypto/hash/auth_test_cases.c
        voip/webrtc/third_party/libsrtp/crypto/hash/hmac_ossl.c
        voip/webrtc/third_party/libsrtp/crypto/hash/null_auth.c
        voip/webrtc/third_party/libsrtp/crypto/kernel/alloc.c
        voip/webrtc/third_party/libsrtp/crypto/kernel/crypto_kernel.c
        voip/webrtc/third_party/libsrtp/crypto/kernel/err.c
        voip/webrtc/third_party/libsrtp/crypto/kernel/key.c
        voip/webrtc/third_party/libsrtp/crypto/math/datatypes.c
        voip/webrtc/third_party/libsrtp/crypto/replay/rdb.c
        voip/webrtc/third_party/libsrtp/crypto/replay/rdbx.c
        voip/webrtc/third_party/libsrtp/srtp/srtp.c)
target_compile_options(srtp PRIVATE -finline-functions -Os)
set_target_properties(srtp PROPERTIES ANDROID_ARM_MODE arm)
# config.h leaves the platform headers to the build (datatypes.h needs HAVE_NETINET_IN_H for the byte-order functions).
target_compile_definitions(srtp PRIVATE HAVE_CONFIG_H HAVE_NETINET_IN_H HAVE_ARPA_INET_H HAVE_SYS_TYPES_H HAVE_UNISTD_H)
# WebRTC M159's SRTP session uses the cryptex API (RFC 9335).
target_compile_definitions(srtp PUBLIC LIBSRTP_HAVE_CRYPTEX)
target_include_directories(srtp BEFORE PRIVATE voip/webrtc/third_party/libsrtp_config)
target_include_directories(srtp PUBLIC
        voip/webrtc/third_party/libsrtp/include
        voip/webrtc/third_party/libsrtp/crypto/include)
target_include_directories(srtp PRIVATE third_party/boringssl/include)

#sframe (the fork's nested cisco/sframe 6a37f061, the revision WebRTC M159 pins; WebRTC's RtpSender/RtpReceiver link
#it). Its headers include <namespace.h>, which the fork carries (voip/webrtc/third_party/sframe/namespace.h, Chromium's,
#namespace sframe); WebRTC reaches them at third_party/sframe/src/include from the fork's root.
add_library(sframe STATIC
        voip/webrtc/third_party/sframe/src/src/crypto.cpp
        voip/webrtc/third_party/sframe/src/src/crypto_boringssl.cpp
        voip/webrtc/third_party/sframe/src/src/header.cpp
        voip/webrtc/third_party/sframe/src/src/result.cpp
        voip/webrtc/third_party/sframe/src/src/sframe.cpp)
set_target_properties(sframe PROPERTIES CXX_STANDARD 20 CXX_STANDARD_REQUIRED ON CXX_EXTENSIONS OFF ANDROID_ARM_MODE arm)
target_compile_options(sframe PRIVATE -Os)
target_compile_definitions(sframe PRIVATE BORINGSSL)
target_include_directories(sframe PUBLIC
        voip/webrtc/third_party/sframe
        voip/webrtc/third_party/sframe/src/include)
target_include_directories(sframe PRIVATE third_party/boringssl/include)

#tgcalls_tp (cold code, -Os)
add_library(tgcalls_tp STATIC
        voip/webrtc/third_party/rnnoise/src/rnn_vad_weights.cc
        voip/webrtc/third_party/pffft/src/fftpack.c
        voip/webrtc/third_party/pffft/src/pffft.c
)
target_compile_options(tgcalls_tp PUBLIC
        -finline-functions -ffast-math -Os )
set_target_properties(tgcalls_tp PROPERTIES
        ANDROID_ARM_MODE arm)
target_compile_definitions(tgcalls_tp PUBLIC
        WEBRTC_HAVE_DCSCTP RTC_DISABLE_TRACE_EVENTS WEBRTC_OPUS_SUPPORT_120MS_PTIME=1 BWE_TEST_LOGGING_COMPILE_TIME_ENABLE=0 ABSL_ALLOCATOR_NOTHROW=1 HAVE_PTHREAD RTC_ENABLE_VP9 RTC_ENABLE_H265 WEBRTC_POSIX WEBRTC_LINUX WEBRTC_ANDROID WEBRTC_USE_H264 NDEBUG WEBRTC_HAVE_SCTP WEBRTC_APM_DEBUG_DUMP=0 WEBRTC_OPUS_VARIABLE_COMPLEXITY=0 HAVE_NETINET_IN_H HAVE_WEBRTC_VIDEO __ANDROID__ TGVOIP_NO_DSP)
target_include_directories(tgcalls_tp PUBLIC
        ./
        voip
        tgcalls
        tgcalls/tgcalls
        third_party/boringssl/include/
        openssl/include
        voip/webrtc/
        voip/webrtc/third_party/abseil-cpp
)
target_link_libraries(tgcalls_tp PUBLIC srtp)

#tgcalls+webrtc
add_library(tgcalls STATIC
        voip/webrtc/third_party/crc32c/src/src/crc32c_portable.cc
        voip/webrtc/third_party/crc32c/src/src/crc32c.cc
        voip/webrtc/third_party/jni_zero/common_apis.cc
        voip/webrtc/third_party/jni_zero/default_conversions.cc
        voip/webrtc/third_party/jni_zero/java_refs.cc
        voip/webrtc/third_party/jni_zero/jni_zero.cc
        voip/webrtc/third_party/jni_zero/logging.cc
        ${TGCALLS_SOURCES}
        ${WEBRTC_SOURCES}

        # Nanogram: the 18/19 engine (InstanceV2PumpImpl, tgcalls v2wasm) with the reference call core embedded as a
        # WebAssembly module and run by WAMR (Telegram-Android 13.4 no longer registers 18/19; iOS and macOS still do).
        voip/ReferenceCoreEmbedded.cpp
        tgcalls/tgcalls/v2wasm/CallCoreHost.cpp
        tgcalls/tgcalls/v2wasm/CoreGzip.cpp
        tgcalls/tgcalls/v2wasm/HostCompressionService.cpp
        tgcalls/tgcalls/v2wasm/InstanceV2PumpImpl.cpp
        tgcalls/tgcalls/v2wasm/NativeCoreBackend.cpp
        tgcalls/tgcalls/v2wasm/ReferenceCallCore.cpp
        tgcalls/tgcalls/v2wasm/reference_core_factory.cpp
        tgcalls/tgcalls/v2wasm/SignalingFraming.cpp
        tgcalls/tgcalls/v2wasm/VariantCallCore.cpp
        tgcalls/tgcalls/v2wasm/variant_core_factory.cpp
        tgcalls/tgcalls/v2wasm/WamrCoreBackend.cpp
        tgcalls/tgcalls/v2wasm/wasm_module_entry.cpp
)
target_compile_options(tgcalls PUBLIC
        -Wall -finline-functions -ffast-math)
set_target_properties(tgcalls PROPERTIES
        ANDROID_ARM_MODE arm)
target_compile_definitions(tgcalls PUBLIC ${NANOGRAM_WEBRTC_DEFINES})
# Opus DRED (tgcalls group/GroupOpusDred.h): the WebRTC fork's DRED patch and libopus built with DRED and its weights
# compiled in (shared/opus/opus-options.sh, no download). When a call uses it is voip.OpusDred's (the server's keys) and
# tgcalls' (a 1:1 call's audio_dred).
target_compile_definitions(tgcalls PRIVATE TGCALLS_ENABLE_OPUS_DRED=1)
target_include_directories(tgcalls PUBLIC
        ./
        voip
        tgcalls
        tgcalls/tgcalls
        third_party/boringssl/include
        openssl/include
        third_party/xiph/rnnoise/include
        voip/webrtc
        voip/webrtc/third_party/abseil-cpp
        third_party/wamr/core/iwasm/include
        third_party/xiph/opus/include
        third_party/xiph/opus/silk
        third_party/xiph/opus/silk/float
        third_party/xiph/opus/celt
        third_party/xiph/opus
        third_party/libyuv/include
        third_party
        ${NANOGRAM_PREBUILD_DIR}/include/${ANDROID_ABI}
        third_party/libvpx
        third_party/dav1d/include
        voip/webrtc/third_party/crc32c/src/include
        voip/webrtc/third_party/jni_zero
)
# FFmpeg's source root held a VERSION file before n9.1 (FF_VERSION since); on a case-insensitive disk an -I on it
# shadowed libc++'s <version>. Searching it after the system headers keeps <libavcodec/...> working without such a clash.
target_compile_options(tgcalls PUBLIC "-idirafter${CMAKE_CURRENT_SOURCE_DIR}/third_party/ffmpeg")
target_include_directories(tgcalls PUBLIC
        ${NANOGRAM_SHIM_DIR}
        voip/webrtc/nanogram/android-generated)
target_include_directories(tgcalls BEFORE PRIVATE
        ${NANOGRAM_CRC32C_CONFIG_DIR}
        ${NANOGRAM_GEN_DIR})
target_sources(tgcalls PRIVATE ${NANOGRAM_FIELD_TRIALS_HEADER})

if (${ANDROID_ABI} STREQUAL "armeabi-v7a")
    target_sources(tgcalls PRIVATE
            voip/webrtc/common_audio/signal_processing/filter_ar_fast_q12_armv7.S)
    target_compile_definitions(tgcalls PUBLIC
            WEBRTC_ARCH_ARM WEBRTC_ARCH_ARM_V7 WEBRTC_HAS_NEON)
elseif(${ANDROID_ABI} STREQUAL "arm64-v8a")
    target_sources(tgcalls PRIVATE
            voip/webrtc/common_audio/signal_processing/filter_ar_fast_q12.c)
    target_compile_definitions(tgcalls PUBLIC
            WEBRTC_ARCH_ARM64 WEBRTC_HAS_NEON)
else()
    target_sources(tgcalls PRIVATE
            voip/webrtc/common_audio/signal_processing/filter_ar_fast_q12.c)
    # WEBRTC_ENABLE_AVX2 lets rtc_base/cpu_info detect AVX2, so the *_avx2 files below are picked at run time.
    target_compile_definitions(tgcalls PUBLIC
            HAVE_SSE2 WEBRTC_ENABLE_AVX2)
endif()

if (${ANDROID_ABI} STREQUAL "armeabi-v7a" OR ${ANDROID_ABI} STREQUAL "arm64-v8a")
    target_sources(tgcalls PRIVATE
            voip/webrtc/common_audio/fir_filter_neon.cc
            voip/webrtc/common_audio/signal_processing/cross_correlation_neon.c
            voip/webrtc/common_audio/signal_processing/downsample_fast_neon.c
            voip/webrtc/common_audio/signal_processing/min_max_operations_neon.c
            voip/webrtc/common_audio/resampler/sinc_resampler_neon.cc
            voip/webrtc/common_audio/third_party/ooura/fft_size_128/ooura_fft_neon.cc)
else()
    target_sources(tgcalls PRIVATE
            voip/webrtc/common_audio/fir_filter_sse.cc
            voip/webrtc/common_audio/resampler/sinc_resampler_sse.cc
            voip/webrtc/common_audio/third_party/ooura/fft_size_128/ooura_fft_sse2.cc)
    # The fork keeps the AVX2 dispatch (resampler, FIR, AEC3, rnn_vad); these files are compiled with -mavx2 -mfma
    # and picked at run time from the CPU features. (The app used to comment the dispatch out.)
    set(NANOGRAM_AVX2_SOURCES
            voip/webrtc/common_audio/fir_filter_avx2.cc
            voip/webrtc/common_audio/resampler/sinc_resampler_avx2.cc
            voip/webrtc/modules/audio_processing/aec3/adaptive_fir_filter_avx2.cc
            voip/webrtc/modules/audio_processing/aec3/adaptive_fir_filter_erl_avx2.cc
            voip/webrtc/modules/audio_processing/aec3/fft_data_avx2.cc
            voip/webrtc/modules/audio_processing/aec3/matched_filter_avx2.cc
            voip/webrtc/modules/audio_processing/aec3/vector_math_avx2.cc
            voip/webrtc/modules/audio_processing/agc2/rnn_vad/vector_math_avx2.cc)
    target_sources(tgcalls PRIVATE ${NANOGRAM_AVX2_SOURCES})
    set_source_files_properties(${NANOGRAM_AVX2_SOURCES} PROPERTIES COMPILE_OPTIONS "-mavx2;-mfma")
endif()

#voipandroid
add_library(voipandroid STATIC
        tgcalls/tgcalls/platform/android/AndroidInterface.cpp
        tgcalls/tgcalls/platform/android/VideoCameraCapturer.cpp
        tgcalls/tgcalls/platform/android/AndroidContext.cpp
        tgcalls/tgcalls/platform/android/VideoCapturerInterfaceImpl.cpp
        # Telegram's legacy Java/OpenSL ES audio device: Android-only app code since M159, as in Telegram-Android (its
        # Java side is org.webrtc.voiceengine in src/main/java).
        voip/legacy_adm/audio_manager.cc
        voip/legacy_adm/audio_record_jni.cc
        voip/legacy_adm/audio_screen_record_jni.cc
        voip/legacy_adm/audio_merged_screen_record_jni.cc
        voip/legacy_adm/audio_track_jni.cc
        voip/legacy_adm/build_info.cc
        voip/legacy_adm/opensles_common.cc
        voip/legacy_adm/opensles_player.cc
        voip/legacy_adm/opensles_recorder.cc
        voip/legacy_adm/legacy_jvm_android.cc
        voip/legacy_adm/legacy_audio_device_module.cc
        voip/org_telegram_messenger_voip_Instance.cpp
        # Livestream (broadcast) playback: app code since tgcalls dropped its player (Telegram-Android 13.4's files).
        voip/GroupBroadcastCoordinator.cpp
        voip/broadcast/BroadcastAudioClock.cpp
        voip/broadcast/BroadcastAudioCore.cpp
        voip/broadcast/BroadcastAudioLevels.cpp
        voip/broadcast/BroadcastListenerAudio.cpp
        voip/broadcast/BroadcastMediaIO.cpp
        voip/broadcast/AndroidBroadcastAudio.cpp
        voip/broadcast/BroadcastVideoDecoder.cpp
        voip/broadcast/BroadcastPartHeader.cpp
        voip/broadcast/AndroidBroadcastVideo.cpp
        voip/CallAudioDeviceModule.cpp
        ${WEBRTC_ANDROID_SDK_SOURCES}
        voice_enhance_jni.cc
        tgcalls/voice_enhance/voice_enhance.cc
)
target_compile_options(voipandroid PUBLIC
        -Wall -finline-functions -ffast-math -fexceptions)
set_target_properties(voipandroid PROPERTIES
        ANDROID_ARM_MODE arm)
target_compile_definitions(voipandroid PUBLIC ${NANOGRAM_WEBRTC_DEFINES})
target_include_directories(voipandroid PUBLIC
        ./
        third_party/xiph/rnnoise/include
        voip
        tgcalls
        tgcalls/tgcalls
        third_party/boringssl/include
        openssl/include
        voip/webrtc
        ${NANOGRAM_SHIM_DIR}
        third_party/xiph/opus/include
        third_party/xiph/opus/silk
        third_party/xiph/opus/silk/float
        third_party/xiph/opus/celt
        third_party/xiph/opus
        third_party/libyuv/include
        voip/webrtc/third_party/abseil-cpp
        voip/webrtc/third_party/jni_zero
        third_party
        ${NANOGRAM_PREBUILD_DIR}/include/${ANDROID_ABI}
        td/tde2e
        td/tde2e/td/e2e
)
target_compile_options(voipandroid PUBLIC "-idirafter${CMAKE_CURRENT_SOURCE_DIR}/third_party/ffmpeg")
target_include_directories(voipandroid PRIVATE voip/webrtc/nanogram/android-generated)

if (${ANDROID_ABI} STREQUAL "armeabi-v7a")
    target_compile_definitions(voipandroid PUBLIC
            WEBRTC_ARCH_ARM WEBRTC_ARCH_ARM_V7 WEBRTC_HAS_NEON)
elseif(${ANDROID_ABI} STREQUAL "arm64-v8a")
    target_compile_definitions(voipandroid PUBLIC
            WEBRTC_ARCH_ARM64 WEBRTC_HAS_NEON)
elseif(${ANDROID_ABI} STREQUAL "x86")
    target_compile_definitions(voipandroid PUBLIC
            HAVE_SSE2)
elseif(${ANDROID_ABI} STREQUAL "x86_64")
    target_compile_definitions(voipandroid PUBLIC
            HAVE_SSE2)
endif()

# WebRTC M159 and tgcalls are C++20 (the project default is 17).
set_target_properties(tgcalls_tp tgcalls voipandroid PROPERTIES CXX_STANDARD 20 CXX_STANDARD_REQUIRED ON CXX_EXTENSIONS OFF)
target_link_libraries(tgcalls PUBLIC srtp sframe)
target_link_libraries(voipandroid PUBLIC srtp)
