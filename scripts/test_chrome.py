import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = [
    ("support.html", "css/studio.css", "theme-word-slug"),
    ("index.html", "css/studio.css", "theme-word-slug"),
    ("original-word-sluggers.html", "css/studio.css", "theme-word-slug"),
    ("privacy-policy.html", "css/studio.css", "theme-word-slug"),
    ("privacy_policy.html", "css/studio.css", "theme-word-slug"),
    ("ws/index.html", "../css/studio.css", "theme-word-slug"),
    ("ws/support.html", "../css/studio.css", "theme-word-slug"),
    ("ws/privacy-policy.html", "../css/studio.css", "theme-word-slug"),
    ("ws/original-word-sluggers.html", "../css/studio.css", "theme-word-slug"),
    ("ws/word-slug-2-account-deletion.html", "../css/studio.css", "theme-word-slug"),
    ("ws/invite.html", "../css/studio.css", "theme-word-slug"),
    ("thump/index.html", "../css/studio.css", "theme-thump"),
    ("thump/support.html", "../css/studio.css", "theme-thump"),
    ("thump/privacy-policy.html", "../css/studio.css", "theme-thump"),
    ("memsmith/index.html", "../css/studio.css", "theme-memsmith"),
    ("memsmith/support.html", "../css/studio.css", "theme-memsmith"),
    ("memsmith/privacy-policy.html", "../css/studio.css", "theme-memsmith"),
    ("gb/index.html", "../css/studio.css", "theme-gym-bingo"),
    ("gb/support.html", "../css/studio.css", "theme-gym-bingo"),
    ("gb/privacy-policy.html", "../css/studio.css", "theme-gym-bingo"),
    ("pj/index.html", "../css/studio.css", "theme-pocket-judge"),
    ("pj/support.html", "../css/studio.css", "theme-pocket-judge"),
    ("pj/privacy-policy.html", "../css/studio.css", "theme-pocket-judge"),
]


class ChromeTest(unittest.TestCase):
    def test_pages_link_studio_css(self):
        for path, stylesheet, theme in PAGES:
            html = (ROOT / path).read_text(encoding="utf-8")
            self.assertIn(stylesheet, html, path)
            self.assertIn(theme, html, path)
            self.assertNotIn("styles.css", html, path)
            self.assertNotIn("fontawesome", html, path)
            self.assertIn("https://casualtechnologies.dev/", html, path)
            self.assertNotIn("scripts.js", html, path)
            self.assertNotIn("bootstrap.bundle", html, path)


if __name__ == "__main__":
    unittest.main()
