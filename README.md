# 해아림한의원 부산서면점 웹사이트

자율신경·뇌신경·심리·소아청소년 클리닉 **해아림한의원 부산서면점**의 공식 웹사이트입니다.
프레임워크 없이 동작하는 순수 정적 사이트(HTML/CSS)이며, 어떤 정적 호스팅(GitHub Pages, Cloudflare Pages, Vercel, Netlify)에도 그대로 올릴 수 있습니다.

- 운영 주소: <https://healimsm.com>
- 상호: **해아림한의원 부산서면점**
- 대표원장: 맹아름
- 주소: 부산시 부산진구 서면로 51 대성빌딩 9층
- 대표전화: 051-807-1075

## 진료시간

| 구분 | 진료시간 | 비고 |
|---|---|---|
| 월·화·금 | 10:00~19:00 | 점심 13:00~14:00 |
| 수요일 | 10:00~21:00 | 야간진료, 점심 13:00~14:00 |
| 토요일 | 10:00~16:00 | 점심시간 없이 진료 |
| 공휴일 | 10:00~14:00 | 점심시간 없이 진료 |
| 목·일요일 | 휴진 | 정기 휴진 |

성탄절(12월 25일)과 신정(1월 1일)은 휴진합니다. 진료시간은 사이트 전체(홈 진료시간표, 푸터, 공지사항, `MedicalClinic` 구조화 데이터)에서 동일하게 유지합니다.

## 페이지 구성

```
/                       홈 — 히어로, 대표원장 인사·약력, 9대 중점 진료, 6단계 초진·6대 검사,
                        칼럼·도서·공지 미리보기, 진료시간·오시는 길, FAQ
/clinic/                9대 중점 특화 진료 상세 (원인·기전·진료 방향)
/column/                칼럼 목록
/column/tic-adhd.html            틱장애·ADHD
/column/panic-insomnia.html      공황장애·불안·불면증
/column/autonomic-dizziness.html 자율신경실조증·어지럼·두통
/notice/                공지사항 게시판
/notice/christmas-schedule.html  12/25 성탄절·1/1 신정 휴진
/notice/first-visit.html         초진 90~120분 사전예약 안내
/notice/night-clinic.html        수요일 야간진료 안내
/notice/parking.html             주차 안내
/404.html
/sitemap.xml  /robots.txt
/assets/style.css  /assets/main.js  /assets/img/*  /assets/favicon.svg
```

## 빌드와 검증

페이지는 `tools/build_site.py`가 `tools/content.py`의 원고를 읽어 생성합니다.
헤더·푸터·스키마가 모든 페이지에서 같아야 하므로, **HTML을 직접 고치기보다 원고를 고친 뒤 다시 빌드**하세요.

```bash
python3 tools/build_site.py     # 페이지·사이트맵·robots 생성
python3 tools/validate_site.py  # HTML 구조, 내부 링크/앵커, JSON-LD, 진료시간 일관성 검사
```

`validate_site.py`는 다음을 확인합니다.

- 모든 페이지의 태그 구조, `h1` 1개, `title`·`description`·`canonical`·`og:image`·JSON-LD 존재
- 내부 링크와 `#앵커` 대상 파일 존재 여부, 중복 `id`
- JSON-LD 문법, `sitemap.xml`의 모든 URL에 대응하는 파일 존재
- `공휴일` 표기가 `10:00~14:00`과 어긋나는 곳이 없는지
- `opacity:0`, `width:1px`, `height:1px` 같은 숨김 링크 패턴이 없는지

## 원고 수정

| 바꾸고 싶은 것 | 파일 |
|---|---|
| 기본 정보(전화·주소·예약 링크), 진료시간 | `tools/content.py` → `SITE`, `HOURS` |
| 9대 중점 진료 | `tools/content.py` → `SPECIALTIES` |
| 칼럼 본문 | `tools/content.py` → `ARTICLES` |
| 공지사항 | `tools/content.py` → `NOTICES` |
| FAQ (홈 + `FAQPage` 스키마) | `tools/content.py` → `FAQS` |
| 대표원장 약력 | `tools/content.py` → `CREDENTIALS` |
| 도서 | `tools/content.py` → `BOOKS` |
| 색·타이포·레이아웃 | `assets/style.css` |

## SEO / 구조화 데이터

- 모든 페이지: `MedicalClinic`, `WebPage`/`CollectionPage`, `BreadcrumbList`
- 홈: `Physician`(맹아름), `WebSite`, `FAQPage`(화면의 FAQ와 동일 문장)
- 칼럼: `Article`(작성자 맹아름, 발행일, 대표 이미지)
- OG/Twitter 카드: 페이지별 1200×630 이미지(`assets/img/og-*.jpg`)
- `sitemap.xml`에 11개 URL과 `lastmod`, `robots.txt`에 사이트맵 주소
- 푸터는 눈에 보이는 권역 안내·상호·진료시간 정보만 둡니다. 숨김 링크나 1px 텍스트는 사용하지 않습니다.

> Hugo의 `enableGitInfo`에 해당하는 기능은 이 저장소에 없습니다(순수 정적 HTML).
> `sitemap.xml`의 `lastmod`는 `tools/content.py`의 발행일과 빌드 기준일로 생성됩니다.

## 로컬 확인

```bash
python3 -m http.server 8000
# http://localhost:8000
```

## 배포

저장소 루트가 그대로 웹 루트입니다. 정적 호스팅의 빌드 명령 없이(또는 `python3 tools/build_site.py` 실행 후) 배포하면 됩니다.
`/column/`, `/clinic/`, `/notice/`는 각 폴더의 `index.html`로 연결됩니다.

`healimsm.com`은 Cloudflare에서 서비스 중입니다. GitHub 저장소를 Cloudflare Pages에 연결했다면 이 브랜치(`claude/friendly-brown-9ny8qa`)에 푸시할 때 자동 배포되지만,
**연결되어 있지 않다면 푸시만으로는 실제 사이트가 바뀌지 않습니다.** 그때는 다음 중 하나로 배포합니다.

1. Cloudflare Pages에서 이 저장소를 연결: 빌드 명령 없음, 출력 디렉터리 `/`
2. 저장소 루트 파일을 ZIP으로 만들어 Cloudflare Pages에 직접 업로드(빌드 없이 업로드)

`_headers`는 Cloudflare Pages에서 `assets/` 장기 캐시와 HTML 재검증 헤더로 쓰입니다.
