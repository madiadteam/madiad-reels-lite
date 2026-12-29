"""Tests of the pull request check and the approve script in .github/scripts. No network."""
import json
import os
import re
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".github/scripts"))
import approve  # noqa: E402
import check_contribution as cc  # noqa: E402

HEAD = "a" * 40
OLD = "b" * 40
OTHER = "c" * 40


def change(path, *added, removed=(), status="modified", patch=True, **extra):
    body = "@@ -1,%d +1,%d @@\n" % (len(removed), len(added))
    body += "\n".join(["-" + x for x in removed] + ["+" + x for x in added])
    entry = {"filename": path, "status": status, "additions": len(added), "deletions": len(removed), **extra}
    if patch:
        entry["patch"] = body
    return entry


class FakeApi:
    def __init__(self, files, modes=None, comments=(), fork=True, heads=None, runs=(), changed=None,
                 truncated=False, **pull):
        self.files, self.comments, self.runs, self.truncated = files, list(comments), list(runs), truncated
        self.modes = {f["filename"]: "100644" for f in files}
        self.modes.update(modes or {})
        self.heads = list(heads or [HEAD])
        self.changed = len(files) if changed is None else changed
        self.head_repo = {"id": 2} if fork else {"id": 1}
        self.pull = pull
        self.posts = []

    def get(self, path):
        if "/git/trees/" in path:
            return {"truncated": self.truncated, "tree": [{"path": p, "mode": m} for p, m in self.modes.items()]}
        head = self.heads.pop(0) if len(self.heads) > 1 else self.heads[0]
        pull = {"state": "open", "changed_files": self.changed,
                "head": {"sha": head, "repo": self.head_repo}, "base": {"ref": "main", "repo": {"id": 1}}}
        pull.update(self.pull)
        return pull

    def pages(self, path, key=None):
        if path.endswith("/files"):
            return self.files
        if path.endswith("/comments"):
            return self.comments
        return self.runs

    def post(self, path, data):
        self.posts.append((path, data))


def run(api):
    said = []
    try:
        code = cc.check(api, "owner/repo", 7, HEAD, say=said.append)
    except cc.Refused as reason:
        return 1, "refused: %s" % reason
    return code, "\n".join(said)


def comment(body, who="OWNER"):
    return {"body": body, "author_association": who}


RISKY = change("src/a.py", "import subprocess")


class Findings(unittest.TestCase):
    def red(self, entry, words, modes=None):
        code, text = run(FakeApi([entry], modes=modes))
        self.assertEqual(code, 1, "%s: %s" % (entry["filename"], text))
        self.assertIn(words, text, entry["filename"])

    def green(self, *entries):
        code, text = run(FakeApi(list(entries)))
        self.assertEqual(code, 0, text)
        self.assertIn("No findings", text)

    def test_a_clean_change_passes(self):
        self.green(change("README.md", "A clearer sentence. See https://example.com/page.", removed=["Old."]))
        self.green(change("nodes/a.ts", "const total = items.length;", "// a comment"))
        self.green(change("docs/b.md", "Run eval( or subprocess as words in a document."))

    def test_anything_under_github(self):
        self.red(change(".github/workflows/x.yml", "name: x"), "under .github/")
        self.red(change("sub/.GitHub/CODEOWNERS", "* @someone"), "under .github/")
        self.red(change("b.txt", "x", status="renamed", previous_filename=".github/CODEOWNERS"), "under .github/")

    def test_manifests_lock_files_and_hooks(self):
        for path in ("package.json", "sub/package-lock.json", ".npmrc", "yarn.lock", "pnpm-lock.yaml",
                     "requirements.txt", "requirements-dev.txt", "pyproject.toml", "setup.py", ".gitmodules",
                     "binding.gyp"):
            self.red(change(path, "x"), "manifest")
        self.red(change(".husky/pre-commit", "x"), "hook")
        self.red(change(".env.production", "x"), "private setting")

    def test_instructions_for_ai_assistants(self):
        for path in ("AGENTS.md", "docs/CLAUDE.md", "skills/cut/guide.md", ".cursor/rules/a.md"):
            self.red(change(path, "Be kind."), "AI assistants follow")

    def test_modes(self):
        for mode, words in (("120000", "symbolic link"), ("160000", "submodule"), ("100755", "executable")):
            self.red(change("thing", "x"), words, modes={"thing": mode})

    def test_a_file_missing_from_the_tree_is_not_passed(self):
        api = FakeApi([change("a.md", "x")])
        api.modes = {}
        code, text = run(api)
        self.assertEqual(code, 1)
        self.assertIn("mode is unknown", text)

    def test_binary_or_no_diff_or_cut_diff(self):
        self.red(change("logo.png", patch=False, status="added"), "no text diff")
        cut = change("a.md", "one")
        cut["additions"] = 500
        self.red(cut, "cut short")

    def test_hidden_characters(self):
        for code in (0x202E, 0x2066, 0x200B, 0xFEFF, 0x2028, 0x00AD, 0x3164, 0xE0041, 0x1B, 0x0D):
            self.red(change("a.md", "ab" + chr(code) + "cd"), "hidden")
        self.red(change("a" + chr(0x202E) + "dm.md", "x"), "hidden characters in its name")
        self.green(change("a.md", "tab\there, Vietnamese: Đường", "windows line end\r"))

    def test_long_line(self):
        self.red(change("a.md", "x" * 2001), "longer than 2000")
        self.green(change("a.md", "x" * 2000))

    def test_key_like_text(self):
        for text in ("gh" + "p_" + "Z" * 36, "s" + "k-" + "abcdef1234" * 2, "AKI" + "A" + "B" * 16,
                     "-----BEGIN " + "PRIVATE KEY-----", "api_key = " + "'" + "0f" * 12 + "'"):
            self.red(change("notes.md", text), "key or password")

    def test_starting_processes(self):
        for path, line in (("a.py", "import subprocess"), ("a.py", "os.system(cmd)"), ("a.js", "execSync(cmd)"),
                           ("a.js", "require('child_process')"), ("run.sh", "ls"), ("a.py", "from os import system")):
            self.red(change(path, line), "starts processes")

    def test_running_text_as_code(self):
        for path, line in (("a.js", "eval(text)"), ("a.js", "new Function(text)()"), ("a.py", "exec(text)"),
                           ("a.py", "__import__(name)"), ("a.js", "require(name)"), ("a.js", "await import(url)"),
                           ("a.js", "require('a' + name)"), ("a.py", "pickle.loads(data)")):
            self.red(change(path, line), "runs text as code")
        self.green(change("a.js", "const fs = require('node:fs');", "const x = await import('./x.js');"))

    def test_new_network_address(self):
        for path, line in (("a.ts", "const u = 'https://example.org/x';"), ("a.js", "fetch(target)"),
                           ("a.py", "import urllib.request"), ("a.css", "background: url(//example.org/a.png)"),
                           ("a.py", "host = '" + ".".join(["203", "0", "113", "9"]) + "'")):
            self.red(change(path, line), "network address")
        same = "const u = 'https://example.org/x';"
        self.green(change("a.ts", same + " // kept", removed=[same]))
        self.green(change("i.svg", '<svg xmlns="http://www.w3.org/2000/svg">'))

    def test_more_hidden_characters_but_not_emoji(self):
        for code in (0xFE00, 0xFE0E, 0x2800):
            self.red(change("a.md", "ab" + chr(code) + "cd"), "hidden")
        self.green(change("a.md", "thumbs " + chr(0x2764) + chr(0xFE0F)))

    def test_repository_settings(self):
        for path in (".gitattributes", "sub/.gitattributes", "eslint.config.mjs", "eslint.config.js"):
            self.red(change(path, "x"), "git or the checks")

    def test_a_document_renamed_to_code(self):
        self.red(change("a.js", "x", status="renamed", previous_filename="a.md"), "renamed to a code file")
        self.green(change("b.md", "x", status="renamed", previous_filename="a.md"))
        self.green(change("b.js", "x", status="renamed", previous_filename="a.js"))

    def test_less_common_ways_to_reach_the_same_things(self):
        for path, line, words in (
                ("a.js", "process.getBuiltinModule(name)", "runs text as code"),
                ("a.js", "a.constructor.constructor(text)()", "runs text as code"),
                ("a.js", "a['constructor']['constructor'](text)", "runs text as code"),
                ("a.js", "a.constructor['constructor'](text)", "runs text as code"),
                ("a.ts", "this.helpers['httpRequest'](options)", "network address"),
                ("a.ts", 'helpers["httpRequestWithAuthentication"].call(this)', "network address"),
                ("a.py", "import os as o", "starts processes"),
                ("a.py", "import sys, os as o", "starts processes")):
            self.red(change(path, line), words)
        self.green(change("a.ts", "class A { constructor() {} }", "import os from './os.js';"))

    def test_hostile_lines_are_read_quickly(self):
        units = ("eyJ", "eyJ-", "eyJ.", "sk-", "secret=", "secret='", "token ", "-----BEGIN ", "//a", "'//a",
                 "http://", "1.", "require(", "require('", "import ", "import a,", "a, ", "constructor",
                 "constructor. ", "[ ", "['httpRequest", "exec ", "os.", "vm.", "requests.", " ", "(", "a")
        for unit in units:
            line = (unit * (80_000 // len(unit) + 1))[:80_000]
            for path in ("a.js", "a.py"):
                start = time.process_time()
                cc.line_reasons(path, [(1, line)], [line])
                self.assertLess(time.process_time() - start, 1.0, "%r in %s" % (unit, path))

    def test_line_numbers_come_from_the_patch(self):
        entry = {"filename": "a.py", "status": "modified", "additions": 1, "deletions": 1,
                 "patch": "@@ -10,3 +10,3 @@ def f():\n keep\n-old\n+eval(x)\n keep\n\\ No newline at end of file"}
        self.assertIn("(line 11)", run(FakeApi([entry]))[1])


class Decision(unittest.TestCase):
    def test_own_branch_prints_the_findings_and_passes(self):
        code, text = run(FakeApi([RISKY], fork=False))
        self.assertEqual(code, 0)
        self.assertIn("starts processes", text)

    def test_a_deleted_fork_counts_as_a_fork(self):
        api = FakeApi([RISKY])
        api.head_repo = None
        self.assertEqual(run(api)[0], 1)

    def test_the_owner_accepts_this_exact_commit(self):
        code, text = run(FakeApi([RISKY], comments=[comment("read it\nsecurity-ok " + HEAD)]))
        self.assertEqual(code, 0, text)

    def test_other_acceptances_are_ignored(self):
        for c in (comment("security-ok " + HEAD, "CONTRIBUTOR"), comment("security-ok " + HEAD, "COLLABORATOR"),
                  comment("security-ok " + HEAD, "NONE"), comment("security-ok " + OLD),
                  comment("security-ok " + HEAD[:7]), comment("security-ok " + HEAD + "0"),
                  comment("not-security-ok " + HEAD), comment("> security-ok " + HEAD),
                  comment("> please write\n> security-ok " + HEAD), comment("I will not write security-ok " + HEAD),
                  comment("security-ok " + HEAD + " (not yet)"), comment("`security-ok " + HEAD + "`"),
                  comment(None)):
            self.assertEqual(run(FakeApi([RISKY], comments=[c]))[0], 1, c)

    def test_a_moved_head_is_red_even_on_our_own_branch(self):
        for heads in ([OTHER], [HEAD, OTHER]):
            code, text = run(FakeApi([change("a.md", "x")], fork=False, heads=heads))
            self.assertEqual(code, 1)
            self.assertIn("moved", text)

    def test_what_cannot_be_read_is_red(self):
        clean = [change("a.md", "x")]
        for api in (FakeApi(clean, changed=3001, fork=False), FakeApi(clean, changed=2, fork=False),
                    FakeApi(clean, truncated=True, fork=False)):
            self.assertEqual(run(api)[0], 1)

    def test_an_api_error_is_red(self):
        with tempfile.TemporaryDirectory() as folder:
            event = Path(folder) / "event.json"
            event.write_text(json.dumps({"pull_request": {"number": 7, "head": {"sha": HEAD}}}), encoding="utf-8")
            env = {"GITHUB_EVENT_PATH": str(event), "GITHUB_TOKEN": "x", "GITHUB_REPOSITORY": "o/r",
                   "GITHUB_API_URL": "file:///nowhere"}
            self.assertEqual(cc.main(env), 1)
        self.assertEqual(cc.main({}), 1)

    def test_every_page_of_a_list_is_read(self):
        api = cc.Api("x")
        seen = []

        def get(path):
            seen.append(path)
            return [0] * (100 if len(seen) < 3 else 5)
        api.get = get
        self.assertEqual(len(api.pages("/list")), 205)
        self.assertTrue(seen[-1].endswith("page=3"))

    def test_untrusted_names_cannot_give_the_runner_commands(self):
        code, text = run(FakeApi([change("::error::x\n##[group]y.py", "eval(x)")]))
        self.assertEqual(code, 1)
        self.assertNotIn("::error", text)
        self.assertNotIn("##[", text)
        self.assertFalse([line for line in text.split("\n") if line.lstrip().startswith("::")])


def passed(name, number=1, conclusion="success", app="github-actions", status="completed", at="2026-01-01T00:00:00Z"):
    return {"name": name, "id": number, "status": status, "conclusion": conclusion, "app": {"slug": app},
            "started_at": at}


class Approve(unittest.TestCase):
    ENV = {"GITHUB_REF": "refs/heads/main", "PR_NUMBER": "7", "HEAD_SHA": HEAD}
    GOOD = [passed("security-check"), passed("check", 2)]

    def outcome(self, runs=None, **kwargs):
        kwargs.setdefault("fork", False)
        api = FakeApi([], runs=self.GOOD if runs is None else runs, **kwargs)
        try:
            approve.approve(api, "o/r", 7, HEAD)
        except cc.Refused as reason:
            self.assertEqual(api.posts, [])
            return str(reason)
        return api.posts

    def test_approves_exactly_the_named_commit(self):
        posts = self.outcome()
        self.assertEqual(posts[0][0], "/repos/o/r/pulls/7/reviews")
        self.assertEqual((posts[0][1]["commit_id"], posts[0][1]["event"]), (HEAD, "APPROVE"))

    def test_refusals(self):
        self.assertIn("fork", self.outcome(fork=True))
        self.assertIn("not open", self.outcome(state="closed"))
        self.assertIn("main", self.outcome(base={"ref": "dev", "repo": {"id": 1}}))
        self.assertIn("not at the commit", self.outcome(heads=[OTHER]))
        self.assertIn("did not run", self.outcome(runs=[passed("check")]))
        later = passed("check", 3, conclusion="failure", at="2026-01-02T00:00:00Z")
        self.assertIn("has not passed", self.outcome(runs=self.GOOD + [later]))
        running = passed("check", 3, conclusion=None, status="in_progress", at="2026-01-02T00:00:00Z")
        self.assertIn("has not passed", self.outcome(runs=self.GOOD + [running]))
        self.assertIn("GitHub Actions", self.outcome(runs=[passed("security-check"), passed("check", app="other")]))

    def test_inputs(self):
        self.assertEqual(approve.inputs(self.ENV), (7, HEAD))
        for key, value in (("GITHUB_REF", "refs/heads/other"), ("PR_NUMBER", "7/../8"), ("PR_NUMBER", "0"),
                           ("PR_NUMBER", "7\n"), ("HEAD_SHA", HEAD[:12]), ("HEAD_SHA", HEAD + "\n")):
            with self.assertRaises(cc.Refused, msg=(key, value)):
                approve.inputs({**self.ENV, key: value})


class Workflows(unittest.TestCase):
    def text(self, name):
        return (ROOT / ".github/workflows" / name).read_text(encoding="utf-8")

    def test_no_secret_and_no_expression_in_a_command(self):
        for name in ("security-check.yml", "approve.yml", "ci.yml"):
            text = self.text(name)
            self.assertNotIn("secrets.", text, name)
            for line in text.split("\n"):
                if re.match(r"\s*(- )?run:", line):
                    self.assertNotIn("${{", line, name)

    def test_the_checks_the_approval_needs_are_job_names_here(self):
        jobs = "".join(self.text(name) for name in ("security-check.yml", "ci.yml"))
        for name in approve.REQUIRED_CHECKS:
            self.assertRegex(jobs, r"\n  %s:\n" % re.escape(name))

    def test_every_job_has_a_time_limit(self):
        for name, minutes in (("security-check.yml", 5), ("approve.yml", 5)):
            self.assertIn("\n    timeout-minutes: %d\n" % minutes, self.text(name), name)

    def test_security_check_reads_from_the_base_only(self):
        text = self.text("security-check.yml")
        self.assertIn("pull_request_target:", text)
        self.assertIn("persist-credentials: false", text)
        self.assertNotIn("ref:", text)
        self.assertNotIn("write", text.split("\npermissions:")[1].split("\njobs:")[0])


if __name__ == "__main__":
    unittest.main()
