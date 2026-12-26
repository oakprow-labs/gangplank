# SPDX-License-Identifier: LGPL-2.1-only
import contextlib
import io
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import check_files

LINE = b"# SPDX-License-Identifier: LGPL-2.1-only\n"
SCRIPT = Path(check_files.__file__).read_bytes()
WORKFLOW = Path(__file__).resolve().parent.parent / ".github" / "workflows" / "ci.yml"
# Without the settings of whoever runs the tests, such as signing and hooks.
ENV = os.environ | {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}


class CheckFiles(unittest.TestCase):
    def problem(self, path, data=LINE, mode="100644"):
        return check_files.problem(path, mode, data)

    def test_a_text_file_of_a_known_kind_with_the_line_passes(self):
        for path in (
            "a.py",
            "docs/a.md",
            ".github/workflows/a.yml",
            "pyproject.toml",
            "map.svg",
            ".gitignore",
            ".github/CODEOWNERS",
        ):
            self.assertIsNone(self.problem(path), path)

    def test_any_other_kind_is_refused(self):
        for path in (
            "box.brep",
            "out/box",
            "a.txt",
            "a.md.zip",
            "a.PY",
            "lib.so",
            "docs/.gitignore",
            "docs/LICENSE",
            "docs/CODEOWNERS",
        ):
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
        command = ["git", "-c", "user.name=a", "-c", "user.email=a", *args]
        return subprocess.run(command, cwd=self.root, env=ENV, stdout=subprocess.PIPE, check=True).stdout.strip()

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

    def test_a_name_with_a_tab_a_newline_quotes_or_a_backslash_is_read_whole(self):
        for name in ("a\tb", "a\nb", 'a"b', "a'b", "a\\b"):
            self.commit(f"{name}.md", LINE)
            self.assertEqual(self.run_check(), (0, ""), name)
        for name in ("c\td.brep", "c\nd.brep", 'c"d.brep', "c\\d.brep"):
            self.commit(name, LINE)
            self.assertIn(f"{name!r} is not of a kind", self.run_check()[1])

    def test_a_file_named_like_a_commit_does_not_stop_the_check(self):
        self.commit("HEAD", LINE)
        self.assertIn("'HEAD' is not of a kind", self.run_check()[1])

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

    def test_it_is_still_refused_when_a_branch_merged_along_the_way_deleted_it(self):
        self.git("checkout", "--quiet", "-b", "side")
        self.commit("box.brep", LINE)
        self.commit("box.brep", None)
        self.git("checkout", "--quiet", "--detach", "base")
        self.commit("b.md", LINE)
        self.git("merge", "--quiet", "--no-edit", "side")
        self.commit("c.md", LINE)
        self.assertIn("'box.brep' is not of a kind", self.run_check()[1])

    def test_a_file_that_only_a_merge_commit_adds_is_still_refused(self):
        self.git("checkout", "--quiet", "-b", "side")
        self.commit("b.md", LINE)
        self.git("checkout", "--quiet", "--detach", "base")
        self.git("merge", "--quiet", "--no-ff", "--no-commit", "side")
        self.commit("box.brep", LINE)
        self.commit("box.brep", None)
        self.assertIn("'box.brep' is not of a kind", self.run_check()[1])

    def test_commits_that_are_on_the_base_already_are_not_read(self):
        self.commit("box.brep", LINE)
        self.commit("box.brep", None)
        self.assertEqual(self.run_check("HEAD")[0], 0)

    def test_a_licence_line_may_be_added_by_a_later_commit(self):
        self.commit("b.py", b"")
        self.assertEqual(self.run_check()[0], 1)
        self.commit("b.py", LINE)
        self.assertEqual(self.run_check()[0], 0)

    def assert_entry_is_refused(self, mode, blob, path, message):
        """Checks one entry of git's index, which need not be a file on disk, before and after its removal."""
        self.git("update-index", "--add", "--cacheinfo", mode, blob, path)
        self.git("commit", "--quiet", "--message", "add")
        self.assertIn(f"{message}\n", self.run_check()[1])
        self.git("rm", "--quiet", "--cached", path)
        self.git("commit", "--quiet", "--message", "remove")
        self.assertIn(f"{message}, in commit", self.run_check()[1])

    def test_a_name_that_is_not_utf_8_is_refused(self):
        blob = self.git("rev-parse", "HEAD:a.md")
        self.assert_entry_is_refused("100644", blob, b"caf\xe9.md", r"'caf\udce9.md' has a name that is not UTF-8")

    def test_a_link_and_a_submodule_are_refused(self):
        blob = self.git("rev-parse", "HEAD:a.md")
        self.assert_entry_is_refused("120000", blob, "b.md", "'b.md' is not a plain file")
        self.assert_entry_is_refused("160000", "1" * 40, "c.md", "'c.md' is not a plain file")

    def test_an_unknown_base_is_an_error(self):
        with self.assertRaises(subprocess.CalledProcessError):
            self.run_check("no-such-branch")

    def start_pull_request(self):
        """Puts the script on the base. The commits that follow are the pull request's."""
        self.commit("scripts/check_files.py", SCRIPT)
        self.git("update-ref", "refs/tags/base", "HEAD")

    def run_ci(self):
        """Runs the workflow's own command on HEAD merged into the base, as GitHub does for a pull request."""
        self.git("branch", "pr")
        self.git("checkout", "--quiet", "--detach", "base")
        self.git("merge", "--quiet", "--no-ff", "--no-edit", "pr")
        command = re.search(r"- name: Only text files.*?\n +run: \|?(.*?)\n +- ", WORKFLOW.read_text(), re.DOTALL)[1]
        # The setting would let Python import the pull request's files, if the command did not refuse it.
        env = ENV | {"PYTHONPATH": "scripts"}
        done = subprocess.run(["bash", "-ec", command], cwd=self.root, env=env, capture_output=True, text=True)
        return done.returncode, done.stderr

    def test_ci_passes_good_files(self):
        self.start_pull_request()
        self.commit("docs/b.md", LINE)
        self.assertEqual(self.run_ci(), (0, ""))

    def test_a_pull_request_cannot_change_the_check_that_ci_runs_on_it(self):
        self.start_pull_request()
        self.commit("scripts/check_files.py", LINE)
        self.commit("scripts/subprocess.py", LINE + b"raise SystemExit(0)\n")
        self.commit("box.brep", LINE)
        self.commit("box.brep", None)
        status, err = self.run_ci()
        self.assertEqual(status, 1)
        self.assertIn("'box.brep' is not of a kind", err)

    def test_a_link_in_place_of_the_scripts_folder_does_not_mislead_ci(self):
        self.start_pull_request()
        self.git("rm", "--quiet", "scripts/check_files.py")
        (self.root / "docs" / "deep").mkdir(parents=True)
        (self.root / "docs" / "deep" / "check_files.py").write_bytes(SCRIPT)
        (self.root / "scripts").symlink_to("docs/deep")
        self.commit("box.brep", LINE)
        status, err = self.run_ci()
        self.assertEqual(status, 1)
        self.assertIn("'box.brep' is not of a kind", err)

    def test_a_path_named_like_the_base_s_script_does_not_stop_ci(self):
        self.start_pull_request()
        self.commit("HEAD^1:scripts/check_files.py", LINE)
        self.assertEqual(self.run_ci(), (0, ""))

    def test_ci_fails_if_the_base_has_no_script(self):
        self.commit("scripts/check_files.py", SCRIPT)
        self.assertNotEqual(self.run_ci()[0], 0)

    def test_ci_checks_the_files_before_it_runs_anything_from_the_pull_request(self):
        self.assertIn("check_files.py", WORKFLOW.read_text().split(" run: ")[1])


if __name__ == "__main__":
    unittest.main()
