"""Automated tests for all four tasks."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).parent.parent
for folder in ROOT.glob("task*"):
    sys.path.insert(0, str(folder))

import chatbot  # noqa: E402
import hangman  # noqa: E402
import organizer  # noqa: E402
import portfolio  # noqa: E402


class HangmanTests(unittest.TestCase):
    def test_mask(self):
        self.assertEqual(hangman.mask_word("cat", {"a"}), "_ A _")

    def test_bad_and_repeat_guesses(self):
        for text in ["", "ab", "1", "a"]:
            self.assertIsNotNone(hangman.check_guess(text, {"a"}))
        self.assertIsNone(hangman.check_guess("b", {"a"}))

    def test_seven_pictures(self):
        self.assertEqual(len(hangman.STAGES), 7)


class PortfolioTests(unittest.TestCase):
    def test_maths(self):
        self.assertEqual(portfolio.evaluate(100, 2, 110),
                         (200, 220, 20, 10.0))

    def test_average_price(self):
        holdings = {}
        portfolio.add_position(holdings, "A", 10, 1)
        portfolio.add_position(holdings, "A", 20, 1)
        self.assertEqual(holdings["A"], (15, 2))

    def test_bad_numbers(self):
        for text in ["abc", "-1", "0", "nan", "inf"]:
            self.assertIsNone(portfolio.parse_positive(text))

    def test_header_written_once(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "out.csv"
            rows = portfolio.build_rows({"A": (1, 1)}, {"A": 2},
                                        {"A": "Test"})
            portfolio.save_rows(rows, path)
            portfolio.save_rows(rows, path)
            self.assertEqual(len(path.read_text().splitlines()), 3)


class OrganizerTests(unittest.TestCase):
    def test_categories(self):
        self.assertEqual(organizer.category_for("A.PDF"), "Documents")
        self.assertEqual(organizer.category_for("x.unknown"), "Others")

    def test_never_overwrites(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder / "Documents").mkdir()
            (folder / "Documents" / "a.txt").write_text("old")
            (folder / "a.txt").write_text("new")
            result = organizer.move_files(organizer.plan_moves(folder))
            self.assertEqual(result, (1, 0))
            docs = folder / "Documents"
            self.assertEqual((docs / "a.txt").read_text(), "old")
            self.assertEqual((docs / "a (1).txt").read_text(), "new")


class ChatbotTests(unittest.TestCase):
    def setUp(self):
        self.data = chatbot.load_data()

    def test_hours(self):
        answer, _ = chatbot.reply("What are your HOURS?", self.data)
        self.assertIn("9:00", answer)

    def test_exit_words(self):
        for word in ["bye", "Exit!", " quit "]:
            self.assertFalse(chatbot.reply(word, self.data)[1])

    def test_fallback(self):
        answer, _ = chatbot.reply("banana spaceship", self.data)
        self.assertEqual(answer, chatbot.FALLBACK)


if __name__ == "__main__":
    unittest.main()
