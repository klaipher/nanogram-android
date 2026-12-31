"""Check the submodule gate and native library configuration without building the app."""
import os
from pathlib import Path
import subprocess
import tempfile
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
