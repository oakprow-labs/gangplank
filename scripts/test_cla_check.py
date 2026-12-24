# SPDX-License-Identifier: LGPL-2.1-only
import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import cla_check

LIST = """# SPDX-License-Identifier: LGPL-2.1-only
# login, number, link

Ann 101 https://example.org/agreed#ann
"""
OWNER = {"login": "gpullela", "id": 41987728}
ANN = {"login": "ann", "id": 101}
BOB = {"login": "bob", "id": 202}


def commit(sha, author):
    return {"sha": sha, "author": author, "commit": {"author": {"name": "gpullela", "email": "ann@example.org"}}}


def page(*commits, total=None):
    return json.dumps({"total_commits": total or len(commits), "commits": commits}) + "\n"


class ClaCheck(unittest.TestCase):
    def run_check(self, author, commits, signed=LIST):
        """The exit status and the output of the whole script."""
        with tempfile.TemporaryDirectory() as folder:
            signed_file, commits_file = Path(folder, "signed"), Path(folder, "commits")
            if signed is not None:
                signed_file.write_text(signed)
            commits_file.write_text(commits)
            env = {"PR_AUTHOR": author["login"], "PR_AUTHOR_ID": str(author["id"])}
            out = io.StringIO()
            with mock.patch.dict(os.environ, env), contextlib.redirect_stdout(out):
                status = cla_check.main([str(signed_file), str(commits_file)])
            return status, out.getvalue()

    def test_the_owner_needs_no_cla(self):
        self.assertEqual(self.run_check(OWNER, page(commit("a1", OWNER)))[0], 0)

    def test_the_automation_account_and_dependabot_need_no_cla(self):
        for login, number in (("gigabot-rpi", 328488783), ("dependabot[bot]", 49699333)):
            account = {"login": login, "id": number}
            self.assertEqual(self.run_check(account, page(commit("a1", account)))[0], 0, login)

    def test_an_account_on_the_list_passes_whatever_the_case_of_its_login(self):
        shouting = {"login": "ANN", "id": 101}
        self.assertEqual(self.run_check(shouting, page(commit("a1", shouting), commit("a2", OWNER)))[0], 0)

    def test_an_author_who_has_not_signed_fails_even_with_signed_commits(self):
        status, out = self.run_check(BOB, page(commit("a1", ANN)))
        self.assertEqual(status, 1)
        self.assertIn("the pull request: bob", out)

    def test_one_commit_by_someone_who_has_not_signed_fails(self):
        status, out = self.run_check(ANN, page(commit("a1", ANN), commit("b2", BOB)))
        self.assertEqual(status, 1)
        self.assertIn("commit b2: bob", out)
        self.assertNotIn("a1", out)

    def test_a_commit_whose_author_has_no_account_fails(self):
        for nobody in (None, {}):
            status, out = self.run_check(OWNER, page(commit("a1", nobody)))
            self.assertEqual(status, 1)
            self.assertIn("commit a1: no GitHub account", out)

    def test_a_known_login_with_another_number_fails(self):
        for login in ("ann", "gpullela", "dependabot[bot]"):
            taken = {"login": login, "id": 999}
            self.assertEqual(self.run_check(taken, page(commit("a1", taken)))[0], 1, login)

    def test_without_a_list_only_the_built_in_accounts_pass(self):
        status, out = self.run_check(OWNER, page(commit("a1", OWNER)), signed=None)
        self.assertEqual(status, 0)
        self.assertIn("no list", out)
        self.assertEqual(self.run_check(ANN, page(commit("a1", ANN)), signed=None)[0], 1)

    def test_every_page_of_commits_is_read(self):
        pages = page(commit("a1", ANN), total=2) + page(commit("b2", BOB), total=2)
        self.assertIn("commit b2: bob", self.run_check(ANN, pages)[1])

    def test_a_line_break_character_in_a_commit_message_is_no_new_page(self):
        pages = page(commit("a1", ANN) | {"message": "one\u0085two\u2028three"})
        pages = json.dumps(json.loads(pages), ensure_ascii=False) + "\n"
        self.assertEqual(self.run_check(ANN, pages)[0], 0)

    def test_an_incomplete_or_empty_list_of_commits_is_an_error(self):
        for commits in (page(commit("a1", ANN), total=2), page(commit("a1", ANN), commit("a1", ANN)), page(), ""):
            with self.assertRaises(ValueError):
                self.run_check(ANN, commits)

    def test_a_broken_line_in_the_list_is_an_error(self):
        for line in ("ann", "ann 101x", "101 ann"):
            with self.assertRaises(ValueError):
                cla_check.read_signed(line)

    def test_the_real_list_can_be_read(self):
        path = Path(__file__).resolve().parent.parent / "CLA-SIGNED.txt"
        cla_check.read_signed(path.read_text())


if __name__ == "__main__":
    unittest.main()
