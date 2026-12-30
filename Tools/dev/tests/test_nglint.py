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

    def test_cpp_catch(self):
        for head in ("...", "const std::exception &error", "const std::bad_alloc &", "ns::Error"):
            self.assertEqual(rules("a.cpp", "try { a(); } catch (%s) {}\n" % head), ["silent-catch"], head)
            self.assertEqual(rules("a.cpp", "try { a(); } catch (%s) { return false; }\n" % head), ["silent-catch"], head)
            self.assertEqual(rules("a.cpp", "try { a(); } catch (%s) { throwJava(env); return 0; }\n" % head), [], head)

    def test_literals_do_not_hide_the_code_after_them(self):
        self.assertEqual(rules("src/a.rs", "fn a<'a>(b: &'a str, c: &'a C) -> &'a D { c.d(b).unwrap() }\n"), ["panic"])
        self.assertEqual(rules("src/a.rs", "const A: &str = r#\"x.unwrap() \"q\" \"#; fn a() { b.unwrap(); }\n"), ["panic"])
        self.assertEqual(rules("a.kt", "val a = \"${b!!} c\"\n"), ["not-null-assertion"])
        self.assertEqual(rules("a.cpp", "int a = 1'000; int b = (int) file.length(); int c = 2'000;\n"), ["narrowing"])

    def test_rust_code_after_a_test_item_is_judged(self):
        self.assertEqual(rules("src/a.rs", "#[cfg(test)]\nuse x::Y;\nfn a() { b.unwrap(); }\n"), ["panic"])
        self.assertEqual(rules("src/a.rs", "#[cfg(test)]\nmod tests {\n    fn t() { c.unwrap(); }\n}\n"), [])

    def test_other_languages(self):
        self.assertEqual(rules("a.kt", "val a = b!!\nval c = d as String\n"), ["not-null-assertion", "unsafe-cast"])
        self.assertEqual(rules("src/a.rs", "fn a() { b.unwrap(); }\n#[cfg(test)]\nfn t() { c.unwrap(); }\n"), ["panic"])
        self.assertEqual(rules("a.sh", "rm x || true\n"), ["or-true"])
        self.assertEqual(rules("a.py", "try:\n    a()\nexcept OSError:\n    pass\n"), ["silent-except"])
        self.assertEqual(rules("a.py", "try:\n    a()\nexcept OSError:\n    # one\n    # two\n    pass\n"), ["silent-except"])
        self.assertEqual(rules("rules.pro", "-dontwarn a.b.**\n"), ["warnings-off"])
        self.assertEqual(rules("Cargo.toml", "[lints.rust]\nunsafe_code = \"allow\"\n"), ["allow"])
        self.assertEqual(rules("lint.xml", "<issue id=\"NewApi\" severity=\"ignore\" />\n"), ["suppress"])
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
            self.assertEqual([(f[0], f[1]) for f in nglint.our_warnings(log, root)], [("A.java", 2)])
            store = root / "cache" / "warnings.json"
            nglint.remember_warnings(log, store, root)
            nglint.remember_warnings("BUILD SUCCESSFUL, everything up to date\n", store, root)
            self.assertEqual(nglint.remembered_warnings(store, root), ["A.java:2: warning: [unchecked] ours"])
            (root / "A.java").write_text(silent + "int x = 0;\n")
            self.assertEqual(nglint.remembered_warnings(store, root), [])

    def test_c_files_with_lines_of_ours_print_their_warnings(self):
        jni = "TMessagesProj/jni/"
        cmake = (nglint.ROOT / jni / "CMakeLists.txt").read_text()
        shown = cmake.split("list(REMOVE_ITEM NATIVE_LIB_UPSTREAM_C", 1)[1].split(")", 1)[0].split()
        ours = [path for path in nglint.our_lines(nglint.upstream_base(), [f"{jni}*.c"]) if not path.startswith(nglint.SKIPPED)]
        self.assertEqual(sorted(ours), sorted(jni + name for name in shown))

    def test_a_personal_git_configuration_does_not_hide_our_lines(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()

            def git(*args):
                subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "core.hooksPath=/dev/null", *args],
                               cwd=root, check=True, capture_output=True)

            git("init", "-q")
            names = ("A.java", "with space.java", "\u00fcber.java")
            for name in names:
                (root / name).write_text("int a;\n")
            git("add", ".")
            git("commit", "-q", "-m", "Import upstream release 1.0.0 (1)")
            for key, value in (("diff.mnemonicPrefix", "true"), ("diff.noprefix", "true"), ("color.ui", "always")):
                git("config", key, value)
            for name in names:
                (root / name).write_text("int a;\ntry { a(); } catch (Exception e) {}\n")
            self.assertEqual(sorted(f[0] for f in nglint.lint(root=root)), sorted(names))


if __name__ == "__main__":
    unittest.main()
