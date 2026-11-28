import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class StudioCssTest(unittest.TestCase):
    def test_tokens_and_icon(self):
        css = (ROOT / "css" / "studio.css").read_text(encoding="utf-8")
        for token in [
            "#78C9B6", "#1F3C40", "#F7F3DF",
            "#E7A351", "#FFB020", "#F5C542", "#FF8811", "#4F46E5",
            "theme-word-slug", "theme-thump", "theme-memsmith",
            "theme-gym-bingo", "theme-pocket-judge",
            ".masthead", ".btn", ".page-section", ".copyright", ".studio-header",
        ]:
            self.assertIn(token, css)
        icon = ROOT / "assets" / "img" / "casual-tech-icon.jpg"
        self.assertTrue(icon.is_file())
        self.assertTrue(icon.read_bytes().startswith(b"\xff\xd8"))


if __name__ == "__main__":
    unittest.main()