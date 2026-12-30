"""Guards for build_ffmpeg.sh against the pinned FFmpeg (jni/third_party/ffmpeg): pure Python, no build."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FFMPEG = ROOT / "TMessagesProj" / "jni" / "third_party" / "ffmpeg"
BUILD_FFMPEG = (ROOT / "TMessagesProj" / "jni" / "prebuild" / "build_ffmpeg.sh").read_text()

# Where FFmpeg registers each kind of component that configure's --enable-<kind>=<name> selects.
REGISTRIES = {
    "decoder": "libavcodec/allcodecs.c",
    "encoder": "libavcodec/allcodecs.c",
    "parser": "libavcodec/parsers.c",
    "bsf": "libavcodec/bitstream_filters.c",
    "demuxer": "libavformat/allformats.c",
    "muxer": "libavformat/allformats.c",
    "protocol": "libavformat/protocols.c",
}


# ignored: a checkout without submodules has no FFmpeg sources; ng check builds need them anyway.
@unittest.skipUnless((FFMPEG / "ffbuild" / "version.sh").is_file(), "the FFmpeg submodule is not checked out")
class FfmpegVersionFile(unittest.TestCase):
    """The patched copy has no .git, so the version comes from the release file that ffbuild/version.sh reads."""

    def setUp(self):
        match = re.search(r'^version=\$\(cd "\$1" && cat (\w+)', (FFMPEG / "ffbuild" / "version.sh").read_text(), re.M)
        self.assertIsNotNone(match, "ffbuild/version.sh no longer reads a release file")
        self.name = match.group(1)

    def test_the_fork_ships_the_file_version_sh_reads(self):
        self.assertTrue((FFMPEG / self.name).is_file(), self.name)

    def test_the_script_reads_and_writes_that_file(self):
        for expected in ('cat "$source_dir/%s"' % self.name, '> "$destination/%s"' % self.name):
            self.assertTrue(expected in BUILD_FFMPEG, expected)
        for other in ("VERSION", "FF_VERSION"):
            if other != self.name:
                for stale in ('"$destination/%s"' % other, '"$source_dir/%s"' % other):
                    self.assertFalse(stale in BUILD_FFMPEG, stale)

    def test_local_patches_still_mark_the_version(self):
        self.assertTrue('version+="-tg$patch_count"' in BUILD_FFMPEG)


# ignored: a checkout without submodules has no FFmpeg sources; ng check builds need them anyway.
@unittest.skipUnless((FFMPEG / "configure").is_file(), "the FFmpeg submodule is not checked out")
class FfmpegComponents(unittest.TestCase):
    def test_every_selected_component_exists_in_the_pinned_ffmpeg(self):
        selected = re.findall(r"--enable-(%s)=([a-z0-9_,]+)" % "|".join(REGISTRIES), BUILD_FFMPEG)
        self.assertGreater(len(selected), 20)
        for kind, names in selected:
            registry = (FFMPEG / REGISTRIES[kind]).read_text()
            for name in filter(None, names.split(",")):
                self.assertRegex(registry, r"\bff_%s_%s\b" % (name, kind), "%s %s" % (kind, name))


if __name__ == "__main__":
    unittest.main()
