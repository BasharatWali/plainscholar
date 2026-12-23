"""Run with: python3 -m unittest discover tests"""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("scan", ROOT / "skills/plainscholar/scripts/scan.py")
scan = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scan)


def found(text, level="FIX", **kwargs):
    return {h["pattern"] for h in scan.scan(text, **kwargs)["hits"] if h["level"] == level}


class Catches(unittest.TestCase):
    def test_single_patterns(self):
        cases = {
            "em dash": "The shop opened late — again.",
            "curly quote": "It doesn’t open on Sundays.",
            "bold label bullet": "- **Price:** ten dollars",
            "AI word": "The team delved into the records.",
            "-ing tail": "Sales rose by 4%, highlighting strong demand.",
            "not only/just X but Y": "It is not only cheap but quick.",
            "not X, it's Y": "This isn't a shop. It's a movement.",
            "recap or announcement": "We fixed it. In summary, it works.",
            "vague authority": "Experts agree on this.",
            "letter phrase": "I am writing to ask for a refund.",
            "chatbot phrase": "I hope this helps!",
            "placeholder": "Dear [Your Name],",
            "chatbot citation debris": "See https://example.com/?utm_source=chatgpt.com",
        }
        for pattern, text in cases.items():
            with self.subTest(pattern):
                self.assertIn(pattern, found(text))

    def test_signs_added_in_december_2026(self):
        fixes = {
            "lecturing or disclaimer": "The figures should be treated as indicative rather than final.",
            "inflated importance": "The distinction matters because the tests differ.",
            "letter phrase": "If there are specific issues, please point them out.",
            "self-praising change note": "Revised the intro to ensure it adheres to the style guide.",
            "placeholder": "Add PASTE_LINK_HERE before sending.",
            "pasted chat log": "You said: write a bio",
            "chatbot citation debris": "It opened in 2001 [attached_file:1].",
            "flagging importance": "This matters because the pump fails in winter.",
            "less X, more Y": "The shed feels less like a store and more like a club.",
            "box-drawing character": "Inputs \u2500 outputs",
            "pointing at the source": "Based on the text, the shop opened in 1998.",
        }
        for pattern, text in fixes.items():
            with self.subTest(pattern):
                self.assertIn(pattern, found(text))
        checks = {
            "source narration": "Records identify him as the founder.",
            "corrective framing": "The stoat should not be confused with the weasel.",
            "free-lunch claim": "It cuts cost without sacrificing speed.",
            "stock transition": "Looking ahead, the club will add a second room.",
        }
        for pattern, text in checks.items():
            with self.subTest(pattern):
                self.assertIn(pattern, found(text, "CHECK"))

    def test_even_sentences_get_a_note(self):
        notes = scan.scan("The cat sat on the mat. " * 9)["notes"]
        self.assertTrue(any("same length" in n for n in notes))


class LeavesAlone(unittest.TestCase):
    def test_clean_text(self):
        text = "The library has 340 tools. Members pay $20 a year and can borrow five at a time (for a week)."
        self.assertEqual(scan.scan(text)["hits"], [])

    def test_words_wikipedia_withdrew(self):
        # the mid-2026 list was removed from the page on 2026-12-23 for lack of a source
        text = "The challenge was clear. Prices rose quietly and steadily, which matters in practice."
        self.assertEqual(found(text) | found(text, "CHECK"), set())

    def test_code_links_and_front_matter(self):
        text = "---\ntitle: a — b\n---\nRun `leverage — x`.\n\n```\ndelve —\n```\n[site](https://example.com/delve)\n"
        self.assertEqual(found(text), set())

    def test_number_ranges_and_hyphens(self):
        self.assertEqual(found("Pages 20–25 cover a well-known case."), set())

    def test_quoted_words_are_only_checks(self):
        text = 'She called it "a crucial step" in the interview.'
        self.assertEqual(found(text), set())
        self.assertIn("AI word (in quotes)", found(text, "CHECK"))

    def test_table_rule_is_not_a_divider(self):
        self.assertEqual(found("| a | b |\n|---|---|\n| 1 | 2 |\n"), set())

    def test_job_title_is_not_a_chatbot_phrase(self):
        self.assertEqual(found("She worked as an AI engineer for two years."), set())


class Positions(unittest.TestCase):
    def test_line_numbers_survive_masking(self):
        text = "```\ncode\n```\n\nWe delve here."
        self.assertEqual([h["line"] for h in scan.scan(text)["hits"]], [5])

    def test_latex_dash(self):
        self.assertIn("em dash", found("The result---shown below---holds.", tex=True))


class Papers(unittest.TestCase):
    TEX = "\\documentclass{IEEEtran}\n\\begin{document}\n%s\n\\end{document}\n"

    def tex(self, body, level="FIX"):
        return found(self.TEX % body, level, tex=True)

    def test_phrase_over_a_line_break(self):
        self.assertIn("inflated importance", self.tex("Pumps play a\npivotal role in this."))
        self.assertIn("inflated importance", found("Pumps play a\npivotal role in this."))

    def test_contractions_only_in_papers(self):
        self.assertIn("contraction", self.tex("This doesn't hold."))
        self.assertNotIn("contraction", found("This doesn't hold."))
        self.assertEqual(self.tex("The don't-care terms are ignored."), set())

    def test_technical_words_are_only_checks(self):
        body = "Contrast-enhanced images were aligned with the atlas."
        self.assertEqual(self.tex(body), set())
        self.assertIn("possible AI word", self.tex(body, "CHECK"))

    def test_bold_label_item(self):
        self.assertIn("bold label bullet", self.tex("\\begin{itemize}\n\\item \\textbf{Speed:} It is fast.\n\\end{itemize}"))

    def test_skips_what_must_not_change(self):
        body = ("We use $a --- b$ here.\n\\begin{tabular}{c}delve --- x\\end{tabular}\n"
                "Pages 10--15 and ``quoted words'' stay.\n"
                "\\begin{thebibliography}{0}\\bibitem{a} Delving into pipes.\\end{thebibliography}")
        self.assertEqual(self.tex(body), set())

    def test_text_copied_from_a_pdf(self):
        text = "Abstract\u2014The pump\u2019s noise was recorded.\n\nREFERENCES\n[1] Delving into pumps."
        self.assertEqual(found(text, paper=True), set())


class Academic(unittest.TestCase):
    def test_cited_authority_is_fine(self):
        self.assertIn("vague authority", found("Studies have shown that frost cuts yield.", paper=True))
        self.assertNotIn("vague authority", found("Studies have shown that frost cuts yield (Lee, 2018).", paper=True))
        self.assertNotIn("vague authority", found("Studies have shown that frost cuts yield [3], [4].", paper=True))

    def test_statistical_association_is_fine(self):
        self.assertNotIn("vague link", found("Age was associated with speed.", "CHECK", paper=True))

    def test_phrases_from_the_study(self):
        self.assertIn("stock paper phrase", found("Recent advancements in pumps are many.", paper=True))
        self.assertIn("needs a citation or a number", found("Existing methods often fail.", "CHECK", paper=True))

    def test_stacked_hedge(self):
        self.assertIn("stacked hedge", found("It may potentially rise.", "CHECK", paper=True))
        self.assertNotIn("stacked hedge", found("It may rise.", "CHECK", paper=True))

    def test_author_by_author_review(self):
        text = "Lee (2018) used diaries. Park et al. (2019) used sensors. Moss and Reed (2020) used both. %s"
        notes = scan.scan(text % "", paper=True)["notes"]
        self.assertTrue(any("cited author" in n for n in notes))


class Docs(unittest.TestCase):
    def test_docs_rules_only_in_docs(self):
        text = "This comprehensive guide will walk you through setup. It's easy."
        self.assertIn("guide about the guide", found(text, docs=True))
        self.assertIn("promise of ease", found(text, docs=True))
        self.assertNotIn("guide about the guide", found(text))

    def test_dated_word(self):
        self.assertIn("word that goes out of date", found("It currently needs Python 3.10.", "CHECK", docs=True))

    def test_interface_labels_and_contractions_are_fine(self):
        self.assertEqual(found("On the **Keys** tab, click **Create**. Don't close the window.", docs=True), set())
        self.assertNotIn("bold in text", found("Click **Create**.", "CHECK", docs=True))


if __name__ == "__main__":
    unittest.main()
