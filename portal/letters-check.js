// Letter desk: mistake check before a letter becomes a PDF (no database part).
// "Start from an earlier letter" copies the old text as it is, so another student's name or university can stay in it.
// LMC.check() only reads the text and returns a list of things to look at; LMC.review() shows that list. It never
// blocks: the writer can always press "Make PDF anyway". Used by letters-docs.js (openWriter) for letters written in
// the portal and by letters.js (startStamp) for uploaded PDFs, whose text is read in the browser with pdf.js
// (LMC.pdfText; the file is not sent anywhere). Labels lt_mc_* in letters-i18n.js, styles lt-mc- in letters.css.
// The check part is plain JS, tested in tests/unit/letters_check_test.js.
const LMC = (() => {
  const SHORT = 150, LONG = 650, PDF_MIN = 20;
  const PDFJS = 'https://cdn.jsdelivr.net/npm/pdfjs-dist@4.10.38/build/';   // same version as certs-import.js
  // same folding as the portal search: lower case, no accents or apostrophes, ı = i
  const fold = (v) => String(v || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[‘’'ʻʼ`]/g, '').replace(/ı/g, 'i');
  const WORD = /[\p{L}\p{M}][\p{L}\p{M}‘’'ʻʼ`-]*/gu;
  const words = (text) => {
    const out = []; let m; WORD.lastIndex = 0;
    while ((m = WORD.exec(text))) {
      let w = m[0].replace(/[‘’'ʻʼ`]s$/i, '').replace(/[‘’'ʻʼ`-]+$/, '');   // "Aziz's" → "Aziz"
      out.push({ w, f: fold(w), i: m.index, cap: w[0] !== w[0].toLowerCase() });
    }
    return out;
  };
  // "Familiya Ism Otasınıń atı": the surname and the given name are what a letter uses
  const nameParts = (full) => String(full || '').split(/\s+/).filter(Boolean).slice(0, 2).map(fold).filter(p => p.length >= 3);
  const allParts = (full) => String(full || '').split(/\s+/).filter(Boolean).map(fold).filter(Boolean);
  const given = (full) => { const p = String(full || '').split(/\s+/).filter(Boolean); return p[1] || p[0] || ''; };
  const sentenceStart = (text, i) => /(^|[.!?…:]\s+|\n\s*)$/.test(text.slice(Math.max(0, i - 12), i)) || i === 0;

  /* ----- universities ----- */
  const UNI_STOP = new Set(['university', 'universities', 'college', 'institute', 'of', 'the', 'and', 'at', 'for', 'in', 'a', 'an', 'to', 'from', 'by', 'with', 'as', 'on',
    'universiteti', 'universitet', 'instituti', 'institut', 'университет', 'институт', 'my', 'our', 'his', 'her', 'their', 'your', 'this', 'that', 'which', 'any', 'top', 'best']);
  const uniWords = (name) => fold(name).replace(/[^\p{L}\p{N}\s]/gu, ' ').split(/\s+/).filter(w => w && !UNI_STOP.has(w));
  const acronym = (name) => { const m = String(name).match(/\(([A-Z][A-Za-z&]{1,9})\)/); if (m) return m[1];
    const caps = String(name).replace(/\(.*?\)/g, '').split(/\s+/).filter(w => /^\p{Lu}/u.test(w)).map(w => w[0]).join(''); return caps.length >= 3 ? caps : ''; };
  const splitUnis = (v) => String(v || '').split(/[,;\n]/).map(s => s.trim()).filter(s => s.length >= 2);
  // the same university written two ways: every real word of one is in the other, or the short name matches
  function sameUni(a, b) {
    const A = uniWords(a), B = uniWords(b);
    if (A.length && B.length && (A.every(w => B.includes(w)) || B.every(w => A.includes(w)))) return true;
    const ca = acronym(a), cb = acronym(b), ta = String(a).trim(), tb = String(b).trim();
    return !!((ca && (ca === cb || ca === tb)) || (cb && cb === ta));
  }
  // "Harvard University", "University of Toronto", "Imperial College London", "Korea Advanced Institute of Science and Technology"
  const UNI_RX = /((?:\p{Lu}[\p{L}&'’.-]*\s+){0,4})(University|College|Institute|Polytechnic)((?:\s+of(?:\s+(?:the\s+|and\s+)?\p{Lu}[\p{L}-]*){1,5})?(?:\s+\p{Lu}[\p{L}-]*){0,2})/gu;
  const LEAD = new Set(['the', 'a', 'an', 'at', 'in', 'to', 'for', 'from', 'by', 'with', 'as', 'on', 'my', 'our', 'his', 'her', 'their', 'your', 'this', 'that', 'dear', 'while', 'when', 'after', 'before', 'since', 'if', 'and', 'but', 'i', 'he', 'she', 'we']);
  function findUnis(text) {
    const out = []; let m; UNI_RX.lastIndex = 0;
    while ((m = UNI_RX.exec(text))) {
      let start = m.index, lead;   // drop "The", "At"… in front of the name
      while ((lead = /^(\S+)\s+/.exec(text.slice(start, m.index + m[1].length))) && LEAD.has(fold(lead[1]))) start += lead[0].length;
      const phrase = text.slice(start, m.index + m[0].length).trim();
      if (uniWords(phrase).length) out.push({ w: phrase, i: start });
    }
    return out;
  }
  // folded text + where each folded letter sits in the original (folding drops accents and apostrophes)
  const foldMap = (text) => { let f = ''; const at = []; let i = 0;
    for (const ch of String(text)) { const c = fold(ch); for (let k = 0; k < c.length; k++) at.push(i); f += c; i += ch.length; }
    at.push(i); return { f, at }; };
  function findPhrase(text, name) {   // a known university name anywhere in the text (any language)
    const { f: ft, at } = foldMap(text), fn = fold(name).trim(), edge = (c) => !/[\p{L}\p{N}]/u.test(c || ' ');
    if (fn.length >= 4) for (let i = ft.indexOf(fn); i >= 0; i = ft.indexOf(fn, i + 1)) if (edge(ft[i - 1]) && edge(ft[i + fn.length])) return { i: at[i], len: at[i + fn.length] - at[i] };
    const ac = /^[A-Z][A-Z&]{2,9}$/.test(name.trim()) ? name.trim() : acronym(name);
    if (ac) { const m = new RegExp('(^|[^\\p{L}\\p{N}])' + ac.replace(/&/g, '\\&') + '(?![\\p{L}\\p{N}])', 'u').exec(text); if (m) return { i: m.index + m[1].length, len: ac.length }; }
    return null;
  }

  /* ----- the check -----
     o.fields: [{ key, text }] — the body must have key 'body'; o.student: this student's full name; o.signer: the writer's
     name; o.others: [{ name, cls, src: 'letter' | 'school' }]; o.teachers: [names]; o.unis: this student's universities;
     o.otherUnis: [{ name, who }] from the writer's other letters; o.school: the school's own name; o.lang: 'en' | 'uz' | 'ru'.
     o.pdf: the text was read from an uploaded PDF (letterhead and signature lines are in it): no length check, and
     long ____ lines and dotted lines are not "unfinished places".
     Red = almost surely a slip (a student or university from the writer's OTHER letters); amber = worth a look.
     Returns [{ id, level: 'red' | 'amber', field, i, len, w, ... }], red first. */
  function check(o) {
    const fields = (o.fields || []).filter(f => f && f.text), body = (fields.find(f => f.key === 'body') || { text: '' }).text;
    const issues = [], own = new Set([...allParts(o.student), ...allParts(o.signer)]);
    const teach = new Set((o.teachers || []).flatMap(allParts));

    // 1. another student's name
    const byPart = new Map();
    const others = (o.others || []).filter(p => p && p.name && fold(p.name) !== fold(o.student));
    [...others.filter(p => p.src === 'letter'), ...others.filter(p => p.src !== 'letter')].forEach(p => nameParts(p.name).forEach(part => {
      if (own.has(part) || (p.src !== 'letter' && teach.has(part))) return;
      if (!byPart.has(part)) byPart.set(part, p);
    }));
    const seen = new Set();
    fields.forEach(f => words(f.text).forEach(x => {
      const p = byPart.get(x.f);
      if (!p || !x.cap || seen.has(p.name)) return;
      if (p.src !== 'letter' && sentenceStart(f.text, x.i)) return;   // "Umid qilaman…" is not the pupil Umid
      seen.add(p.name);
      issues.push({ id: 'name', level: p.src === 'letter' ? 'red' : 'amber', field: f.key, i: x.i, len: x.w.length, w: x.w, who: p.name, cls: p.cls || '', src: p.src || 'school' });
    }));

    // 2. a university that is not on this student's list
    const mine = [...new Set((o.unis || []).map(u => String(u || '').trim()).filter(u => u.length >= 2))];
    const isMine = (n) => mine.some(u => sameUni(u, n)) || (o.school && sameUni(o.school, n));
    const flagged = [];
    const addUni = (f, hit, w, who) => { if (flagged.some(u => sameUni(u, w))) return; flagged.push(w);
      issues.push({ id: 'uni', level: who ? 'red' : 'amber', field: f.key, i: hit.i, len: hit.len, w, who: who || '', list: mine.slice(0, 6) }); };
    const foreign = (o.otherUnis || []).filter(u => u && u.name && !isMine(u.name));
    fields.forEach(f => foreign.forEach(u => { const hit = findPhrase(f.text, u.name); if (hit) addUni(f, hit, f.text.slice(hit.i, hit.i + hit.len), u.who || '?'); }));
    if (mine.length) fields.forEach(f => findUnis(f.text).forEach(u => { if (!isMine(u.w)) addUni(f, { i: u.i, len: u.w.length }, u.w, ''); }));

    // 3. unfinished places: [notes], blanks, XXX
    const PH = o.pdf ? /\[[^\]\n]{0,300}\]|(?<!_)_{2,6}(?!_)|\bX{3,}\b|\b(?:TODO|TBD|FIXME)\b|lorem ipsum/gi
      : /\[[^\]\n]{0,300}\]|_{2,}|\bX{3,}\b|\b(?:TODO|TBD|FIXME)\b|\.{4,}|…{2,}|\{[^}\n]{1,40}\}|<[^>\n]{1,40}>|lorem ipsum/gi;
    const ph = [...body.matchAll(PH)];
    if (ph.length) issues.push({ id: 'ph', level: 'amber', field: 'body', i: ph[0].index, len: ph[0][0].length, w: ph[0][0].length > 60 ? ph[0][0].slice(0, 57) + '…' : ph[0][0], n: ph.length });

    // 4. the student's own name is missing
    const bw = words(body), mineParts = nameParts(o.student);
    if (mineParts.length && bw.length && !bw.some(x => mineParts.includes(x.f))) issues.push({ id: 'noname', level: 'amber', field: 'body', i: 0, len: 0, w: given(o.student) });

    // 5. he and she in one English letter
    if ((o.lang || 'en') === 'en') {
      const HE = new Set(['he', 'him', 'his', 'himself']), SHE = new Set(['she', 'her', 'hers', 'herself']);
      const he = bw.filter(x => HE.has(x.f)), she = bw.filter(x => SHE.has(x.f));
      if (he.length && she.length) { const few = he.length <= she.length ? he : she;
        issues.push({ id: 'pron', level: 'amber', field: 'body', i: few[0].i, len: few[0].w.length, w: few[0].w, he: he.length, she: she.length }); }
    }

    // 6. length
    const n = (body.match(/\S+/g) || []).length;
    if (o.pdf) { /* the page also holds the letterhead, address and signature: the count would mislead */ }
    else if (n && n < SHORT) issues.push({ id: 'short', level: 'amber', field: 'body', i: 0, len: 0, n });
    else if (n > LONG) issues.push({ id: 'long', level: 'amber', field: 'body', i: 0, len: 0, n });

    return [...issues.filter(x => x.level === 'red'), ...issues.filter(x => x.level !== 'red')];
  }

  /* ----- the list on the screen ----- resolves { make: true } or { issue } (the place to show) or null (back) */
  function review(issues, o = {}) {
    return new Promise((resolve) => {
      const reds = issues.filter(x => x.level === 'red').length;
      const title = (x) => t('lt_mc_' + x.id, { w: x.w, n: x.n });
      const detail = (x) => ({
        name: () => t(x.src === 'letter' ? 'lt_mc_name_letter' : 'lt_mc_name_school', { p: [x.who, x.cls].filter(Boolean).join(', ') }),
        uni: () => [x.who ? t('lt_mc_uni_from', { p: x.who }) : '', x.list.length ? t('lt_mc_uni_list', { l: x.list.join(', ') }) : t('lt_mc_uni_none')].filter(Boolean).join(' '),
        ph: () => (x.n > 1 ? t('lt_mc_more', { n: x.n - 1 }) + ' ' : '') + t('lt_mc_ph_d'),
        noname: () => t('lt_mc_noname_d'),
        pron: () => t('lt_mc_pron_d', { a: x.he, b: x.she }),
        short: () => t('lt_mc_short_d'),
        long: () => t('lt_mc_long_d')
      })[x.id]();
      const d = document.createElement('dialog');
      d.className = 'lt-dlg lt-mc';
      d.innerHTML = `<form novalidate>
        <div class="lt-dlg-h"><h2>${icon('search', 18)} ${esc(t(o.pdf ? 'lt_mc_h_pdf' : 'lt_mc_h'))}</h2><button type="button" class="iconbtn" data-back aria-label="${esc(t('cancel'))}">${icon('x', 18)}</button></div>
        <p class="muted small">${esc(t(o.pdf ? 'lt_mc_sub_pdf' : 'lt_mc_sub', { s: o.student || '' }))}</p>
        <ul class="lt-mc-list">${issues.map((x, k) => `<li class="lt-mc-row lt-mc-${x.level}" data-id="${x.id}">
          <span class="lt-mc-ic">${icon(x.level === 'red' ? 'alert' : 'eye', 16)}</span>
          <span class="lt-mc-t"><b>${esc(title(x))}</b><small>${esc(detail(x))}</small></span>
          ${o.pdf ? (x.page && x.len ? `<span class="lt-mc-pg">${esc(t('lt_mc_page', { n: x.page }))}</span>` : '')
            : x.len || x.field !== 'body' ? `<button type="button" class="btn ghost sm" data-show="${k}">${esc(t('lt_mc_show'))}</button>` : ''}</li>`).join('')}</ul>
        <p class="muted small">${esc(t('lt_mc_note'))}</p>
        <div class="lt-dlg-f"><button type="button" class="btn ghost" data-make>${esc(t(o.pdf ? 'lt_mc_anyway_pdf' : 'lt_mc_anyway'))}</button>
          <button type="button" class="btn" data-back>${icon(o.pdf ? 'upload' : 'edit', 15)} ${esc(t(o.pdf ? 'lt_mc_back_pdf' : 'lt_mc_back'))}</button></div></form>`;
      let done = false;
      const end = (v) => { if (done) return; done = true; d.close(); d.remove(); resolve(v); };
      d.addEventListener('click', (e) => {
        const b = e.target.closest('button'); if (!b) return;
        if (b.dataset.show) end({ issue: issues[+b.dataset.show] });
        else if ('make' in b.dataset) end({ make: true, reds });
        else end(null);
      });
      d.addEventListener('cancel', (e) => { e.preventDefault(); end(null); });
      document.body.appendChild(d);
      d.showModal();
      d.querySelector('.lt-dlg-f [data-back]').focus();   // making the PDF anyway needs a deliberate click
    });
  }

  // put the cursor on the place in the letter
  function show(el, x) {
    if (!el) return;
    el.focus();
    if (!x.len) return;
    try {
      el.setSelectionRange(x.i, x.i + x.len);
      if (el.tagName === 'TEXTAREA') {   // scroll the textarea so the selected words are in view
        const lines = el.value.slice(0, x.i).split('\n').length, lh = parseFloat(getComputedStyle(el).lineHeight) || 20;
        const share = x.i / Math.max(1, el.value.length);
        el.scrollTop = Math.max(0, Math.max(share * el.scrollHeight, (lines - 1) * lh) - el.clientHeight / 2);
      }
      el.scrollIntoView({ block: 'center' });
    } catch (e) { /* old browsers: the field is focused, that is enough */ }
  }

  /* ----- uploaded PDFs: the text, read in the browser -----
     Returns { text, pages: [start of each page in text], words } or null when the PDF has no text (a scan). */
  let _pdfjs = null;
  async function pdfText(buf) {
    if (!_pdfjs) { _pdfjs = await import(PDFJS + 'pdf.min.mjs'); _pdfjs.GlobalWorkerOptions.workerSrc = PDFJS + 'pdf.worker.min.mjs'; }
    const doc = await _pdfjs.getDocument({ data: new Uint8Array(buf.slice(0)) }).promise;   // pdf.js keeps the bytes: give it a copy
    let text = ''; const pages = [];
    for (let p = 1; p <= Math.min(doc.numPages, 12); p++) {
      const tc = await (await doc.getPage(p)).getTextContent();
      pages.push(text.length);
      text += tc.items.map(it => it.str + (it.hasEOL ? ' ' : '')).join('').replace(/[ \t]+/g, ' ') + '\n\n';
    }
    try { doc.destroy(); } catch (e) { /* nothing to free */ }
    const n = (text.match(/\p{L}{2,}/gu) || []).length;
    return n >= PDF_MIN ? { text, pages, words: n } : null;
  }
  const pageOf = (pages, i) => { let n = 1; pages.forEach((st, k) => { if (i >= st) n = k + 1; }); return n; };

  return { check, review, show, pdfText, pageOf, sameUni, findUnis, splitUnis, fold, SHORT, LONG };
})();
if (typeof module !== 'undefined') module.exports = LMC;
