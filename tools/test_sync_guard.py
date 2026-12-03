"""Tests for sync_guard.py on throwaway git repos and a pretend place. Run: python -m unittest tools/test_sync_guard.py"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sync_guard as g  # noqa: E402

PROJECT = {"name": "T", "servePlaceIds": [1], "tree": {
    "$className": "DataModel",
    "ReplicatedStorage": {"Packages": {"$path": "Packages"}, "Shared": {"$path": "src/shared"}},
    "ServerScriptService": {"Server": {"$path": "src/server"}}}}


class Guard(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.r = Path(self.tmp.name)
        self.sh("init", "-q", "-b", "main")
        self.write("default.project.json", json.dumps(PROJECT))
        self.write("src/shared/A.luau", "return 1\n")
        self.write("src/server/init.server.luau", "print(1)\n")
        self.first = self.commit("first")
        self.roots = g.mapped_roots(self.r)

    def tearDown(self):
        self.tmp.cleanup()

    def sh(self, *a):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false", *a],
                              cwd=self.r, check=True, capture_output=True).stdout.decode().strip()

    def write(self, rel, text):
        p = self.r / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(text.encode())

    def commit(self, name):
        self.sh("add", "-A")
        self.sh("commit", "-q", "-m", name)
        return self.sh("rev-parse", "HEAD")

    def place(self, **changes):
        """The place as if HEAD's files had been synced, with some scripts changed (None = not there)."""
        p = {"ReplicatedStorage.Shared.A": g.mark(b"return 1"), "ServerScriptService.Server": g.mark(b"print(1)")}
        for k, v in changes.items():
            name = {"A": "ReplicatedStorage.Shared.A", "B": "ReplicatedStorage.Shared.B"}[k]
            p.pop(name, None)
            if v is not None:
                p[name] = g.mark(v.encode())
        return p

    def judge(self, place, only=None, allow=(), ours=()):
        return g.judge(self.r, place, g.local_scripts(self.r, self.roots), self.roots, set(ours), only, set(allow))

    def test_same_code_is_fine(self):
        stop, n = self.judge(self.place())
        self.assertEqual(stop, [])
        self.assertEqual(n["same"], 2)

    def test_line_endings_do_not_matter(self):
        self.write("src/shared/A.luau", "local a = 1\r\nreturn a\r\n")
        self.assertEqual(self.judge(self.place(A="local a = 1\nreturn a"))[0], [])

    def test_my_newer_file_may_replace_an_older_one(self):
        self.write("src/shared/A.luau", "return 2\n")
        self.commit("newer")
        stop, n = self.judge(self.place(A="return 1"))
        self.assertEqual((stop, n["safe to replace"]), ([], 1))

    def test_THE_ROLLBACK_old_branch_over_newer_place(self):
        """What happened four times: main got new code, it was synced, then a branch from before it was synced."""
        self.sh("checkout", "-q", "-b", "combat")
        self.write("src/server/init.server.luau", "print(1)\n")
        self.sh("checkout", "-q", "main")
        self.write("src/shared/A.luau", "return 2\n")
        self.write("src/shared/B.luau", "return 'dragon'\n")
        self.commit("dragon")
        self.sh("checkout", "-q", "combat")
        self.assertEqual(len(g.behind_main(self.r, "main")), 1)  # the first check already stops it
        stop, _ = self.judge(self.place(A="return 2", B="return 'dragon'"))
        self.assertEqual(len(stop), 2)  # and so does the second, alone
        self.assertTrue(any("B.luau" in s and "delete" in s for s in stop))
        self.assertTrue(any("A.luau" in s and "overwrite" in s for s in stop))

    def test_the_other_branch_is_ahead_in_the_place(self):
        """The place holds the teammate's branch work that is not in main yet: main is complete, the sync still loses it."""
        self.sh("checkout", "-q", "-b", "combat")
        self.write("src/shared/A.luau", "return 'kit'\n")
        self.commit("kit")
        self.sh("checkout", "-q", "main")
        self.assertEqual(g.behind_main(self.r, "main"), [])
        self.assertEqual(len(self.judge(self.place(A="return 'kit'"))[0]), 1)

    def test_text_in_no_commit_stops(self):
        stop, _ = self.judge(self.place(A="return 'typed in Studio'"))
        self.assertEqual(len(stop), 1)
        self.assertIn("no commit", stop[0])

    def test_script_only_in_the_place_stops(self):
        stop, _ = self.judge(self.place(B="return 'new in Studio'"))
        self.assertEqual(len(stop), 1)
        self.assertIn("only in the place", stop[0])

    def test_my_own_earlier_draft_is_mine(self):
        self.write("src/shared/A.luau", "return 'draft 2'\n")
        draft = f"src/shared/A.luau {g.mark(b'return 1.5')}"
        self.assertEqual(len(self.judge(self.place(A="return 1.5"))[0]), 1)
        self.assertEqual(self.judge(self.place(A="return 1.5"), ours=[draft])[0], [])

    def test_a_file_deleted_on_purpose_may_go(self):
        self.write("src/shared/B.luau", "return 'old'\n")
        self.commit("add")
        (self.r / "src/shared/B.luau").unlink()
        self.commit("remove")
        self.assertEqual(self.judge(self.place(B="return 'old'"))[0], [])

    def test_new_uncommitted_file_is_fine(self):
        self.write("src/shared/B.luau", "return 'mine'\n")
        stop, n = self.judge(self.place())
        self.assertEqual((stop, n["new to the place"]), ([], 1))

    def test_only_my_files(self):
        """Writing one script does not touch the others' work, so that work does not stop it."""
        self.write("src/shared/A.luau", "return 2\n")
        place = self.place(A="return 1", B="return 'theirs'")
        self.assertEqual(self.judge(place, only={"src/shared/A.luau"})[0], [])
        self.assertEqual(len(self.judge(self.place(A="theirs"), only={"src/shared/A.luau"})[0]), 1)

    def test_allow_by_hand(self):
        stop, n = self.judge(self.place(A="return 'x'"), allow=["src/shared/A.luau"])
        self.assertEqual((stop, n["allowed by hand"]), ([], 1))

    def test_a_cut_answer_is_never_a_go_ahead(self):
        good = "GUARD 2\na.b|1:2\nc.d|3:4\nGUARD END"
        self.assertEqual(len(g.parse_place(good)), 2)
        for bad in ("", "GUARD 3\na.b|1:2\nc.d|3:4\nGUARD END", "GUARD 2\na.b|1:2", "GUARD 0\n\nGUARD END"):
            with self.assertRaises(g.CannotCheck):
                g.parse_place(bad)


if __name__ == "__main__":
    unittest.main()
