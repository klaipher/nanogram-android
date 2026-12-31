cmake_minimum_required(VERSION 3.16)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

set(CMAKE_CXX_FLAGS "-DANDROID -g")
set(CMAKE_C_FLAGS "-std=c11 -DANDROID -D_LARGEFILE_SOURCE=1 -g")
# Nanogram: upstream's two switches for C, moved here from the flags above so that the main library can leave them out
# for our files.
# ignored: upstream and vendored C only; the C files with lines of ours print their warnings (end of this file).
set(NANOGRAM_UPSTREAM_C_OPTIONS -w -Wno-error=implicit-function-declaration)
add_compile_options("$<$<COMPILE_LANGUAGE:C>:${NANOGRAM_UPSTREAM_C_OPTIONS}>")
set(CMAKE_ASM_FLAGS "${CFLAGS} -x assembler-with-cpp")
# Nanogram: release uses ThinLTO for all C and C++ code (parallel, cached between builds, close to full LTO in
# speed and size); debug skips LTO so native rebuilds and links stay fast.
if (CMAKE_BUILD_TYPE STREQUAL "Debug")
    set(NANOGRAM_LTO "")
    set(NANOGRAM_LTO_LINK "")
else()
    set(NANOGRAM_LTO "-flto=thin")
    # Shared cache outside .cxx/<hash> (Tools/dev/ng passes it) so it survives configuration changes and worktrees;
    # lld keys entries by module and flags hash. Falls back to the binary dir when unset.
    if (NANOGRAM_THINLTO_CACHE_DIR)
        set(NANOGRAM_THINLTO_CACHE "${NANOGRAM_THINLTO_CACHE_DIR}")
    else()
        set(NANOGRAM_THINLTO_CACHE "${CMAKE_BINARY_DIR}/thinlto-cache")
    endif()
    set(NANOGRAM_LTO_LINK "-flto=thin -Wl,--thinlto-cache-dir=${NANOGRAM_THINLTO_CACHE} -Wl,--thinlto-cache-policy=cache_size_bytes=2g")
endif()
set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -ffunction-sections -fdata-sections -fvisibility=hidden ${NANOGRAM_LTO}")
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -ffunction-sections -fdata-sections -fvisibility=hidden -fvisibility-inlines-hidden ${NANOGRAM_LTO}")
set(CMAKE_SHARED_LINKER_FLAGS "${CMAKE_SHARED_LINKER_FLAGS} ${NANOGRAM_LTO_LINK} -Wl,--gc-sections -Wl,--icf=safe -Wl,-Bsymbolic")

# Nanogram: memory-safety hardening for every C and C++ file CMake compiles here. The flags are all named here, because
# the two `set` lines at the top of this file replace the NDK toolchain's CMAKE_C_FLAGS and CMAKE_CXX_FLAGS.
# Automatic variables start zeroed, libc++ traps on out-of-bounds container access in constant time (the flags iOS and
# macOS set), and arm64 signs return addresses and marks branch targets (PAC and BTI are no-ops on ARMv8.0). The
# prebuilt libraries take the same from prebuild/common.sh (Tools/dev/tests/test_native_hardening.py).
set(NANOGRAM_HARDENING "-fstack-protector-strong -ftrivial-auto-var-init=zero -D_FORTIFY_SOURCE=2 -D_LIBCPP_HARDENING_MODE=_LIBCPP_HARDENING_MODE_FAST -Wformat -Werror=format-security")
if (ANDROID_ABI STREQUAL "arm64-v8a")
    set(NANOGRAM_HARDENING "${NANOGRAM_HARDENING} -mbranch-protection=standard")
    set(CMAKE_ASM_FLAGS "${CMAKE_ASM_FLAGS} -mbranch-protection=standard")
endif()
set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} ${NANOGRAM_HARDENING}")
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} ${NANOGRAM_HARDENING}")

# Nanogram: compiler cache (Tools/dev/ng passes it) and prebuilt libraries from the content-addressed cache.
if (NANOGRAM_CCACHE)
    set(CMAKE_C_COMPILER_LAUNCHER ${NANOGRAM_CCACHE})
    set(CMAKE_CXX_COMPILER_LAUNCHER ${NANOGRAM_CCACHE})
    set(CMAKE_ASM_COMPILER_LAUNCHER ${NANOGRAM_CCACHE})
endif()
# The prebuilt static libraries and generated headers exist only in the content-addressed cache that `Tools/dev/ng
# prebuild` fills; there is no committed fallback (upstream's jni/prebuild/lib and include were removed on purpose).
if (NOT NANOGRAM_PREBUILD_DIR OR NOT EXISTS "${NANOGRAM_PREBUILD_DIR}/COMPLETE")
    message(FATAL_ERROR "nanogramPrebuildDir is missing or incomplete (NANOGRAM_PREBUILD_DIR='${NANOGRAM_PREBUILD_DIR}'): run Tools/dev/ng prebuild / build; it builds the native libraries into ~/.cache/nanogram-android/prebuild/<key> and passes -PnanogramPrebuildDir to Gradle")
endif()

if (${ANDROID_ABI} STREQUAL "armeabi-v7a" OR ${ANDROID_ABI} STREQUAL "arm64-v8a")
    enable_language(ASM)
else()
    enable_language(ASM_NASM)
endif()

set(CAN_COMPILE_SME FALSE CACHE INTERNAL "Disable libyuv SME" FORCE)
add_subdirectory(
        third_party/libyuv
        ${CMAKE_CURRENT_BINARY_DIR}/libyuv
        EXCLUDE_FROM_ALL)

# Abseil: d9b93ccc (Chromium's WebRTC M159 roll), the fork's nested submodule (voip/webrtc/third_party/abseil-cpp), the
# same commit iOS and macOS build. WebRTC M159 needs C++20 and absl picks its std:: aliases by the language level, so it
# is built as C++20 too (as Telegram-Android 13.4 does).
set(CMAKE_CXX_STANDARD 20)
set(ABSL_PROPAGATE_CXX_STD ON)
set(ABSL_BUILD_TESTING OFF)
set(ABSL_ENABLE_INSTALL OFF)
# NDEBUG in every build type, as WebRTC and tgcalls are compiled (voip/CMakeLists.txt): absl's containers change their
# behaviour by NDEBUG (raw_hash_set's kIsDebug), so its compiled part must agree with the inline code in WebRTC, or a
# Debug build corrupts hash tables (Telegram-Android 13.4 saw a crash in WebRtcVoiceEngine::RegisterSendChannel).
get_directory_property(ABSL_SAVED_COMPILE_DEFINITIONS COMPILE_DEFINITIONS)
add_compile_definitions(NDEBUG)
add_subdirectory(
        voip/webrtc/third_party/abseil-cpp
        ${CMAKE_CURRENT_BINARY_DIR}/absl
        EXCLUDE_FROM_ALL)
set_directory_properties(PROPERTIES COMPILE_DEFINITIONS "${ABSL_SAVED_COMPILE_DEFINITIONS}")
set(CMAKE_CXX_STANDARD 17)

add_library(webrtc_absl INTERFACE)
target_link_libraries(webrtc_absl INTERFACE
        absl::base
        absl::strings
        absl::str_format
        absl::cord
        absl::synchronization
        absl::time
        absl::status
        absl::statusor
        absl::hash
        absl::flat_hash_map
        absl::flat_hash_set
        absl::flags
        absl::flags_parse
        absl::random_random
        absl::random_distributions
        absl::crc32c
        absl::log
        absl::check
)

add_library(avutil STATIC IMPORTED)
set_target_properties(avutil PROPERTIES IMPORTED_LOCATION ${NANOGRAM_PREBUILD_DIR}/lib/${ANDROID_ABI}/libavutil.a)

add_library(avformat STATIC IMPORTED)
set_target_properties(avformat PROPERTIES IMPORTED_LOCATION ${NANOGRAM_PREBUILD_DIR}/lib/${ANDROID_ABI}/libavformat.a)

add_library(avcodec STATIC IMPORTED)
set_target_properties(avcodec PROPERTIES IMPORTED_LOCATION ${NANOGRAM_PREBUILD_DIR}/lib/${ANDROID_ABI}/libavcodec.a)

add_library(swresample STATIC IMPORTED)
set_target_properties(swresample PROPERTIES IMPORTED_LOCATION ${NANOGRAM_PREBUILD_DIR}/lib/${ANDROID_ABI}/libswresample.a)

add_library(swscale STATIC IMPORTED)
set_target_properties(swscale PROPERTIES IMPORTED_LOCATION ${NANOGRAM_PREBUILD_DIR}/lib/${ANDROID_ABI}/libswscale.a)

add_library(crypto STATIC IMPORTED)
set_target_properties(crypto PROPERTIES IMPORTED_LOCATION ${NANOGRAM_PREBUILD_DIR}/lib/${ANDROID_ABI}/libcrypto.a)

add_library(ssl STATIC IMPORTED)
set_target_properties(ssl PROPERTIES IMPORTED_LOCATION ${NANOGRAM_PREBUILD_DIR}/lib/${ANDROID_ABI}/libssl.a)


#aesige
#add_library(aesige STATIC openssl/aes_ige.c)
#target_compile_options(aesige PUBLIC -Wall -frtti -finline-functions -ffast-math -Oz)
#target_include_directories(aesige PUBLIC third_party/boringssl/include openssl/include)
#target_link_libraries(aesige crypto)


add_library(libvpx STATIC IMPORTED)
set_target_properties(libvpx PROPERTIES IMPORTED_LOCATION ${NANOGRAM_PREBUILD_DIR}/lib/${ANDROID_ABI}/libvpx.a)

add_library(libdav1d STATIC IMPORTED)
set_target_properties(libdav1d PROPERTIES IMPORTED_LOCATION ${NANOGRAM_PREBUILD_DIR}/lib/${ANDROID_ABI}/libdav1d.a)

add_library(libopus STATIC IMPORTED)
set_target_properties(libopus PROPERTIES IMPORTED_LOCATION ${NANOGRAM_PREBUILD_DIR}/lib/${ANDROID_ABI}/libopus.a)

add_library(tde2e STATIC IMPORTED)
set_target_properties(tde2e PROPERTIES IMPORTED_LOCATION ${NANOGRAM_PREBUILD_DIR}/lib/${ANDROID_ABI}/libtde2e.a)

add_library(tdutils STATIC IMPORTED)
set_target_properties(tdutils PROPERTIES IMPORTED_LOCATION ${NANOGRAM_PREBUILD_DIR}/lib/${ANDROID_ABI}/libtdutils.a)

add_subdirectory(
        prisma
        ${CMAKE_CURRENT_BINARY_DIR}/prisma
        EXCLUDE_FROM_ALL)

#tgnet
add_library(tgnet STATIC
        openssl/aes_ige.c
        tgnet/ApiScheme.cpp
        tgnet/BuffersStorage.cpp
        tgnet/ByteArray.cpp
        tgnet/ByteStream.cpp
        tgnet/Connection.cpp
        tgnet/ConnectionSession.cpp
        tgnet/ConnectionsManager.cpp
        tgnet/TLSHello.cpp
        tgnet/ConnectionSocket.cpp
        tgnet/Datacenter.cpp
        tgnet/EventObject.cpp
        tgnet/FileLog.cpp
        tgnet/MTProtoScheme.cpp
        tgnet/NativeByteBuffer.cpp
        tgnet/Request.cpp
        tgnet/Timer.cpp
        tgnet/TLObject.cpp
        tgnet/ProxyCheckInfo.cpp
        tgnet/Handshake.cpp
        tgnet/Config.cpp
        tgnet/EngineHost.cpp
        tgnet/ConnectionsManagerEngine.cpp)
# Nanogram: -O2 for code that runs per message, per file chunk and per frame (was -Oz).
target_compile_options(tgnet PUBLIC
        -Wall -frtti -finline-functions -ffast-math -fhonor-infinities -fhonor-nans -O2)
set_target_properties(tgnet PROPERTIES
        ANDROID_ARM_MODE arm)
target_compile_definitions(tgnet PUBLIC
        HAVE_PTHREAD)
target_include_directories(tgnet PUBLIC
        third_party/boringssl/include
        openssl/include
        ${NANOGRAM_PREBUILD_DIR}/include)
# Every Rust library as one prebuilt static archive (prebuild/build_rust_bundle.sh, into the prebuild cache): tlottie, tinyasr, tinylid,
# Wallet Engine (gram-wallet), the MTProto engine and the widgets' client share (twidget_client) over a single copy of
# the Rust standard library. The engine runs
# tgnet's sessions in engine mode (tgnet/EngineHost.h), chosen by the debug switch SharedConfig.mtprotoRustEngine.
add_library(tgrust STATIC IMPORTED)
set_target_properties(tgrust PROPERTIES
        IMPORTED_LOCATION ${NANOGRAM_PREBUILD_DIR}/lib/${ANDROID_ABI}/libtgrust.a)
target_link_libraries(tgnet
        crypto
        tgrust)

# Wallet Engine: the generated UniFFI C++20 wrapper (prebuild/build_wallet_engine.sh) over its scaffolding in tgrust.
set(WALLET_ENGINE_INCLUDE_DIR ${NANOGRAM_PREBUILD_DIR}/include/wallet-engine)

add_library(wallet_engine_cpp STATIC
        ${WALLET_ENGINE_INCLUDE_DIR}/wallet_engine.cpp
        ${WALLET_ENGINE_INCLUDE_DIR}/gram_wallet.cpp)
# Keep C++20 local: the legacy JNI sources build as C++17.
# Any new source that includes wallet_engine.hpp must also opt into C++20.
target_compile_features(wallet_engine_cpp PRIVATE cxx_std_20)
# Keep unused bindings discardable even when voip resets CMAKE_CXX_FLAGS below.
target_compile_options(wallet_engine_cpp PRIVATE -ffunction-sections -fdata-sections)
target_include_directories(wallet_engine_cpp PUBLIC ${WALLET_ENGINE_INCLUDE_DIR})
target_link_libraries(wallet_engine_cpp PUBLIC tgrust dl m)

# Compile the JNI bridge as C++20 without changing the legacy JNI sources.
# An object library keeps its JNI entry points in the existing tmessages .so.
add_library(wallet_engine_jni OBJECT wallet/WalletEngineBridge.cpp wallet/GramWalletAdapter.cpp)
target_compile_features(wallet_engine_jni PRIVATE cxx_std_20)
set_target_properties(wallet_engine_jni PROPERTIES POSITION_INDEPENDENT_CODE ON)
target_link_libraries(wallet_engine_jni PRIVATE wallet_engine_cpp)

#sqlite (klaipher/sqlcipher-amalgamation, SQLCipher 4.22.0 on SQLite 3.55.0: one source for iOS, macOS and Android)
# Built without the SQLCipher codec (no SQLITE_HAS_CODEC): Android never sets a key, and SQLCipher 4.22's OpenSSL provider
# needs OpenSSL 3 (EVP_MAC) that BoringSSL lacks. The amalgamation is then plain SQLite 3.55.0. SQLITE_DQS=0 and
# SQLITE_OMIT_DEPRECATED stay off: Java code relies on legacy behaviour.
add_library(sqlite STATIC
        third_party/sqlite/sqlite3.c)
target_compile_options(sqlite PUBLIC
        -fno-strict-aliasing -O2)
set_target_properties(sqlite PROPERTIES
        ANDROID_ARM_MODE arm)
target_compile_definitions(sqlite PRIVATE
        SQLITE_THREADSAFE=1
        SQLITE_TEMP_STORE=2
        SQLITE_OMIT_LOAD_EXTENSION
        HAVE_USLEEP=1
        NDEBUG=1)
target_include_directories(sqlite PUBLIC
        third_party/sqlite/headers)
target_compile_definitions(sqlite PUBLIC
        NULL=0 SOCKLEN_T=socklen_t LOCALE_NOT_USED ANDROID_NDK DISABLE_IMPORTGL AVOID_TABLES ANDROID_TILE_BASED_DECODE HAVE_STRCHRNUL=0 ANDROID_ARMV6_IDCT)

#voip
include(${CMAKE_HOME_DIRECTORY}/voip/CMakeLists.txt)

set(NATIVE_LIB "tmessages.49")

#tmessages
add_library(${NATIVE_LIB} SHARED
        jni.c
        audio.c
        webm_encoder.c
        image.cpp
        intro/IntroRenderer.c
        SqliteWrapper.cpp
        utilities.cpp
        gifvideo.cpp
        lottie.cpp
        TgNetWrapper.cpp
        ffmpeg_jni.cc
        fast-edge.cpp
        genann.c
        secureid_ocr.cpp
        tde2e/bridge.cpp
        tests.cpp
)
# Only NANOGRAM_UPSTREAM_C_OPTIONS so far; the C sources that keep them get them one by one at the end.
set_target_properties(${NATIVE_LIB} PROPERTIES COMPILE_OPTIONS "")

# HTML widgets are libtwidget.so, apart from the client library: the isolated engine process loads only it
# (WidgetEngineService), the client never does. What the client needs of the same code (the gesture policy, the CPU
# filter pass; no widget code reaches either) is Rust in tgrust, with its JNI in the client library
# (twidget_client_sources).
include(twidget/twidget.cmake)
add_library(twidget SHARED twidget/twidget-onload.cpp twidget/twidget-seccomp.cpp)
twidget_target_sources(twidget)
twidget_client_sources(${NATIVE_LIB})
target_link_options(twidget PRIVATE "-Wl,-z,max-page-size=16384")
# android+relr: RELR for relative relocations plus APS2 for the rest (loader support since API 30; minSdk 31). Non-Debug only, as before.
target_link_options(twidget PRIVATE "$<$<NOT:$<CONFIG:Debug>>:-Wl,--pack-dyn-relocs=android+relr>")
target_link_options(twidget PRIVATE "-Wl,--version-script=${CMAKE_CURRENT_SOURCE_DIR}/twidget/exports.map")

# [DICTATION] tinylid: spoken language identification (Rust, C API) — JNI bridge; the library is in the prebuilt tgrust
target_sources(${NATIVE_LIB} PRIVATE tinylid_jni.c)
# [DICTATION] tinyasr: speech recognition for en / ru / uk (Rust, C API) — JNI bridge; the library is in the prebuilt tgrust
target_sources(${NATIVE_LIB} PRIVATE tinyasr_jni.c)

# Compile JNI directly into the shared library so archive extraction cannot drop its exports.
set(PRISMA_BRIDGE_SOURCES
        "${CMAKE_CURRENT_SOURCE_DIR}/prisma/bridge/PrismaEngine.cpp"
        "${CMAKE_CURRENT_SOURCE_DIR}/prisma/bridge/PrismaJni.cpp")
target_sources(${NATIVE_LIB} PRIVATE ${PRISMA_BRIDGE_SOURCES})
target_include_directories(${NATIVE_LIB} PRIVATE
        "${CMAKE_CURRENT_SOURCE_DIR}/prisma/bridge")
set_property(SOURCE ${PRISMA_BRIDGE_SOURCES} APPEND PROPERTY
        COMPILE_OPTIONS -fexceptions -frtti)
set_property(SOURCE ${PRISMA_BRIDGE_SOURCES} APPEND PROPERTY
        COMPILE_DEFINITIONS BOOST_REGEX_STANDALONE)

target_compile_options(${NATIVE_LIB} PUBLIC
        -ffast-math -fhonor-infinities -fhonor-nans -O2 -funroll-loops -fno-strict-aliasing -fno-math-errno)

target_compile_definitions(${NATIVE_LIB} PUBLIC
        BSD=1 NULL=0 SOCKLEN_T=socklen_t ANDROID_NDK DISABLE_IMPORTGL AVOID_TABLES ANDROID_TILE_BASED_DECODE __STDC_CONSTANT_MACROS ANDROID_ARMV6_IDCT OPUS_BUILD USE_ALLOCA restrict= __EMX__ LOCALE_NOT_USED HAVE_LRINT HAVE_LRINTF)

target_sources(${NATIVE_LIB} PRIVATE

        third_party/xiph/opusfile/src/info.c
        third_party/xiph/opusfile/src/internal.c
        third_party/xiph/opusfile/src/opusfile.c
        third_party/xiph/opusfile/src/stream.c
        third_party/xiph/ogg/src/bitwise.c
        third_party/xiph/ogg/src/framing.c)

target_include_directories(${NATIVE_LIB} PUBLIC
        third_party/xiph/opus/include
        third_party/xiph/opus/silk
        third_party/xiph/opus/silk/float
        third_party/xiph/opus/celt
        third_party/xiph/opus
        third_party/xiph/opusfile/include
        third_party/xiph/ogg/include
        third_party/libyuv/include
        voip/webrtc/third_party/abseil-cpp
        third_party/boringssl/include
        openssl/include
        ${NANOGRAM_PREBUILD_DIR}/include/${ANDROID_ABI}
        third_party/libvpx
        third_party/dav1d/include
        emoji
        exoplayer/include
        intro
        tlottie/include
        tinylid/include
        ${NANOGRAM_PREBUILD_DIR}/include/tinyasr
        tgcalls/
        webrtc/
        td/tde2e
        td/tde2e/td/e2e
)
# FFmpeg's source root held a VERSION file before n9.1 (FF_VERSION since); on a case-insensitive disk an -I on it
# shadowed libc++'s <version>. Searching it after the system headers keeps <libavcodec/...> working without such a clash.
target_compile_options(${NATIVE_LIB} PUBLIC "-idirafter${CMAKE_CURRENT_SOURCE_DIR}/third_party/ffmpeg")

# The linker map next to the library, for shared/opus/check-link-map.sh --osce (the OSCE weights are static arrays that a stripped
# library no longer shows; the object names in the map do): sh shared/opus/check-link-map.sh --osce <ABI build dir>/${NATIVE_LIB}.map
target_link_options(${NATIVE_LIB} PRIVATE "-Wl,-Map=${CMAKE_CURRENT_BINARY_DIR}/${NATIVE_LIB}.map")
target_link_options(${NATIVE_LIB} PRIVATE "-Wl,-z,max-page-size=16384")
target_link_options(${NATIVE_LIB} PRIVATE "-Wl,-z,common-page-size=16384")
target_link_options(${NATIVE_LIB} PRIVATE "$<$<NOT:$<CONFIG:Debug>>:-Wl,--pack-dyn-relocs=android+relr>")
target_link_options(${NATIVE_LIB} PRIVATE "-Wl,--version-script=${CMAKE_CURRENT_SOURCE_DIR}/exports.map")

# Interface options of linked targets (rnnoise -O3, tgcalls_tp -Os) are appended after the target's own, so the last -O
# wins; source-level options come after those, which makes -O2 effective for the main library.
get_target_property(NATIVE_LIB_SOURCES ${NATIVE_LIB} SOURCES)
set_property(SOURCE ${NATIVE_LIB_SOURCES} APPEND PROPERTY COMPILE_OPTIONS -O2)
set(NATIVE_LIB_UPSTREAM_C ${NATIVE_LIB_SOURCES})
list(FILTER NATIVE_LIB_UPSTREAM_C INCLUDE REGEX "\\.c$")
list(REMOVE_ITEM NATIVE_LIB_UPSTREAM_C audio.c tinyasr_jni.c)
# Every C source without a line of ours.
set_property(SOURCE ${NATIVE_LIB_UPSTREAM_C} APPEND PROPERTY COMPILE_OPTIONS ${NANOGRAM_UPSTREAM_C_OPTIONS})
target_link_libraries(${NATIVE_LIB}
        -Wl,--whole-archive rnnoise openh264 voipandroid -Wl,--no-whole-archive
        webrtc_absl
        tgcalls
        tgcalls_tp
        tgnet
        prisma
        tgrust
        wallet_engine_jni
        wallet_engine_cpp
        sqlite
        swscale
        avformat
        avcodec
        swresample
        libvpx
        libdav1d
        libopus
        tde2e
        tdutils
        yuv
        avutil
        ssl
        crypto
        jnigraphics
        log
        z
        GLESv2
        EGL
        android
        OpenSLES
        cpufeatures)

#if (${ANDROID_ABI} STREQUAL "x86" OR ${ANDROID_ABI} STREQUAL "x86_64")
#    target_link_libraries(${NATIVE_LIB}
#            -Wl,--whole-archive vpxasm -Wl,--no-whole-archive
#            c)
#endif()

include(AndroidNdkModules)
android_ndk_import_module_cpufeatures()
