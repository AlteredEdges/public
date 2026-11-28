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
