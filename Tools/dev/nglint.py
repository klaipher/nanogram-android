"""`ng lint`: nothing is ignored in the code we added or changed against upstream Telegram.

A file that differs from the upstream snapshot is judged whole: every line of ours in it, not only the lines of one push.
Upstream lines we did not touch are not judged. Every finding fails. One place is excepted by a comment that starts with
`ignored:` and gives the reason, on the line, in the comment right above it, or inside the catch block.
"""
from __future__ import annotations

import bisect
import hashlib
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
REASON = re.compile(r"(?://|#|<!--)[^\n]*?\bignored:\s*\S.{9,}")
# Values that are wider than int: casting one away loses data for large files, long uptimes and 64-bit ids.
WIDE = (r"(?:currentTimeMillis|nanoTime|elapsedRealtime|uptimeMillis|\.length\(\)|TotalSpace|FreeSpace|UsableSpace|getLong\("
        r"|[dD]ialog_?[iI]d|\b(?:user|chat|channel)_?[iI]d|[dD]ocument\.(?:id|size))")
# Java and C++ `Type name`, Kotlin `name: Type`, C++ `const Type &` and `...`.
CATCH = re.compile(r"\bcatch\s*\(\s*(?:(\w+)\s*:(?!:)[^()]*|[^()]*?[\w>][\s&*]+(\w+)|[^()]*)\s*\)\s*\{")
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
        "allow": r"#!?\[(?:allow|expect)\b|\bcfg_attr\([^\]]*\b(?:allow|expect)\(",
        "panic": r"\.(?:unwrap|expect)\(|\b(?:panic|unreachable|todo|unimplemented)!",
        "ignored-test": r"#\[ignore\b",
    },
    "c": {
        "warning-off": r"#\s*pragma\s+(?:GCC|clang)\s+diagnostic\s+ignored",
        "narrowing": r"(?:\(int(?:32_t)?\)|static_cast<int(?:32_t)?>\()\s*[^;\n]*?" + WIDE,
    },
    "py": {
        "suppress": r"#\s*(?:noqa|(?:ruff|flake8):\s*noqa|pylint:\s*disable|type:\s*ignore)",
        "silent-except": r"\bexcept\s*:|\bexcept\b[^\n]*:(?:\s*#[^\n]*)*\s*(?:pass|continue)\b|\bsuppress\(",
        "ignored-test": r"\bunittest\.skip\w*|\bskipTest\(",
    },
    "sh": {
        "or-true": r"\|\|\s*(?:true\b|:(?=\s|$|\)))",
        "shellcheck-off": r"shellcheck\s+disable",
        "errexit-off": r"\bset\s+\+e\b",
    },
    "build": {},
    "toml": {"allow": r"=\s*\"allow\""},
    "pro": {"warnings-off": r"^\s*-(?:dontwarn|dontnote|ignorewarnings)\b"},
    "xml": {"suppress": r"\btools:ignore\s*=|\bseverity\s*=\s*\"ignore\""},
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
            "c": "c", "cc": "c", "cpp": "c", "h": "c", "hpp": "c", "toml": "toml", "pro": "pro", "xml": "xml"}.get(ext)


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
    # Every option that a personal git configuration could change is given, or no line would be recognised as ours.
    diff = git("-c", "core.quotePath=false", "diff", "-U0", "--no-color", "--no-ext-diff", "--no-textconv", "--src-prefix=a/", "--dst-prefix=b/",
               "--no-renames", "--ignore-submodules", base, "--", *(paths or []), root=root)
    in_header = True
    for row in diff.split("\n"):
        if row.startswith("diff --git "):
            in_header = True
        if in_header and row.startswith("+++ "):
            if row != "+++ /dev/null" and not row.startswith("+++ b/"):
                raise SystemExit(f"ng lint: cannot read the path in {row!r}; rename the file")
            current = row[6:].rstrip("\t") if row.startswith("+++ b/") else None
            in_header = False
        elif row.startswith("@@") and current:
            match = re.search(r"\+(\d+)(?:,(\d+))?", row)
            start, count = int(match[1]), int(match[2] or 1)
            lines.setdefault(current, set()).update(range(start, start + count))
    for path in git("ls-files", "--others", "--exclude-standard", "--", *(paths or []), root=root).split("\n"):
        if path and (root / path).is_file():
            lines[path] = set(range(1, (root / path).read_text(errors="replace").count("\n") + 2))
    return lines


COMMENT = r"//[^\n]*|/\*.*?\*/"
STRING = r'"(?:\\.|[^"\\\n])*"'
# One character only: a Rust lifetime ('a) and a C++ digit separator (1'000) are not the start of a literal.
CHAR = r"'(?:\\[^\n']+|\\'|[^'\\\n])'"
TOKENS = {
    "java": re.compile("|".join((COMMENT, r'"""(?:\\.|[^\\])*?"""', STRING, CHAR)), re.DOTALL),
    "kt": re.compile("|".join((COMMENT, r'""".*?"""', STRING, CHAR)), re.DOTALL),
    "rs": re.compile("|".join((COMMENT, r'\bb?r(#*)".*?"\1', r'"(?:\\.|[^"\\])*"', CHAR)), re.DOTALL),
    "c": re.compile("|".join((COMMENT, r'\b(?:u8|[uUL])?R"([^(\n]*)\(.*?\)\1"', STRING, CHAR)), re.DOTALL),
}


def strip_c_like(source: str, kind: str = "java") -> str:
    """Comments and string contents removed, line numbers kept."""
    def blank(match: re.Match[str]) -> str:
        text = match[0]
        if text.startswith(("//", "/*")):
            return " " + "\n" * text.count("\n")
        # The expressions in a Kotlin string are code.
        code = " ".join(re.findall(r"\$\{([^}\n]*)\}", text)) if kind == "kt" else ""
        return '""' + (f" {code} " if code else "") + "\n" * text.count("\n")

    return TOKENS[kind].sub(blank, source)


def without_test_items(code: str) -> str:
    """Rust: each item under #[cfg(test)] blanked, the code after it kept."""
    mark = "#[cfg(test)]"
    start = code.find(mark)
    while start >= 0:
        opening = re.compile(r"[;{]").search(code, start)
        if not opening:
            end = len(code)
        elif opening[0] == ";":
            end = opening.end()
        else:
            end = block_end(code, opening.end()) + 1
        code = code[:start] + "\n" * code.count("\n", start, end) + code[end:]
        start = code.find(mark, start)
    return code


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
    elif kind in TOKENS:
        code = strip_c_like(source, kind)
    else:
        code = source
    if kind == "rs":
        if "/tests/" in path or path.endswith("/build.rs"):
            code = re.sub(r"\.(?:unwrap|expect)\(|\b(?:panic|unreachable)!", "", code)
        code = without_test_items(code)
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
            name = match[2] if match[1] in (None, "_") else match[1]
            if kind == "c":
                silent = re.fullmatch(r"\s*(?:(?:return\b[^;]*|continue|break)\s*;\s*)?", body) is not None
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


def our_warnings(log: str, root: Path = ROOT) -> list[tuple[str, int, str]]:
    """javac, kotlinc and clang warnings of a build log that point at a line of ours: (path, line, row)."""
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
    return [h for h in hits if h[1] in lines.get(h[0], set()) and not h[0].startswith(SKIPPED)]


def remember_warnings(log: str, store: Path, root: Path = ROOT) -> None:
    """Keeps the warnings in our lines by file content: a build that finds the compiled file up to date prints none."""
    known = json.loads(store.read_text()) if store.exists() else {}
    for path, _, row in our_warnings(log, root):
        rows = known.setdefault(f"{path}@{content_key(root / path)}", [])
        text = row.replace(f"{root}/", "")
        if text not in rows:
            rows.append(text)
    store.parent.mkdir(parents=True, exist_ok=True)
    fresh = store.with_suffix(".new")
    fresh.write_text(json.dumps(known, indent=1, sort_keys=True))
    fresh.replace(store)


def remembered_warnings(store: Path, root: Path = ROOT) -> list[str]:
    """Every kept warning whose file still has the content it was compiled with."""
    rows = set()
    for key, texts in (json.loads(store.read_text()) if store.exists() else {}).items():
        path, _, content = key.rpartition("@")
        if (root / path).is_file() and content_key(root / path) == content:
            rows.update(texts)
    return sorted(rows)


def content_key(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]
