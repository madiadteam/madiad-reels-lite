"""The scan's --already-public option: what is public already is not read again, what is new is read in full."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCAN = Path(__file__).resolve().parent.parent / "tools/quet-dau-vet.py"
CO_AUTHOR = "Co-Authored-By: An Assistant <noreply" + "@" + "example.org>"
BANNED = "secretword"


class AlreadyPublic(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.repo = Path(holder.name) / "repo"
        self.words = Path(holder.name) / "words.txt"
        self.words.write_text(BANNED + "\n", encoding="utf-8")
        self.repo.mkdir()
        self.git("init", "-q")

    def git(self, *args, name="MADIAD", mail="madiadteam" + "@" + "users.noreply.github.com"):
        return subprocess.run(["git", "-C", str(self.repo), "-c", "user.name=" + name, "-c", "user.email=" + mail,
                               "-c", "commit.gpgsign=false", *args],
                              check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, name, text, message="change", student=False):
        (self.repo / name).write_text(text, encoding="utf-8")
        self.git("add", "-A")
        who = {"name": "A Student", "mail": "student" + "@" + "example.org"} if student else {}
        self.git("commit", "-qm", message, **who)
        return self.git("rev-parse", "HEAD")

    def scan(self, *args):
        return subprocess.run([sys.executable, str(SCAN), "--thu-muc", str(self.repo), "--git",
                               "--tu", str(self.words), *args], capture_output=True, text=True)

    def assert_clean(self, done):
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_a_public_author_message_and_old_file_do_not_stop_the_scan(self):
        self.commit("a.md", BANNED + "\n", message="fix\n\n" + CO_AUTHOR, student=True)
        public = self.commit("a.md", "clean\n", student=True)
        before = self.scan().stdout  # control: without the option all three are findings
        for kind in ("danh-tinh-git", ": email:", "(git blob"):
            self.assertIn(kind, before)
        self.assert_clean(self.scan("--already-public", public))

    def test_a_new_commit_has_its_author_checked(self):
        public = self.commit("a.md", "clean\n")
        self.commit("b.md", "also clean\n", student=True)
        self.assertIn("danh-tinh-git", self.scan("--already-public", public).stdout)

    def test_a_new_commit_has_its_message_checked(self):
        public = self.commit("a.md", "clean\n")
        self.commit("b.md", "also clean\n", message="add\n\n" + CO_AUTHOR)
        out = self.scan("--already-public", public).stdout
        self.assertIn("(git: lời commit)", out)
        self.assertIn(": email:", out)

    def test_the_whole_tree_of_a_new_commit_is_scanned(self):
        public = self.commit("old.md", BANNED + "\n")
        self.commit("b.md", "clean\n")
        (self.repo / "old.md").unlink()  # not on disk: only the new commit's tree can show it
        out = self.scan("--already-public", public).stdout
        self.assertIn("old.md (git blob", out)
        self.assertIn(BANNED, out)

    def test_an_unknown_commit_is_an_error(self):
        self.commit("a.md", "clean\n")
        done = self.scan("--already-public", "0" * 40)
        self.assertEqual(done.returncode, 1)
        self.assertIn("loi-quet", done.stdout)


if __name__ == "__main__":
    unittest.main()
