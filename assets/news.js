/*!
 * 해아림한의원 부산서면점 — 언론보도 · 원장 칼럼 목록 렌더링
 *
 * 언론보도: 원문으로 확인해 정리한 /news-data.json 을 읽습니다.
 *            (맹아름 대표원장 본인 기사·칼럼만 담겨 있어 /api/news 자동 수집 결과를 쓰지 않습니다.)
 * 원장 칼럼: /columns-data.json (검수·승인된 칼럼만 사람이 추가) 을 읽습니다.
 */
(function () {
  'use strict';

  var NEWS_API = '/api/news';
  var NEWS_FALLBACK = '/news-data.json';
  var COLUMN_DATA = '/columns-data.json';
  var BLOG_URL = 'https://blog.naver.com/healimsm';

  /* ---------------------------------------------------------------- utils */
  function esc(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function formatDate(value) {
    if (!value) return '';
    var d = new Date(value);
    if (isNaN(d.getTime())) return esc(value);
    var p = function (n) { return (n < 10 ? '0' : '') + n; };
    return d.getFullYear() + '.' + p(d.getMonth() + 1) + '.' + p(d.getDate());
  }

  function formatUpdated(value) {
    if (!value) return '';
    var d = new Date(value);
    if (isNaN(d.getTime())) return '';
    var p = function (n) { return (n < 10 ? '0' : '') + n; };
    return d.getFullYear() + '년 ' + (d.getMonth() + 1) + '월 ' + d.getDate() + '일 '
      + p(d.getHours()) + ':' + p(d.getMinutes()) + ' 기준';
  }

  function normalize(payload) {
    if (!payload) return { updated: null, items: [] };
    if (Array.isArray(payload)) return { updated: null, items: payload };
    return { updated: payload.updated || null, items: payload.items || [] };
  }

  /* ---------------------------------------------------------------- news */
  function newsItemHtml(item) {
    var badge = item.featured
      ? '<span class="px-1.5 py-0.5 rounded-md bg-teal-50 text-teal-700 border border-teal-100 text-[10px] font-extrabold tracking-tight">해아림 보도</span>'
      : '';

    return '' +
      '<a href="' + esc(item.url) + '" target="_blank" rel="noopener noreferrer" ' +
      'class="group flex items-center gap-4 sm:gap-6 px-5 sm:px-8 py-5 hover:bg-toss-bg/70 transition">' +
        '<span class="hidden sm:block w-[86px] shrink-0 whitespace-nowrap text-[11px] font-bold text-slate-400 tracking-tight">' + formatDate(item.date) + '</span>' +
        '<span class="min-w-0 flex-1">' +
          '<span class="flex items-center gap-2 mb-1.5">' +
            '<span class="text-[11px] font-bold text-teal-700 tracking-tight">' + esc(item.press || '보도기사') + '</span>' +
            '<span class="sm:hidden text-[11px] font-medium text-slate-400">' + formatDate(item.date) + '</span>' +
            badge +
          '</span>' +
          '<span class="block font-bold text-toss-black text-[15px] sm:text-base leading-snug group-hover:text-teal-700 transition line-clamp-2">' + esc(item.title) + '</span>' +
        '</span>' +
        '<svg class="w-4 h-4 shrink-0 text-slate-300 group-hover:text-teal-700 transition" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7"/><path d="M7 7h10v10"/></svg>' +
      '</a>';
  }

  function emptyNewsHtml() {
    return '' +
      '<div class="px-6 py-12 text-center">' +
        '<p class="text-sm font-bold text-slate-700">아직 등록된 보도기사가 없습니다.</p>' +
        '<p class="text-xs text-slate-500 mt-2">새 보도기사가 나오면 이곳에 자동으로 올라갑니다.</p>' +
      '</div>';
  }

  function renderNews(container, payload, limit) {
    var data = normalize(payload);
    var items = data.items.slice();
    if (limit) items = items.slice(0, limit);

    container.innerHTML = items.length
      ? items.map(newsItemHtml).join('')
      : emptyNewsHtml();

    var updatedEl = document.getElementById(
      container.id === 'homeNewsList' ? 'homeNewsUpdated' : 'newsUpdated'
    );
    if (updatedEl) {
      var label = formatUpdated(data.updated);
      updatedEl.textContent = label || '';
      updatedEl.classList.toggle('hidden', !label);
    }

    var countEl = document.getElementById(
      container.id === 'homeNewsList' ? 'homeNewsCount' : 'newsCount'
    );
    if (countEl) countEl.textContent = '총 ' + data.items.length + '건';
  }

  function renderNewsError(container) {
    container.innerHTML = '' +
      '<div class="px-6 py-12 text-center">' +
        '<p class="text-sm font-bold text-slate-700">보도기사를 불러오지 못했습니다.</p>' +
        '<p class="text-xs text-slate-500 mt-2">잠시 후 다시 확인해 주세요.</p>' +
      '</div>';
  }

  async function loadNews() {
    var containers = [];
    var home = document.getElementById('homeNewsList');
    if (home) containers.push({ el: home, limit: parseInt(home.getAttribute('data-news-limit'), 10) || 0 });
    var page = document.getElementById('newsList');
    if (page) containers.push({ el: page, limit: 0 });
    if (!containers.length) return;

    var payload = null;
    var tried = [NEWS_FALLBACK];

    for (var i = 0; i < tried.length; i++) {
      try {
        var res = await fetch(tried[i], { headers: { Accept: 'application/json' } });
        if (!res.ok) continue;
        var data = await res.json();
        if (data && (Array.isArray(data) || Array.isArray(data.items))) {
          payload = data;
          break;
        }
      } catch (err) {
        /* 다음 경로로 넘어갑니다. */
      }
    }

    containers.forEach(function (target) {
      if (payload) {
        renderNews(target.el, payload, target.limit);
      } else if (!target.el.children.length) {
        renderNewsError(target.el);
      }
      /* 서버에서 미리 그려 둔 목록이 있으면 그대로 둡니다. */
    });
  }

  /* -------------------------------------------------------------- columns */
  function columnCardHtml(item) {
    var meta = [formatDate(item.date), item.category || ''].filter(Boolean).join(' · ');
    var url = item.url || BLOG_URL;
    var external = /^https?:\/\//i.test(url);
    var linkAttrs = external ? ' target="_blank" rel="noopener noreferrer"' : '';
    var thumbBg = item.thumbBg || '#F5F4F0';
    var thumb = item.image
      ? '<div class="aspect-square overflow-hidden" style="background:' + esc(thumbBg) + '">' +
          '<img src="' + esc(item.image) + '" alt="' + esc(item.title) + '" loading="lazy" decoding="async" ' +
               'class="w-full h-full object-contain">' +
        '</div>'
      : '';
    var summary = item.summary
      ? '<p class="text-slate-500 text-[13px] sm:text-sm leading-relaxed line-clamp-3 mb-6">' + esc(item.summary) + '</p>'
      : '';

    return '' +
      '<a href="' + esc(url) + '"' + linkAttrs + ' ' +
      'class="group bg-white rounded-3xl border border-slate-100 shadow-soft hover:shadow-soft-lg hover:-translate-y-1.5 transition-all duration-300 overflow-hidden flex flex-col">' +
        thumb +
        '<div class="p-6 sm:p-7 flex flex-col flex-1">' +
          '<div class="flex items-center justify-between text-[11px] text-slate-400 mb-4">' +
            '<span class="font-bold text-teal-700 tracking-tight">맹아름 원장 칼럼</span>' +
            '<span>' + esc(meta) + '</span>' +
          '</div>' +
          '<h3 class="font-bold text-toss-black text-base sm:text-lg leading-snug group-hover:text-teal-700 transition mb-3 line-clamp-2">' + esc(item.title) + '</h3>' +
          summary +
          '<div class="mt-auto pt-4 border-t border-slate-100 flex items-center justify-between text-xs font-bold text-teal-700">' +
            '<span>칼럼 읽기</span>' +
            '<svg class="w-4 h-4" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7"/><path d="M7 7h10v10"/></svg>' +
          '</div>' +
        '</div>' +
      '</a>';
  }

  function emptyColumnHtml(full) {
    var card = '<div class="' + (full ? 'max-w-3xl mx-auto ' : '') + 'bg-white rounded-3xl border border-slate-100 shadow-soft px-6 py-12 sm:px-10 sm:py-14 text-center">' +
        '<div class="w-14 h-14 mx-auto mb-6 rounded-2xl bg-teal-50 border border-teal-100 flex items-center justify-center">' +
          '<svg class="w-6 h-6 text-teal-700" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 20h9"/><path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4Z"/></svg>' +
        '</div>' +
        '<h3 class="text-xl sm:text-2xl font-black text-toss-black tracking-tight mb-3">원장 칼럼을 준비하고 있습니다</h3>' +
        '<p class="text-slate-600 text-sm sm:text-[15px] leading-relaxed">맹아름 대표원장이 직접 집필·검수한 칼럼이 순차적으로 올라갑니다.</p>' +
        '<a href="' + BLOG_URL + '" target="_blank" rel="noopener noreferrer" class="inline-flex items-center gap-2 mt-7 px-5 py-3 rounded-2xl bg-teal-700 text-white text-xs font-bold hover:bg-teal-800 transition shadow-soft-sm">' +
          '<span>네이버 블로그에서 먼저 보기</span>' +
          '<svg class="w-4 h-4" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><path d="M15 3h6v6"/><path d="M10 14 21 3"/></svg>' +
        '</a>' +
      '</div>';
    return '<div class="sm:col-span-2 lg:col-span-3">' + card + '</div>';
  }

  function renderColumns(container, items, full) {
    if (!items || !items.length) {
      container.innerHTML = emptyColumnHtml(full);
      return;
    }
    container.innerHTML = items.map(columnCardHtml).join('');
  }

  async function loadColumns() {
    var home = document.getElementById('homeColumnList');
    var page = document.getElementById('columnList');
    if (!home && !page) return;

    var items = [];
    try {
      var res = await fetch(COLUMN_DATA, { headers: { Accept: 'application/json' } });
      if (res.ok) {
        var data = await res.json();
        items = Array.isArray(data) ? data : (data && data.items) || [];
      }
    } catch (err) {
      items = [];
    }

    if (home) renderColumns(home, items.slice(0, 3), false);
    if (page) renderColumns(page, items, true);
  }

  /* ----------------------------------------------------------------- boot */
  function boot() {
    loadNews();
    loadColumns();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
