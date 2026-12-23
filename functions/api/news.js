/**
 * GET /api/news
 *
 * 해아림한의원 부산서면점 언론보도 API — Cloudflare Pages Function
 *
 * 원문으로 확인해 정리한 /news-data.json (맹아름 대표원장 본인 기사·칼럼만 수록)을
 * 그대로 돌려줍니다. Google 뉴스 RSS 자동 수집 결과를 쓰지 않습니다.
 * 실패하면 503 을 돌려주고, 프런트는 /news-data.json 정적 파일을 그대로 사용합니다.
 */

export async function onRequestGet(context) {
  const url = new URL(context.request.url);
  const assetUrl = new URL('/news-data.json', url.origin);

  try {
    const res = await context.env.ASSETS.fetch(new Request(assetUrl.toString(), { method: 'GET' }));
    if (res.ok) {
      const body = await res.text();
      return new Response(body, {
        status: 200,
        headers: {
          'Content-Type': 'application/json; charset=utf-8',
          'Cache-Control': 'public, max-age=600, must-revalidate',
        },
      });
    }
  } catch (err) {
    /* 아래 503 응답으로 넘어갑니다. */
  }

  return new Response(
    JSON.stringify({ error: 'news_unavailable', items: [] }),
    { status: 503, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' } },
  );
}
