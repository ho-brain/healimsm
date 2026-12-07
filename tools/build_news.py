#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""해아림한의원 부산서면점 — 언론보도 데이터 생성기

Google 뉴스 RSS에서 아래 세 검색어의 기사를 모아
  · news-data.json 을 만들고
  · index.html / news/index.html 의 목록 자리에 서버 렌더링용 HTML을 채웁니다.
(브라우저에서는 assets/news.js 가 /api/news → /news-data.json 순서로 다시 확인합니다.)

사용법:
    python3 tools/build_news.py

Cloudflare Pages Function(functions/api/news.js)도 같은 규칙으로 수집합니다.
"""
from __future__ import annotations

import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KST = timezone(timedelta(hours=9))

FEEDS = [
    ("맹아름", '"맹아름"'),
    ("부산서면", '"해아림한의원 부산서면점"'),
    ("해아림한의원", '"해아림한의원"'),
]
RSS = "https://news.google.com/rss/search?q={q}&hl=ko&gl=KR&ceid=KR:ko"
UA = "Mozilla/5.0 (compatible; HealimNewsBot/1.0; +https://healimsm.com)"

FEATURED_WORDS = ("맹아름", "부산서면", "부산 서면", "해아림한의원 부산")
HOME_LIMIT = 6

TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")


def clean(value: str | None) -> str:
    if not value:
        return ""
    return WS_RE.sub(" ", html.unescape(TAG_RE.sub("", value))).strip()


def fetch(query: str, attempts: int = 3) -> str:
    """Google 뉴스 RSS — 429(요청 과다)에는 잠시 쉬었다 다시 시도합니다."""
    url = RSS.format(q=urllib.parse.quote(query))
    last = None
    for n in range(attempts):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=25) as res:
                return res.read().decode("utf-8", "replace")
        except Exception as exc:
            last = exc
            if n < attempts - 1:
                time.sleep(4 * (n + 1))
    raise last


def parse(xml_text: str, feed_name: str) -> list[dict]:
    root = ET.fromstring(xml_text)
    channel = root.find("channel")
    if channel is None:
        return []

    out = []
    for item in channel.findall("item"):
        title = clean(item.findtext("title"))
        link = (item.findtext("link") or "").strip()
        pub = (item.findtext("pubDate") or "").strip()
        desc = clean(item.findtext("description"))
        source = item.find("source")
        press = clean(source.text if source is not None else "")

        if not title or not link:
            continue
        if press and title.endswith(" - " + press):
            title = title[: -(len(press) + 3)].strip()

        try:
            dt = datetime.strptime(pub, "%a, %d %b %Y %H:%M:%S %Z").replace(tzinfo=timezone.utc)
        except ValueError:
            try:
                dt = datetime.fromisoformat(pub.replace("Z", "+00:00"))
            except ValueError:
                continue

        blob = f"{title} {desc} {press}"
        featured = any(word in blob for word in FEATURED_WORDS) or feed_name in ("맹아름", "부산서면")

        out.append({
            "title": title,
            "press": press,
            "date": dt.astimezone(KST).strftime("%Y-%m-%d"),
            "url": link,
            "featured": featured,
            "feed": feed_name,
        })
    return out


def key(item: dict) -> str:
    t = re.sub(r"[\s\W_]+", "", item["title"]).lower()
    return t or item["url"]


def esc(value: str) -> str:
    return (str(value)
            .replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;").replace("'", "&#39;"))


def fmt_date(value: str) -> str:
    try:
        return datetime.strptime(value, "%Y-%m-%d").strftime("%Y.%m.%d")
    except ValueError:
        return value


def item_html(item: dict) -> str:
    badge = (
        '<span class="px-1.5 py-0.5 rounded-md bg-teal-50 text-teal-700 border border-teal-100 '
        'text-[10px] font-extrabold tracking-tight">해아림 보도</span>'
    ) if item["featured"] else ""

    return (
        '<a href="{url}" target="_blank" rel="noopener noreferrer" '
        'class="group flex items-center gap-4 sm:gap-6 px-5 sm:px-8 py-5 hover:bg-toss-bg/70 transition">'
        '<span class="hidden sm:block w-[86px] shrink-0 whitespace-nowrap text-[11px] font-bold text-slate-400 tracking-tight">{date}</span>'
        '<span class="min-w-0 flex-1">'
        '<span class="flex items-center gap-2 mb-1.5">'
        '<span class="text-[11px] font-bold text-teal-700 tracking-tight">{press}</span>'
        '<span class="sm:hidden text-[11px] font-medium text-slate-400">{date}</span>'
        '{badge}'
        '</span>'
        '<span class="block font-bold text-toss-black text-[15px] sm:text-base leading-snug '
        'group-hover:text-teal-700 transition line-clamp-2">{title}</span>'
        '</span>'
        '<svg class="w-4 h-4 shrink-0 text-slate-300 group-hover:text-teal-700 transition" '
        'xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M7 17 17 7"/><path d="M7 7h10v10"/></svg>'
        '</a>'
    ).format(
        url=esc(item["url"]), date=fmt_date(item["date"]),
        press=esc(item["press"] or "보도기사"), badge=badge, title=esc(item["title"]),
    )


def empty_html() -> str:
    return (
        '<div class="px-6 py-12 text-center">'
        '<p class="text-sm font-bold text-slate-700">아직 등록된 보도기사가 없습니다.</p>'
        '<p class="text-xs text-slate-500 mt-2">새 보도기사가 나오면 이곳에 자동으로 올라갑니다.</p>'
        '</div>'
    )


def home_order(items: list[dict], limit: int) -> list[dict]:
    """최신순 그대로 앞에서 limit건. (같은 날짜면 해아림 보도가 먼저)"""
    return items[:limit]


def inject(path: Path, items: list[dict]) -> None:
    # read_bytes/write_bytes: 원본의 CRLF 줄바꿈을 그대로 보존합니다.
    text = path.read_bytes().decode("utf-8")
    start = text.find("<!-- NEWS_LIST_START -->")
    end = text.find("<!-- NEWS_LIST_END -->")
    if start < 0 or end < 0:
        raise SystemExit(f"목록 위치 주석을 찾지 못했습니다: {path}")

    body = "".join("\n            " + item_html(i) for i in items) if items else empty_html()
    newline = "\r\n" if "\r\n" in text else "\n"
    block = ("<!-- NEWS_LIST_START -->" + body.replace("\n", newline) + newline +
             "            <!-- NEWS_LIST_END -->")
    text = text[:start] + block + text[end + len("<!-- NEWS_LIST_END -->"):]
    path.write_bytes(text.encode("utf-8"))
    print(f"  · {path.relative_to(ROOT)} → {len(items)}건")


def load_existing() -> dict[str, dict]:
    path = ROOT / "news-data.json"
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    items = data.get("items", []) if isinstance(data, dict) else data
    return {key(i): i for i in items if isinstance(i, dict) and i.get("title") and i.get("url")}


def main() -> int:
    collected: dict[str, dict] = load_existing()
    known = len(collected)
    for name, query in FEEDS:
        try:
            items = parse(fetch(query), name)
        except Exception as exc:  # 네트워크/파싱 실패 시 기존 데이터를 지우지 않습니다.
            print(f"[warn] {name} 수집 실패: {exc}", file=sys.stderr)
            items = []
        for item in items:
            k = key(item)
            prev = collected.get(k)
            if prev is None:
                collected[k] = item
            else:
                # 같은 기사가 여러 검색어에 걸리면 더 높은 우선순위 정보를 남깁니다.
                prev["featured"] = prev["featured"] or item["featured"]

    if not collected:
        print("[error] 수집된 기사가 없어 기존 news-data.json 을 유지합니다.", file=sys.stderr)
        return 1
    print(f"기존 {known}건 + 새 수집 → 총 {len(collected)}건")

    items = sorted(collected.values(),
                   key=lambda i: (i["date"], i["featured"], i["title"]),
                   reverse=True)

    payload = {
        "updated": datetime.now(KST).isoformat(timespec="seconds"),
        "source": "Google News RSS",
        "count": len(items),
        "items": items,
    }

    (ROOT / "news-data.json").write_bytes(
        (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )
    print(f"news-data.json → {len(items)}건")

    inject(ROOT / "index.html", home_order(items, HOME_LIMIT))
    inject(ROOT / "news" / "index.html", items)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
