"""Check the submodule gate and native library configuration without building the app."""
import os
from pathlib import Path
import subprocess
import tempfile
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[3]


class BuildEntrypointsTests(unittest.TestCase):
    def test_pin_check_resolves_git_in_the_nested_repository(self):
        with tempfile.TemporaryDirectory() as directory:
            checkout = Path(directory).resolve()
            nested = checkout / "shared"
            env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
            for path in (checkout, nested):
                subprocess.run(["git", "init", "-q", str(path)], env=env, check=True)
            (nested / "check_shared.py").write_text(
                "from pathlib import Path\n"
                "import subprocess\n"
                "here = Path(__file__).resolve().parent\n"
                "actual = subprocess.check_output(['git', '-C', str(here), 'rev-parse', '--show-toplevel'], text=True)\n"
                "assert Path(actual.strip()).resolve() == here, actual\n"
                "(here / 'verified').touch()\n"
            )
            env.update(GIT_DIR=str(checkout / ".git"), GIT_WORK_TREE=str(checkout),
                       GIT_INDEX_FILE=str(checkout / ".git" / "index"))
            result = subprocess.run(["sh", str(ROOT / "Tools/git-hooks/pre-push")], cwd=checkout,
                                    env=env, input="", capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((nested / "verified").is_file())

    def test_boringssl_prebuild_only_configures_linked_libraries(self):
        text = (ROOT / "TMessagesProj/jni/prebuild/build_boringssl.sh").read_text()
        configure, build = text.split('"$CMAKE_BIN" --build', 1)
        self.assertIn("-DBUILD_TESTING=OFF", configure)
        self.assertIn("--target crypto ssl", build)
        for library in ("libcrypto.a", "libssl.a"):
            self.assertIn(f'finalize_archive "$abi_out/{library}"', build)

    def test_wallet_and_bundle_match_the_engine_ffi_version(self):
        jni = ROOT / "TMessagesProj/jni"
        engine = tomllib.loads((jni / "wallet-engine/Cargo.toml").read_text())
        version = engine["dependencies"]["uniffi"]
        generator = tomllib.loads((jni / "wallet-engine/bindgen/cpp/Cargo.toml").read_text())
        deps = generator["workspace"]["dependencies"]
        self.assertEqual(deps["uniffi"], version)
        self.assertEqual(deps["uniffi_bindgen"]["version"], version)
        wrapper = tomllib.loads((jni / "gram-wallet/Cargo.toml").read_text())
        self.assertEqual(wrapper["dependencies"]["uniffi"], version)
        for crate in ("gram-wallet", "rust-bundle"):
            lock = tomllib.loads((jni / crate / "Cargo.lock").read_text())
            self.assertEqual([p["version"] for p in lock["package"] if p["name"] == "uniffi"],
                             [version.removeprefix("=")], crate)

    def test_openh264_version_is_read_from_the_source_checkout(self):
        text = (ROOT / "TMessagesProj/jni/prebuild/build_openh264.sh").read_text()
        self.assertIn('git -C "$OPENH264_SRC" rev-parse --absolute-git-dir', text)
        self.assertIn('export GIT_WORK_TREE=', text)
        self.assertIn('export GIT_DIR=', text)
        self.assertIn('--exclude=.git', text)

    def test_unavailable_audio_parsers_do_not_update_the_average(self):
        text = (ROOT / "TMessagesProj/jni/third_party/ffmpeg/libavcodec/aac_ac3_parser.c").read_text()
        parsers = text.split('if (got_frame) {', 1)[1].split('s->frame_number++;', 1)[0]
        for name in ("AC3", "AAC"):
            block = parsers.split("#if CONFIG_" + name + "_PARSER", 1)[1].split("#endif", 1)[0]
            enabled, separator, disabled = block.partition("#else")
            self.assertIn("bit_rate = hdr.bit_rate;", enabled)
            self.assertTrue(separator, name)
            self.assertEqual(disabled.strip(), "return i;", name)

    def test_dav1d_uses_the_pinned_meson(self):
        pins = (ROOT / "Tools/dev/toolchain.properties").read_text()
        launcher = (ROOT / "Tools/dev/ng").read_text()
        self.assertRegex(pins, r"(?m)^meson=[0-9]+[.][0-9]+[.][0-9]+$")
        self.assertIn('"MESON_VERSION": TC["meson"]', launcher)

    def test_tdlib_host_links_keep_object_flags_on_the_device_only(self):
        script = (ROOT / "TMessagesProj/jni/prebuild/build_tdlib.sh").read_text()
        host, device = script.split("for abi in $ABIS; do", 1)
        for policy in ("CMP0156", "CMP0179"):
            self.assertIn(f"-DCMAKE_POLICY_DEFAULT_{policy}=NEW", host)
        for language in ("C", "CXX"):
            flags = "CMAKE_REPRO_" + language + "_FLAGS"
            self.assertIn("${" + flags + "//-fno-ident/}", host)
            self.assertIn("$" + flags + " $(nanogram_hardening_cflags", device)
