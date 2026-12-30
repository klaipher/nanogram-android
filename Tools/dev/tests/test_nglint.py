import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
# ignored: E402, the tool lives one directory up and needs the path set first.
import nglint  # noqa: E402


def rules(path, source, mine=None):
    lines = set(range(1, source.count("\n") + 2)) if mine is None else mine
    return [rule for rule, _, _ in nglint.scan(path, source, lines)]


class Scan(unittest.TestCase):
    def test_silent_catch(self):
        self.assertEqual(rules("A.java", "try { a(); } catch (Exception ignore) {}\n"), ["silent-catch"])
        self.assertEqual(rules("A.java", "try { a(); } catch (Exception e) {\n    return false;\n}\n"), ["silent-catch"])

    def test_handled_catch(self):
        for body in ("FileLog.e(e);", "NanogramLog.ignored(\"x\", e);", "throw new IOException();", "failure = e.getMessage();",
                     "Thread.currentThread().interrupt();", "// ignored: a closed stream has nothing left to flush."):
            self.assertEqual(rules("A.java", "try { a(); } catch (Exception e) {\n    %s\n}\n" % body), [], body)

    def test_reason_must_say_something(self):
        self.assertEqual(rules("A.java", "try { a(); } catch (Exception e) {\n    // ignored:\n}\n"), ["silent-catch"])

    def test_only_our_lines(self):
        source = "class A {\n    void a() { try { b(); } catch (Exception e) {} }\n}\n"
        self.assertEqual(rules("A.java", source, {1}), [])
        self.assertEqual(rules("A.java", source, {2}), ["silent-catch"])

    def test_narrowing(self):
        self.assertEqual(rules("A.java", "int a = (int) file.length();\n"), ["narrowing"])
        self.assertEqual(rules("A.java", "int a = (int) (progress * 100);\n"), [])

    def test_comments_and_strings_are_not_code(self):
        self.assertEqual(rules("A.java", "// catch (Exception e) {}\nString s = \"@SuppressWarnings\";\n"), [])
        self.assertEqual(rules("a.py", "x = 'except:'\n"), [])

    def test_other_languages(self):
        self.assertEqual(rules("a.kt", "val a = b!!\nval c = d as String\n"), ["not-null-assertion", "unsafe-cast"])
        self.assertEqual(rules("src/a.rs", "fn a() { b.unwrap(); }\n#[cfg(test)]\nfn t() { c.unwrap(); }\n"), ["panic"])
        self.assertEqual(rules("a.sh", "rm x || true\n"), ["or-true"])
        self.assertEqual(rules("a.py", "try:\n    a()\nexcept OSError:\n    pass\n"), ["silent-except"])
        self.assertEqual(rules("CMakeLists.txt", "target_compile_options(x PRIVATE -Wno-narrowing)\n"), ["warnings-off"])
        self.assertEqual(rules("CMakeLists.txt", "set(CMAKE_C_FLAGS \"-w -std=c11\")\n"), ["warnings-off"])


class Repository(unittest.TestCase):
    def test_whole_changed_file_is_judged_against_the_upstream_snapshot(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()

            def git(*args):
                subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "core.hooksPath=/dev/null", *args],
                               cwd=root, check=True, capture_output=True)

            silent = "try { a(); } catch (Exception e) {}\n"
            git("init", "-q")
            (root / "A.java").write_text(silent)
            git("add", "A.java")
            git("commit", "-q", "-m", "Import upstream release 1.0.0 (1)")
            (root / "A.java").write_text(silent + "int x = (int) file.length();\n")
            git("commit", "-q", "-a", "-m", "ours")
            (root / "A.java").write_text(silent + "int x = (int) file.length();\nint y;\n")
            self.assertEqual([(f[1], f[2]) for f in nglint.lint(["A.java"], root)], [("narrowing", 2)])
            log = f"{root}/A.java:1: warning: [unchecked] upstream\n{root}/A.java:2: warning: [unchecked] ours\n"
            self.assertEqual(nglint.build_warnings(log, root), [log.split("\n")[1]])


if __name__ == "__main__":
    unittest.main()
