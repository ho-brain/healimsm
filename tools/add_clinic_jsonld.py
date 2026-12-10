#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""모든 페이지의 <head> 끝에 '해아림한의원 부산서면점' MedicalClinic JSON-LD를 넣는다.

- 화면에 그려지는 마크업(디자인·문구·에셋)은 건드리지 않고 </head> 앞에 블록만 삽입한다.
- 이미 들어 있으면 다시 넣지 않는다(멱등).
- 지역/질환 페이지를 다시 생성한 뒤에도 이 스크립트를 한 번 돌리면 전 페이지에 반영된다.

사용: python3 tools/add_clinic_jsonld.py
"""

import json
import os
import sys

MARKER = "<!-- 구조화 데이터: 해아림한의원 부산서면점 (AI 검색·지도 노출용, 화면 표시 없음) -->"

CLINIC = {
    "@context": "https://schema.org",
    "@type": "MedicalClinic",
    "@id": "https://healimsm.com/#clinic",
    "name": "해아림한의원 부산서면점",
    "url": "https://healimsm.com/",
    "telephone": "+82-51-807-1075",
    "address": {
        "@type": "PostalAddress",
        "streetAddress": "서면로 51 대성빌딩 9층",
        "addressLocality": "부산광역시 부산진구",
        "addressRegion": "부산광역시",
        "postalCode": "47285",
        "addressCountry": "KR",
    },
    "geo": {
        "@type": "GeoCoordinates",
        "latitude": 35.1554534,
        "longitude": 129.0576031,
    },
    "founder": {
        "@type": "Person",
        "@id": "https://healimsm.com/#director",
        "name": "맹아름",
        "jobTitle": "대표원장",
        "description": "한방신경정신과 박사 과정, 식품영양학 석사",
    },
    "director": {
        "@type": "Person",
        "@id": "https://healimsm.com/#director",
        "name": "맹아름",
        "jobTitle": "대표원장",
        "description": "한방신경정신과 박사 과정, 식품영양학 석사",
    },
    "medicalSpecialty": [
        "틱장애",
        "어린이틱장애",
        "성인틱장애",
        "뚜렛장애",
        "ADHD",
        "불안장애",
        "공황장애",
        "자율신경실조증",
        "불면증",
        "다한증",
        "미주신경성 실신",
        "신경성 소화장애",
    ],
    "knowsAbout": [
        "틱장애",
        "어린이틱장애",
        "성인틱장애",
        "뚜렛장애",
        "ADHD",
        "불안장애",
        "공황장애",
        "자율신경실조증",
        "불면증",
        "다한증",
        "미주신경성 실신",
        "신경성 소화장애",
    ],
    "openingHoursSpecification": [
        {
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Friday"],
            "opens": "10:00",
            "closes": "19:00",
        },
        {
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Wednesday"],
            "opens": "10:00",
            "closes": "21:00",
        },
        {
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Saturday"],
            "opens": "10:00",
            "closes": "16:00",
        },
        {
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["PublicHolidays"],
            "opens": "10:00",
            "closes": "14:00",
        },
    ],
    "sameAs": ["https://blog.naver.com/healimsm"],
}


def build_block(newline):
    body = json.dumps(CLINIC, ensure_ascii=False, indent=2)
    body = body.replace("\n", newline)
    indented = newline.join("  " + line if line else line for line in body.split(newline))
    return (
        "  " + MARKER + newline
        + '  <script type="application/ld+json">' + newline
        + indented + newline
        + "  </script>" + newline
    )


SKIP_DIRS = {".git", "node_modules", "tools", "work", "scratch"}


def html_files(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in sorted(filenames):
            if name.endswith(".html"):
                yield os.path.join(dirpath, name)


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    inserted = skipped = failed = 0
    for path in html_files(root):
        with open(path, "r", encoding="utf-8", newline="") as fh:
            html = fh.read()
        if '"@type": "MedicalClinic"' in html or '"@type":"MedicalClinic"' in html:
            skipped += 1
            continue
        if html.count("</head>") != 1:
            print("SKIP (</head> count != 1):", os.path.relpath(path, root))
            failed += 1
            continue
        newline = "\r\n" if "\r\n" in html else "\n"
        block = build_block(newline)
        new_html = html.replace("</head>", block + "</head>", 1)
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(new_html)
        inserted += 1
    print(f"inserted={inserted} already={skipped} failed={failed}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
