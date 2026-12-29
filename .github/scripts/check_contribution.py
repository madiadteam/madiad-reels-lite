#!/usr/bin/env python3
"""Security check for a pull request. Python 3 standard library only.

The workflow runs this file from the base branch. It reads the pull request through the GitHub
REST API and never checks out or runs anything from it.

It lists changes that need a careful look. On a pull request from a fork an unaccepted finding
fails the check. On a branch of this repository the findings are printed and the check passes.
The repository owner accepts the findings of one exact commit with a comment on the pull request:

    security-ok <full 40 character commit id>

on a line of its own (a quoted line does not count), and then runs the check again. Anything the script cannot read makes the check fail.

Everything that comes from the pull request (file names, text) is untrusted data.
"""
import json
import os
import re
import sys
import unicodedata
import urllib.request

MAX_FILES = 3000
MAX_LINE = 2000
PER_PAGE = 100


class Refused(Exception):
    """The check cannot be completed, so it fails."""


# ---- what counts as a finding ------------------------------------------------

MANIFESTS = {
    "package.json", "package-lock.json", "npm-shrinkwrap.json", "yarn.lock", "pnpm-lock.yaml",
    "pnpm-workspace.yaml", "bun.lock", "bun.lockb", ".npmrc", ".yarnrc", ".yarnrc.yml",
    ".pnpmfile.cjs", "binding.gyp", "pyproject.toml", "setup.py", "setup.cfg", "pipfile",
    "pipfile.lock", "poetry.lock", "uv.lock", ".pre-commit-config.yaml", ".gitmodules",
}
REQUIREMENTS = re.compile(r"^(requirements|constraints)[^/]*\.(txt|in)$")
# Text that AI assistants follow on the computer of whoever uses this repository.
ASSISTANT_FILES = {"agents.md", "claude.md", "gemini.md", "skill.md", ".cursorrules", ".windsurfrules", ".mcp.json"}
ASSISTANT_FOLDERS = {"skills", ".claude", ".cursor", ".codex", ".gemini", ".agents"}
HOOK_FOLDERS = {".husky", ".githooks"}
# Files that change how git stores or shows the others, or that the checks themselves run.
REPOSITORY_SETTINGS = re.compile(r"^(\.gitattributes|eslint\.config\.[a-z]+|\.eslintrc(\.[a-z]+)?)$")
KEY_FILES = re.compile(r"^(\.env(\..*)?|.*\.(pem|key|p12|pfx))$")

PROSE_SUFFIXES = (".md", ".markdown", ".txt", ".rst", ".adoc")
PROSE_NAMES = {"license", "notice", "authors"}
SHELL_SUFFIXES = (".sh", ".bash", ".zsh", ".ps1", ".bat", ".cmd")

# Characters a reader cannot see, or that change the order text is shown in.
# U+FE0F is left out: it is part of ordinary emoji.
HIDDEN_EXTRA = {0x115F, 0x1160, 0x17B4, 0x17B5, 0x2028, 0x2029, 0x2800, 0x3164, 0xFFA0, 0x034F,
                *range(0xFE00, 0xFE0F)}

KEY_PATTERNS = re.compile(
    r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{16,}"
    r"|[sr]k_live_[A-Za-z0-9]{16,}|whsec_[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}"
    r"|xox[abprs]-[A-Za-z0-9-]{10,}|npm_[A-Za-z0-9]{30,}"
    # The lookbehind keeps this linear: without it every "eyJ" inside one long run is tried again.
    r"|(?<![A-Za-z0-9_-])eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{10,}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----|AGE-SECRET-KEY-1[0-9A-Z]{20,}"
    r"|(?i:api[_-]?key|secret|token|passw(or)?d)[\"']?\s*[:=]\s*[\"'][A-Za-z0-9+/_=.-]{16,}[\"']"
)
PROCESS = re.compile(
    r"child_process|\bexec(File)?(Sync)?\s*\(|\bspawn(Sync)?\s*\(|\bfork\s*\(|\bsubprocess\b"
    r"|\bos\.(system|popen|exec\w*|spawn\w*|posix_spawn\w*|startfile)\b|\bfrom\s+os\s+import\b"
    r"|\bPopen\b|\bshell\s*=\s*True|\bpty\.spawn\b|\bDeno\.(Command|run)\b|\bBun\.(spawn\w*|\$)"
    r"|\bimport\s+([\w.]+\s*,\s*){0,20}os\s+as\b"
)
EVALUATE = re.compile(
    r"\beval\s*\(|\bnew\s+Function\b|(?<![\w.])Function\s*\(|\bvm\.(run\w+|Script|compileFunction)\b"
    r"|(?<![\w.])(exec|compile)\s*\(|__import__|__builtins__|\bimportlib\b"
    r"|\b(pickle|marshal|dill)\.loads?\b|\byaml\.(unsafe_load|load)\s*\("
    r"|\bset(Timeout|Interval)\s*\(\s*[\"'`]"
    r"|\b(require|import)\s*\((?!\s*(?P<quote>[\"'])[^\"'`]*(?P=quote)\s*\))"
    r"|\bgetBuiltinModule\b|\bconstructor\b[\"'`\]]{0,2}\s{0,9}(\?\.|\.)?\s{0,9}\[?[\"'`]?constructor\b"
)
NETWORK = re.compile(
    r"\bfetch\s*\(|\bXMLHttpRequest\b|\bWebSocket\s*\(|\bEventSource\s*\(|\bsendBeacon\b|\burllib\b"
    r"|\bhttp\.client\b|\brequests\.\w+\s*\(|\bhttpx\b|\baiohttp\b|\bsocket\b|\bsmtplib\b|\bftplib\b"
    r"|\baxios\b|[\"'](node:)?(https?|net|tls|dns|dgram)[\"']|\bcurl\s|\bwget\s|\bhttpRequest\w*\s*\("
    r"|\[\s{0,9}[\"'`]httpRequest\w*[\"'`]\s{0,9}\]"
)
ADDRESS = re.compile(
    r"(?i:https?|wss?|ftp)://[^\s\"'<>()`\\]*|(?<=[\"'(=])//[A-Za-z0-9-]+\.[A-Za-z0-9.-]+"
    r"|(?<![\w.])(\d{1,3}\.){3}\d{1,3}(?![\w.])"
)
XML_NAMESPACES = {"http://www.w3.org/2000/svg", "http://www.w3.org/1999/xlink", "http://www.w3.org/1999/xhtml"}


def hidden_characters(text):
    """Code points in text that a reader cannot see. A tab is allowed."""
    found = []
    for ch in text:
        code = ord(ch)
        if ch == "\t":
            continue
        if (unicodedata.category(ch) in ("Cc", "Cf", "Co", "Cs") or code in HIDDEN_EXTRA
                or 0xE0000 <= code <= 0xE01EF):
            found.append("U+%04X" % code)
    return sorted(set(found))


def path_reasons(path):
    """Why this file name needs a look."""
    parts = path.lower().split("/")
    name = parts[-1]
    reasons = []
    if ".github" in parts:
        reasons.append("is under .github/ (workflows and repository rules)")
    if name in MANIFESTS or REQUIREMENTS.match(name):
        reasons.append("is a package manifest, lock file or install setting")
    if HOOK_FOLDERS.intersection(parts[:-1]):
        reasons.append("is an install or git hook")
    if name in ASSISTANT_FILES or ASSISTANT_FOLDERS.intersection(parts[:-1]):
        reasons.append("holds instructions that AI assistants follow")
    if REPOSITORY_SETTINGS.match(name):
        reasons.append("changes how git or the checks treat other files")
    if KEY_FILES.match(name):
        reasons.append("may hold a key or a private setting")
    if hidden_characters(path):
        reasons.append("has hidden characters in its name")
    return reasons


def mode_reasons(mode):
    if mode == "100644":
        return []
    return [{"120000": "is a symbolic link", "160000": "is a git submodule",
             "100755": "is an executable file"}.get(mode, "has an unusual file mode %s" % mode)]


def patch_lines(patch):
    """(added, removed) lines of a patch. Added lines come with their line number.

    Split on the newline only: str.splitlines also splits on characters that must be seen here.
    """
    added, removed, number = [], [], 0
    for line in patch.split("\n"):
        if line.startswith("@@"):
            match = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)", line)
            if not match:
                raise Refused("cannot read a patch")
            number = int(match.group(1))
        elif line.startswith("+"):
            added.append((number, line[1:]))
            number += 1
        elif line.startswith("-"):
            removed.append(line[1:])
        elif not line.startswith("\\"):
            number += 1
    return added, removed


def is_prose(path):
    name = path.lower().split("/")[-1]
    if REQUIREMENTS.match(name):
        return False
    return name.endswith(PROSE_SUFFIXES) or name in PROSE_NAMES


def addresses(line):
    return {m.group(0) for m in ADDRESS.finditer(line)} - XML_NAMESPACES


def line_reasons(path, added, removed):
    """Why the added lines need a look: {reason: first line number}."""
    reasons = {}
    known = set()
    for line in removed:
        known |= addresses(line)
    code = not is_prose(path)
    shell = path.lower().endswith(SHELL_SUFFIXES)
    for number, line in added:
        if line.endswith("\r"):
            line = line[:-1]
        hidden = hidden_characters(line)
        if hidden:
            reasons.setdefault("adds hidden or direction changing characters (%s)" % " ".join(hidden[:5]), number)
        if len(line) > MAX_LINE:
            reasons.setdefault("adds a line longer than %d characters" % MAX_LINE, number)
        if KEY_PATTERNS.search(line):
            reasons.setdefault("adds text that looks like a key or password", number)
        if not code:
            continue
        if PROCESS.search(line) or (shell and line.strip() and not line.strip().startswith("#")):
            reasons.setdefault("adds code that starts processes", number)
        if EVALUATE.search(line):
            reasons.setdefault("adds code that runs text as code or loads code by name", number)
        if NETWORK.search(line) or addresses(line) - known:
            reasons.setdefault("adds a network address or code that opens a connection", number)
    return reasons


def review(files, modes):
    """Findings for the files of a pull request: a list of (path, line or None, reason)."""
    findings = []
    for entry in files:
        path, status = entry["filename"], entry["status"]
        previous = entry.get("previous_filename")
        if previous and is_prose(previous) and not is_prose(path):
            # The lines that did not change were never looked at as code.
            findings.append((path, None, "was a document and is renamed to a code file"))
        names = [path] + ([previous] if previous else [])
        for name in names:
            findings.extend((name, None, reason) for reason in path_reasons(name))
        if status != "removed":
            if path not in modes:
                findings.append((path, None, "is not in the commit tree, so its file mode is unknown"))
            else:
                findings.extend((path, None, reason) for reason in mode_reasons(modes[path]))
        patch = entry.get("patch")
        if patch is None:
            findings.append((path, None, "has no text diff (binary, too large, empty or only renamed)"))
            continue
        added, removed = patch_lines(patch)
        if len(added) != entry["additions"] or len(removed) != entry["deletions"]:
            findings.append((path, None, "has a diff that GitHub cut short"))
        findings.extend((path, number, reason) for reason, number in line_reasons(path, added, removed).items())
    return findings


def accepted(comments, head):
    """True when the repository owner wrote "security-ok <head>", alone on a line, for this exact commit."""
    return any(c.get("author_association") == "OWNER"
               and any(line.split() == ["security-ok", head] for line in (c.get("body") or "").split("\n"))
               for c in comments)


def is_fork(pull):
    """A pull request whose branch is not in this repository (a deleted fork counts too)."""
    head_repo = pull["head"].get("repo")
    return not head_repo or head_repo["id"] != pull["base"]["repo"]["id"]


def safe(text):
    """Untrusted text, made harmless for the job log: one line, no workflow commands."""
    shown = "".join(ch if ch.isprintable() else "\\u{%04X}" % ord(ch) for ch in str(text))
    return shown.replace("::", ":\\:").replace("##[", "#\\#[")[:300]


# ---- GitHub ------------------------------------------------------------------

class Api:
    def __init__(self, token, base="https://api.github.com"):
        self.token, self.base = token, base.rstrip("/")

    def _call(self, path, data=None):
        request = urllib.request.Request(
            self.base + path, data=None if data is None else json.dumps(data).encode(),
            headers={"Authorization": "Bearer " + self.token, "Accept": "application/vnd.github+json",
                     "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "pull-request-check"})
        with urllib.request.urlopen(request, timeout=60) as answer:
            return json.load(answer)

    def get(self, path):
        return self._call(path)

    def post(self, path, data):
        return self._call(path, data)

    def pages(self, path, key=None):
        """Every item of a list endpoint."""
        items = []
        for page in range(1, 101):
            answer = self.get("%s%sper_page=%d&page=%d" % (path, "&" if "?" in path else "?", PER_PAGE, page))
            batch = answer[key] if key else answer
            items.extend(batch)
            if len(batch) < PER_PAGE:
                return items
        raise Refused("a list is too long to read: " + path)


def check(api, repo, number, head, say=print):
    """The exit code of the check for pull request `number` at commit `head`."""
    if not re.fullmatch(r"[0-9a-f]{40}", head):
        raise Refused("the event has no full commit id")
    address = "/repos/%s/pulls/%d" % (repo, number)
    pull = api.get(address)
    if pull["head"]["sha"] != head:
        raise Refused("the branch moved since this run started; the run for the new commit decides")
    if pull["changed_files"] > MAX_FILES:
        raise Refused("more than %d changed files" % MAX_FILES)
    files = api.pages(address + "/files")
    if len(files) != pull["changed_files"]:
        raise Refused("read %d of %d changed files" % (len(files), pull["changed_files"]))
    tree = api.get("/repos/%s/git/trees/%s?recursive=1" % (repo, head))
    if tree.get("truncated"):
        raise Refused("the file tree is too large to read")
    findings = review(files, {item["path"]: item["mode"] for item in tree["tree"]})
    comments = api.pages("/repos/%s/issues/%d/comments" % (repo, number))
    if api.get(address)["head"]["sha"] != head:
        raise Refused("the branch moved while it was being read")

    if not findings:
        say("No findings in %d changed files." % len(files))
        return 0
    say("%d finding(s) in commit %s:" % (len(findings), head))
    for path, line, reason in findings:
        say("  - %s%s %s" % (safe(path), "" if line is None else " (line %d)" % line, safe(reason)))
    if not is_fork(pull):
        say("This branch is in the repository itself: the findings are for information.")
        return 0
    if accepted(comments, head):
        say("The repository owner accepted these findings for this commit.")
        return 0
    say("A maintainer has to read these changes. To accept them for this commit, the repository owner")
    say("comments on the pull request, on a line of its own, the words below and runs this check again:")
    say("    security-ok %s" % head)
    return 1


def main(env=os.environ):
    try:
        with open(env["GITHUB_EVENT_PATH"], encoding="utf-8") as handle:
            event = json.load(handle)["pull_request"]
        api = Api(env["GITHUB_TOKEN"], env.get("GITHUB_API_URL") or "https://api.github.com")
        return check(api, env["GITHUB_REPOSITORY"], int(event["number"]), event["head"]["sha"])
    except Refused as reason:
        print("The check failed: " + safe(reason))
    except Exception as error:  # fail closed on anything unexpected
        print("The check could not be completed: " + safe("%s: %s" % (type(error).__name__, error)))
    return 1


if __name__ == "__main__":
    sys.exit(main())
