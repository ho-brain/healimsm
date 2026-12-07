# -*- coding: utf-8 -*-
"""해아림한의원 부산서면점 — static site builder.

Run from the repository root:

    python3 tools/build_site.py

It writes index.html, clinic/index.html, column/*.html, notice/*.html,
404.html, sitemap.xml and robots.txt. The page copy lives in tools/content.py.
"""

from __future__ import annotations

import html
import json
import os
from datetime import date

import content as C

SITE = C.SITE
BASE = SITE["base"]
TODAY = date(2026, 12, 7)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

NAV = [
    ("clinic", "중점 진료", "/clinic/"),
    ("doctor", "원장 소개", "/#doctor"),
    ("column", "칼럼", "/column/"),
    ("notice", "공지사항", "/notice/"),
    ("contact", "오시는 길", "/#contact"),
]


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def url_for(path: str) -> str:
    """Canonical URL for a repo-relative page path."""
    if path.endswith("index.html"):
        rel = path[: -len("index.html")]
    else:
        rel = path
    return BASE + "/" + rel.lstrip("/")


def asset(name: str) -> str:
    return BASE + "/assets/img/" + name


# --------------------------------------------------------------------------
# structured data
# --------------------------------------------------------------------------


def clinic_node() -> dict:
    return {
        "@type": "MedicalClinic",
        "@id": BASE + "/#clinic",
        "name": SITE["name"],
        "alternateName": "해아림한의원 부산서면점 한방신경정신과 클리닉",
        "url": BASE + "/",
        "logo": asset("og-cover.jpg"),
        "image": [
            asset("hero-reception.jpg"),
            asset("clinic-waiting.jpg"),
            asset("clinic-corridor.jpg"),
        ],
        "description": SITE["description"],
        "disambiguatingDescription": "목요일·일요일 휴진. 성탄절(12월 25일)과 신정(1월 1일)은 휴진.",
        "telephone": SITE["phone_tel"],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "서면로 51 대성빌딩 9층",
            "addressLocality": "부산진구",
            "addressRegion": "부산광역시",
            "addressCountry": "KR",
        },
        "geo": {
            "@type": "GeoCoordinates",
            "latitude": SITE["lat"],
            "longitude": SITE["lng"],
        },
        "medicalSpecialty": "Psychiatric",
        "availableService": [
            {"@type": "MedicalTherapy", "name": item["title"]}
            for item in C.SPECIALTIES
        ],
        "openingHoursSpecification": [
            {
                "@type": "OpeningHoursSpecification",
                "dayOfWeek": ["Monday", "Tuesday", "Friday"],
                "opens": "10:00",
                "closes": "13:00",
            },
            {
                "@type": "OpeningHoursSpecification",
                "dayOfWeek": ["Monday", "Tuesday", "Friday"],
                "opens": "14:00",
                "closes": "19:00",
            },
            {
                "@type": "OpeningHoursSpecification",
                "dayOfWeek": "Wednesday",
                "opens": "10:00",
                "closes": "13:00",
            },
            {
                "@type": "OpeningHoursSpecification",
                "dayOfWeek": "Wednesday",
                "opens": "14:00",
                "closes": "21:00",
            },
            {
                "@type": "OpeningHoursSpecification",
                "dayOfWeek": "Saturday",
                "opens": "10:00",
                "closes": "16:00",
            },
            {
                "@type": "OpeningHoursSpecification",
                "dayOfWeek": "PublicHolidays",
                "opens": "10:00",
                "closes": "14:00",
            },
        ],
        "priceRange": "₩₩",
        "currenciesAccepted": "KRW",
        "paymentAccepted": "현금, 카드",
        "areaServed": [
            {"@type": "City", "name": "부산광역시"},
            {"@type": "AdministrativeArea", "name": "부산진구"},
        ],
        "sameAs": [SITE["map"], SITE["kakao"], SITE["blog"], SITE["youtube"]],
    }


def physician_node() -> dict:
    return {
        "@type": "Physician",
        "@id": BASE + "/#physician",
        "name": SITE["director"],
        "jobTitle": SITE["director_title"],
        "medicalSpecialty": "Psychiatric",
        "image": asset("doctor-consult.jpg"),
        "url": BASE + "/#doctor",
        "worksFor": {"@id": BASE + "/#clinic"},
        "knowsAbout": [item["title"] for item in C.SPECIALTIES],
        "memberOf": [
            {"@type": "Organization", "name": "대한한방신경정신과학회"},
            {"@type": "Organization", "name": "대한한방소아과학회"},
            {"@type": "Organization", "name": "대한스트레스학회"},
        ],
        "description": "한방신경정신과 박사 과정, 이학석사(식품영양학). 자율신경·뇌신경·심리·소아청소년 진료를 합니다.",
    }


def website_node() -> dict:
    return {
        "@type": "WebSite",
        "@id": BASE + "/#website",
        "url": BASE + "/",
        "name": SITE["name"],
        "inLanguage": "ko-KR",
        "publisher": {"@id": BASE + "/#clinic"},
    }


def faq_node() -> dict:
    return {
        "@type": "FAQPage",
        "@id": BASE + "/#faq",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in C.FAQS
        ],
    }


def breadcrumb_node(items: list[tuple[str, str]]) -> dict:
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": i + 1,
                "name": name,
                "item": url,
            }
            for i, (name, url) in enumerate(items)
        ],
    }


def graph(nodes: list[dict]) -> str:
    payload = {"@context": "https://schema.org", "@graph": nodes}
    return json.dumps(payload, ensure_ascii=False, indent=2)


# --------------------------------------------------------------------------
# layout
# --------------------------------------------------------------------------


def head(
    *,
    title: str,
    description: str,
    path: str,
    og_type: str = "website",
    og_image: str = "og-cover.jpg",
    jsonld: str = "",
    extra_head: str = "",
) -> str:
    canonical = url_for(path)
    og_img = asset(og_image) if not og_image.startswith("http") else og_image
    return f"""
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <link rel="canonical" href="{esc(canonical)}">
  <meta name="robots" content="index,follow,max-image-preview:large">
  <meta name="theme-color" content="#F4F2ED">
  <meta name="author" content="{esc(SITE['name'])}">

  <meta property="og:type" content="{esc(og_type)}">
  <meta property="og:site_name" content="{esc(SITE['name'])}">
  <meta property="og:locale" content="ko_KR">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:url" content="{esc(canonical)}">
  <meta property="og:image" content="{esc(og_img)}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{esc(title)}">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(description)}">
  <meta name="twitter:image" content="{esc(og_img)}">

  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&display=swap">
  <link rel="stylesheet" href="/assets/style.css">
  <script type="application/ld+json">
{jsonld}
  </script>{extra_head}"""


def header(active: str = "") -> str:
    links = []
    for key, label, href in NAV:
        current = ' aria-current="page"' if key == active else ""
        links.append(f'<a href="{href}"{current}>{label}</a>')
    links.append(
        f'<a class="nav-booking" href="{esc(SITE["booking"])}" target="_blank" rel="noopener">네이버 예약</a>'
    )
    nav = "\n          ".join(links)
    return f"""
  <a class="skip-link" href="#main">본문 바로가기</a>
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="/">해아림한의원 <small>부산서면점</small></a>
      <nav class="site-nav" id="site-nav" aria-label="주요 메뉴">
          {nav}
      </nav>
      <div class="header-actions">
        <a class="btn" href="{esc(SITE["booking"])}" target="_blank" rel="noopener">네이버 예약</a>
      </div>
      <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="메뉴 열기">
        <span></span>
      </button>
    </div>
  </header>"""


def footer() -> str:
    hours = "\n".join(
        f'<div><span>{label}</span><span>{time}</span></div>'
        for label, time in C.HOURS_FOOTER
    )
    return f"""
  <footer class="site-footer">
    <div class="container">
      <div class="footer-top">
        <div class="footer-brand">
          <a class="brand" href="/">해아림한의원 <small>부산서면점</small></a>
          <p>{esc(SITE['tagline'])}. 자율신경과 뇌신경, 마음의 균형을 함께 보는 진료를 합니다.</p>
          <p style="margin-top:.85rem">
            <a href="tel:{esc(SITE['phone_tel'])}" style="color:inherit">{esc(SITE['phone'])}</a><br>
            {esc(SITE['address'])}
          </p>
        </div>
        <div>
          <p class="footer-title">진료시간</p>
          <div class="footer-hours">
            {hours}
          </div>
          <p style="margin-top:.9rem;font-size:.72rem;color:rgba(251,250,247,.45)">
            점심 13:00~14:00 · 토·공휴일은 점심시간 없이 진료
          </p>
        </div>
        <div>
          <p class="footer-title">바로가기</p>
          <div class="footer-links">
            <a href="{esc(SITE['booking'])}" target="_blank" rel="noopener">네이버 예약</a>
            <a href="{esc(SITE['kakao'])}" target="_blank" rel="noopener">카카오톡 상담</a>
            <a href="{esc(SITE['blog'])}" target="_blank" rel="noopener">네이버 블로그</a>
            <a href="{esc(SITE['youtube'])}" target="_blank" rel="noopener">유튜브</a>
            <a href="{esc(SITE['map'])}" target="_blank" rel="noopener">오시는 길</a>
          </div>
        </div>
      </div>
      <div class="footer-info">
        <span>상호 <strong>{esc(SITE['name'])}</strong></span>
        <span>대표원장 <strong>{esc(SITE['director'])}</strong></span>
        <span>주소 <strong>{esc(SITE['address'])}</strong></span>
        <span>대표전화 <strong>{esc(SITE['phone'])}</strong></span>
      </div>
      <p class="footer-legal">
        본 사이트의 칼럼은 원장이 직접 작성했으며, 의료법 제56조를 준수합니다. 치료 효과와 기간은 개인에 따라 다를 수 있습니다.
        의료기관 등록 및 사업자 정보는 원내 비치 기준을 준수합니다.
      </p>
      <div class="footer-bottom">
        <span>© 2026 {esc(SITE['name'])}. All rights reserved.</span>
        <span>{esc(SITE['name_en'])}</span>
      </div>
    </div>
  </footer>
  <script src="/assets/main.js" defer></script>"""


def page(
    *,
    path: str,
    title: str,
    description: str,
    body: str,
    active: str = "",
    og_type: str = "website",
    og_image: str = "og-cover.jpg",
    nodes: list[dict] | None = None,
    extra_head: str = "",
) -> str:
    jsonld = graph(nodes or [clinic_node(), website_node()])
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>{head(title=title, description=description, path=path, og_type=og_type, og_image=og_image, jsonld=jsonld, extra_head=extra_head)}
</head>
<body>
{header(active)}
  <main id="main">
{body}
  </main>
{footer()}
</body>
</html>
"""


# --------------------------------------------------------------------------
# shared chunks
# --------------------------------------------------------------------------


def cta_band() -> str:
    return f"""
    <section class="cta-band">
      <div class="container cta-inner">
        <div>
          <p class="eyebrow">First Visit</p>
          <h2>초진은 90~120분, 사전 예약제입니다</h2>
          <p>검사와 상담을 한 번에 진행합니다. 증상에 필요한 검사만 선별해 시행하고, 결과는 당일 원장이 직접 설명드립니다.</p>
        </div>
        <div class="btn-row">
          <a class="btn btn--light" href="{esc(SITE['booking'])}" target="_blank" rel="noopener">네이버 예약</a>
          <a class="btn btn--outline-light" href="tel:{esc(SITE['phone_tel'])}">{esc(SITE['phone'])}</a>
        </div>
      </div>
    </section>"""


def column_card(article: dict) -> str:
    return f"""
        <a class="column-card" href="/column/{article['slug']}.html">
          <figure>
            <img src="/assets/img/{article['image']}" alt="{esc(article['image_alt'])}" width="800" height="800" loading="lazy">
          </figure>
          <div class="meta"><span>{esc(article['category'])}</span><span>{article['display_date']}</span></div>
          <h3>{esc(article['short_title'])}</h3>
          <p>{esc(article['desc'])}</p>
        </a>"""


def notice_rows(limit: int | None = None) -> str:
    rows = []
    for item in C.NOTICES[:limit]:
        rows.append(
            f"""
        <a class="notice-row" href="/notice/{item['slug']}.html">
          <time datetime="{item['date']}">{item['display_date']}</time>
          <strong><span class="tag">{esc(item['tag'])}</span>{esc(item['title'])}</strong>
          <span class="arrow" aria-hidden="true">→</span>
        </a>"""
        )
    return "".join(rows)


# --------------------------------------------------------------------------
# home
# --------------------------------------------------------------------------


def build_home() -> str:
    cards = []
    for item in C.SPECIALTIES:
        cards.append(
            f"""
        <a class="specialty-card" href="/clinic/#{item['id']}">
          <span class="num">{item['no']}</span>
          <h3>{esc(item['title'])}</h3>
          <p>{esc(item['desc'])}</p>
          <span class="more">자세히 보기 →</span>
        </a>"""
        )

    steps = "\n".join(
        f"""
        <li class="step">
          <span class="num">STEP {no}</span>
          <h3>{esc(name)}</h3>
          <p>{esc(note)}</p>
        </li>"""
        for no, name, note in C.STEPS
    )

    tests = "\n".join(
        f"""
        <div class="test">
          <span class="num">{no}</span>
          <div>
            <h4>{esc(name)}</h4>
            <p>{esc(desc)}</p>
          </div>
        </div>"""
        for no, name, desc in C.TESTS
    )

    credentials = "\n".join(f"<li>{esc(c)}</li>" for c in C.CREDENTIALS)

    values = "\n".join(
        f"""
          <div>
            <h4>{esc(title)}</h4>
            <p>{esc(text)}</p>
          </div>"""
        for title, text in C.VALUES
    )

    hours_rows = "\n".join(
        f"""
              <tr>
                <th scope="row">{esc(row['label'])}</th>
                <td>{esc(row['time'])}{f'<small>{esc(row["note"])}</small>' if row.get('note') else ''}</td>
              </tr>"""
        for row in C.HOURS
    )

    faqs = "\n".join(
        f"""
        <details>
          <summary>{esc(q)}</summary>
          <p>{esc(a)}</p>
        </details>"""
        for q, a in C.FAQS
    )

    column_cards = "".join(column_card(a) for a in C.ARTICLES)

    books = "".join(
        f"""
        <a class="book-card" href="{esc(url)}" target="_blank" rel="noopener">
          <h3>{esc(title)}</h3>
          <p>{esc(subtitle)}</p>
          <span class="book-author">{esc(author)}</span>
          <span class="book-link">예스24에서 보기 →</span>
        </a>"""
        for title, subtitle, author, url in C.BOOKS
    )

    body = f"""
    <section class="hero">
      <div class="container hero-grid">
        <div>
          <p class="eyebrow">Busan Seomyeon · 한방신경정신과</p>
          <h1>증상 너머의 삶,<br>치유의 여정을 <em>함께</em>합니다</h1>
          <p class="hero-lead">
            자율신경실조증, 공황·불안, 만성 불면증부터 소아청소년 틱장애·ADHD까지.
            몸의 토대를 바로잡고 두뇌와 마음의 회복탄력성을 키워, 일상으로 돌아오는 힘을 함께 세웁니다.
          </p>
          <div class="btn-row">
            <a class="btn" href="{esc(SITE['booking'])}" target="_blank" rel="noopener">네이버 예약</a>
            <a class="btn btn--ghost" href="tel:{esc(SITE['phone_tel'])}">전화 {esc(SITE['phone'])}</a>
          </div>
          <ul class="hero-meta">
            <li>초진 90~120분 정밀검사·심층상담</li>
            <li>서면역 7번 출구 231m</li>
            <li>전 진료 사전 예약제</li>
          </ul>
        </div>
        <figure class="hero-visual">
          <img src="/assets/img/hero-reception.jpg" alt="해아림한의원 부산서면점 접수·대기 공간" width="1080" height="810" fetchpriority="high">
          <figcaption>해아림한의원 부산서면점 접수·대기 공간</figcaption>
        </figure>
      </div>
    </section>

    <section class="section section--line" id="doctor">
      <div class="container doctor-grid">
        <figure class="doctor-portrait">
          <img src="/assets/img/doctor-consult.jpg" alt="대표원장 맹아름" width="1080" height="810" loading="lazy">
          <figcaption>대표원장 맹아름<br>한방신경정신과 박사 과정 · 이학석사(식품영양학)</figcaption>
        </figure>
        <div class="doctor-copy">
          <p class="eyebrow">대표원장 인사말</p>
          <h2><span>맹아름 대표원장</span>제 가족과 제 아이를 치료하는 마음으로 진료합니다</h2>
          <p>안녕하세요. 해아림한의원 부산서면점 대표원장 맹아름입니다.</p>
          <p>
            요즘 우리는 이전 그 어떤 시대보다 빠른 변화와 치열한 경쟁, 다양한 미디어의 자극 속에서 살아갑니다.
            바쁜 삶 속에서 정작 자신을 돌보는 시간은 줄어들고, 내 몸과 마음에 병이 생기는 것은 알아채지 못합니다.
          </p>
          <p>
            신경정신질환은 의지가 약해서 생기거나 낫지 않는 병이 아닙니다. 체계적인 진단과 치료가 필요한 질병입니다.
            치료를 미루면 중요한 시기를 놓쳐 더 오래, 더 힘들게 치료하게 되는 악순환이 반복됩니다.
          </p>
          <p>
            같은 병이라도 개개인이 지나온 하루가 다르고 체질이 다르기 때문에, 병이 생긴 원인도 환자분마다 다릅니다.
            그래서 개인의 체질을 살펴 몸과 마음의 균형을 맞추는 한방치료가 신경정신질환 치료에 더 근본적인 도움을 줄 수 있습니다.
          </p>
          <p>
            외부 자극에 더 민감한 소아청소년이 자극적인 매체에 과도하게 노출되면서 틱장애, ADHD, 학습능력 저하 같은
            질병의 발병률도 늘고 있습니다. 아이가 아플 때 부모가 대신해 줄 수 없는 마음은 저도 아이를 키우는 엄마로 잘 압니다.
          </p>
          <blockquote class="doctor-voice">
            제 가족과 제 아이를 치료하는 마음으로,<br>
            내원하시는 한 분 한 분의 이야기에 진심으로 경청하겠습니다.
            <footer>— 해아림한의원 부산서면점 대표원장 맹아름</footer>
          </blockquote>
          <div class="credentials">
            <h3>전문 자격 및 주요 경력</h3>
            <ul class="credential-grid">
              {credentials}
            </ul>
          </div>
        </div>
      </div>
      <div class="container">
        <div class="value-strip">
          {values}
        </div>
      </div>
    </section>

    <section class="section section--paper section--line" id="specialty">
      <div class="container">
        <div class="section-head">
          <p class="eyebrow">Specialty</p>
          <h2 class="section-title">해아림 9대 중점 특화 진료</h2>
          <p class="section-lead">질환 카드를 누르면 진료에서 보는 원인과 접근 방향을 확인하실 수 있습니다. 증상이 겹쳐 있어도 한 번의 진료에서 함께 살펴봅니다.</p>
        </div>
        <div class="specialty-grid">
          {''.join(cards)}
        </div>
        <p class="specialty-note">같은 증상이라도 원인과 경과는 사람마다 다릅니다. 진단과 치료 방향은 진료 후에 정합니다.</p>
      </div>
    </section>

    <section class="section section--line" id="process">
      <div class="container">
        <div class="process-top">
          <div class="section-head">
            <p class="eyebrow">Diagnosis & Tests</p>
            <h2 class="section-title">내원에서 검사·진단까지, 6단계</h2>
            <p class="section-lead">
              초진은 검사부터 상담까지 한 자리에서 진행되어 90~120분이 걸립니다.
              대기 시간을 줄이기 위해 전 진료를 예약제로 운영하고, 증상에 꼭 필요한 검사만 선별해 시행합니다.
            </p>
          </div>
          <div class="duration">
            <strong>90~120</strong>
            <span>분 · 첫 진료 한 번에 검사와 상담을 함께 진행합니다.</span>
          </div>
        </div>
        <ol class="steps">
          {steps}
        </ol>
        <div class="tests">
          <h3>해아림 보유 6대 정밀 검사</h3>
          <div class="test-grid">
            {tests}
          </div>
        </div>
      </div>
    </section>

    <section class="section section--paper section--line" id="column">
      <div class="container">
        <div class="section-head section-head--split">
          <div>
            <p class="eyebrow">Column</p>
            <h2 class="section-title">원장이 직접 쓴 칼럼</h2>
            <p class="section-lead">진료실에서 자주 받는 질문을 원장이 직접 글로 정리했습니다.</p>
          </div>
          <a class="link-arrow" href="/column/">칼럼 전체 보기</a>
        </div>
        <div class="column-grid">
          {column_cards}
        </div>
      </div>
    </section>

    <section class="section section--line" id="books">
      <div class="container">
        <div class="section-head section-head--split">
          <div>
            <p class="eyebrow">Books</p>
            <h2 class="section-title">해아림 원장단의 책</h2>
            <p class="section-lead">진료실에서 쌓인 경험을 정리해 책으로 펴냈습니다.</p>
          </div>
        </div>
        <div class="book-grid">
          {books}
        </div>
      </div>
    </section>

    <section class="section section--paper section--line" id="notice">
      <div class="container">
        <div class="section-head section-head--split">
          <div>
            <p class="eyebrow">Notice</p>
            <h2 class="section-title">공지사항</h2>
            <p class="section-lead">휴진과 진료시간, 내원 안내를 알려드립니다.</p>
          </div>
          <a class="link-arrow" href="/notice/">공지사항 전체 보기</a>
        </div>
        <div class="notice-list">
          {notice_rows()}
        </div>
      </div>
    </section>

    <section class="section section--paper section--line" id="contact">
      <div class="container">
        <div class="section-head">
          <p class="eyebrow">Map &amp; Hours</p>
          <h2 class="section-title">진료시간 및 오시는 길</h2>
          <p class="section-lead">지하철 1·2호선 서면역 인근입니다. 아래 지도 링크에서 실시간 길찾기를 이용하실 수 있습니다.</p>
        </div>
        <div class="contact-grid" style="margin-top:3rem">
          <div>
            <table class="hours-table">
              <caption>정밀 진료 시간표</caption>
              <thead>
                <tr><th scope="col">구분</th><th scope="col">진료시간</th></tr>
              </thead>
              <tbody>
                {hours_rows}
              </tbody>
            </table>
            <p class="hours-note">
              사전 예약제로 운영합니다. 초진은 검사·상담까지 90~120분이 소요되니 시간 여유를 두고 예약해 주세요.
              성탄절(12월 25일)과 신정(1월 1일)은 휴진합니다.
            </p>
          </div>
          <div>
            <dl class="place-list">
              <div>
                <dt>주소</dt>
                <dd><strong>{esc(SITE['address'])}</strong><span>{esc(SITE['directions'])}</span></dd>
              </div>
              <div>
                <dt>전화</dt>
                <dd><a href="tel:{esc(SITE['phone_tel'])}"><strong>{esc(SITE['phone'])}</strong></a><span>예약·문의</span></dd>
              </div>
              <div>
                <dt>주차</dt>
                <dd><strong>{esc(SITE['parking'])}</strong><span>자세한 안내는 원내 안내 데스크에서 확인해 주세요.</span></dd>
              </div>
            </dl>
            <div class="place-actions">
              <a class="btn" href="{esc(SITE['map'])}" target="_blank" rel="noopener">네이버 지도로 길찾기</a>
              <a class="btn btn--ghost" href="{esc(SITE['kakao'])}" target="_blank" rel="noopener">카카오톡 상담</a>
            </div>
            <div class="place-visual">
              <strong>서면역 7번 출구에서 231m</strong>
              <p>대성빌딩 9층에 있습니다. 부암역과 전포역에서도 걸어오실 수 있으며, 수요일은 21시까지 야간진료를 합니다.</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="section section--line" id="faq">
      <div class="container">
        <div class="section-head">
          <p class="eyebrow">FAQ</p>
          <h2 class="section-title">자주 묻는 질문</h2>
        </div>
        <div class="faq-list">
          {faqs}
        </div>
      </div>
    </section>
{cta_band()}"""

    nodes = [
        clinic_node(),
        physician_node(),
        website_node(),
        {
            "@type": "WebPage",
            "@id": BASE + "/#webpage",
            "url": BASE + "/",
            "name": "해아림한의원 부산서면점 | 자율신경·뇌신경·심리·소아청소년 클리닉",
            "description": SITE["description"],
            "isPartOf": {"@id": BASE + "/#website"},
            "about": {"@id": BASE + "/#clinic"},
            "inLanguage": "ko-KR",
            "primaryImageOfPage": asset("og-cover.jpg"),
        },
        faq_node(),
    ]

    return page(
        path="index.html",
        title="해아림한의원 부산서면점 | 자율신경·뇌신경·심리·소아청소년 클리닉",
        description=SITE["description"],
        body=body,
        active="",
        nodes=nodes,
    )


# --------------------------------------------------------------------------
# clinic
# --------------------------------------------------------------------------


def build_clinic() -> str:
    nav = "\n".join(
        f'<a href="#{item["id"]}">{item["no"]}. {esc(item["title"])}</a>'
        for item in C.SPECIALTIES
    )

    sections = []
    for item in C.SPECIALTIES:
        watch = "".join(f"<li>{esc(x)}</li>" for x in item["watch"])
        care = "".join(f"<li>{esc(x)}</li>" for x in item["care"])
        column = ""
        if item["column"]:
            slug, label = item["column"]
            column = f'<p class="disease-links">관련 칼럼 · <a href="/column/{slug}">{esc(label)}</a></p>'
        sections.append(
            f"""
      <article class="disease" id="{item['id']}">
        <div class="disease-head">
          <span class="num">{item['no']}</span>
          <div>
            <h2>{esc(item['title'])}</h2>
            <span class="en">{esc(item['en'])}</span>
          </div>
        </div>
        <p class="disease-desc">{esc(item['desc'])}</p>
        <div class="disease-grid">
          <div>
            <h3>진료에서 보는 원인</h3>
            <ul>{watch}</ul>
          </div>
          <div>
            <h3>몸에서 일어나는 일</h3>
            <p>{esc(item['body'])}</p>
          </div>
          <div>
            <h3>진료 방향</h3>
            <ul>{care}</ul>
          </div>
        </div>
        {column}
      </article>"""
        )

    body = f"""
    <section class="page-hero">
      <div class="container">
        <nav class="breadcrumb" aria-label="위치">
          <ol style="display:flex;gap:.5rem">
            <li><a href="/">홈</a></li>
            <li>중점 진료</li>
          </ol>
        </nav>
        <p class="eyebrow">Specialty</p>
        <h1>해아림 9대 중점 특화 진료</h1>
        <p class="section-lead">
          자율신경과 뇌신경, 수면과 소화, 소아청소년의 발달까지 함께 봅니다.
          아래 내용은 진료에서 참고하는 관점이며, 같은 증상이라도 원인과 경과는 사람마다 다릅니다.
          진단과 치료 방향은 진료 후에 정합니다.
        </p>
        <nav class="disease-nav" aria-label="진료 항목">
          {nav}
        </nav>
      </div>
    </section>

    <section class="section section--tight">
      <div class="container">
        <div class="space-strip">
          <figure>
            <img src="/assets/img/clinic-waiting.jpg" alt="해아림한의원 부산서면점 대기 공간" width="1080" height="810" loading="lazy">
            <figcaption>대기 공간</figcaption>
          </figure>
          <figure>
            <img src="/assets/img/clinic-corridor.jpg" alt="해아림한의원 부산서면점 진료실 복도" width="1080" height="810" loading="lazy">
            <figcaption>진료실 복도</figcaption>
          </figure>
        </div>
      </div>
    </section>

    <div class="container">
      {''.join(sections)}
    </div>
{cta_band()}"""

    items = [
        {
            "@type": "ListItem",
            "position": i + 1,
            "name": item["title"],
            "url": BASE + "/clinic/#" + item["id"],
        }
        for i, item in enumerate(C.SPECIALTIES)
    ]

    nodes = [
        clinic_node(),
        physician_node(),
        {
            "@type": "CollectionPage",
            "@id": url_for("clinic/index.html"),
            "url": url_for("clinic/index.html"),
            "name": "해아림 9대 중점 특화 진료 | 해아림한의원 부산서면점",
            "description": "자율신경실조증, 공황·불안, 불면, 틱장애·ADHD 등 해아림한의원 부산서면점의 9대 중점 진료를 정리했습니다.",
            "isPartOf": {"@id": BASE + "/#website"},
            "about": {"@id": BASE + "/#clinic"},
            "inLanguage": "ko-KR",
        },
        {
            "@type": "ItemList",
            "name": "9대 중점 특화 진료",
            "itemListElement": items,
        },
        breadcrumb_node(
            [
                ("홈", BASE + "/"),
                ("중점 진료", url_for("clinic/index.html")),
            ]
        ),
    ]

    return page(
        path="clinic/index.html",
        title="9대 중점 특화 진료 | 해아림한의원 부산서면점",
        description="자율신경실조증, 공황·불안, 만성 불면, 틱장애·ADHD, 다한증, 미주신경성 실신, 신경성 소화장애까지. 해아림한의원 부산서면점의 9대 중점 진료를 정리했습니다.",
        body=body,
        active="clinic",
        nodes=nodes,
    )


# --------------------------------------------------------------------------
# column
# --------------------------------------------------------------------------


def build_column_index() -> str:
    items = []
    for article in C.ARTICLES:
        items.append(
            f"""
        <a class="column-item" href="/column/{article['slug']}.html">
          <figure>
            <img src="/assets/img/{article['image']}" alt="{esc(article['image_alt'])}" width="800" height="800" loading="lazy">
          </figure>
          <div>
            <p class="meta">{esc(article['category'])} · {article['display_date']}</p>
            <h2>{esc(article['title'])}</h2>
            <p>{esc(article['desc'])}</p>
          </div>
          <span class="arrow" aria-hidden="true">→</span>
        </a>"""
        )

    body = f"""
    <section class="page-hero">
      <div class="container">
        <nav class="breadcrumb" aria-label="위치">
          <ol style="display:flex;gap:.5rem">
            <li><a href="/">홈</a></li>
            <li>칼럼</li>
          </ol>
        </nav>
        <p class="eyebrow">Column</p>
        <h1>맹아름 원장의 칼럼</h1>
        <p class="section-lead">
          진료실에서 자주 받는 질문을 원장이 직접 글로 정리했습니다.
          증상의 이름보다 그 뒤에 있는 하루를 함께 보려는 관점을 담았습니다.
        </p>
      </div>
    </section>

    <section class="section section--tight">
      <div class="container">
        <div class="column-index">
          {''.join(items)}
        </div>
        <p class="specialty-note" style="margin-top:2rem">
          본 칼럼은 의료법 제56조를 준수하여 원장이 직접 작성했습니다. 치료 효과와 기간은 개인에 따라 다를 수 있으며,
          진단과 치료 방향은 진료 후에 정합니다.
        </p>
      </div>
    </section>
{cta_band()}"""

    list_items = [
        {
            "@type": "ListItem",
            "position": i + 1,
            "url": url_for(f"column/{a['slug']}.html"),
            "name": a["title"],
        }
        for i, a in enumerate(C.ARTICLES)
    ]

    nodes = [
        clinic_node(),
        {
            "@type": "CollectionPage",
            "@id": url_for("column/index.html"),
            "url": url_for("column/index.html"),
            "name": "칼럼 | 해아림한의원 부산서면점",
            "description": "틱장애·ADHD, 공황·불안·불면, 자율신경실조증·어지럼에 대해 맹아름 원장이 직접 쓴 칼럼입니다.",
            "isPartOf": {"@id": BASE + "/#website"},
            "inLanguage": "ko-KR",
        },
        {"@type": "ItemList", "itemListElement": list_items},
        breadcrumb_node(
            [("홈", BASE + "/"), ("칼럼", url_for("column/index.html"))]
        ),
    ]

    return page(
        path="column/index.html",
        title="칼럼 | 해아림한의원 부산서면점",
        description="틱장애·ADHD, 공황·불안·불면, 자율신경실조증·어지럼에 대해 맹아름 원장이 직접 쓴 칼럼을 모았습니다.",
        body=body,
        active="column",
        nodes=nodes,
    )


def build_article(article: dict) -> str:
    related = [a for a in C.ARTICLES if a["slug"] in article["related"]]
    related_cards = "".join(column_card(a) for a in related)

    body = f"""
    <article>
      <header class="article-hero">
        <div class="container container--narrow">
          <nav class="breadcrumb" aria-label="위치">
            <ol style="display:flex;gap:.5rem;flex-wrap:wrap">
              <li><a href="/">홈</a></li>
              <li><a href="/column/">칼럼</a></li>
              <li>{esc(article['category'])}</li>
            </ol>
          </nav>
          <span class="category">{esc(article['category'])}</span>
          <h1>{esc(article['title'])}</h1>
          <div class="article-byline">
            <p><strong>글 · 맹아름</strong> · 해아림한의원 부산서면점 대표원장 · 한방신경정신과 박사 과정</p>
            <time datetime="{article['date']}">{article['display_date']}</time>
          </div>
        </div>
      </header>

      <div class="article-body">
        <blockquote class="article-lead">
          {esc(article['lead'])}
          <footer>※ {esc(article['lead_note'])}</footer>
        </blockquote>

        <figure class="article-hero-img">
          <img src="/assets/img/{article['image']}" alt="{esc(article['image_alt'])}" width="800" height="800" fetchpriority="high">
          <figcaption>{esc(article['image_alt'])}</figcaption>
        </figure>

        <div class="prose">
          {article['body']}
        </div>

        <div class="article-end">
          <strong>의료법 제56조 준수 안내</strong>
          본 콘텐츠는 의료법 제56조를 준수하여 원장이 직접 작성했습니다.
          치료 효과와 기간은 개인에 따라 다를 수 있습니다.
          복용 중인 약이 있다면 임의로 중단하지 마시고, 처방하신 선생님과 상의해 주세요.
        </div>

        <div class="article-cta">
          <p>
            <strong>해아림한의원 부산서면점</strong>
            서면역 7번 출구 231m · 서면로 51 대성빌딩 9층<br>
            초진 90~120분, 전 진료 사전 예약제
          </p>
          <div class="btn-row">
            <a class="btn" href="{esc(SITE['booking'])}" target="_blank" rel="noopener">네이버 예약</a>
            <a class="btn btn--ghost" href="tel:{esc(SITE['phone_tel'])}">{esc(SITE['phone'])}</a>
          </div>
        </div>
      </div>
    </article>

    <section class="section section--paper section--line">
      <div class="container">
        <div class="section-head section-head--split">
          <div>
            <p class="eyebrow">More Column</p>
            <h2 class="section-title">이어서 읽기</h2>
          </div>
          <a class="link-arrow" href="/column/">칼럼 전체 보기</a>
        </div>
        <div class="column-grid column-grid--two">
          {related_cards}
        </div>
      </div>
    </section>
{cta_band()}"""

    nodes = [
        clinic_node(),
        {
            "@type": "Article",
            "@id": url_for(f"column/{article['slug']}.html") + "#article",
            "headline": article["title"],
            "description": article["desc"],
            "image": [asset(article["image"]), asset(article["og_image"])],
            "datePublished": article["date"],
            "dateModified": article["date"],
            "inLanguage": "ko-KR",
            "articleSection": article["category"],
            "author": {
                "@type": "Person",
                "name": "맹아름",
                "jobTitle": "대표원장",
                "worksFor": {"@id": BASE + "/#clinic"},
            },
            "publisher": {"@id": BASE + "/#clinic"},
            "mainEntityOfPage": {
                "@type": "WebPage",
                "@id": url_for(f"column/{article['slug']}.html"),
            },
            "isPartOf": {"@id": BASE + "/#website"},
        },
        breadcrumb_node(
            [
                ("홈", BASE + "/"),
                ("칼럼", url_for("column/index.html")),
                (article["short_title"], url_for(f"column/{article['slug']}.html")),
            ]
        ),
    ]

    return page(
        path=f"column/{article['slug']}.html",
        title=article["title"] + " | 해아림한의원 부산서면점",
        description=article["desc"],
        body=body,
        active="column",
        og_type="article",
        og_image=article["og_image"],
        nodes=nodes,
    )


# --------------------------------------------------------------------------
# notice
# --------------------------------------------------------------------------


def build_notice_index() -> str:
    body = f"""
    <section class="page-hero">
      <div class="container">
        <nav class="breadcrumb" aria-label="위치">
          <ol style="display:flex;gap:.5rem">
            <li><a href="/">홈</a></li>
            <li>공지사항</li>
          </ol>
        </nav>
        <p class="eyebrow">Notice</p>
        <h1>공지사항</h1>
        <p class="section-lead">휴진과 진료시간, 내원 안내를 알려드립니다.</p>
      </div>
    </section>

    <section class="section section--tight section--notice">
      <div class="container">
        <div class="notice-list" style="margin-top:0">
          {notice_rows()}
        </div>
      </div>
    </section>
{cta_band()}"""

    nodes = [
        clinic_node(),
        {
            "@type": "CollectionPage",
            "@id": url_for("notice/index.html"),
            "url": url_for("notice/index.html"),
            "name": "공지사항 | 해아림한의원 부산서면점",
            "description": "휴진 안내, 진료시간, 초진 예약 안내 등 해아림한의원 부산서면점의 공지사항입니다.",
            "isPartOf": {"@id": BASE + "/#website"},
            "inLanguage": "ko-KR",
        },
        {
            "@type": "ItemList",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": i + 1,
                    "url": url_for(f"notice/{n['slug']}.html"),
                    "name": n["title"],
                }
                for i, n in enumerate(C.NOTICES)
            ],
        },
        breadcrumb_node(
            [("홈", BASE + "/"), ("공지사항", url_for("notice/index.html"))]
        ),
    ]

    return page(
        path="notice/index.html",
        title="공지사항 | 해아림한의원 부산서면점",
        description="휴진 안내, 진료시간, 초진 예약 안내 등 해아림한의원 부산서면점의 공지사항입니다.",
        body=body,
        active="notice",
        nodes=nodes,
    )


def build_notice_detail(item: dict) -> str:
    index = C.NOTICES.index(item)
    prev_item = C.NOTICES[index + 1] if index + 1 < len(C.NOTICES) else None
    next_item = C.NOTICES[index - 1] if index > 0 else None

    nav = ['<a href="/notice/">목록으로</a>']
    if prev_item:
        nav.append(
            f'<a href="/notice/{prev_item["slug"]}.html">이전 글 · {esc(prev_item["title"][:28])}</a>'
        )
    if next_item:
        nav.append(
            f'<a href="/notice/{next_item["slug"]}.html">다음 글 · {esc(next_item["title"][:28])}</a>'
        )

    body = f"""
    <article class="notice-article">
      <nav class="breadcrumb" aria-label="위치">
        <ol style="display:flex;gap:.5rem">
          <li><a href="/">홈</a></li>
          <li><a href="/notice/">공지사항</a></li>
          <li>{esc(item['tag'])}</li>
        </ol>
      </nav>
      <h1>{esc(item['title'])}</h1>
      <div class="notice-meta">
        <span>해아림한의원 부산서면점</span>
        <time datetime="{item['date']}">{item['display_date']}</time>
      </div>
      <div class="notice-body">
        {item['body']}
      </div>
      <div class="notice-nav">
        <a href="/notice/">목록으로</a>
        <span style="display:flex;gap:1.25rem;flex-wrap:wrap">
          {f'<a href="/notice/{prev_item["slug"]}.html">이전 글</a>' if prev_item else ''}
          {f'<a href="/notice/{next_item["slug"]}.html">다음 글</a>' if next_item else ''}
        </span>
      </div>
    </article>
{cta_band()}"""

    nodes = [
        clinic_node(),
        {
            "@type": "WebPage",
            "@id": url_for(f"notice/{item['slug']}.html"),
            "url": url_for(f"notice/{item['slug']}.html"),
            "name": item["title"] + " | 해아림한의원 부산서면점",
            "description": item["summary"],
            "datePublished": item["date"],
            "isPartOf": {"@id": BASE + "/#website"},
            "inLanguage": "ko-KR",
        },
        breadcrumb_node(
            [
                ("홈", BASE + "/"),
                ("공지사항", url_for("notice/index.html")),
                (item["title"], url_for(f"notice/{item['slug']}.html")),
            ]
        ),
    ]

    return page(
        path=f"notice/{item['slug']}.html",
        title=item["title"] + " | 해아림한의원 부산서면점",
        description=item["summary"],
        body=body,
        active="notice",
        nodes=nodes,
    )


# --------------------------------------------------------------------------
# 404 / sitemap / robots
# --------------------------------------------------------------------------


def build_404() -> str:
    body = f"""
    <section class="notfound">
      <div class="container">
        <p class="eyebrow" style="justify-content:center">404</p>
        <h1>페이지를 찾을 수 없습니다</h1>
        <p>주소가 바뀌었거나 페이지가 없습니다. 아래에서 원하시는 곳으로 이동해 주세요.</p>
        <div class="btn-row">
          <a class="btn" href="/">홈으로</a>
          <a class="btn btn--ghost" href="/column/">칼럼 보기</a>
          <a class="btn btn--ghost" href="tel:{esc(SITE['phone_tel'])}">전화 {esc(SITE['phone'])}</a>
        </div>
      </div>
    </section>"""
    nodes = [clinic_node()]
    return page(
        path="404.html",
        title="페이지를 찾을 수 없습니다 | 해아림한의원 부산서면점",
        description="요청하신 페이지를 찾을 수 없습니다.",
        body=body,
        nodes=nodes,
        extra_head='\n  <meta name="robots" content="noindex">',
    )


def build_sitemap() -> str:
    urls = [
        ("/", TODAY.isoformat(), "1.0", "weekly"),
        ("/clinic/", TODAY.isoformat(), "0.9", "monthly"),
        ("/column/", TODAY.isoformat(), "0.9", "weekly"),
    ]
    for article in C.ARTICLES:
        urls.append((f"/column/{article['slug']}.html", article["date"], "0.8", "monthly"))
    urls.append(("/notice/", TODAY.isoformat(), "0.6", "weekly"))
    for item in C.NOTICES:
        urls.append((f"/notice/{item['slug']}.html", item["date"], "0.5", "yearly"))

    entries = "\n".join(
        f"""  <url>
    <loc>{BASE}{path}</loc>
    <lastmod>{lastmod}</lastmod>
    <changefreq>{freq}</changefreq>
    <priority>{priority}</priority>
  </url>"""
        for path, lastmod, priority, freq in urls
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{entries}
</urlset>
"""


def build_robots() -> str:
    return f"""User-agent: *
Allow: /

Sitemap: {BASE}/sitemap.xml
"""


FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="해아림한의원 부산서면점">
  <rect width="64" height="64" rx="14" fill="#4A5D52"/>
  <circle cx="32" cy="27" r="8.5" fill="none" stroke="#F4F2ED" stroke-width="2.6"/>
  <path d="M19 44c7.4-5 18.6-5 26 0" fill="none" stroke="#F4F2ED" stroke-width="2.6" stroke-linecap="round"/>
</svg>
"""


def write(path: str, text: str) -> None:
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print("wrote", path, len(text.encode("utf-8")), "bytes")


def main() -> None:
    write("index.html", build_home())
    write("clinic/index.html", build_clinic())
    write("column/index.html", build_column_index())
    for article in C.ARTICLES:
        write(f"column/{article['slug']}.html", build_article(article))
    write("notice/index.html", build_notice_index())
    for item in C.NOTICES:
        write(f"notice/{item['slug']}.html", build_notice_detail(item))
    write("404.html", build_404())
    write("sitemap.xml", build_sitemap())
    write("robots.txt", build_robots())
    write("assets/favicon.svg", FAVICON)


if __name__ == "__main__":
    main()
