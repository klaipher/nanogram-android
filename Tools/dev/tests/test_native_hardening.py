"""Every C and C++ file the app ships is compiled with the memory-safety hardening: pure Python, no build.

jni/CMakeLists.txt covers what Gradle compiles; prebuild/common.sh names the same flags for the libraries the
prebuild scripts build. Rust parts (the Rust bundle, the widget engine's bridge) need none of them.
"""
import re
import unittest
from pathlib import Path

JNI = Path(__file__).resolve().parents[3] / "TMessagesProj" / "jni"
PREBUILD = JNI / "prebuild"
FLAGS = (
    "-fstack-protector-strong",
    "-ftrivial-auto-var-init=zero",
    "-D_FORTIFY_SOURCE=2",
    "-D_LIBCPP_HARDENING_MODE=_LIBCPP_HARDENING_MODE_FAST",
)
BRANCH_PROTECTION = "-mbranch-protection=standard"
# Each script that compiles C or C++, and how many compile invocations in it take the flags of its ABI.
SCRIPTS = {
    "build_boringssl.sh": 2,
    "build_dav1d.sh": 1,
    "build_ffmpeg.sh": 1,
    "build_libvpx.sh": 1,
    "build_openh264.sh": 1,
    "build_opus.sh": 1,
    "build_tdlib.sh": 2,
}
# Codec libraries, where automatic arrays over 256 bytes stay uninitialised (common.sh gives the measured cost).
CODECS = {"build_ffmpeg.sh", "build_libvpx.sh", "build_opus.sh"}
RUST_ONLY = {"build_rust_bundle.sh", "build_twidget_rust.sh", "build_wallet_engine.sh", "build_all.sh", "common.sh"}


class NativeHardening(unittest.TestCase):
    def test_cmake_names_every_flag_after_replacing_the_toolchain_flags(self):
        cmake = (JNI / "CMakeLists.txt").read_text()
        flags = re.search(r'^set\(NANOGRAM_HARDENING "([^"]*)"\)', cmake, re.M)
        self.assertIsNotNone(flags)
        for flag in FLAGS + ("-Werror=format-security",):
            self.assertIn(flag, flags.group(1).split())
        for language in ("C", "CXX"):
            line = 'set(CMAKE_%s_FLAGS "${CMAKE_%s_FLAGS} ${NANOGRAM_HARDENING}")' % (language, language)
            self.assertIn(line, cmake)
            # Nothing may replace the variable afterwards and drop them again.
            later = cmake[cmake.index(line) + len(line):]
            for value in re.findall(r'set\(CMAKE_%s_FLAGS "([^"]*)"\)' % language, later):
                self.assertIn("${CMAKE_%s_FLAGS}" % language, value)
        self.assertRegex(cmake, r'if \(ANDROID_ABI STREQUAL "arm64-v8a"\)\n\s+set\(NANOGRAM_HARDENING "\$\{NANOGRAM_HARDENING\} %s"\)' % BRANCH_PROTECTION)

    def test_common_sh_gives_the_same_flags(self):
        common = (PREBUILD / "common.sh").read_text()
        body = re.search(r"^nanogram_hardening_cflags\(\) \{\n(.*?)^\}", common, re.S | re.M).group(1)
        for flag in FLAGS:
            self.assertIn(flag, body)
        self.assertIn('[[ "$1" == "arm64-v8a" ]] && flags+=" %s"' % BRANCH_PROTECTION, body)

    def test_every_c_and_cpp_prebuild_script_uses_them(self):
        self.assertEqual({p.name for p in PREBUILD.glob("*.sh")}, set(SCRIPTS) | RUST_ONLY,
                         "a new prebuild script: give it the flags, or list it as Rust only")
        for name, count in SCRIPTS.items():
            text = (PREBUILD / name).read_text()
            call = '$(nanogram_hardening_cflags "$abi"%s)' % (" codec" if name in CODECS else "")
            self.assertEqual(text.count(call), count, name)

    def test_only_codecs_leave_large_arrays_uninitialised(self):
        common = (PREBUILD / "common.sh").read_text()
        self.assertIn('[[ "${2:-}" == codec ]] && flags+=" -ftrivial-auto-var-init-max-size=256"', common)
        self.assertNotIn("max-size", (JNI / "CMakeLists.txt").read_text())

    def test_an_empty_signaling_packet_is_not_indexed(self):
        # libc++'s fast hardening checks element access: the packet's vector is built from the range.
        text = (JNI / "voip" / "org_telegram_messenger_voip_Instance.cpp").read_text()
        body = text.split("NativeInstance_onSignalingDataReceive", 1)[1].split("\n}", 1)[0]
        self.assertIn("std::vector<uint8_t>(valueBytes, valueBytes + size)", body)
        self.assertNotIn("array[0]", re.sub(r"//.*", "", body))

    def test_16_kib_pages(self):
        cmake = (JNI / "CMakeLists.txt").read_text()
        for target in ("${NATIVE_LIB}", "twidget"):
            self.assertIn('target_link_options(%s PRIVATE "-Wl,-z,max-page-size=16384")' % target, cmake)


if __name__ == "__main__":
    unittest.main()
