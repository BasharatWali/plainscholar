"""Run with: python3 -m unittest discover tests"""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("compare", ROOT / "skills/plainscholar/scripts/compare.py")
compare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compare)
PAPER = (ROOT / "examples/ieee/before.tex").read_text(encoding="utf-8")


def changes(before, after, tex=False):
    return {(level, name) for level, name, _ in compare.compare(before, after, tex)}


class Tex(unittest.TestCase):
    def test_same_file(self):
        self.assertEqual(changes(PAPER, PAPER, True), set())

    def test_rewrapped_lines_are_not_changes(self):
        self.assertEqual(changes(PAPER, PAPER.replace("recordings from 72 pipes", "recordings\nfrom 72 pipes"), True), set())

    def test_damage(self):
        cases = [
            ("pipes: 48 metal", "pipes: 49 metal", {("LOST", "number"), ("NEW", "number")}),
            (r"~\cite{ref3}", "", {("LOST", "citation")}),
            (r"\sqrt{d}", r"\sqrt{2d}", {("LOST", "display math"), ("NEW", "display math")}),
            (r"$\rho = 0.41$", r"$\rho = 0.14$", {("LOST", "inline math"), ("NEW", "inline math")}),
            (r"0.52 $\pm$ 0.09", r"0.53 $\pm$ 0.09", {("LOST", "table or drawing"), ("NEW", "table or drawing")}),
            ("shall be attached", "must be attached", {("LOST", "quotation"), ("NEW", "quotation")}),
            ("Delving into spectrograms", "Using spectrograms", {("LOST", "bibliography"), ("NEW", "bibliography")}),
            (r"\label{fig:pipeline}", "", {("LOST", "label")}),
            ("may be due to", "is due to", {("NOTE", "hedges")}),
        ]
        for old, new, expected in cases:
            with self.subTest(old):
                self.assertIn(old, PAPER)
                self.assertLessEqual(expected, changes(PAPER, PAPER.replace(old, new), True))


    def test_number_taken_from_the_papers_own_table(self):
        after = PAPER.replace("outperforming\nall baselines", "against 0.52 for correlation on plastic pipes and 0.99 elsewhere")
        self.assertNotEqual(after, PAPER)
        found = compare.compare(PAPER, after, True)
        self.assertIn("0.99", [text for level, name, text in found if (level, name) == ("NEW", "number")])
        self.assertNotIn("0.52", [text for level, name, text in found if (level, name) == ("NEW", "number")])
        self.assertIn(("NOTE", "number"), {f[:2] for f in found})

class Text(unittest.TestCase):
    def test_damage(self):
        before = 'It costs $20 a year. See https://example.com/a. She said "we open on Saturdays only".\n\nRun `make all`.'
        self.assertEqual(changes(before, before), set())
        self.assertIn(("LOST", "number"), changes(before, before.replace("$20", "little")))
        self.assertIn(("LOST", "link"), changes(before, before.replace("/a", "/b")))
        self.assertIn(("LOST", "quotation"), changes(before, before.replace("only", "now")))
        self.assertIn(("LOST", "inline code"), changes(before, before.replace("make all", "make")))

    def test_3d_is_a_word(self):
        self.assertEqual(changes("The printed part bent.", "The 3D-printed part bent."), set())

    def test_thousands_separator(self):
        self.assertEqual(changes("It has 41,000 rows.", "There are 41000 rows."), set())


class Claims(unittest.TestCase):
    def test_lost_citation(self):
        before = "Frost cut yield (Lee, 2018). Wind did not [4]."
        self.assertEqual(changes(before, "Frost cut yield, as Lee (2018) found. Wind did not [4]."), set())
        self.assertIn(("LOST", "citation"), changes(before, "Frost cut yield (Lee, 2018). Wind did not."))
        self.assertIn(("LOST", "citation"), changes(before, "Frost cut yield. Wind did not [4]."))

    def test_hedge_gone_from_a_cited_claim(self):
        found = changes("Frost may cut yield (Lee, 2018).", "Frost cuts yield (Lee, 2018).")
        self.assertIn(("NOTE", "hedge gone"), found)

    def test_past_result_made_general(self):
        self.assertIn(("NOTE", "tense"), changes("The drug reduced pain.", "The drug reduces pain."))

    def test_finding_made_into_advice(self):
        self.assertIn(("NOTE", "recommendations"), changes("Scores rose after tutoring.", "Schools should offer tutoring."))

    def test_author_removed(self):
        before = "We chose oak. We cut it. We dried it. Our saw was old."
        self.assertIn(("NOTE", "first person"), changes(before, "Oak was chosen, cut and dried. The saw was old."))


if __name__ == "__main__":
    unittest.main()
