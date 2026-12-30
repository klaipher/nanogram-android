"""`ng lint`: nothing is ignored in the code we added or changed against upstream Telegram.

A file that differs from the upstream snapshot is judged whole: every line of ours in it, not only the lines of one push.
Upstream lines we did not touch are not judged. Every finding fails. One place is excepted by a comment that starts with
`ignored:` and gives the reason, on the line, in the comment right above it, or inside the catch block.
"""
from __future__ import annotations

import bisect
import io
import json
import re
import shutil
import subprocess
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UPSTREAM_SUBJECT = "^Import upstream release"
SKIPPED = ("TMessagesProj/jni/third_party/",)
REASON = re.compile(r"(?://|#)[^\n]*?\bignored:\s*\S.{9,}")
# Values that are wider than int: casting one away loses data for large files, long uptimes and 64-bit ids.
WIDE = (r"(?:currentTimeMillis|nanoTime|elapsedRealtime|uptimeMillis|\.length\(\)|TotalSpace|FreeSpace|UsableSpace|getLong\("
        r"|[dD]ialog_?[iI]d|\b(?:user|chat|channel)_?[iI]d|[dD]ocument\.(?:id|size))")
CATCH = re.compile(r"\bcatch\s*\(\s*(?:final\s+)?(?:(\w+)\s*:\s*[\w.]+|[\w.| ]+?\s+(\w+)|\.\.\.)\s*\)\s*\{")
HANDLED = re.compile(r"\b(?:FileLog|Log|NanogramLog)\s*\.|\bthrow\b|\.interrupt\(\)|\bfail\(|\bassert\w*\b")

JAVA = {
    "suppress": r"@Suppress(?:Warnings|Lint)?\b",
    "print-stack-trace": r"\.printStackTrace\(\)",
    "narrowing": r"\(int\)\s*[^;\n]*?" + WIDE,
    "ignored-test": r"@Ignore\b",
}
RULES = {
    "java": JAVA,
    "kt": {
        "not-null-assertion": r"[\w)\]]!!",
        "unsafe-cast": r"^(?!import\b).*?\sas\s+[A-Z]",
        "lateinit": r"\blateinit\b",
        "run-catching": r"\brunCatching\b",
        "suppress": r"@(?:file:)?Suppress(?:Warnings|Lint)?\b",
        "narrowing": WIDE + r"[^;\n]*?\.toInt\(\)",
        "ignored-test": r"@Ignore\b",
    },
    "rs": {
        "allow": r"#!?\[allow\b",
        "panic": r"\.(?:unwrap|expect)\(|\b(?:panic|unreachable|todo|unimplemented)!",
        "ignored-test": r"#\[ignore\b",
    },
    "c": {
        "warning-off": r"#\s*pragma\s+(?:GCC|clang)\s+diagnostic\s+ignored",
        "narrowing": r"(?:\(int(?:32_t)?\)|static_cast<int(?:32_t)?>\()\s*[^;\n]*?" + WIDE,
    },
    "py": {
        "suppress": r"#\s*(?:noqa|type:\s*ignore)",
        "silent-except": r"\bexcept\s*:|\bexcept\b[^\n]*:\s*(?:#[^\n]*)?\n?\s*(?:pass|continue)\b",
        "ignored-test": r"\bunittest\.skip\w*|\bskipTest\(",
    },
    "sh": {
        "or-true": r"\|\|\s*(?:true\b|:(?=\s|$|\)))",
        "shellcheck-off": r"shellcheck\s+disable",
        "errexit-off": r"\bset\s+\+e\b",
    },
    "build": {},
}
# Compiler and lint switches that hide findings, in build files of any kind.
WARNINGS_OFF = (r"(?:FLAGS|flags|compile_options|cFlags|cppFlags)[^\n]*?(?<=[\s\"'])-w(?=[\s\"')]|$)|-Wno-[\w=-]+|-nowarn\b|--cap-lints"
                r"|suppress\w*Warnings?\b|checkReleaseBuilds\s*=?\s*false|abortOnError\s*=?\s*false|ignoreFailures|lint-baseline"
                r"|\bbaseline\s*=?\s*file\(|Xdoclint:none|\bdisable\s*\+?=\s*\[")


def kind_of(path: str) -> str | None:
    name = path.rsplit("/", 1)[-1]
    if path == "Tools/dev/ng":
        return "py"
    if path.startswith("Tools/git-hooks/"):
        return "sh"
    if name == "CMakeLists.txt" or name.endswith((".gradle", ".cmake", ".properties", ".gradle.kts")):
        return "build"
    ext = name.rsplit(".", 1)[-1]
    return {"java": "java", "kt": "kt", "rs": "rs", "py": "py", "sh": "sh",
            "c": "c", "cc": "c", "cpp": "c", "h": "c", "hpp": "c"}.get(ext)


def git(*args: str, root: Path = ROOT) -> str:
    return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, text=True, errors="replace").stdout


def upstream_base(root: Path = ROOT) -> str:
    base = git("log", "-1", f"--grep={UPSTREAM_SUBJECT}", "--format=%H", "HEAD", root=root).strip()
    if not base:
        raise SystemExit("ng lint: no upstream snapshot commit ('Import upstream release ...') in the history; fetch the full history")
    return base


def our_lines(base: str, paths: list[str] | None = None, root: Path = ROOT) -> dict[str, set[int]]:
    """Lines of the working tree that are not upstream's, per file."""
    lines: dict[str, set[int]] = {}
    current = None
    for row in git("diff", "-U0", "--no-renames", "--ignore-submodules", base, "--", *(paths or []), root=root).split("\n"):
        if row.startswith("+++ "):
            current = row[6:] if row.startswith("+++ b/") else None
        elif row.startswith("@@") and current:
            match = re.search(r"\+(\d+)(?:,(\d+))?", row)
            start, count = int(match[1]), int(match[2] or 1)
            lines.setdefault(current, set()).update(range(start, start + count))
    for path in git("ls-files", "--others", "--exclude-standard", "--", *(paths or []), root=root).split("\n"):
        if path and (root / path).is_file():
            lines[path] = set(range(1, (root / path).read_text(errors="replace").count("\n") + 2))
    return lines


def strip_c_like(source: str) -> str:
    """Comments and string contents removed, line numbers kept."""
    token = re.compile(r'//[^\n]*|/\*.*?\*/|"""(?:.*?)"""|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'', re.DOTALL)
    return token.sub(lambda m: ('""' if m[0][0] in "\"'" else " ") + "\n" * m[0].count("\n"), source)


def strip_python(source: str) -> str:
    """String contents removed (comments stay: noqa lives there), line numbers kept."""
    rows = source.split("\n")
    strings = {tokenize.STRING, getattr(tokenize, "FSTRING_MIDDLE", tokenize.STRING)}
    spans = [(t.start, t.end) for t in tokenize.generate_tokens(io.StringIO(source).readline) if t.type in strings]
    for (start_row, start_col), (end_row, end_col) in reversed(spans):
        head, tail = rows[start_row - 1][:start_col], rows[end_row - 1][end_col:]
        if start_row == end_row:
            rows[start_row - 1] = head + '""' + tail
        else:
            rows[start_row - 1] = head + '""'
            rows[start_row:end_row - 1] = [""] * (end_row - start_row - 1)
            rows[end_row - 1] = tail
    return "\n".join(rows)


def excused(raw: list[str], first: int, last: int) -> bool:
    """A written reason on lines first..last (1-based) or in the comment block right above them."""
    if any(REASON.search(row) for row in raw[first - 1:last]):
        return True
    index = first - 2
    # A shell command continued over several lines is one place.
    while index >= 0 and (raw[index].rstrip().endswith("\\") or raw[index].lstrip().startswith(("//", "#", "*", "/*", "@"))):
        if REASON.search(raw[index]):
            return True
        index -= 1
    return False


def block_end(code: str, start: int) -> int:
    depth, index = 1, start
    while depth and index < len(code):
        depth += {"{": 1, "}": -1}.get(code[index], 0)
        index += 1
    return index - 1


def scan(path: str, source: str, mine: set[int]) -> list[tuple[str, int, str]]:
    """(rule, line, text) for every finding of this file that touches a line of ours."""
    kind = kind_of(path)
    if kind is None or not mine:
        return []
    if kind == "py":
        code = strip_python(source)
    elif kind in ("sh", "build"):
        code = source
    else:
        code = strip_c_like(source)
    if kind == "rs":
        if "/tests/" in path or path.endswith("/build.rs"):
            code = re.sub(r"\.(?:unwrap|expect)\(|\b(?:panic|unreachable)!", "", code)
        cut = code.find("#[cfg(test)]")
        if cut >= 0:
            code = code[:cut]
    newlines = [i for i, char in enumerate(code) if char == "\n"]
    raw = source.split("\n")
    found = []

    def line_of(offset: int) -> int:
        return bisect.bisect_right(newlines, offset - 1) + 1

    def add(rule: str, start: int, end: int) -> None:
        first, last = line_of(start), line_of(max(start, end - 1))
        if any(n in mine for n in range(first, last + 1)) and not excused(raw, first, last):
            found.append((rule, first, raw[first - 1].strip()[:160]))

    rules = dict(RULES[kind])
    if kind in ("build", "sh") or path == "Tools/dev/ng":
        rules["warnings-off"] = WARNINGS_OFF
    for rule, pattern in rules.items():
        for match in re.finditer(pattern, code, re.MULTILINE):
            text = raw[line_of(match.start()) - 1].lstrip()
            # A comment may name a switch without setting it.
            if rule == "warnings-off" and text.startswith(("#", "//")):
                continue
            add(rule, match.start(), match.end())
    if kind in ("java", "kt", "c"):
        for match in CATCH.finditer(code):
            end = block_end(code, match.end())
            body = code[match.end():end]
            name = match[1] or match[2]
            if kind == "c":
                silent = not body.strip()
            else:
                silent = not (HANDLED.search(body) or name and re.search(rf"\b{name}\b", body))
            if silent:
                add("silent-catch", match.start(), end + 1)
    return sorted(set(found), key=lambda f: (f[1], f[0]))


def tool_findings(paths: list[str], lines: dict[str, set[int]], root: Path = ROOT) -> list[tuple[str, str, int, str]]:
    """ruff and shellcheck on our Python and shell files, limited to our lines."""
    found = []
    python = [p for p in paths if kind_of(p) == "py"]
    shell = [p for p in paths if kind_of(p) == "sh"]
    for tool, files, command in (
            ("ruff", python, ["ruff", "check", "--isolated", "--no-cache", "--select", "E4,E7,E9,F,B", "--output-format", "json"]),
            ("shellcheck", shell, ["shellcheck", "-x", "-P", "SCRIPTDIR", "-S", "warning", "-f", "json"])):
        if not files:
            continue
        if not shutil.which(tool):
            found.append((files[0], "missing-tool", 0, f"{tool} is not installed (brew install {tool})"))
            continue
        run = subprocess.run([*command, *files], cwd=root, capture_output=True, text=True, check=False)
        if run.returncode not in (0, 1):
            found.append((files[0], tool, 0, run.stderr.strip()[:300]))
            continue
        for item in json.loads(run.stdout or "[]"):
            name = item.get("filename") or item.get("file")
            path = str(Path(name).resolve().relative_to(root.resolve())) if Path(name).is_absolute() else name
            row = item["location"]["row"] if tool == "ruff" else item["line"]
            if row in lines.get(path, set()):
                found.append((path, f"{tool}-{item['code']}", row, item["message"]))
    return found


def lint(paths: list[str] | None = None, root: Path = ROOT) -> list[tuple[str, str, int, str]]:
    """(path, rule, line, text). `paths` limits the run to those files; None means every file that differs from upstream."""
    lines = our_lines(upstream_base(root), paths, root)
    found = []
    judged = []
    for path, mine in sorted(lines.items()):
        if path.startswith(SKIPPED) or kind_of(path) is None or not (root / path).is_file():
            continue
        judged.append(path)
        for rule, line, text in scan(path, (root / path).read_text(errors="replace"), mine):
            found.append((path, rule, line, text))
    return found + tool_findings(judged, lines, root)


WARNING = re.compile(
    r"^(?:w: (?:file://)?|.*?(?=/))(?P<path>/[^:\n]+\.(?:java|kt|c|cc|cpp|h|hpp)):(?P<line>\d+)(?::\d+)?:?(?P<rest>.*)$")


def build_warnings(log: str, root: Path = ROOT) -> list[str]:
    """javac, kotlinc and clang warnings of a build log that point at a line of ours."""
    hits = []
    for row in log.split("\n"):
        match = WARNING.match(row)
        if not match or not (row.startswith("w: ") or "warning:" in match["rest"]):
            continue
        path = Path(match["path"])
        if path.is_relative_to(root):
            hits.append((str(path.relative_to(root)), int(match["line"]), row))
    if not hits:
        return []
    lines = our_lines(upstream_base(root), sorted({h[0] for h in hits}), root)
    return sorted({row for path, line, row in hits if line in lines.get(path, set()) and not path.startswith(SKIPPED)})
