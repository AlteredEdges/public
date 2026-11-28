# Altered Edges Studio Chrome Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rebuild all 23 Altered Edges HTML pages in the Casual Technologies frame without changing readable copy, links, or image text.

**Architecture:** A stdlib HTML comparer snapshots the live copy and ignores only the new studio header link, the new flamingo icon, and the old “Menu” button. Shared rules live in `css/studio.css`. Each page keeps its existing headings, paragraphs, anchors, and images, and only the chrome around them is replaced.

**Tech Stack:** Static HTML, one new CSS file, Python 3 stdlib (`html.parser`) for the text lock. No new packages.

## Global Constraints

- All 23 HTML paths stay where they are. No page is deleted.
- Readable copy stays word for word. `alterededges@gmail.com` stays. “Altered Edges” inside a sentence, title, or meta description stays.
- The header link href is exactly `https://casualtechnologies.dev/`, and the words “Casual Tech” appear only inside that link.
- App accents: Word Slug `#E7A351`, Thump `#FFB020`, MemSmith `#F5C542`, Gym Bingo `#FF8811`, Pocket Judge `#4F46E5`. Accent colors the masthead and `.btn` elements only.
- Page background `#78C9B6`, ink `#1F3C40`, cards `#F7F3DF`.
- `css/styles.css` and `js/scripts.js` stay in the repo and are no longer linked.
- `ws/invite.html` keeps its inline script byte for byte, and keeps `id="status"` and `id="open-app"`.
- Do not push, and do not publish, until the operator asks.

---

### Task 1: Text-lock comparer

**Files:**
- Create: `scripts/text_lock.py`
- Create: `scripts/test_text_lock.py`
- Create: `tests/text-lock-baseline.txt`

**Interfaces:**
- Consumes: nothing
- Produces: `compare_documents(old_html: str, new_html: str) -> list[str]` — empty when the spec’s text lock passes. `main()` reads `tests/text-lock-baseline.txt` (one git SHA) and compares each of the 23 working-tree HTML files with `git show <SHA>:<path>`. Exit 0 when every list is empty.

- [ ] **Step 1: Write the failing test**

Create `scripts/test_text_lock.py`:

```python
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
```

- [ ] **Step 2: Run the test to verify it fails**

Run from the repo root: `python3 scripts/test_text_lock.py`

Expected: FAIL with `ModuleNotFoundError: No module named 'text_lock'` (or import error).

- [ ] **Step 3: Write the comparer**

Create `scripts/text_lock.py`:

```python
#!/usr/bin/env python3
"""Compare rebuilt Altered Edges pages to their original copy."""

import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "tests" / "text-lock-baseline.txt"
PAGES = [
    "index.html",
    "support.html",
    "privacy-policy.html",
    "privacy_policy.html",
    "original-word-sluggers.html",
    "ws/index.html",
    "ws/support.html",
    "ws/privacy-policy.html",
    "ws/original-word-sluggers.html",
    "ws/invite.html",
    "ws/word-slug-2-account-deletion.html",
    "thump/index.html",
    "thump/support.html",
    "thump/privacy-policy.html",
    "memsmith/index.html",
    "memsmith/support.html",
    "memsmith/privacy-policy.html",
    "gb/index.html",
    "gb/support.html",
    "gb/privacy-policy.html",
    "pj/index.html",
    "pj/support.html",
    "pj/privacy-policy.html",
]
VOID = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "source", "track", "wbr",
}
DROP_TAGS = {"script", "style", "link"}


class Node:
    def __init__(self, tag, attrs):
        self.tag = tag
        self.attrs = dict(attrs)
        self.children = []


class Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("document", [])
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = Node(tag.lower(), attrs)
        self.stack[-1].children.append(node)
        if tag.lower() not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        tag = tag.lower()
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                return

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def parse(html):
    builder = Builder()
    builder.feed(html)
    builder.close()
    return builder.root


def collapsed(text):
    return " ".join(text.split())


def own_text(node):
    parts = []

    def walk(item):
        if isinstance(item, str):
            parts.append(item)
        else:
            for child in item.children:
                walk(child)

    for child in node.children:
        walk(child)
    return collapsed("".join(parts))


def is_menu_button(node):
    return isinstance(node, Node) and node.tag == "button" and own_text(node) == "Menu"


def is_studio_link(node):
    return (
        isinstance(node, Node)
        and node.tag == "a"
        and node.attrs.get("href") == "https://casualtechnologies.dev/"
    )


def is_studio_icon(node):
    src = node.attrs.get("src", "") if isinstance(node, Node) else ""
    return isinstance(node, Node) and node.tag == "img" and src.endswith("casual-tech-icon.jpg")


def drop(node, new_file):
    kept = []
    for child in node.children:
        if isinstance(child, str):
            kept.append(child)
            continue
        if child.tag in DROP_TAGS or is_menu_button(child):
            continue
        if new_file and (is_studio_link(child) or is_studio_icon(child)):
            continue
        child.children = drop(child, new_file).children
        kept.append(child)
    node.children = kept
    return node


def text_content(node):
    parts = []

    def walk(item):
        if isinstance(item, str):
            parts.append(item)
        else:
            for child in item.children:
                walk(child)

    walk(node)
    return collapsed("".join(parts))


def walk(node):
    yield node
    if isinstance(node, Node):
        for child in node.children:
            if isinstance(child, Node):
                yield from walk(child)


def meta_content(root, name):
    for node in walk(root):
        if node.tag == "meta" and node.attrs.get("name") == name:
            return node.attrs.get("content", "")
    return ""


def title_text(root):
    for node in walk(root):
        if node.tag == "title":
            return own_text(node)
    return ""


def social_tags(root):
    found = []
    for node in walk(root):
        if node.tag != "meta":
            continue
        key = node.attrs.get("property") or node.attrs.get("name") or ""
        if key.startswith("og:") or key.startswith("twitter:"):
            found.append((key, node.attrs.get("content", "")))
    return found


def inline_scripts(html):
    root = parse(html)
    scripts = []
    for node in walk(root):
        if node.tag == "script" and "src" not in node.attrs:
            scripts.append("".join(child for child in node.children if isinstance(child, str)))
    return scripts


def clip(old, new):
    limit = min(len(old), len(new))
    index = 0
    while index < limit and old[index] == new[index]:
        index += 1
    start = max(0, index - 48)
    return old[start:index + 48], new[start:index + 48]


def compare_documents(old_html, new_html):
    diffs = []
    old_root = drop(parse(old_html), False)
    new_root = drop(parse(new_html), True)
    if title_text(old_root) != title_text(new_root):
        diffs.append("title mismatch")
    if meta_content(old_root, "description") != meta_content(new_root, "description"):
        diffs.append("description mismatch")
    old_social = social_tags(parse(old_html))
    new_social = social_tags(parse(new_html))
    if old_social != new_social:
        diffs.append("social meta mismatch")
    if inline_scripts(old_html) != inline_scripts(new_html):
        diffs.append("script mismatch")
    old_text = text_content(old_root)
    new_text = text_content(new_root)
    if old_text != new_text:
        old_clip, new_clip = clip(old_text, new_text)
        diffs.append(f"text mismatch\n  old: {old_clip}\n  new: {new_clip}")
    old_hrefs = [node.attrs.get("href", "") for node in walk(old_root) if node.tag == "a"]
    new_hrefs = [node.attrs.get("href", "") for node in walk(new_root) if node.tag == "a"]
    if old_hrefs != new_hrefs:
        diffs.append(f"href mismatch\n  old: {old_hrefs}\n  new: {new_hrefs}")
    old_images = [
        (node.attrs.get("src", ""), node.attrs.get("alt", ""))
        for node in walk(old_root)
        if node.tag == "img"
    ]
    new_images = [
        (node.attrs.get("src", ""), node.attrs.get("alt", ""))
        for node in walk(new_root)
        if node.tag == "img"
    ]
    if old_images != new_images:
        diffs.append(f"image mismatch\n  old: {old_images}\n  new: {new_images}")
    return diffs


def git_show(sha, path):
    result = subprocess.run(
        ["git", "show", f"{sha}:{path}"],
        cwd=ROOT,
        check=True,
        capture_output=True,
    )
    return result.stdout.decode("utf-8")


def main():
    sha = BASELINE.read_text(encoding="utf-8").strip()
    failed = False
    for path in PAGES:
        diffs = compare_documents(git_show(sha, path), (ROOT / path).read_text(encoding="utf-8"))
        if diffs:
            failed = True
            print(path)
            for line in diffs:
                print(line)
    if failed:
        sys.exit(1)
    print("text lock passed for 23 pages")


if __name__ == "__main__":
    main()
```

Create `tests/text-lock-baseline.txt` containing the current `git rev-parse HEAD` of this repo and nothing else. That SHA is the original HTML. Do not update it after page edits.

- [ ] **Step 4: Run the tests**

Run: `python3 scripts/test_text_lock.py`

Expected: `Ran 4 tests` and `OK`.

Run: `python3 scripts/text_lock.py`

Expected: `text lock passed for 23 pages`

- [ ] **Step 5: Commit**

```bash
git add scripts/text_lock.py scripts/test_text_lock.py tests/text-lock-baseline.txt
git commit -m "Add a text lock so page rebuilds cannot change copy."
```

### Task 2: Studio stylesheet and flamingo

**Files:**
- Create: `css/studio.css`
- Create: `assets/img/casual-tech-icon.jpg` by copying `/Users/jeremybenetz/dev/github/casual-technologies/icon.jpg`
- Create: `scripts/test_studio_css.py`

**Interfaces:**
- Consumes: nothing
- Produces: `css/studio.css` with body themes `theme-word-slug`, `theme-thump`, `theme-memsmith`, `theme-gym-bingo`, `theme-pocket-judge`, each setting `--accent`. Classes `.studio-header`, `.masthead`, `.page-section`, `.copyright`, and `.btn`.

- [ ] **Step 1: Write the failing test**

Create `scripts/test_studio_css.py`:

```python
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
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `python3 scripts/test_studio_css.py`

Expected: FAIL because `css/studio.css` does not exist.

- [ ] **Step 3: Add the icon and the stylesheet**

Copy the company icon:

```bash
cp /Users/jeremybenetz/dev/github/casual-technologies/icon.jpg assets/img/casual-tech-icon.jpg
```

Create `css/studio.css`:

```css
:root {
  --mint: #78C9B6;
  --cream: #F7F3DF;
  --petrol: #1F3C40;
  --accent: #E7A351;
  --on-accent: #1F3C40;
}
body.theme-word-slug { --accent: #E7A351; --on-accent: #1F3C40; }
body.theme-thump { --accent: #FFB020; --on-accent: #1F3C40; }
body.theme-memsmith { --accent: #F5C542; --on-accent: #1F3C40; }
body.theme-gym-bingo { --accent: #FF8811; --on-accent: #1F3C40; }
body.theme-pocket-judge { --accent: #4F46E5; --on-accent: #F7F3DF; }

body {
  margin: 0;
  background: var(--mint);
  color: var(--petrol);
  font-family: "Plus Jakarta Sans", sans-serif;
  line-height: 1.5;
}
h1, h2, h3, .studio-header a, .btn {
  font-family: Oswald, sans-serif;
  text-transform: uppercase;
  letter-spacing: 0.02em;
}
.studio-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  background: var(--cream);
  color: var(--petrol);
  border-bottom: 3px solid var(--petrol);
  padding: 0.75rem 1.25rem;
  position: sticky;
  top: 0;
}
.studio-header a {
  color: var(--petrol);
  font-weight: 700;
  text-decoration: none;
}
.studio-brand {
  display: inline-flex;
  align-items: center;
  gap: 0.6rem;
  font-size: 1.4rem;
}
.studio-brand img,
.copyright img {
  width: 3rem;
  height: 3rem;
  border-radius: 999px;
  object-fit: cover;
}
.studio-nav {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem 1.25rem;
  list-style: none;
  margin: 0;
  padding: 0;
}
.masthead {
  background: var(--accent);
  color: var(--on-accent);
  border-bottom: 3px solid var(--petrol);
  padding: 3.5rem 1rem 2.5rem;
  text-align: center;
}
.page-section {
  background: var(--cream);
  color: var(--petrol);
  border: 3px solid var(--petrol);
  box-shadow: 7px 7px 0 var(--petrol);
  border-radius: 24px;
  margin: 2rem auto;
  max-width: 1100px;
  padding: 1.5rem;
}
.btn {
  display: inline-block;
  background: var(--accent);
  color: var(--on-accent);
  border: 3px solid var(--petrol);
  box-shadow: 4px 4px 0 var(--petrol);
  border-radius: 12px;
  padding: 0.7rem 1.1rem;
  text-decoration: none;
}
.page-section a {
  color: var(--petrol);
}
.copyright {
  background: var(--petrol);
  color: var(--cream);
  padding: 1.5rem 1rem;
}
.copyright a { color: var(--cream); }
.copyright .container {
  max-width: 1100px;
  margin: 0 auto;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
}
img { max-width: 100%; height: auto; }
.divider-custom { display: none; }
```

- [ ] **Step 4: Run the test**

Run: `python3 scripts/test_studio_css.py`

Expected: `OK`

- [ ] **Step 5: Commit**

```bash
git add css/studio.css assets/img/casual-tech-icon.jpg scripts/test_studio_css.py
git commit -m "Add the shared studio frame for the public pages."
```

### Task 3: Word Slug support page

**Files:**
- Modify: `support.html`
- Create: `scripts/test_chrome.py`

**Interfaces:**
- Consumes: `compare_documents` and `css/studio.css`
- Produces: `support.html` with `body class="theme-word-slug"`, a link to `css/studio.css`, and no link to `styles.css`. Existing sentences and hrefs stay.

- [ ] **Step 1: Write the failing test**

Create `scripts/test_chrome.py`:

```python
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = [
    ("support.html", "css/studio.css", "theme-word-slug"),
]


class ChromeTest(unittest.TestCase):
    def test_pages_link_studio_css(self):
        for path, stylesheet, theme in PAGES:
            html = (ROOT / path).read_text(encoding="utf-8")
            self.assertIn(stylesheet, html, path)
            self.assertIn(theme, html, path)
            self.assertNotIn("styles.css", html, path)
            self.assertNotIn("fontawesome", html, path)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `python3 scripts/test_chrome.py`

Expected: FAIL on `support.html` because it still links `styles.css`.

- [ ] **Step 3: Rebuild the chrome only**

Replace the head’s font, Font Awesome, and `css/styles.css` links with Oswald, Plus Jakarta Sans, and `css/studio.css`. Leave the title, description, author, and favicon attributes exactly as they are.

Set the body tag to `<body id="page-top" class="theme-word-slug">`.

Replace the `<nav>...</nav>` block with:

```html
<header class="studio-header">
  <a class="studio-brand" href="https://casualtechnologies.dev/">
    <img src="assets/img/casual-tech-icon.jpg" alt="" />
    Casual Tech
  </a>
  <ul class="studio-nav">
    <li><a href="index.html">Word Slug 2</a></li>
    <li><a href="index.html">Home</a></li>
  </ul>
</header>
```

Those two anchors are the existing nav anchors. Do not add or rename any other anchor in the file.

Delete both `<script src=...>` tags at the bottom. Leave the section and the copyright block’s words and hrefs unchanged. Inside the copyright container, before the `<small>`, add only:

```html
<img src="assets/img/casual-tech-icon.jpg" alt="" />
```

- [ ] **Step 4: Run the checks**

Run: `python3 scripts/test_chrome.py`

Expected: `OK`

Run: `python3 scripts/test_text_lock.py && python3 scripts/text_lock.py`

Expected: tests `OK`, then `text lock passed for 23 pages`

- [ ] **Step 5: Commit**

```bash
git add support.html scripts/test_chrome.py
git commit -m "Restyle the Word Slug support page in the studio frame."
```

### Task 4: Remaining root Word Slug pages

**Files:**
- Modify: `index.html`
- Modify: `original-word-sluggers.html`
- Modify: `privacy-policy.html`
- Modify: `privacy_policy.html`
- Modify: `scripts/test_chrome.py`

**Interfaces:**
- Consumes: the chrome pattern from Task 3
- Produces: those four files on `theme-word-slug` with root-relative `css/studio.css` and `assets/img/casual-tech-icon.jpg`

- [ ] **Step 1: Extend the failing test**

Add these tuples to `PAGES` in `scripts/test_chrome.py`:

```python
    ("index.html", "css/studio.css", "theme-word-slug"),
    ("original-word-sluggers.html", "css/studio.css", "theme-word-slug"),
    ("privacy-policy.html", "css/studio.css", "theme-word-slug"),
    ("privacy_policy.html", "css/studio.css", "theme-word-slug"),
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `python3 scripts/test_chrome.py`

Expected: FAIL on `index.html`.

- [ ] **Step 3: Rebuild chrome on each file**

For each of the four files:

- Swap Font Awesome, Montserrat, Lato, and `css/styles.css` for the same font and `css/studio.css` links used on `support.html`.
- Set `<body id="page-top" class="theme-word-slug">`.
- Replace the `<nav>` with a `studio-header`. The brand link is the same Casual Tech link as Task 3. The `<ul class="studio-nav">` contains every existing `<a>` from that nav, in the same order, with the same `href`, the same child image, and the same link text. Do not invent a label for an image-only brand link.
- Delete every element whose class contains `divider-custom`.
- Delete Font Awesome `<i>` tags. They have no readable text.
- Delete the Bootstrap script and `js/scripts.js` script.
- Add `<img src="assets/img/casual-tech-icon.jpg" alt="" />` as the first node inside `.copyright .container`.
- Do not edit headings, paragraphs, list items, remaining anchors, image `src`, image `alt`, titles, or meta descriptions.

- [ ] **Step 4: Run the checks**

Run: `python3 scripts/test_chrome.py`

Expected: `OK`

Run: `python3 scripts/text_lock.py`

Expected: `text lock passed for 23 pages`

- [ ] **Step 5: Commit**

```bash
git add index.html original-word-sluggers.html privacy-policy.html privacy_policy.html scripts/test_chrome.py
git commit -m "Restyle the root Word Slug pages in the studio frame."
```

### Task 5: Word Slug pages under ws/

**Files:**
- Modify: `ws/index.html`
- Modify: `ws/support.html`
- Modify: `ws/privacy-policy.html`
- Modify: `ws/original-word-sluggers.html`
- Modify: `ws/word-slug-2-account-deletion.html`
- Modify: `ws/invite.html`
- Modify: `scripts/test_chrome.py`

**Interfaces:**
- Consumes: `compare_documents` invite-script rule
- Produces: six pages using `../css/studio.css` and `../assets/img/casual-tech-icon.jpg` on `theme-word-slug`

- [ ] **Step 1: Extend the failing test**

Add these tuples to `PAGES`:

```python
    ("ws/index.html", "../css/studio.css", "theme-word-slug"),
    ("ws/support.html", "../css/studio.css", "theme-word-slug"),
    ("ws/privacy-policy.html", "../css/studio.css", "theme-word-slug"),
    ("ws/original-word-sluggers.html", "../css/studio.css", "theme-word-slug"),
    ("ws/word-slug-2-account-deletion.html", "../css/studio.css", "theme-word-slug"),
    ("ws/invite.html", "../css/studio.css", "theme-word-slug"),
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `python3 scripts/test_chrome.py`

Expected: FAIL on `ws/index.html`.

- [ ] **Step 3: Rebuild chrome**

For each file except the invite exceptions below:

- Replace Font Awesome, Montserrat, Lato, and `../css/styles.css` with Oswald, Plus Jakarta Sans, and `../css/studio.css`.
- Set `<body id="page-top" class="theme-word-slug">`.
- Replace `<nav>...</nav>` with:

```html
<header class="studio-header">
  <a class="studio-brand" href="https://casualtechnologies.dev/">
    <img src="../assets/img/casual-tech-icon.jpg" alt="" />
    Casual Tech
  </a>
  <ul class="studio-nav">
    <!-- every existing nav anchor, unchanged, in the same order -->
  </ul>
</header>
```

The comment above is an instruction, not markup to leave in the file. Copy each existing nav `<a>` into the list with its `href`, child image, and link text unchanged.

- Delete every `divider-custom` element and every Font Awesome `<i>`.
- Delete the Bootstrap script and the `../js/scripts.js` script.
- Add `<img src="../assets/img/casual-tech-icon.jpg" alt="" />` as the first node inside `.copyright .container`.
- Do not edit remaining text, hrefs, image src, image alt, titles, or meta descriptions.

On `ws/invite.html` only:

- Do not change the inline `<script>` by even one character.
- Do not change any `og:` or `twitter:` meta tag.
- Keep `id="status"` and `id="open-app"`.
- There is no nav. Add the studio header as the first body element. Add the flamingo image inside the copyright container. Remove Font Awesome, Montserrat, Lato, and `../css/styles.css`.

- [ ] **Step 4: Run the checks**

Run: `python3 scripts/test_chrome.py && python3 scripts/text_lock.py`

Expected: chrome test `OK`, then `text lock passed for 23 pages`

- [ ] **Step 5: Commit**

```bash
git add ws/index.html ws/support.html ws/privacy-policy.html ws/original-word-sluggers.html ws/word-slug-2-account-deletion.html ws/invite.html scripts/test_chrome.py
git commit -m "Restyle the ws Word Slug pages in the studio frame."
```

### Task 6: Thump pages

**Files:**
- Modify: `thump/index.html`
- Modify: `thump/support.html`
- Modify: `thump/privacy-policy.html`
- Modify: `scripts/test_chrome.py`

**Interfaces:**
- Consumes: `theme-thump` from `css/studio.css`
- Produces: three Thump pages on accent `#FFB020`

- [ ] **Step 1: Extend the failing test**

Add:

```python
    ("thump/index.html", "../css/studio.css", "theme-thump"),
    ("thump/support.html", "../css/studio.css", "theme-thump"),
    ("thump/privacy-policy.html", "../css/studio.css", "theme-thump"),
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `python3 scripts/test_chrome.py`

Expected: FAIL on `thump/index.html`.

- [ ] **Step 3: Rebuild chrome**

For each Thump file, use `../css/studio.css`, flamingo src `../assets/img/casual-tech-icon.jpg`, and `<body id="page-top" class="theme-thump">`. Header:

```html
<header class="studio-header">
  <a class="studio-brand" href="https://casualtechnologies.dev/">
    <img src="../assets/img/casual-tech-icon.jpg" alt="" />
    Casual Tech
  </a>
  <ul class="studio-nav">
    <!-- existing Thump nav anchors, unchanged -->
  </ul>
</header>
```

Do not leave that comment in the file. Keep “Thump”, “About”, “Support”, and “Contact” only where that file already has those links. Delete `divider-custom` elements, Font Awesome `<i>` tags (including the music icon, which has no text), and the Bootstrap and `../js/scripts.js` scripts. Add the flamingo image inside the copyright container. Do not edit remaining copy.

- [ ] **Step 4: Run the checks**

Run: `python3 scripts/test_chrome.py && python3 scripts/text_lock.py`

Expected: `OK`, then `text lock passed for 23 pages`

- [ ] **Step 5: Commit**

```bash
git add thump/index.html thump/support.html thump/privacy-policy.html scripts/test_chrome.py
git commit -m "Restyle the Thump pages in the studio frame."
```

### Task 7: MemSmith pages

**Files:**
- Modify: `memsmith/index.html`
- Modify: `memsmith/support.html`
- Modify: `memsmith/privacy-policy.html`
- Modify: `scripts/test_chrome.py`

**Interfaces:**
- Consumes: `theme-memsmith`
- Produces: three MemSmith pages on accent `#F5C542`

- [ ] **Step 1: Extend the failing test**

Add:

```python
    ("memsmith/index.html", "../css/studio.css", "theme-memsmith"),
    ("memsmith/support.html", "../css/studio.css", "theme-memsmith"),
    ("memsmith/privacy-policy.html", "../css/studio.css", "theme-memsmith"),
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `python3 scripts/test_chrome.py`

Expected: FAIL on `memsmith/index.html`.

- [ ] **Step 3: Rebuild chrome**

For each MemSmith file, use `../css/studio.css`, flamingo src `../assets/img/casual-tech-icon.jpg`, and `<body id="page-top" class="theme-memsmith">`. Header:

```html
<header class="studio-header">
  <a class="studio-brand" href="https://casualtechnologies.dev/">
    <img src="../assets/img/casual-tech-icon.jpg" alt="" />
    Casual Tech
  </a>
  <ul class="studio-nav">
    <!-- existing MemSmith nav anchors, unchanged -->
  </ul>
</header>
```

Do not leave that comment in the file. An image-only brand anchor stays image-only. Delete `divider-custom` elements, Font Awesome `<i>` tags, and the Bootstrap and `../js/scripts.js` scripts. Add the flamingo image inside the copyright container. Do not edit remaining copy.

- [ ] **Step 4: Run the checks**

Run: `python3 scripts/test_chrome.py && python3 scripts/text_lock.py`

Expected: `OK`, then `text lock passed for 23 pages`

- [ ] **Step 5: Commit**

```bash
git add memsmith/index.html memsmith/support.html memsmith/privacy-policy.html scripts/test_chrome.py
git commit -m "Restyle the MemSmith pages in the studio frame."
```

### Task 8: Gym Bingo pages

**Files:**
- Modify: `gb/index.html`
- Modify: `gb/support.html`
- Modify: `gb/privacy-policy.html`
- Modify: `scripts/test_chrome.py`

**Interfaces:**
- Consumes: `theme-gym-bingo`
- Produces: three Gym Bingo pages on accent `#FF8811`

- [ ] **Step 1: Extend the failing test**

Add:

```python
    ("gb/index.html", "../css/studio.css", "theme-gym-bingo"),
    ("gb/support.html", "../css/studio.css", "theme-gym-bingo"),
    ("gb/privacy-policy.html", "../css/studio.css", "theme-gym-bingo"),
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `python3 scripts/test_chrome.py`

Expected: FAIL on `gb/index.html`.

- [ ] **Step 3: Rebuild chrome**

For each Gym Bingo file, use `../css/studio.css`, flamingo src `../assets/img/casual-tech-icon.jpg`, and `<body id="page-top" class="theme-gym-bingo">`. Header:

```html
<header class="studio-header">
  <a class="studio-brand" href="https://casualtechnologies.dev/">
    <img src="../assets/img/casual-tech-icon.jpg" alt="" />
    Casual Tech
  </a>
  <ul class="studio-nav">
    <!-- existing Gym Bingo nav anchors, unchanged, including CGB -->
  </ul>
</header>
```

Do not leave that comment in the file. Keep the “CGB” brand text. Delete `divider-custom` elements, Font Awesome `<i>` tags, and the Bootstrap and `../js/scripts.js` scripts. Add the flamingo image inside the copyright container. Do not edit remaining copy.

- [ ] **Step 4: Run the checks**

Run: `python3 scripts/test_chrome.py && python3 scripts/text_lock.py`

Expected: `OK`, then `text lock passed for 23 pages`

- [ ] **Step 5: Commit**

```bash
git add gb/index.html gb/support.html gb/privacy-policy.html scripts/test_chrome.py
git commit -m "Restyle the Gym Bingo pages in the studio frame."
```

### Task 9: Pocket Judge pages

**Files:**
- Modify: `pj/index.html`
- Modify: `pj/support.html`
- Modify: `pj/privacy-policy.html`
- Modify: `scripts/test_chrome.py`

**Interfaces:**
- Consumes: `theme-pocket-judge` and `--on-accent: #F7F3DF`
- Produces: three Pocket Judge pages on accent `#4F46E5`

- [ ] **Step 1: Extend the failing test**

Add:

```python
    ("pj/index.html", "../css/studio.css", "theme-pocket-judge"),
    ("pj/support.html", "../css/studio.css", "theme-pocket-judge"),
    ("pj/privacy-policy.html", "../css/studio.css", "theme-pocket-judge"),
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `python3 scripts/test_chrome.py`

Expected: FAIL on `pj/index.html`.

- [ ] **Step 3: Rebuild chrome**

For each Pocket Judge file, use `../css/studio.css`, flamingo src `../assets/img/casual-tech-icon.jpg`, and `<body id="page-top" class="theme-pocket-judge">`. Header:

```html
<header class="studio-header">
  <a class="studio-brand" href="https://casualtechnologies.dev/">
    <img src="../assets/img/casual-tech-icon.jpg" alt="" />
    Casual Tech
  </a>
  <ul class="studio-nav">
    <!-- existing Pocket Judge nav anchors, unchanged -->
  </ul>
</header>
```

Do not leave that comment in the file. Keep the “Pocket Judge” brand text. Delete `divider-custom` elements, Font Awesome `<i>` tags, and the Bootstrap and `../js/scripts.js` scripts. Add the flamingo image inside the copyright container. Do not edit remaining copy.

- [ ] **Step 4: Run the checks**

Run: `python3 scripts/test_chrome.py && python3 scripts/test_text_lock.py && python3 scripts/text_lock.py`

Expected: both unittest modules `OK`, then `text lock passed for 23 pages`

Confirm `PAGES` in `scripts/test_chrome.py` lists all 23 HTML files.

- [ ] **Step 5: Commit**

```bash
git add pj/index.html pj/support.html pj/privacy-policy.html scripts/test_chrome.py
git commit -m "Restyle the Pocket Judge pages in the studio frame."
```
