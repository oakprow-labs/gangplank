# SPDX-License-Identifier: LGPL-2.1-only
import contextlib
import io
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import check_files

LINE = b"# SPDX-License-Identifier: LGPL-2.1-only\n"


class CheckFiles(unittest.TestCase):
    def problem(self, path, data=LINE, mode="100644"):
        return check_files.problem(path, mode, data)

    def test_a_text_file_of_a_known_kind_with_the_line_passes(self):
        for path in ("a.py", "docs/a.md", ".github/workflows/a.yml", "pyproject.toml", "map.svg", ".gitignore"):
            self.assertIsNone(self.problem(path), path)

    def test_any_other_kind_is_refused(self):
        for path in ("box.brep", "out/box", "a.txt", "a.md.zip", "a.PY", "lib.so", "docs/.gitignore", "docs/LICENSE"):
            self.assertIn("allow list", self.problem(path), path)

    def test_a_binary_file_under_a_known_name_is_refused(self):
        self.assertIn("plain text", self.problem("a.py", LINE + b"\0"))
        self.assertIn("plain text", self.problem("a.md", LINE + b"\xff\xfe"))

    def test_links_and_submodules_are_refused(self):
        self.assertIn("plain file", self.problem("a.md", mode="120000"))
        self.assertIn("plain file", self.problem("a.md", mode="160000"))
        self.assertIsNone(self.problem("a.py", mode="100755"))

    def test_the_licence_line_must_be_in_the_first_five_lines(self):
        self.assertIsNone(self.problem("a.py", b"\n" * 4 + LINE))
        self.assertIn("licence line", self.problem("a.py", b"\n" * 5 + LINE))

    def test_another_licence_is_refused(self):
        self.assertIn("licence line", self.problem("a.py", b"# SPDX-License-Identifier: MIT\n"))
        self.assertIn("licence line", self.problem("a.py", b"# SPDX-License-Identifier: LGPL-2.1-only OR MIT\n"))

    def test_legal_texts_by_others_need_no_line(self):
        self.assertIsNone(self.problem("LICENSE", b"text"))
        self.assertIsNone(self.problem("CLA.md", b"text"))


class WholeRun(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.git("init", "--quiet")
        self.commit("a.md", LINE)
        self.git("tag", "base")

    def git(self, *args):
        # Without the settings of whoever runs the tests, such as signing and hooks.
        env = os.environ | {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
        subprocess.run(["git", "-c", "user.name=a", "-c", "user.email=a", *args], cwd=self.root, env=env, check=True)

    def commit(self, path, data):
        """Commits the file with this content, or its removal if there is none."""
        file = self.root / path
        file.parent.mkdir(exist_ok=True)
        file.unlink() if data is None else file.write_bytes(data)
        self.git("add", "--all")
        self.git("commit", "--quiet", "--message", path)

    def run_check(self, base="base"):
        err = io.StringIO()
        with mock.patch.object(check_files, "ROOT", self.root), contextlib.redirect_stderr(err):
            status = check_files.main([base])
        return status, err.getvalue()

    def test_good_files_pass(self):
        self.commit("docs/b.md", LINE)
        self.assertEqual(self.run_check(), (0, ""))

    def test_a_name_with_other_letters_passes(self):
        self.commit("docs/é.md", LINE)
        self.assertEqual(self.run_check(), (0, ""))

    def test_a_file_that_is_added_but_not_committed_is_checked(self):
        (self.root / "box.brep").write_bytes(LINE)
        self.git("add", "--all")
        status, err = self.run_check()
        self.assertEqual(status, 1)
        self.assertIn("'box.brep' is not of a kind", err)

    def test_a_file_that_a_later_commit_deletes_is_still_refused(self):
        self.commit("box.brep", LINE)
        self.commit("box.brep", None)
        status, err = self.run_check()
        self.assertEqual(status, 1)
        self.assertIn("'box.brep' is not of a kind", err)
        self.assertIn("in commit", err)

    def test_it_is_still_refused_after_a_merge_commit(self):
        self.git("checkout", "--quiet", "-b", "side")
        self.commit("box.brep", LINE)
        self.commit("box.brep", None)
        self.git("checkout", "--quiet", "--detach", "base")
        self.git("merge", "--quiet", "--no-ff", "--no-edit", "side")
        self.assertEqual(self.run_check("HEAD^1")[0], 1)

    def test_commits_that_are_on_the_base_already_are_not_read(self):
        self.commit("box.brep", LINE)
        self.commit("box.brep", None)
        self.assertEqual(self.run_check("HEAD")[0], 0)

    def test_a_licence_line_may_be_added_by_a_later_commit(self):
        self.commit("b.py", b"")
        self.assertEqual(self.run_check()[0], 1)
        self.commit("b.py", LINE)
        self.assertEqual(self.run_check()[0], 0)

    def test_an_unknown_base_is_an_error(self):
        with self.assertRaises(subprocess.CalledProcessError):
            self.run_check("no-such-branch")


if __name__ == "__main__":
    unittest.main()
