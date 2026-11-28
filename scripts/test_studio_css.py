import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def css_rules(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    rules = []
    for match in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
        selector = " ".join(match.group(1).split())
        props = {}
        for chunk in match.group(2).split(";"):
            if ":" not in chunk:
                continue
            name, value = chunk.split(":", 1)
            props[name.strip().lower()] = " ".join(value.split())
        rules.append((selector, props))
    return rules


def selector_parts(selector):
    return [part.strip() for part in selector.split(",")]


class StudioCssTest(unittest.TestCase):
    def setUp(self):
        self.css = (ROOT / "css" / "studio.css").read_text(encoding="utf-8")
        self.rules = css_rules(self.css)

    def test_tokens_and_icon(self):
        for token in [
            "#78C9B6", "#1F3C40", "#F7F3DF",
            "#E7A351", "#FFB020", "#F5C542", "#FF8811", "#4F46E5",
            "theme-word-slug", "theme-thump", "theme-memsmith",
            "theme-gym-bingo", "theme-pocket-judge",
            ".masthead", ".btn", ".page-section", ".copyright", ".studio-header",
        ]:
            self.assertIn(token, self.css)
        icon = ROOT / "assets" / "img" / "casual-tech-icon.jpg"
        self.assertTrue(icon.is_file())
        self.assertTrue(icon.read_bytes().startswith(b"\xff\xd8"))

    def test_uppercase_rule_excludes_btn(self):
        uppercase = [
            selector
            for selector, props in self.rules
            if props.get("text-transform") == "uppercase"
        ]
        self.assertTrue(uppercase)
        for selector in uppercase:
            self.assertNotIn(".btn", selector_parts(selector), selector)

    def test_btn_sets_oswald(self):
        families = [
            props.get("font-family", "")
            for selector, props in self.rules
            if ".btn" in selector_parts(selector)
        ]
        self.assertTrue(any("Oswald" in family for family in families))

    def test_masthead_avatar_width(self):
        props = dict(self.rules).get(".masthead .masthead-avatar", {})
        self.assertEqual(props.get("width"), "15rem")

    def test_portfolio_item_max_width(self):
        props = dict(self.rules).get(".portfolio .portfolio-item", {})
        self.assertEqual(props.get("max-width"), "25rem")

    def test_section_links_skip_buttons(self):
        selectors = [selector for selector, _props in self.rules]
        self.assertIn(".page-section a:not(.btn)", selectors)

    def test_scroll_padding_clears_sticky_header(self):
        props = dict(self.rules).get("html", {})
        self.assertEqual(props.get("scroll-padding-top"), "5rem")


if __name__ == "__main__":
    unittest.main()
