/* ===== School blog: shared by the portal (blog.html) and the website (blog/) =====
   md(text): a small, safe Markdown → HTML. Everything is escaped first, so a post can never carry its own HTML or
   scripts. Supported: ## / ### headings, **bold**, *italic*, `code`, [link](https://…), bare https links,
   - lists, 1. lists, > quotes, --- lines, ![caption](https://image) on its own line (only the school's own file
   storage, so readers' browsers never call other sites), and a YouTube link on its own line (privacy-friendly player).
   CATS: the categories with an emoji and 4 languages. Tested by portal/tests/unit/blog_test.js. */
var BLOG = (function () {
  var IMG_OK = /^https:\/\/(files\.kegeyliqm\.uz|pub-[a-z0-9]+\.r2\.dev|kegeyliqm\.uz)\/[^\s"'<>()]+$/i;
  var CATS = {
    school: ['🏫', 'Mektep turmısı', 'School life', 'Maktab hayoti', 'Жизнь школы'],
    study: ['📚', 'Oqıw hám keńesler', 'Study tips', 'O‘qish va maslahatlar', 'Учёба и советы'],
    science: ['🔬', 'Ilim', 'Science', 'Fan', 'Наука'],
    olympiad: ['🏆', 'Olimpiadalar', 'Olympiads', 'Olimpiadalar', 'Олимпиады'],
    abroad: ['🌍', 'Shet elde oqıw', 'Study abroad', 'Chet elda o‘qish', 'Учёба за рубежом'],
    life: ['✨', 'Turmıs', 'Life', 'Hayot', 'Жизнь'],
    opinion: ['💬', 'Pikir', 'Opinion', 'Fikr', 'Мнение'],
    creative: ['🎨', 'Dóretiwshilik', 'Creative', 'Ijod', 'Творчество'],
    sport: ['⚽', 'Sport', 'Sport', 'Sport', 'Спорт'],
    news: ['📰', 'Jańalıqlar', 'News', 'Yangiliklar', 'Новости']
  };
  var LI = { kaa: 1, en: 2, uz: 3, ru: 4 };
  function catName(k, lang) { var c = CATS[k] || CATS.life; return c[LI[lang] || 1]; }
  function catIcon(k) { return (CATS[k] || CATS.life)[0]; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function link(u, t) {
    var own = /^https:\/\/([a-z0-9-]+\.)*kegeyliqm\.uz(\/|$)/i.test(u);
    return '<a href="' + u + '"' + (own ? '' : ' target="_blank" rel="noopener nofollow ugc"') + '>' + t + '</a>';
  }
  // inline marks on already-escaped text
  function inline(h) {
    var codes = [];
    h = h.replace(/`([^`\n]+)`/g, function (_, c) { codes.push(c); return '\u0000' + (codes.length - 1) + '\u0000'; });
    h = h.replace(/\[([^\]\n]+)\]\((https?:\/\/[^\s)<"]+)\)/g, function (_, t, u) { return '\u0001' + link(u, t) + '\u0002'; });
    h = h.replace(/(^|[\s(])(https:\/\/[^\s<)"\u0001\u0002]+)/g, function (_, a, u) {
      var tail = (u.match(/[.,!?:;]+$/) || [''])[0]; u = u.slice(0, u.length - tail.length);
      return a + link(u, u.replace(/^https:\/\/(www\.)?/, '').replace(/\/$/, '')) + tail;
    });
    h = h.replace(/\*\*([^*\n]+)\*\*/g, '<strong>$1</strong>').replace(/(^|[^*\w])\*([^*\n]+)\*(?!\w)/g, '$1<em>$2</em>')
      .replace(/(^|\s)_([^_\n]+)_(?=\s|$|[.,!?])/g, '$1<em>$2</em>');
    h = h.replace(/[\u0001\u0002]/g, '');
    return h.replace(/\u0000(\d+)\u0000/g, function (_, i) { return '<code>' + codes[+i] + '</code>'; });
  }
  function youtube(u) {
    var m = u.match(/^https:\/\/(?:www\.|m\.)?(?:youtube\.com\/(?:watch\?v=|shorts\/|embed\/)|youtu\.be\/)([A-Za-z0-9_-]{11})(?:[?&#][^\s]*)?$/);
    return m ? m[1] : null;
  }
  function md(src) {
    var lines = String(src || '').replace(/\r\n?/g, '\n').split('\n'), out = [], para = [], list = null;
    function flushP() { if (para.length) { out.push('<p>' + para.map(function (l) { return inline(esc(l)); }).join('<br>') + '</p>'); para = []; } }
    function flushL() { if (list) { out.push('<' + list.t + '>' + list.items.map(function (x) { return '<li>' + inline(esc(x)) + '</li>'; }).join('') + '</' + list.t + '>'); list = null; } }
    for (var i = 0; i < lines.length; i++) {
      var l = lines[i], t = l.trim(), m;
      if (!t) { flushP(); flushL(); continue; }
      if ((m = t.match(/^(#{2,3})\s+(.+)$/))) { flushP(); flushL(); var lv = m[1].length; out.push('<h' + lv + '>' + inline(esc(m[2])) + '</h' + lv + '>'); continue; }
      if (/^(-{3,}|\*{3,})$/.test(t)) { flushP(); flushL(); out.push('<hr>'); continue; }
      if ((m = t.match(/^!\[([^\]]*)\]\((https:\/\/[^\s)]+)\)$/))) {
        flushP(); flushL();
        if (IMG_OK.test(m[2])) out.push('<figure><img src="' + esc(m[2]) + '" alt="' + esc(m[1]) + '" loading="lazy" decoding="async">' + (m[1] ? '<figcaption>' + esc(m[1]) + '</figcaption>' : '') + '</figure>');
        continue;
      }
      var yt = /^https:\/\/\S+$/.test(t) && youtube(t);
      if (yt) { flushP(); flushL(); out.push('<div class="bl-video"><iframe src="https://www.youtube-nocookie.com/embed/' + yt + '" title="YouTube" loading="lazy" allow="encrypted-media; picture-in-picture" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>'); continue; }
      if ((m = t.match(/^>\s?(.*)$/))) {
        flushP(); flushL();
        var q = [m[1]]; while (i + 1 < lines.length && /^\s*>/.test(lines[i + 1])) { i++; q.push(lines[i].trim().replace(/^>\s?/, '')); }
        out.push('<blockquote>' + q.map(function (x) { return inline(esc(x)); }).join('<br>') + '</blockquote>'); continue;
      }
      if ((m = t.match(/^[-*•]\s+(.+)$/)) || (m = t.match(/^\d{1,3}[.)]\s+(.+)$/))) {
        flushP(); var tp = /^\d/.test(t) ? 'ol' : 'ul';
        if (list && list.t !== tp) flushL();
        if (!list) list = { t: tp, items: [] };
        list.items.push(m[1]); continue;
      }
      flushL(); para.push(t);
    }
    flushP(); flushL();
    return out.join('\n');
  }
  // plain text (for summaries, search, word counts)
  function plain(src) {
    return String(src || '').replace(/!\[[^\]]*\]\([^)]*\)/g, ' ').replace(/\[([^\]]+)\]\([^)]*\)/g, '$1').replace(/^#{1,6}\s+|^>\s?|^[-*•]\s+|^\d+[.)]\s+/gm, '')
      .replace(/[*_`]/g, '').replace(/https?:\/\/\S+/g, ' ').replace(/\s+/g, ' ').trim();
  }
  function words(src) { var p = plain(src); return p ? p.split(' ').length : 0; }
  function readMin(src) { return Math.max(1, Math.round(words(src) / 180)); }
  function firstImage(src) { var m = String(src || '').match(/^!\[[^\]]*\]\((https:\/\/[^\s)]+)\)\s*$/m); return m && IMG_OK.test(m[1]) ? m[1] : null; }
  return { md: md, plain: plain, words: words, readMin: readMin, firstImage: firstImage, CATS: CATS, catName: catName, catIcon: catIcon, esc: esc, IMG_OK: IMG_OK, youtube: youtube };
})();
if (typeof module !== 'undefined') module.exports = BLOG;
