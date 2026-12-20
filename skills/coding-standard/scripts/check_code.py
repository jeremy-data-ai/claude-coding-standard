"""Scan source files for what the coding standard forbids and a machine can see.

Usage:  python check_code.py <file or folder> [...] [--json]     scan everything given
        python check_code.py <file or folder> [...] --changed    only lines changed since the last commit
        python check_code.py --staged                            only staged lines (for a git pre-commit hook)
        python check_code.py --hook                              Claude Code PostToolUse hook, reads the edit from stdin
Exit 1 when a blocking finding exists (secrets, credentials in a URL, swallowed errors), else 0.
The scan is a net, not a verdict: it cannot see a missing access check or a value that should be derived.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass

CODE_SUFFIXES = {".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".go", ".rs", ".java", ".kt", ".swift", ".rb", ".php",
                 ".cs", ".sh", ".sql", ".astro", ".vue", ".svelte", ".html", ".yml", ".yaml", ".toml", ".env", ".tf"}
SKIPPED_DIRS = {".git", "node_modules", "dist", "build", "vendor", "__pycache__", ".venv", "venv", ".next", ".astro", "coverage"}
SKIPPED_NAME = re.compile(r"(\.min\.(js|css)$|-lock\.json$|\.lock$|\.map$)")
MAX_FILE_BYTES = 1_500_000          # generated bundles above this size are not hand-written code
MAX_LINE_CHARS = 2_000              # a longer line is data or minified, not something to judge
MAX_FILE_LINES = 1_000              # rule 10: the size at which one person stops holding the whole file in mind
SHOWN_PER_RULE = 25                 # keep the report readable; the count stays exact
TEXT_SHOWN_CHARS = 140              # one finding fits on one terminal line
CODE_SHOWN_CHARS = 90
NUMBERS_SHOWN = 4

BLOCK, WARN = "block", "warn"


@dataclass
class Finding:
    rule: str
    level: str
    path: str
    line: int
    text: str


COMMENT = re.compile(r"^\s*(//|#(?!!)|\*|/\*|--|<!--)\s?(?P<body>.*)$")
INLINE_COMMENT = re.compile(r"(?<![:\"'])(//|\s#\s)(?P<body>.*)$")

SECRET_PATTERNS = [
    ("provider key", re.compile(r"\b(sk-ant-[\w-]{20,}|sk-(live|proj|test)-[\w-]{16,}|ghp_[A-Za-z0-9]{30,}|github_pat_\w{20,}|AKIA[0-9A-Z]{16}|"
                                r"xox[baprs]-[\w-]{10,}|AIza[\w-]{30,}|re_[A-Za-z0-9]{20,}|eyJhbGciOi[\w-]{20,}\.[\w-]{10,})")),
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("assigned secret", re.compile(r"""(?i)\b(pass(word|wd)?|secret|api[_-]?key|access[_-]?token|auth[_-]?token|client[_-]?secret)\b\s*[:=]\s*["'](?!\s*["'])"""
                                   r"""(?!.*\b(example|placeholder|changeme|your[_-]|xxx|<|\$\{|process\.env|os\.environ)\b)[^"'\s]{8,}["']""")),
]
SECRET_IN_URL = re.compile(r"""(?i)[?&](token|api[_-]?key|access[_-]?token|secret|password|sig(nature)?)=(?!\s*["'`]?\s*[+$]|\{|<|%s|:)[\w.-]{8,}""")
SECRET_PARAM_BUILT = re.compile(r"""(?i)[?&](token|api[_-]?key|access[_-]?token|secret|password)=\s*["'`]?\s*(\+|\$\{|\{|%s)""")

SWALLOWED = [
    re.compile(r"^\s*except(\s+\w[\w., ()]*)?\s*:\s*(pass|\.\.\.)\s*(#.*)?$"),
    re.compile(r"catch\s*(\(\s*\w*\s*\))?\s*\{\s*(/\*.*?\*/)?\s*\}"),
    re.compile(r"\.catch\(\s*\(?\s*\w*\s*\)?\s*=>\s*(\{\s*\}|null|undefined|void 0)\s*\)"),
]
EXCEPT_OPEN = re.compile(r"^\s*except(\s+\w[\w., ()]*)?(\s+as\s+\w+)?\s*:\s*(#.*)?$")
PASS_ONLY = re.compile(r"^\s*(pass|\.\.\.)\s*(#.*)?$")

HISTORY_WORDS = re.compile(r"(?i)\b(previously|used to|no longer|was changed|changed to|changed from|fixed (a |the )?bug|bug ?fix|hotfix|"
                           r"workaround for now|for now|temporary|temp fix|quick fix|hack|legacy|deprecated|old version|removed the|replaced the)\b")
NARRATION = re.compile(r"(?i)\b(now we|as requested|as discussed|updated to|added per|simplified (version|for)|in a real (implementation|app)|"
                       r"placeholder|dummy (data|value)|mock (data|value|response)|todo: implement|not implemented yet|sample data)\b")
DATED = re.compile(r"\b(19|20)\d\d-\d\d-\d\d\b|\b\d{1,2} (jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]* (19|20)\d\d\b", re.I)
TODO_NO_REF = re.compile(r"\b(TODO|FIXME|XXX)\b(?!.*(#\d+|[A-Z]{2,}-\d+|https?://))")
CODE_IN_COMMENT = re.compile(r"^(const |let |var |if \(|for \(|while \(|return\b.*;|await |import |from \w+ import|def \w+\(|print\(|console\.\w+\(|"
                             r"\w[\w.]*\(.*\);?$|\w+\s*=\s*[^=].*;$|[a-z_]\w*\s*=\s*\w+[\[(.].*[\])]\s*([*/+-]\s*[\w.]+)?$)")
# Common Dutch function words and the words Dutch code comments are made of. A comment with enough of them is not English.
DUTCH_WORDS = re.compile(r"(?i)\b(de|het|een|niet|voor|naar|wordt|worden|zijn|deze|geen|alleen|omdat|daarom|ook|maar|bij|uit|dus|zodat|moet|"
                         r"kunnen|wanneer|waar|hier|elke|alle|dan|nog|wel|tot|onder|tussen|als|leest|schrijft|zet|haalt|maakt|geeft|regel|"
                         r"regels|bestand|bestanden|waarde|waarden|lijst|fout|klaar|nodig|weg|eerst|daarna|altijd|nooit|tijdelijk|gebruikt)\b")
DUTCH_WORDS_NEEDED = 3
SHORT_COMMENT_WORDS = 6             # in a comment this short two such words are already enough
DUTCH_WORDS_NEEDED_SHORT = 2

HARD_URL = re.compile(r"""["'`](https?://(?!localhost|127\.0\.0\.1|example\.|www\.w3\.org|schemas?\.|json-schema\.org|[\w.-]*\$\{)[\w.-]+\.[a-z]{2,}[^"'`\s]*)["'`]""")
HARD_IP = re.compile(r"""["'`](?!127\.0\.0\.1|0\.0\.0\.0)\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}(:\d+)?["'`]""")
HARD_PATH = re.compile(r"""["'`]([A-Za-z]:[\\/](Users|Projects|home)[\\/]|/(home|Users)/\w+/)[^"'`]*["'`]""")
NAMED_CONSTANT = re.compile(r"^\s*(export\s+)?(const\s+)?[A-Z][A-Z0-9_]{2,}\s*(:\s*[\w\[\], |]+)?\s*=")
# Numbers that carry no hidden meaning: indexes, halves, percentages, powers of ten, angles of a circle.
PLAIN_NUMBERS = {"0", "1", "2", "-1", "0.0", "1.0", "0.5", "10", "100", "1000", "90", "180", "360", "24", "60"}
NUMBER = re.compile(r"(?<![\w.#\"'/-])-?\d+(\.\d+)?(?![\w.%\"'-])")
STRING = re.compile(r"""("(\\.|[^"\\])*"|'(\\.|[^'\\])*'|`(\\.|[^`\\])*`)""")
MAGIC_PER_FILE_SHOWN = 6
NUMBER_SUFFIXES = {".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".go", ".rs", ".java", ".kt", ".rb", ".php", ".cs"}

PIPED_TEST = re.compile(r"\b(pytest|npm (run )?test|node --test|go test|cargo test|sh \S*checks?\S*\.sh)\b[^|\n]*\|\s*(tail|head|grep|tee)\b")


def source_files(targets):
    for target in targets:
        if os.path.isfile(target):
            yield target
            continue
        for base, dirs, names in os.walk(target):
            dirs[:] = [d for d in dirs if d not in SKIPPED_DIRS]
            for name in names:
                path = os.path.join(base, name)
                suffix = os.path.splitext(name)[1].lower() or ("." + name.lstrip(".") if name.startswith(".env") else "")
                if suffix in CODE_SUFFIXES and not SKIPPED_NAME.search(name) and os.path.getsize(path) <= MAX_FILE_BYTES:
                    yield path


def comment_body(line):
    whole = COMMENT.match(line)
    if whole:
        return whole.group("body"), True
    inline = INLINE_COMMENT.search(STRING.sub('""', line))
    return (inline.group("body"), False) if inline else (None, False)


def scan_file(path):
    try:
        lines = open(path, encoding="utf-8", errors="replace").read().split("\n")
    except OSError:
        return []
    found, magic_seen = [], 0
    suffix = os.path.splitext(path)[1].lower()
    is_test = bool(re.search(r"(^|[\\/])(tests?|fixtures|__tests__)[\\/]|\.test\.|\.spec\.|(^|[\\/])test_", path))

    def add(rule, level, number, text):
        found.append(Finding(rule, level, path.replace("\\", "/"), number, text.strip()[:TEXT_SHOWN_CHARS]))

    if len(lines) > MAX_FILE_LINES and suffix in NUMBER_SUFFIXES and not is_test:
        add("10 file too large", WARN, 1, f"{len(lines)} lines; split by responsibility")
    for number, line in enumerate(lines, 1):
        if len(line) > MAX_LINE_CHARS:
            continue
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(line) and not (is_test and label == "assigned secret"):
                add("4 secret in code", BLOCK, number, f"{label}: value hidden")
                break
        if SECRET_IN_URL.search(line) or SECRET_PARAM_BUILT.search(line):
            add("4 secret in a URL", BLOCK, number, "a credential in a query string lands in access logs; send it in a header")
        if any(p.search(line) for p in SWALLOWED) or (EXCEPT_OPEN.match(line) and number < len(lines) and PASS_ONLY.match(lines[number])):
            add("6 swallowed error", BLOCK, number, line)
        if PIPED_TEST.search(line):
            add("9 test result piped", WARN, number, line)
        body, whole_line = comment_body(line)
        if body is not None and body.strip():
            if DATED.search(body):
                add("2 date in a comment", WARN, number, body)
            if HISTORY_WORDS.search(body):
                add("2 history in a comment", WARN, number, body)
            if NARRATION.search(body):
                add("2 or 11 narration or placeholder", WARN, number, body)
            if TODO_NO_REF.search(body):
                add("2 TODO without a reference", WARN, number, body)
            if whole_line and CODE_IN_COMMENT.match(body.strip()):
                add("2 commented-out code", WARN, number, body)
            needed = DUTCH_WORDS_NEEDED_SHORT if len(body.split()) <= SHORT_COMMENT_WORDS else DUTCH_WORDS_NEEDED
            if len({w.lower() for w in DUTCH_WORDS.findall(body)}) >= needed:
                add("1 comment not in English", WARN, number, body)
            if whole_line:
                continue
        if is_test:
            continue
        code = line if body is None else line[: line.rfind(body)]
        if HARD_URL.search(code) and not re.search(r"(?i)(license|licence|see |docs?:|spec:)", code):
            add("3 address in code", WARN, number, HARD_URL.search(code).group(1))
        if HARD_IP.search(code) or HARD_PATH.search(code):
            add("3 machine-specific value in code", WARN, number, code)
        if suffix in NUMBER_SUFFIXES and not NAMED_CONSTANT.match(code) and magic_seen < MAGIC_PER_FILE_SHOWN:
            bare = [m.group(0) for m in NUMBER.finditer(STRING.sub('""', code)) if m.group(0) not in PLAIN_NUMBERS]
            if bare and not re.match(r"^\s*(import|from|#|//|@|case\b|\}|\]|\))", code):
                magic_seen += 1
                add("3 bare number", WARN, number, f"{', '.join(bare[:NUMBERS_SHOWN])}  in: {code.strip()[:CODE_SHOWN_CHARS]}")
    return found


HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", re.M)
GIT_TIMEOUT_S = 10
HOOK_SHOWN = 8                      # feedback after an edit stays short enough to act on


def git(args, cwd):
    done = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=GIT_TIMEOUT_S)
    return done.stdout if done.returncode == 0 else None


def changed_lines(path, staged=False):
    """Line numbers added or changed against the last commit; None means judge the whole file (new or untracked)."""
    folder, name = os.path.dirname(os.path.abspath(path)), os.path.basename(path)
    try:
        if git(["ls-files", "--error-unmatch", name], folder) is None:
            return None
        diff = git(["diff", "-U0", "--cached" if staged else "HEAD", "--", name], folder)
    except (OSError, ValueError, subprocess.SubprocessError):
        return None
    if diff is None:
        return None
    lines = set()
    for start, count in HUNK.findall(diff):
        lines.update(range(int(start), int(start) + int(count or 1)))
    return lines


def scan_changed(path, staged=False):
    touched = changed_lines(path, staged)
    found = scan_file(path)
    return found if touched is None else [f for f in found if f.line in touched or f.rule.startswith("10")]


def run_hook():
    """PostToolUse hook: read the edit from stdin, answer with findings on the lines that changed. Never fails the edit."""
    try:
        event = json.load(sys.stdin)
        path = (event.get("tool_response") or {}).get("filePath") or (event.get("tool_input") or {}).get("file_path") or ""
        if not path or not os.path.isfile(path) or os.path.splitext(path)[1].lower() not in CODE_SUFFIXES:
            return 0
        if SKIPPED_NAME.search(path) or os.path.getsize(path) > MAX_FILE_BYTES:
            return 0
        found = scan_changed(path)
    except Exception as err:                      # a broken check must not stop the work; say so instead
        print(f"coding-standard check did not run: {err}", file=sys.stderr)
        return 0
    blocking = [f for f in found if f.level == BLOCK]
    rest = [f for f in found if f.level == WARN and not f.rule.startswith("10")]
    show = lambda group: "\n".join(f"- {f.path}:{f.line} rule {f.rule}: {f.text}" for f in group[:HOOK_SHOWN])
    if blocking:
        reason = "The coding standard blocks what was just written. Fix it before you go on:\n" + show(blocking)
        if rest:
            reason += "\nAlso on these lines:\n" + show(rest)
        print(json.dumps({"decision": "block", "reason": reason}))
    elif rest:
        note = "Coding standard, on the lines you just changed (judge each; fix or keep with a reason):\n" + show(rest)
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": note}}))
    return 0


def staged_files():
    out = git(["diff", "--cached", "--name-only", "--diff-filter=ACM"], os.getcwd()) or ""
    return [p for p in out.split("\n") if p and os.path.splitext(p)[1].lower() in CODE_SUFFIXES and os.path.isfile(p)]


def main(argv):
    if "--hook" in argv:
        return run_hook()
    as_json = "--json" in argv
    targets = [a for a in argv if not a.startswith("--")]
    if "--staged" in argv:
        findings = [f for path in staged_files() for f in scan_changed(path, staged=True)]
    elif not targets:
        print(__doc__)
        return 2
    elif "--changed" in argv:
        findings = [f for path in source_files(targets) for f in scan_changed(path)]
    else:
        findings = [f for path in source_files(targets) for f in scan_file(path)]
    blocking = [f for f in findings if f.level == BLOCK]
    if as_json:
        print(json.dumps([f.__dict__ for f in findings], indent=1))
        return 1 if blocking else 0
    by_rule = {}
    for f in findings:
        by_rule.setdefault((f.level, f.rule), []).append(f)
    for (level, rule), group in sorted(by_rule.items()):
        print(f"\n[{level}] rule {rule}: {len(group)}")
        for f in group[:SHOWN_PER_RULE]:
            print(f"  {f.path}:{f.line}  {f.text}")
        if len(group) > SHOWN_PER_RULE:
            print(f"  ... and {len(group) - SHOWN_PER_RULE} more")
    print(f"\n{len(findings)} findings, {len(blocking)} blocking.")
    print("Not checked by this scan: access control per tenant, values that should be derived, dead code, licences.")
    return 1 if blocking else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
