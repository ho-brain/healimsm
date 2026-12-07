/**
 * GET /api/news
 *
 * 해아림한의원 부산서면점 언론보도 API — Cloudflare Pages Function
 * Google 뉴스 RSS 세 검색어를 모아 news-data.json 과 같은 형식으로 돌려줍니다.
 * 엣지 캐시 1시간(s-maxage=3600). 실패하면 503 을 돌려주고, 프런트는
 * 자동으로 /news-data.json 으로 넘어갑니다.
 */

const FEEDS = [
  { name: '맹아름', query: '"맹아름"' },
  { name: '부산서면', query: '"해아림한의원 부산서면점"' },
  { name: '해아림한의원', query: '"해아림한의원"' },
];

const FEATURED_WORDS = ['맹아름', '부산서면', '부산 서면', '해아림한의원 부산'];
const RSS = 'https://news.google.com/rss/search?q=';
const CACHE_SECONDS = 3600;

const decode = (s) => String(s || '')
  .replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, '$1')
  .replace(/<[^>]+>/g, '')
  .replace(/&lt;/g, '<')
  .replace(/&gt;/g, '>')
  .replace(/&quot;/g, '"')
  .replace(/&#39;/g, "'")
  .replace(/&nbsp;/g, ' ')
  .replace(/&amp;/g, '&')
  .replace(/\s+/g, ' ')
  .trim();

function pick(block, tag) {
  const m = block.match(new RegExp(`<${tag}[^>]*>([\\s\\S]*?)</${tag}>`));
  return m ? decode(m[1]) : '';
}

function parseFeed(xml, feedName) {
  const items = [];
  const re = /<item>([\s\S]*?)<\/item>/g;
  let m;
  while ((m = re.exec(xml)) !== null) {
    const block = m[1];
    let title = pick(block, 'title');
    const link = pick(block, 'link');
    const pub = pick(block, 'pubDate');
    const press = pick(block, 'source');
    if (!title || !link) continue;
    if (press && title.endsWith(' - ' + press)) {
      title = title.slice(0, -(press.length + 3)).trim();
    }

    const when = new Date(pub);
    if (isNaN(when.getTime())) continue;

    const blob = `${title} ${press}`;
    const featured = FEATURED_WORDS.some((w) => blob.includes(w))
      || feedName === '맹아름' || feedName === '부산서면';

    items.push({
      title,
      press,
      date: when.toLocaleDateString('en-CA', { timeZone: 'Asia/Seoul' }),
      url: link,
      featured,
      feed: feedName,
    });
  }
  return items;
}

async function fetchFeed(feed) {
  const res = await fetch(RSS + encodeURIComponent(feed.query) + '&hl=ko&gl=KR&ceid=KR:ko', {
    headers: {
      'User-Agent': 'Mozilla/5.0 (compatible; HealimNewsBot/1.0; +https://healimsm.com)',
      Accept: 'application/rss+xml, application/xml, text/xml',
    },
    cf: { cacheTtl: CACHE_SECONDS, cacheEverything: true },
  });
  if (!res.ok) throw new Error(`feed ${feed.name} ${res.status}`);
  return parseFeed(await res.text(), feed.name);
}

const KEY = (item) => item.title.replace(/[\s\W_]+/g, '').toLowerCase() || item.url;

export async function onRequestGet(context) {
  const url = new URL(context.request.url);
  const cache = caches.default;
  const cacheKey = new Request(new URL('/api/news', url.origin).toString(), { method: 'GET' });

  const hit = await cache.match(cacheKey);
  if (hit) return hit;

  let results;
  try {
    results = await Promise.all(FEEDS.map((f) => fetchFeed(f).catch(() => [])));
  } catch (err) {
    results = [];
  }

  const byKey = new Map();
  for (const list of results) {
    for (const item of list) {
      const k = KEY(item);
      const prev = byKey.get(k);
      if (!prev) byKey.set(k, item);
      else prev.featured = prev.featured || item.featured;
    }
  }

  if (byKey.size === 0) {
    return new Response(
      JSON.stringify({ error: 'news_unavailable', items: [] }),
      { status: 503, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' } },
    );
  }

  const items = [...byKey.values()].sort((a, b) => {
    if (a.date !== b.date) return a.date < b.date ? 1 : -1;
    if (a.featured !== b.featured) return a.featured ? -1 : 1;
    return a.title < b.title ? 1 : -1;
  });

  const body = JSON.stringify({
    updated: new Date().toISOString(),
    source: 'Google News RSS',
    count: items.length,
    items,
  });

  const response = new Response(body, {
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': `public, max-age=600, s-maxage=${CACHE_SECONDS}`,
    },
  });

  context.waitUntil(cache.put(cacheKey, response.clone()));
  return response;
}
