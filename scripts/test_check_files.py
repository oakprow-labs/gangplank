# SPDX-License-Identifier: LGPL-2.1-only
import unittest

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


if __name__ == "__main__":
    unittest.main()
