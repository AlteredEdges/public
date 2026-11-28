import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from text_lock import compare_documents

OLD = """<!DOCTYPE html><html><head>
<title>Word Slug 2</title>
<meta name="description" content="Home Page for Word Slug 2 - Altered Edges, LLC">
</head><body>
<button>Menu</button>
<p>Hello from Altered Edges.</p>
<a href="mailto:alterededges@gmail.com">alterededges@gmail.com</a>
<img src="assets/img/Icon-512.png" alt="Word Slug 2 app icon">
</body></html>"""

NEW_OK = """<!DOCTYPE html><html><head>
<title>Word Slug 2</title>
<meta name="description" content="Home Page for Word Slug 2 - Altered Edges, LLC">
<link rel="stylesheet" href="css/studio.css">
</head><body>
<a href="https://casualtechnologies.dev/"><img src="assets/img/casual-tech-icon.jpg" alt="">Casual Tech</a>
<p>Hello from Altered Edges.</p>
<a href="mailto:alterededges@gmail.com">alterededges@gmail.com</a>
<img src="assets/img/Icon-512.png" alt="Word Slug 2 app icon">
<img src="assets/img/casual-tech-icon.jpg" alt="">
</body></html>"""


class TextLockTest(unittest.TestCase):
    def test_studio_chrome_is_ignored(self):
        self.assertEqual(compare_documents(OLD, NEW_OK), [])

    def test_dropped_sentence_fails(self):
        changed = NEW_OK.replace("Hello from Altered Edges.", "Hello.")
        diffs = compare_documents(OLD, changed)
        self.assertTrue(diffs)
        self.assertTrue(any("text" in line for line in diffs))

    def test_mailto_change_fails(self):
        changed = NEW_OK.replace("alterededges@gmail.com", "hello@casualtechnologies.dev")
        diffs = compare_documents(OLD, changed)
        self.assertTrue(any("href" in line for line in diffs))

    def test_invite_script_change_fails(self):
        old = OLD.replace("</body>", "<script>var appUrl = \"wordslug2://invite\";</script></body>")
        new = NEW_OK.replace("</body>", "<script>var appUrl = \"wordslug2://changed\";</script></body>")
        diffs = compare_documents(old, new)
        self.assertTrue(any("script" in line for line in diffs))


if __name__ == "__main__":
    unittest.main()
