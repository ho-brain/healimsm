# -*- coding: utf-8 -*-
"""Static checks for the built site: HTML structure, links, JSON-LD, hours."""

from __future__ import annotations

import html.parser
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOID = {
    "area", "base", "br", "col", "embed", "hr", "img", "input", "link",
    "meta", "param", "source", "track", "wbr",
}
SKIP_DIRS = {".git", "tools", "assets"}

errors: list[str] = []
warnings: list[str] = []


class Checker(html.parser.HTMLParser):
    def __init__(self, path: str):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.stack: list[tuple[str, int]] = []
        self.ids: set[str] = set()
        self.dup_ids: list[str] = []
        self.links: list[tuple[str, str]] = []
        self.imgs: list[dict] = []
        self.jsonld: list[str] = []
        self.in_jsonld = False
        self.jsonld_buf = ""
        self.tags = 0
        self.hidden_style = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags += 1
        if "id" in attrs:
            if attrs["id"] in self.ids:
                self.dup_ids.append(attrs["id"])
            self.ids.add(attrs["id"])
        if tag == "a" and "href" in attrs:
            self.links.append(("a", attrs["href"]))
        if tag in ("img", "script", "link"):
            if tag == "img":
                self.imgs.append(attrs)
            elif tag == "script" and "src" in attrs:
                self.links.append(("script", attrs["src"]))
            elif tag == "link" and "href" in attrs:
                self.links.append(("link", attrs["href"]))
        style = attrs.get("style", "")
        if re.search(r"opacity\s*:\s*0(?![.\d])|width\s*:\s*1px|height\s*:\s*1px", style):
            self.hidden_style = True
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self.in_jsonld = True
            self.jsonld_buf = ""
            return
        if tag not in VOID:
            self.stack.append((tag, self.getpos()[0]))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and self.stack and self.stack[-1][0] == tag:
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag == "script" and self.in_jsonld:
            self.jsonld.append(self.jsonld_buf)
            self.in_jsonld = False
            return
        if tag in VOID:
            return
        if not self.stack:
            errors.append(f"{self.path}: stray </{tag}> at line {self.getpos()[0]}")
            return
        if self.stack[-1][0] == tag:
            self.stack.pop()
            return
        # tolerate implicit closes such as <li> or <p>
        for depth in range(len(self.stack) - 1, max(-1, len(self.stack) - 4), -1):
            if self.stack[depth][0] == tag:
                unclosed = [t for t, _ in self.stack[depth + 1:]]
                warnings.append(
                    f"{self.path}: <{tag}> closed while {unclosed} open at line {self.getpos()[0]}"
                )
                del self.stack[depth:]
                return
        errors.append(f"{self.path}: unmatched </{tag}> at line {self.getpos()[0]}")

    def handle_data(self, data):
        if self.in_jsonld:
            self.jsonld_buf += data


def walk_pages():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            if name.endswith(".html"):
                yield os.path.relpath(os.path.join(dirpath, name), ROOT)


def main() -> int:
    pages = sorted(walk_pages())
    parsed: dict[str, Checker] = {}

    for rel in pages:
        with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
            text = fh.read()
        parser = Checker(rel)
        parser.feed(text)
        parser.close()
        parsed[rel] = parser

        if parser.stack:
            errors.append(f"{rel}: unclosed tags {[t for t, _ in parser.stack]}")
        if parser.dup_ids:
            errors.append(f"{rel}: duplicate ids {parser.dup_ids}")
        if parser.hidden_style:
            errors.append(f"{rel}: hidden-link / 1px style pattern found")
        if text.count("<h1") != 1:
            errors.append(f"{rel}: expected exactly one h1, found {text.count('<h1')}")
        if "<title>" not in text:
            errors.append(f"{rel}: missing title")
        if 'name="description"' not in text:
            errors.append(f"{rel}: missing description")
        if 'rel="canonical"' not in text:
            errors.append(f"{rel}: missing canonical")
        if 'property="og:image"' not in text:
            errors.append(f"{rel}: missing og:image")
        if 'application/ld+json' not in text:
            errors.append(f"{rel}: missing JSON-LD")
        for i, block in enumerate(parser.jsonld):
            try:
                json.loads(block)
            except json.JSONDecodeError as exc:
                errors.append(f"{rel}: JSON-LD block {i + 1} invalid — {exc}")

        for img in parser.imgs:
            if "alt" not in img:
                errors.append(f"{rel}: <img src={img.get('src')}> without alt")
            if not (img.get("width") and img.get("height")):
                warnings.append(f"{rel}: <img src={img.get('src')}> without width/height")

    # internal links and anchors
    for rel, parser in parsed.items():
        for kind, href in parser.links:
            if not href or href.startswith(("#", "tel:", "mailto:", "javascript:")):
                continue
            if href.startswith("http"):
                if href.startswith("https://healimsm.com"):
                    path = href[len("https://healimsm.com"):]
                else:
                    continue
            else:
                path = href
            path, _, frag = path.partition("#")
            path = path.split("?")[0]
            if not path:
                continue
            target = os.path.normpath(os.path.join(ROOT, path.lstrip("/")))
            if os.path.isdir(target):
                target = os.path.join(target, "index.html")
            if not os.path.exists(target):
                errors.append(f"{rel}: broken link {href}")
                continue
            if frag:
                sub = os.path.relpath(target, ROOT)
                if sub in parsed and frag not in parsed[sub].ids:
                    errors.append(f"{rel}: missing anchor #{frag} in {sub}")

    # sitemap
    sm_path = os.path.join(ROOT, "sitemap.xml")
    try:
        tree = ET.parse(sm_path)
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        for loc in tree.getroot().findall(".//s:loc", ns):
            url = loc.text or ""
            path = url[len("https://healimsm.com"):]
            target = os.path.normpath(os.path.join(ROOT, path.lstrip("/")))
            if os.path.isdir(target):
                target = os.path.join(target, "index.html")
            if not os.path.exists(target):
                errors.append(f"sitemap: {url} has no file")
        total = len(tree.getroot().findall(".//s:url", ns))
        print(f"sitemap: {total} urls")
    except Exception as exc:  # noqa: BLE001
        errors.append(f"sitemap.xml invalid: {exc}")

    # robots
    robots = open(os.path.join(ROOT, "robots.txt"), encoding="utf-8").read()
    if "Sitemap: https://healimsm.com/sitemap.xml" not in robots:
        errors.append("robots.txt: missing sitemap line")

    # hours consistency
    bad_hours = re.compile(r"공휴일[^\n]{0,30}?(?!10:00~14:00)\d{1,2}:\d{2}~\d{1,2}:\d{2}")
    for rel in pages:
        text = open(os.path.join(ROOT, rel), encoding="utf-8").read()
        for match in re.finditer(r"공휴일[^\n<]{0,60}", text):
            snippet = match.group(0)
            if re.search(r"\d{2}:\d{2}", snippet) and "10:00~14:00" not in snippet:
                errors.append(f"{rel}: holiday hours mismatch — {snippet}")
        if "센텀" in text:
            warnings.append(f"{rel}: mentions 센텀 (check whether intended)")
        for match in re.finditer(r"해아림한의원.{0,12}", text):
            chunk = match.group(0)
            if "부산서면점" not in chunk and "<small" not in chunk:
                warnings.append(f"{rel}: possible name without 지점 — {chunk!r}")

    print(f"pages: {len(pages)}")
    for warning in warnings:
        print("WARN", warning)
    for error in errors:
        print("ERROR", error)
    print("OK" if not errors else f"{len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
