"""Look at a whole repository the way a buyer's reviewer does, before the buyer does.

Usage:  python sale_check.py [<repository>]             report for a person
        python sale_check.py [<repository>] --json      the same as data
Levels: STOPS a deal, PRICE lowers it or holds money back, TIDY costs trust.
Exit 1 when something STOPS a deal, 2 when the folder cannot be read, else 0.
Reads only. Never prints the value of a secret. What it cannot see is listed at the end and is yours to prove.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from collections import Counter
from dataclasses import asdict, dataclass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_code import CODE_SUFFIXES, MAX_FILE_LINES, SECRET_PATTERNS, SKIPPED_DIRS, SKIPPED_NAME  # noqa: E402

STOPS, PRICE, TIDY = "STOPS", "PRICE", "TIDY"
GIT_TIMEOUT_S = 300                 # reading the full history of a large repository takes minutes
NAMES_SHOWN = 8
KEY_PERSON_SHARE = 0.8              # above this share of commits the product depends on one person
MIN_COMMITS_TO_JUDGE = 10           # below this the share says nothing

# Strong copyleft can reach the whole product; weak copyleft asks for changes to the component only.
STRONG_COPYLEFT = re.compile(r"(?i)(?<![a-z])(AGPL|GPL|SSPL|OSL|EUPL)(?![a-z])")
WEAK_COPYLEFT = re.compile(r"(?i)(?<![a-z])(LGPL|MPL|EPL|CDDL)(?![a-z])")
NOT_A_LICENCE = re.compile(r"(?i)^(unlicensed|see licen[cs]e.*|none|)$")

# Manifest: the lock files of which one must sit next to it or in a folder above it.
LOCKS = {
    "package.json": ("package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lock", "bun.lockb", "npm-shrinkwrap.json"),
    "pyproject.toml": ("uv.lock", "poetry.lock", "pdm.lock", "pylock.toml", "requirements.txt"),
    "Cargo.toml": ("Cargo.lock",),
    "go.mod": ("go.sum",),
    "Gemfile": ("Gemfile.lock",),
    "composer.json": ("composer.lock",),
}
CI_PLACES = (".github/workflows", ".gitlab-ci.yml", "azure-pipelines.yml", ".circleci", "Jenkinsfile", "bitbucket-pipelines.yml")
ACTION = re.compile(r"^\s*-?\s*uses:\s*([\w./-]+)@(\S+)", re.M)
COMMIT_HASH = re.compile(r"^[0-9a-f]{40}$")
# A bundler puts a hash in the name of what it writes; nobody maintains that file by hand.
BUNDLE = re.compile(r"-(?=[\w-]*[A-Z0-9_])[\w-]{8}\.(js|css)$")
TEST_FILE = re.compile(r"(^|/)(tests?|__tests__|spec)/|\.(test|spec)\.|(^|/)test_|_test\.(go|py)$")
# A paper a buyer asks for: how it is recognised by name, and why it is asked.
PAPERS = {
    "how to build, test and run it": (re.compile(r"(?i)(^|/)readme"), "the buyer's team starts here"),
    "architecture page": (re.compile(r"(?i)(architecture|(^|/)adrs?/|(^|/)design\.md)"), "without it only you can explain the product"),
    "runbook": (re.compile(r"(?i)(runbook|operations\.md|playbook)"), "what to do at night when it stops"),
    "security page": (re.compile(r"(?i)(^|/)security\.md$"), "how a weakness is reported and handled"),
    "SBOM": (re.compile(r"(?i)(sbom|\.spdx|cyclonedx|bom\.json$)"), "every component with version and licence"),
}
ENV_NAME = re.compile(r"""(?:process\.env\.|process\.env\[["']|os\.environ(?:\.get\(|\[)["']|os\.getenv\(["']|import\.meta\.env\.)([A-Z][A-Z0-9_]+)""")
CREDENTIAL_NAME = re.compile(r"_(KEY|TOKEN|SECRET|DSN)$")
AI_TRAILER = re.compile(r"(?im)^(co-authored-by:.*\b(claude|copilot|cursor|codex|gemini)\b|claude-session:|generated with)")

NOT_SEEN = [
    "written assignment of rights from every author, also friends, students and freelancers",
    "whether customer contracts may pass to a new owner, and which outside services are in the company's name",
    "whether every figure you quote (customers, revenue, churn) can be rebuilt from the source",
    "a restore of a backup, done and dated; a full export and a full erasure of one customer, done and dated",
    "at how many times today's load it breaks",
    "licences of components outside package-lock.json",
]


@dataclass
class Finding:
    level: str
    area: str
    text: str
    fix: str


class CannotRead(Exception):
    """The repository could not be read, so no verdict is possible."""


def git(root, *args):
    try:
        done = subprocess.run(["git", "-C", root, *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=GIT_TIMEOUT_S)
    except (OSError, subprocess.SubprocessError) as err:
        raise CannotRead(f"git {args[0]} did not run: {err}") from err
    if done.returncode != 0:
        raise CannotRead(f"git {args[0]}: {done.stderr.strip()}")
    return done.stdout


def few(names):
    names = list(names)
    more = len(names) - NAMES_SHOWN
    return ", ".join(names[:NAMES_SHOWN]) + (f" and {more} more" if more > 0 else "")


def read(root, path):
    with open(os.path.join(root, path), encoding="utf-8", errors="replace") as file:
        return file.read()


def ownership(root, files):
    authors = Counter(git(root, "log", "--format=%aN").splitlines())
    if len(authors) > 1:
        yield Finding(PRICE, "ownership", f"{len(authors)} people wrote code: {few(authors)}", "have a signed assignment of rights from each, to the company that sells")
    total = sum(authors.values())
    top, count = authors.most_common(1)[0]
    if total >= MIN_COMMITS_TO_JUDGE and count / total >= KEY_PERSON_SHARE:
        yield Finding(PRICE, "key person", f"{top} made {count} of {total} commits", "write the runbook and let someone else do one release from it")
    helped = sum(1 for body in git(root, "log", "--format=%B%x00").split("\0") if AI_TRAILER.search(body))
    if helped:
        yield Finding(TIDY, "ownership", f"{helped} commits name an AI as author", "keep the record of the human decisions: design notes, reviews, reasons in commit messages")
    if not any(re.match(r"(?i)licen[cs]e", path) for path in files):
        yield Finding(TIDY, "ownership", "no licence or ownership notice in the root", "add one that names the company that owns the code")


def one_laptop(root, files):
    changed = [line for line in git(root, "status", "--porcelain").splitlines() if line]
    if changed:
        yield Finding(PRICE, "one laptop", f"{len(changed)} files are changed or new and not committed", "commit them; what is not in version control is not for sale")
    if not git(root, "remote").strip():
        yield Finding(PRICE, "one laptop", "the repository has no remote", "push it to a private repository in the company's name")
    elif (ahead := len(git(root, "log", "--branches", "--not", "--remotes", "--format=%h").splitlines())):
        yield Finding(PRICE, "one laptop", f"{ahead} commits were never pushed", "push them")


def secrets(root, files):
    seen = {}
    commit = path = ""
    for line in git(root, "log", "--all", "-p", "-U0", "--no-color", "--format=commit %h").splitlines():
        if line.startswith("commit "):
            commit = line.split()[1]
        elif line.startswith("+++ "):
            path = line[len("+++ b/"):]
        elif line.startswith("+") and not TEST_FILE.search(path):
            for label, pattern in SECRET_PATTERNS:
                if pattern.search(line):
                    seen.setdefault((path, label), commit)
                    break
    # A known key format is a key. A quoted word after "password" can also be an example, so a person decides.
    sure = {place: found_in for place, found_in in seen.items() if place[1] != "assigned secret"}
    maybe = {place: found_in for place, found_in in seen.items() if place not in sure}
    for level, places, what in ((STOPS, sure, "hold a key"), (PRICE, maybe, "read like a password")):
        if places:
            shown = few(f"{path} ({label}, {commit})" for (path, label), commit in places.items())
            yield Finding(level, "secrets", f"{len(places)} places in the history {what}: {shown}", "check each; revoke and replace the real ones, removing the line is not enough")


def npm_licences(root, files):
    for lock in (path for path in files if os.path.basename(path) == "package-lock.json"):
        strong, weak, unknown = [], [], []
        for place, package in json.loads(read(root, lock)).get("packages", {}).items():
            if "node_modules/" not in place or package.get("dev") or package.get("link"):
                continue
            name, licence = place.split("node_modules/")[-1], str(package.get("license", ""))
            # With "MIT OR GPL" the user picks, so only what every option asks for counts.
            options = [part for part in re.split(r"(?i)\s+or\s+", licence.strip("() ")) if part]
            if NOT_A_LICENCE.match(licence):
                unknown.append(name)
            elif all(STRONG_COPYLEFT.search(part) for part in options):
                strong.append(f"{name} ({licence})")
            elif all(STRONG_COPYLEFT.search(part) or WEAK_COPYLEFT.search(part) for part in options):
                weak.append(f"{name} ({licence})")
        if strong:
            yield Finding(STOPS, "licences", f"{lock}: strong copyleft in what ships: {few(strong)}", "replace it, or have a lawyer write down why it does not reach your code")
        if weak:
            yield Finding(TIDY, "licences", f"{lock}: weak copyleft in what ships: {few(weak)}", "ship it unchanged and with its notice")
        if unknown:
            yield Finding(PRICE, "licences", f"{lock}: no licence stated: {few(unknown)}", "look each one up and write down what you found")


def build(root, files):
    present = set(files)
    for path in files:
        locks = LOCKS.get(os.path.basename(path))
        if not locks:
            continue
        folder, found = os.path.dirname(path), False
        while True:
            found = found or any("/".join(filter(None, (folder, lock))) in present for lock in locks)
            if found or not folder:
                break
            folder = os.path.dirname(folder)
        if not found:
            yield Finding(PRICE, "build", f"{path} has no lock file", "commit the lock file, so that next month's build equals today's")
    if not any(TEST_FILE.search(path) for path in files):
        yield Finding(PRICE, "build", "no tests", "start with the three workflows customers pay for")
    pipelines = [path for path in files if path.startswith(CI_PLACES)]
    if not pipelines:
        yield Finding(PRICE, "build", "no pipeline: tests run only when someone thinks of it", "run tests, a secret scan and a dependency scan on every change")
    loose = {f"{action}@{version}" for path in pipelines for action, version in ACTION.findall(read(root, path)) if not action.startswith("./") and not COMMIT_HASH.match(version)}
    if loose:
        yield Finding(TIDY, "build", f"pipeline steps not pinned to a commit: {few(sorted(loose))}", "pin each to a full commit hash")


def papers(root, files):
    for name, (pattern, why) in PAPERS.items():
        if not any(pattern.search(path) for path in files):
            yield Finding(TIDY, "papers", f"no {name}", why)


def shape(root, files):
    code = [path for path in files if os.path.splitext(path)[1].lower() in CODE_SUFFIXES and not SKIPPED_NAME.search(path) and not BUNDLE.search(path) and not SKIPPED_DIRS & set(path.split("/"))]
    long, services = [], set()
    for path in code:
        text = read(root, path)
        lines = text.count("\n") + 1
        if lines > MAX_FILE_LINES and not TEST_FILE.search(path):
            long.append((lines, path))
        services.update(name for name in ENV_NAME.findall(text) if CREDENTIAL_NAME.search(name))
    if long:
        yield Finding(PRICE, "handover", f"{len(long)} files over {MAX_FILE_LINES} lines: " + few(f"{path} ({lines})" for lines, path in sorted(long, reverse=True)), "split by responsibility, the largest first")
    if services:
        yield Finding(TIDY, "outside services", f"the code asks for {len(services)} credentials: {few(sorted(services))}", "list each service, its contract, its cost per customer and what you do when it stops")


CHECKS = (ownership, one_laptop, secrets, npm_licences, build, papers, shape)


def look(root):
    root = git(root, "rev-parse", "--show-toplevel").strip()
    files = [path for path in git(root, "-c", "core.quotepath=off", "ls-files").splitlines() if os.path.isfile(os.path.join(root, path))]
    if not files or not git(root, "rev-list", "--all", "--max-count=1").strip():
        raise CannotRead("the repository has no committed files")
    found = [finding for check in CHECKS for finding in check(root, files)]
    return sorted(found, key=lambda finding: (STOPS, PRICE, TIDY).index(finding.level))


def main(argv):
    targets = [arg for arg in argv if not arg.startswith("--")]
    try:
        found = look(targets[0] if targets else ".")
    except (CannotRead, OSError, json.JSONDecodeError) as err:
        print(f"not checked: {err}", file=sys.stderr)
        return 2
    if "--json" in argv:
        print(json.dumps({"findings": [asdict(finding) for finding in found], "not_seen": NOT_SEEN}, indent=1))
    else:
        for finding in found:
            print(f"{finding.level:<6} {finding.area}: {finding.text}\n       fix: {finding.fix}")
        count = Counter(finding.level for finding in found)
        print(f"\n{count[STOPS]} stop a deal, {count[PRICE]} cost price, {count[TIDY]} cost trust.")
        print("Not seen by this check, and asked by every buyer:")
        print("\n".join(f"- {line}" for line in NOT_SEEN))
    return 1 if any(finding.level == STOPS for finding in found) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
