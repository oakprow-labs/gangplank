# SPDX-License-Identifier: LGPL-2.1-only
import unittest

import progress_map as pm

TABLE = """# Progress

| Area | Feature | State | Release | Evidence |
|---|---|---|---|---|
| a | one | verified | 0.1.0 | tests/x.py |
| a | two | missing | none | open task |
| b | three | partial | 0.1.0 | known limit |
"""


class ProgressMap(unittest.TestCase):
    def test_parse_reads_one_row_per_feature(self):
        self.assertEqual(
            pm.parse(TABLE),
            [("a", "one", "verified", "0.1.0"), ("a", "two", "missing", "none"), ("b", "three", "partial", "0.1.0")],
        )

    def test_unknown_state_is_an_error(self):
        with self.assertRaises(ValueError):
            pm.parse("| a | x | shiny | none | e |\n")

    def test_a_row_without_a_release_is_refused(self):
        with self.assertRaises(ValueError):
            pm.parse("| a | x | verified | | e |\n")

    def test_score_weights_states(self):
        self.assertEqual(pm.score([("x", "verified"), ("y", "missing")]), 50)
        self.assertEqual(pm.score([("x", "partial")] * 4), 25)
        self.assertEqual(pm.score([("x", "unchecked")]), 50)
        self.assertEqual(pm.score([("x", "broken")]), 0)

    def test_map_has_one_tile_per_feature_and_one_title_per_area(self):
        svg = pm.map_svg(pm.parse(TABLE), dark=False)
        self.assertEqual(svg.count('stroke-width="2"'), 3)
        self.assertIn("one: verified", svg)
        self.assertEqual(svg.count(">a<"), 1)

    def test_escapes_markup_in_names(self):
        svg = pm.map_svg([("a<b", "x & y", "verified", "0.1.0")], dark=False)
        self.assertNotIn("a<b", svg)
        self.assertIn("x &amp; y", svg)

    def test_dark_and_light_differ(self):
        out = pm.outputs(pm.parse(TABLE))
        self.assertEqual(set(out), {"map-light.svg", "map-dark.svg"})
        self.assertNotEqual(out["map-light.svg"], out["map-dark.svg"])

    def test_squarify_fills_its_rectangle_without_overlap(self):
        tiles = pm.squarify([1.0] * 7, (0.0, 0.0, 300.0, 200.0))
        self.assertEqual(len(tiles), 7)
        self.assertAlmostEqual(sum(w * h for _, _, w, h in tiles), 300.0 * 200.0, places=6)
        for i, (x, y, w, h) in enumerate(tiles):
            self.assertGreaterEqual(x, -1e-9)
            self.assertGreaterEqual(y, -1e-9)
            self.assertLessEqual(x + w, 300.0 + 1e-9)
            self.assertLessEqual(y + h, 200.0 + 1e-9)
            for x2, y2, w2, h2 in tiles[i + 1 :]:
                beside = x + w <= x2 + 1e-9 or x2 + w2 <= x + 1e-9
                above = y + h <= y2 + 1e-9 or y2 + h2 <= y + 1e-9
                self.assertTrue(beside or above)

    def test_areas_come_in_table_order_with_their_score(self):
        svg = pm.map_svg(pm.parse(TABLE), dark=False)
        self.assertLess(svg.index(">a<"), svg.index(">b<"))
        self.assertLess(svg.index("50%"), svg.index("25%"))

    def test_every_feature_line_of_the_real_page_is_read(self):
        text = (pm.Path(__file__).resolve().parent.parent / "docs" / "PROGRESS.md").read_text()
        table = text.split("## Features", 1)[1]
        lines = [line for line in table.splitlines() if line.startswith("| ") and not line.startswith("| Area ")]
        self.assertEqual(len(pm.parse(text)), len(lines))
        self.assertTrue(lines)


if __name__ == "__main__":
    unittest.main()
