# 해아림한의원 부산서면점 — 공식 홈페이지

자율신경·뇌신경·심리·소아청소년 클리닉 **해아림한의원 부산서면점**의 홈페이지입니다.
프레임워크 없이 동작하는 정적 사이트이며, Cloudflare Pages 에서 운영합니다.

- 운영 주소: <https://healimsm.com>
- 상호: 해아림한의원 부산서면점 / 대표원장: 맹아름
- 주소: 부산광역시 부산진구 서면로 51, 대성빌딩 9층
- 대표전화: 051-807-1075

## 페이지 구성

| 경로 | 내용 |
|---|---|
| `/` | 홈 — 히어로, 대표원장 인사말, 약력·치료철학, 9대 특화진료, 6단계 진단·검사, 미디어·영상, **언론보도(최신 6건)**, **원장 칼럼**, 진료시간·오시는 길 |
| `/news/` | 언론보도 전체 목록 (자동 수집) |
| `/column/` | 원장 칼럼 목록 (검수 후 발행) |
| `/assets/news.js` | 언론보도·칼럼 목록 렌더링 |
| `/news-data.json`, `/columns-data.json` | 목록 데이터 |
| `/functions/api/news.js` | `/api/news` — Cloudflare Pages Function (1시간 엣지 캐시) |
| `/tools/build_news.py` | Google 뉴스 RSS 수집 → `news-data.json` + 목록 HTML 갱신 |

## 디자인 원칙

- 홈의 디자인(색·타이포그래피·여백·섹션 구성)은 원본 그대로 유지합니다.
  새로 추가한 `언론보도`·`원장 칼럼` 섹션만 같은 토큰(Tailwind `toss-*` 팔레트, `rounded-3xl`, `shadow-soft`, teal 포인트)으로 맞췄습니다.
- 헤더 내비게이션: 원장 인사말 · 약력·치료철학 · 9대 특화진료 · 진단·검사안내 · 미디어·영상 · **언론보도** · **칼럼** · 진료시간·오시는길
- 1024px 미만에서는 햄버거 메뉴, 1280px 미만에서는 상단 CTA(카톡·원내관리·네이버예약)를 숨겨 내비게이션이 겹치지 않게 했습니다. (그 폭에서는 우측·하단 빠른 바로가기로 예약·상담 가능)

## 언론보도 자동 갱신

`tools/build_news.py` 가 아래 세 검색어의 Google 뉴스 RSS 를 모아 **최신순**으로 정리합니다.

1. `"맹아름"`
2. `"해아림한의원 부산서면점"`
3. `"해아림한의원"`

```bash
python3 tools/build_news.py
```

- 결과: `news-data.json` (제목·언론사·날짜·기사 URL·`featured`), `index.html`/`news/index.html` 의 목록 자리 갱신
- `featured` 는 제목에 **맹아름 / 부산서면 / 해아림한의원 부산** 이 들어간 기사 — 목록에 `원장 보도` 표시가 붙습니다.
- 같은 검색어 결과가 겹치면 제목 기준으로 중복을 제거합니다.

브라우저에서는 `assets/news.js` 가 **`/api/news` → `/news-data.json` 순서**로 확인합니다.

- `/api/news`: `functions/api/news.js` (같은 규칙으로 수집, 엣지 캐시 1시간)
- `/api/news` 가 없으면(예: Functions 없이 정적 파일만 업로드) 자동으로 `news-data.json` 으로 넘어갑니다.

> Cloudflare Pages 에 이 저장소를 연결하면 `functions/` 가 자동 배포됩니다.
> ZIP 으로 직접 업로드하는 경우에는 Functions 가 포함되지 않으므로 `news-data.json` 이 기준이 됩니다.
> 정기 갱신은 `python3 tools/build_news.py` 실행 후 커밋·푸시(또는 재업로드)하면 됩니다.

## 원장 칼럼 추가

**검수·승인된 칼럼만** `columns-data.json` 에 추가합니다. 형식은 아래와 같습니다.

```json
[
  {
    "title": "칼럼 제목",
    "date": "2026-12-10",
    "category": "자율신경",
    "summary": "한두 줄 요약 (목록 카드에 표시)",
    "url": "https://blog.naver.com/healimsm/223000000000"
  }
]
```

- 빈 배열(`[]`)이면 “맹아름 대표원장이 직접 집필·검수한 칼럼이 순차적으로 올라갑니다.” 안내 카드가 보입니다.
- 홈에는 최신 3건, `/column/` 에는 전체가 표시됩니다.

## 이미지 자산

- `assets/map_location.png` — 오시는 길 약도 (원본 이미지)
- `assets/hero_bg.png` (히어로 수묵화 배경), `assets/director_yu.png` (대표원장 사진)은 원본 저장소에 파일이 없어 자리만 비워 두었습니다.
  파일을 준비해 `index.html` 의 주석 처리된 자리에 `<img>` 를 넣으면 그대로 반영됩니다.

## 배포

```bash
python3 -m http.server 3000   # 로컬 확인
```

- Cloudflare Pages: 빌드 없음 / 출력 디렉터리 `/`
- 진료시간·연락처를 바꿀 때는 `index.html` 의 `#contact` 섹션과 푸터를 함께 확인해 주세요.
