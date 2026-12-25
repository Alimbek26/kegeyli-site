/* ===== Articles (articles.html, sql/66) =====
   Teachers, the admin and members the admin allows (article_writers) write. A writer's article goes to the website
   (kegeyliqm.uz/articles/) only after the admin publishes it; the admin's own articles are published at once.
   Tabs: #mine · #write · #edit/<id> · #a<id> (read) · #review (admin) · #all · #writers (admin).
   Text is Markdown, shown with BLOG.md() (blog-core.js), the same code the website uses; topics in articles-core.js.
   Editor styles are shared with the blog (blog.css, bl-*); own bits use the prefix ax-. */
let ME = null, ADMIN = false, CAN = false;
let MINE = [], QUEUE = [], PUB = [], WRITERS = [], NAMES = {}, ERR = null, DIRTY = false;
const $ = (id) => document.getElementById(id);
const SITE = 'https://kegeyliqm.uz/';
const LPATH = { kaa: '', en: 'en/', uz: 'uz/', ru: 'ru/' };
const artUrl = (p) => SITE + (LPATH[LANG] || '') + 'articles/?p=' + encodeURIComponent(p.slug);
const STATUS_IC = { draft: 'edit', submitted: 'clock', published: 'check', rejected: 'reply', hidden: 'eye' };
const MB = 1024 * 1024;

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (!isMember(ME.profile)) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('ax_title', ME.profile);
  ADMIN = ME.profile.role === 'admin';
  window.addEventListener('hashchange', (e) => { if (DIRTY && !confirm(t('bl_leave'))) { history.replaceState(null, '', e.oldURL); return; } DIRTY = false; route(); });
  window.addEventListener('beforeunload', (e) => { if (DIRTY) { e.preventDefault(); e.returnValue = ''; } });
  await load();
  route();
})();

async function load() {
  const me = ME.user.id;
  const cols = 'id, slug, title, summary, cover_url, category, audience, tags, lang, status, published_at, author_id, author_name, author_title, featured, views, useful_yes, useful_no, updated_at';
  const jobs = [
    sb.from('articles').select('*').eq('author_id', me).order('updated_at', { ascending: false }),
    fetchAll(() => sb.from('articles').select(cols).eq('status', 'published').order('published_at', { ascending: false })),
    sb.rpc('art_can_write')
  ];
  if (ADMIN) {
    jobs.push(sb.from('articles').select('*').eq('status', 'submitted').order('submitted_at', { ascending: true }));
    jobs.push(sb.from('article_writers').select('profile_id, created_at'));
  }
  const [m, p, c, q, w] = await Promise.all(jobs);
  ERR = m.error || p.error || null;
  MINE = m.data || []; PUB = p.data || [];
  CAN = !!(c && !c.error && c.data === true);
  QUEUE = q && q.data ? q.data : [];
  WRITERS = w && w.data ? w.data : [];
  const need = [...new Set(QUEUE.map(x => x.author_id).concat(WRITERS.map(x => x.profile_id)))].filter(id => !NAMES[id]);
  if (need.length && isStaff(ME.profile)) {
    const { data } = await sb.rpc('task_names', { ids: need });
    (data || []).forEach(x => { NAMES[x.id] = x.full_name; });
  }
  NAMES[me] = ME.profile.full_name;
}

/* ---------- routing and tabs ---------- */
function route() {
  const h = decodeURIComponent(location.hash.slice(1));
  const tabs = [['mine', 'ax_tab_mine', 0]].concat(ADMIN ? [['review', 'ax_tab_review', QUEUE.length]] : []).concat([['all', 'ax_tab_all', 0]]).concat(ADMIN ? [['writers', 'ax_tab_writers', 0]] : []);
  let tab = tabs.some(x => x[0] === h) ? h : (h === 'write' || h.startsWith('edit/')) ? 'write' : /^a\d+$/.test(h) ? 'art' : (CAN ? 'mine' : 'all');
  $('tabs').innerHTML = tabs.filter(x => CAN || x[0] !== 'mine').map(([k, label, n]) => `<a href="#${k}" class="${k === tab ? 'on' : ''}">${esc(t(label))}${n ? ` <b class="tk-count">${n}</b>` : ''}</a>`).join('');
  $('acts').innerHTML = tab === 'write' || !CAN ? '' : `<a class="btn" href="#write">${icon('edit', 16)} ${esc(t('ax_write'))}</a>`;
  if (ERR) { $('view').innerHTML = `<div class="card">${emptyState('shield', tableMissing(ERR) ? t('ax_not_ready') : niceError(ERR))}</div>`; return hydrateIcons(); }
  if (tab === 'write' && !CAN) tab = 'all';
  if (tab === 'write') editor(h.startsWith('edit/') ? MINE.find(x => String(x.id) === h.slice(5)) || null : null);
  else if (tab === 'review') viewReview();
  else if (tab === 'writers') viewWriters();
  else if (tab === 'all') viewAll();
  else if (tab === 'art') viewArt(+h.slice(1));
  else viewMine();
  hydrateIcons();
  window.scrollTo(0, 0);
}

/* ---------- small pieces ---------- */
const badge = (s) => `<span class="bl-st bl-st-${s}">${icon(STATUS_IC[s] || 'edit', 12)} ${esc(t('ax_st_' + s))}</span>`;
const catChip = (c) => `<span class="ax-chip" style="--c:${ART.catColor(c)}"><span aria-hidden="true">${ART.catIcon(c)}</span> ${esc(ART.catName(c, LANG))}</span>`;
const audChip = (a) => a && a !== 'all' ? `<span class="ax-aud">${esc(ART.audName(a, LANG))}</span>` : '';
const thumb = (p) => p.cover_url ? `<img src="${esc(p.cover_url)}" alt="" loading="lazy">` : `<span class="bl-thumb-ic ax-ph" style="--c:${ART.catColor(p.category)}" aria-hidden="true">${ART.catIcon(p.category)}</span>`;
const pct = (p) => { const n = (p.useful_yes || 0) + (p.useful_no || 0); return n ? Math.round(100 * (p.useful_yes || 0) / n) + '%' : '—'; };
const nums = (p) => `<span class="bl-nums"><span title="${esc(t('ax_k_views'))}">${icon('eye', 13)} ${p.views || 0}</span><span title="${esc(t('ax_k_useful'))}">👍 ${pct(p)}</span></span>`;
const authorLine = (p) => esc(p.author_name || NAMES[p.author_id] || '—') + (p.author_title ? ` · ${esc(p.author_title)}` : '');

/* ---------- My articles ---------- */
function viewMine() {
  const pubN = MINE.filter(p => p.status === 'published').length, views = MINE.reduce((a, p) => a + (p.views || 0), 0);
  const y = MINE.reduce((a, p) => a + (p.useful_yes || 0), 0), n = MINE.reduce((a, p) => a + (p.useful_no || 0), 0);
  const stats = MINE.length ? `<div class="bl-kpis">${[['check', pubN, 'ax_k_published'], ['clock', MINE.filter(p => p.status === 'submitted').length, 'ax_k_waiting'], ['eye', views, 'ax_k_views'], ['heart', y + n ? Math.round(100 * y / (y + n)) + '%' : '—', 'ax_k_useful']]
    .map(([ic, v, l]) => `<div class="bl-kpi"><span class="ic">${icon(ic, 18)}</span><b>${v}</b><small>${esc(t(l))}</small></div>`).join('')}</div>` : '';
  $('view').innerHTML = stats + (MINE.length ? `<div class="bl-grid">${MINE.map(p => `
    <article class="card bl-card">
      <a class="bl-thumb" href="#a${p.id}">${thumb(p)}</a>
      <div class="bl-card-b">
        <div class="bl-card-top">${badge(p.status)}${p.featured ? `<span class="bl-feat">★ ${esc(t('ax_featured'))}</span>` : ''}${catChip(p.category)}</div>
        <h2><a href="#a${p.id}">${esc(p.title)}</a></h2>
        ${p.status === 'rejected' && p.review_note ? `<p class="bl-note">${icon('reply', 14)} <b>${esc(t('ax_returned_note'))}:</b> ${esc(p.review_note)}</p>` : `<p class="muted bl-sum">${esc(p.summary || BLOG.plain(p.body).slice(0, 140))}</p>`}
        <div class="bl-card-f"><small class="muted">${esc(fmtDate(p.published_at || p.updated_at))}</small>${p.status === 'published' ? nums(p) : ''}</div>
        <div class="bl-card-acts">
          <a class="btn ghost sm" href="#edit/${p.id}">${icon('edit', 14)} ${esc(t('ax_edit'))}</a>
          ${p.status === 'published' ? `<a class="btn ghost sm" href="${esc(artUrl(p))}" target="_blank" rel="noopener">${icon('globe', 14)} ${esc(t('ax_on_site'))}</a>` : ''}
          ${p.status !== 'published' || ADMIN ? `<button class="iconbtn" type="button" data-del="${p.id}" title="${esc(t('ax_delete'))}" aria-label="${esc(t('ax_delete'))}">${icon('trash', 15)}</button>` : ''}
        </div>
      </div>
    </article>`).join('')}</div>` : `<div class="card bl-empty">${emptyState('edit', t('ax_none_mine'))}<p class="center"><a class="btn" href="#write">${icon('edit', 16)} ${esc(t('ax_write'))}</a></p></div>`);
  $('view').querySelectorAll('[data-del]').forEach(b => b.onclick = () => delArt(MINE.find(p => p.id === +b.dataset.del)));
}
async function delArt(p) {
  if (!p || !confirm(t('ax_delete_q', { x: p.title }))) return;
  const { error } = await sb.from('articles').delete().eq('id', p.id);
  if (error) return toast(niceError(error), 'err');
  try { localStorage.removeItem('ax-draft-' + p.id); } catch (_) {}
  toast(t('ax_deleted')); await load(); location.hash = 'mine'; route();
}

/* ---------- Editor ---------- */
function editor(p) {
  const key = 'ax-draft-' + (p ? p.id : 'new');
  const lastTitle = (MINE.find(x => x.author_title) || {}).author_title || '';
  const v = { title: p ? p.title : '', summary: p ? p.summary || '' : '', body: p ? p.body : '', category: p ? p.category : 'study', audience: p ? p.audience : 'all',
    tags: p ? (p.tags || []).join(', ') : '', lang: p ? p.lang : LANG, cover: p ? p.cover_url || '' : '', sources: p ? p.sources || '' : '', atitle: p ? p.author_title || '' : lastTitle };
  let saved = null;
  try { saved = JSON.parse(localStorage.getItem(key) || 'null'); } catch (_) { saved = null; }
  const newer = saved && (!p || new Date(saved.at) > new Date(p.updated_at)) && (saved.title || saved.body);
  $('view').innerHTML = `
  ${newer ? `<div class="bl-restore" id="axRestore">${icon('clock', 16)} <span>${esc(t('bl_restore', { t: fmtDateTime(saved.at) }))}</span>
     <button class="btn sm" type="button" id="axRestoreY">${esc(t('bl_restore_yes'))}</button><button class="btn ghost sm" type="button" id="axRestoreN">${esc(t('bl_restore_no'))}</button></div>` : ''}
  ${p && ['published', 'hidden'].includes(p.status) && !ADMIN ? `<p class="bl-warn">${icon('alert', 16)} ${esc(t('ax_edit_pub'))}</p>` : ''}
  ${p && p.status === 'rejected' && p.review_note ? `<p class="bl-note">${icon('reply', 14)} <b>${esc(t('ax_returned_note'))}:</b> ${esc(p.review_note)}</p>` : ''}
  <div class="bl-ed">
    <div class="card bl-ed-main">
      <label class="bl-title-l" for="axTitle">${esc(t('ax_title_lbl'))}</label>
      <input class="bl-title-in" id="axTitle" maxlength="160" placeholder="${esc(t('ax_title_ph'))}" aria-label="${esc(t('ax_title_lbl'))}">
      <textarea class="bl-sum-in" id="axSum" maxlength="400" rows="2" placeholder="${esc(t('ax_summary_ph'))}" aria-label="${esc(t('ax_summary_ph'))}"></textarea>
      <div class="bl-modes" role="tablist"><button type="button" class="on" data-mode="write" role="tab">${icon('edit', 14)} ${esc(t('bl_editor'))}</button><button type="button" data-mode="preview" role="tab">${icon('eye', 14)} ${esc(t('bl_preview'))}</button>
        <span class="bl-count muted small" id="axCount"></span></div>
      <div class="bl-write" id="axWrite">
        <div class="bl-tools" role="toolbar">${[['h2', 'H2'], ['h3', 'H3'], ['b', '<b>B</b>'], ['i', '<i>I</i>'], ['ul', '•'], ['ol', '1.'], ['q', '❝'], ['link', icon('globe', 15)], ['img', icon('image', 15)], ['yt', '▶'], ['hr', '—']]
          .map(([k, lbl]) => `<button type="button" data-tool="${k}" title="${esc(t('bl_t_' + k))}" aria-label="${esc(t('bl_t_' + k))}">${lbl}</button>`).join('')}</div>
        <textarea class="bl-body-in" id="axBody" rows="22" placeholder="${esc(t('ax_body_ph'))}" aria-label="${esc(t('bl_editor'))}"></textarea>
      </div>
      <article class="bl-art bl-prev" id="axPrev" hidden></article>
      <label for="axSrc">${esc(t('ax_sources'))}</label>
      <textarea id="axSrc" rows="3" maxlength="4000" placeholder="${esc(t('ax_sources_ph'))}"></textarea>
      <p class="muted small bl-auto" id="axAuto" aria-live="polite"></p>
    </div>
    <aside class="bl-ed-side">
      <div class="card">
        <label>${esc(t('ax_category'))}</label>
        <div class="ax-cats" id="axCats">${Object.keys(ART.CATS).map(c => `<label class="ax-catpick" style="--c:${ART.catColor(c)}"><input type="radio" name="axcat" value="${c}"><span><span aria-hidden="true">${ART.catIcon(c)}</span> ${esc(ART.catName(c, LANG))}</span></label>`).join('')}</div>
        <label for="axAud">${esc(t('ax_audience'))}</label><select id="axAud">${Object.keys(ART.AUD).map(a => `<option value="${a}">${esc(ART.audName(a, LANG))}</option>`).join('')}</select>
        <label for="axAt">${esc(t('ax_atitle'))}</label><input id="axAt" maxlength="80" placeholder="${esc(t('ax_atitle_ph'))}">
        <label for="axTags">${esc(t('bl_tags'))}</label><input id="axTags" maxlength="250" placeholder="${esc(t('bl_tags_ph'))}">
        <label for="axLang">${esc(t('bl_lang'))}</label><select id="axLang">${['kaa', 'en', 'uz', 'ru'].map(l => `<option value="${l}">${esc(LANG_NAMES[l])}</option>`).join('')}</select>
        <label>${esc(t('bl_cover'))}</label>
        <div class="bl-cover" id="axCover"></div>
        <small class="muted">${esc(t('bl_pic_only'))}</small>
      </div>
      <div class="card bl-rules"><b>💡 ${esc(t('ax_tips_h'))}</b><ul>${t('ax_tips').split(' · ').map(x => `<li>${esc(x)}</li>`).join('')}</ul></div>
      <div class="bl-ed-acts">
        <p class="err-text" id="axErr" hidden></p>
        <button class="btn ghost" type="button" id="axDraft">${icon('file', 16)} ${esc(t('ax_save_draft'))}</button>
        <button class="btn" type="button" id="axSend">${icon('send', 16)} ${esc(t(ADMIN ? 'ax_publish_now' : 'ax_send'))}</button>
      </div>
    </aside>
  </div>`;
  const fill = (x) => {
    $('axTitle').value = x.title; $('axSum').value = x.summary; $('axBody').value = x.body; $('axTags').value = x.tags; $('axLang').value = x.lang;
    $('axAud').value = x.audience || 'all'; $('axSrc').value = x.sources || ''; $('axAt').value = x.atitle || '';
    const r = document.querySelector(`#axCats input[value="${x.category}"]`) || document.querySelector('#axCats input'); r.checked = true;
    v.cover = x.cover; drawCover(); counts();
  };
  const read = () => ({ title: $('axTitle').value, summary: $('axSum').value, body: $('axBody').value, category: (document.querySelector('#axCats input:checked') || {}).value || 'study',
    audience: $('axAud').value, tags: $('axTags').value, lang: $('axLang').value, cover: v.cover, sources: $('axSrc').value, atitle: $('axAt').value });
  const counts = () => { $('axCount').textContent = t('ax_words', { n: BLOG.words($('axBody').value), m: BLOG.readMin($('axBody').value) }); };
  function drawCover() {
    $('axCover').innerHTML = v.cover ? `<img src="${esc(v.cover)}" alt=""><button class="btn ghost sm" type="button" id="axCoverRm">${icon('x', 14)} ${esc(t('bl_cover_rm'))}</button>`
      : `<button class="bl-cover-add" type="button" id="axCoverAdd">${icon('image', 22)}<span>${esc(t('bl_cover_add'))}</span></button>`;
    hydrateIcons($('axCover'));
    if ($('axCoverRm')) $('axCoverRm').onclick = () => { v.cover = ''; changed(); drawCover(); };
    if ($('axCoverAdd')) $('axCoverAdd').onclick = () => pickPic(async (url) => { v.cover = url; changed(); drawCover(); });
  }
  let tm = null;
  const changed = () => {
    DIRTY = true; counts(); if ($('axErr')) $('axErr').hidden = true;
    clearTimeout(tm);
    tm = setTimeout(() => { try { localStorage.setItem(key, JSON.stringify({ ...read(), at: new Date().toISOString() })); $('axAuto').textContent = t('bl_autosaved', { t: new Date().toTimeString().slice(0, 5) }); } catch (_) {} }, 700);
    if (!$('axPrev').hidden) preview();
  };
  fill(v);
  ['axTitle', 'axSum', 'axBody', 'axTags', 'axLang', 'axAud', 'axSrc', 'axAt'].forEach(id => $(id).addEventListener('input', changed));
  $('axTitle').addEventListener('input', () => $('axTitle').classList.remove('bad'));
  $('axCats').addEventListener('change', changed);
  if (newer) {
    $('axRestoreY').onclick = () => { fill({ ...v, ...saved }); $('axRestore').remove(); DIRTY = true; };
    $('axRestoreN').onclick = () => { try { localStorage.removeItem(key); } catch (_) {} $('axRestore').remove(); };
  }
  const preview = () => { $('axPrev').innerHTML = articleHtml({ ...toRow(read()), author_id: ME.user.id, status: p ? p.status : 'draft', updated_at: new Date().toISOString() }, true); };
  document.querySelectorAll('.bl-modes [data-mode]').forEach(b => b.onclick = () => {
    const pv = b.dataset.mode === 'preview';
    document.querySelectorAll('.bl-modes [data-mode]').forEach(x => { x.classList.toggle('on', x === b); x.setAttribute('aria-selected', String(x === b)); });
    $('axWrite').hidden = pv; $('axPrev').hidden = !pv;
    if (pv) preview(); else $('axBody').focus();
  });
  // toolbar (same as the blog)
  const ta = $('axBody');
  const wrap = (a, b, ph) => { const s = ta.selectionStart, e = ta.selectionEnd, sel = ta.value.slice(s, e) || ph; ta.setRangeText(a + sel + b, s, e, 'end'); if (s === e) { ta.selectionStart = s + a.length; ta.selectionEnd = s + a.length + sel.length; } ta.focus(); changed(); };
  const lines = (pre) => { const s = ta.value.lastIndexOf('\n', ta.selectionStart - 1) + 1, e0 = ta.value.indexOf('\n', ta.selectionEnd), e = e0 < 0 ? ta.value.length : e0;
    const chunk = ta.value.slice(s, e).split('\n').map((l, i) => (typeof pre === 'function' ? pre(i) : pre) + l.replace(/^(#{2,3}\s|[-*]\s|\d+\.\s|>\s?)/, '')).join('\n');
    ta.setRangeText(chunk, s, e, 'end'); ta.focus(); changed(); };
  const block = (txt) => { const s = ta.selectionStart, before = ta.value.slice(0, s), pad = before && !before.endsWith('\n\n') ? (before.endsWith('\n') ? '\n' : '\n\n') : ''; ta.setRangeText(pad + txt + '\n\n', s, ta.selectionEnd, 'end'); ta.focus(); changed(); };
  $('axWrite').querySelector('.bl-tools').onclick = (e) => {
    const b = e.target.closest('[data-tool]'); if (!b) return;
    const k = b.dataset.tool;
    if (k === 'h2') lines('## '); else if (k === 'h3') lines('### ');
    else if (k === 'b') wrap('**', '**', t('bl_t_b')); else if (k === 'i') wrap('*', '*', t('bl_t_i'));
    else if (k === 'ul') lines('- '); else if (k === 'ol') lines((i) => (i + 1) + '. '); else if (k === 'q') lines('> ');
    else if (k === 'link') { const s = ta.selectionStart, e2 = ta.selectionEnd, sel = ta.value.slice(s, e2) || t('bl_link_text'); ta.setRangeText(`[${sel}](https://)`, s, e2, 'end'); ta.selectionStart = ta.selectionEnd = s + sel.length + 11; ta.focus(); changed(); }
    else if (k === 'img') pickPic((url, name) => block(`![${name}](${url})`));
    else if (k === 'yt') { toast(t('bl_yt_line')); block('https://www.youtube.com/watch?v='); ta.selectionStart = ta.selectionEnd = ta.selectionStart - 2; }
    else if (k === 'hr') block('---');
  };
  ta.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'b') { e.preventDefault(); wrap('**', '**', t('bl_t_b')); }
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'i') { e.preventDefault(); wrap('*', '*', t('bl_t_i')); }
  });
  document.onkeydown = (e) => { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 's' && $('axDraft')) { e.preventDefault(); save(false); } };
  ta.addEventListener('paste', (e) => { const f = [...(e.clipboardData?.files || [])].find(x => /^image\//.test(x.type)); if (f) { e.preventDefault(); uploadPic(f).then(r => r && block(`![${r.name}](${r.url})`)); } });
  ta.addEventListener('drop', (e) => { const f = [...(e.dataTransfer?.files || [])].find(x => /^image\//.test(x.type)); if (f) { e.preventDefault(); uploadPic(f).then(r => r && block(`![${r.name}](${r.url})`)); } });

  async function save(send) {
    if ($('axDraft').disabled) return;   // Ctrl+S pressed again while it is saving: a new article was saved twice
    const x = read();
    const err = (m) => { $('axErr').textContent = m; $('axErr').hidden = !m; };
    $('axTitle').classList.toggle('bad', x.title.trim().length < 3);
    if (x.title.trim().length < 3) { $('axTitle').focus(); $('axTitle').scrollIntoView({ block: 'center', behavior: 'smooth' }); return err(t('ax_need_title')); }
    if (send && x.summary.trim().length < 10) { $('axSum').focus(); return err(t('ax_need_sum')); }
    if (send && BLOG.words(x.body) < 150) return err(t('ax_need_body'));
    err('');
    const row = { ...toRow(x), status: send ? 'submitted' : (p && p.status === 'submitted' ? 'submitted' : 'draft') };
    $('axDraft').disabled = $('axSend').disabled = true;
    const isNew = key === 'ax-draft-new';
    try {
      const r = p ? await sb.from('articles').update(row).eq('id', p.id).select('*').single() : await sb.from('articles').insert(row).select('*').single();
      if (r.error) throw r.error;
      p = r.data;   // the article exists now: another try after an error below must not add a second one
      if (send && ADMIN) { const pr = await sb.rpc('art_review', { p_id: r.data.id, p_action: 'publish', p_note: null }); if (pr.error) throw pr.error; }
      clearTimeout(tm); try { localStorage.removeItem(key); } catch (_) {}
      DIRTY = false;
      toast(send ? t(ADMIN ? 'ax_published' : 'ax_sent') : t('ax_saved'));
      await load();
      if (!send && ta.isConnected && JSON.stringify(read()) !== JSON.stringify(x)) {   // typed while it was saving: kept on this device, the editor offers it at once
        clearTimeout(tm);
        try { localStorage.removeItem(key); localStorage.setItem('ax-draft-' + p.id, JSON.stringify({ ...read(), at: new Date(Math.max(Date.now(), Date.parse(p.updated_at) + 1)).toISOString() })); } catch (_) {}
        DIRTY = false;
      }
      if (send || isNew) location.hash = send ? 'mine' : 'edit/' + r.data.id; else route();
    } catch (ex) { err(niceError(ex)); }
    finally { if ($('axDraft')) $('axDraft').disabled = $('axSend').disabled = false; }
  }
  $('axDraft').onclick = () => save(false);
  $('axSend').onclick = () => save(true);
  if (!v.title) $('axTitle').focus();
}
function toRow(x) {
  return { title: x.title.trim(), summary: x.summary.trim() || null, body: x.body, category: x.category, audience: x.audience || 'all', lang: x.lang,
    cover_url: x.cover || null, sources: (x.sources || '').trim() || null, author_title: (x.atitle || '').trim() || null,
    tags: (x.tags || '').split(/[,،\n]/).map(s => s.trim()).filter(Boolean).slice(0, 8) };
}

/* ---------- pictures: made smaller, then stored publicly in Cloudflare (folder "blog", same as the blog) ---------- */
let PIC_CB = null;
function pickPic(cb) { PIC_CB = cb; $('picIn').value = ''; $('picIn').click(); }
$('picIn').addEventListener('change', async () => {
  const f = $('picIn').files[0]; if (!f || !PIC_CB) return;
  const r = await uploadPic(f); if (r) PIC_CB(r.url, r.name);
});
async function uploadPic(f) {
  if (!/^image\/(jpeg|png|webp|gif)$/.test(f.type)) { toast(t('bl_pic_only'), 'err'); return null; }
  toast(t('bl_uploading'));
  try {
    const small = f.type === 'image/gif' ? f : await compressImage(f, 1600, 0.82);
    if (small.size > 8 * MB) { toast(t('bl_pic_only'), 'err'); return null; }
    const name = (f.name || 'picture').replace(/\.[^.]+$/, '');
    const ext = small.type === 'image/jpeg' ? 'jpg' : (small.type.split('/')[1] || 'jpg');
    const up = await r2Upload(small, { visibility: 'public', purpose: 'blog', name: name.slice(0, 80) + '.' + ext });
    if (!up.public_url) throw new Error('no public link');
    return { url: up.public_url, name: name.slice(0, 80) };
  } catch (e) { toast(niceError(e), 'err'); return null; }
}

/* ---------- Read one article ---------- */
function articleHtml(p, bare) {
  const src = String(p.sources || '').split(/\n+/).map(x => x.trim()).filter(Boolean);
  return `<article class="${bare ? '' : 'card '}bl-art ax-art-p">${p.cover_url ? `<img class="bl-art-cover" src="${esc(p.cover_url)}" alt="">` : ''}
    <div class="bl-art-top">${bare ? '' : badge(p.status)}${p.featured ? `<span class="bl-feat">★ ${esc(t('ax_featured'))}</span>` : ''}${catChip(p.category)}${audChip(p.audience)}</div>
    <h1>${esc(p.title || t('ax_title_ph'))}</h1>${p.summary ? `<p class="bl-art-lead">${esc(p.summary)}</p>` : ''}
    <div class="bl-art-meta">${authorLine(p)} · ${esc(fmtDate(p.published_at || p.submitted_at || p.updated_at))} · ${esc(t('ax_words', { n: BLOG.words(p.body || ''), m: BLOG.readMin(p.body || '') }))}</div>
    <div class="bl-art-body">${BLOG.md(p.body || '')}</div>
    ${src.length ? `<div class="ax-src-p"><b>📎 ${esc(t('ax_sources'))}</b><ol>${src.map(x => `<li>${BLOG.md(x).replace(/^<p>|<\/p>$/g, '')}</li>`).join('')}</ol></div>` : ''}
    ${(p.tags || []).length ? `<div class="bl-tags">${p.tags.map(x => `<span>#${esc(x)}</span>`).join('')}</div>` : ''}</article>`;
}
async function viewArt(id) {
  let p = MINE.find(x => x.id === id) || QUEUE.find(x => x.id === id);
  if (!p) { const { data } = await sb.from('articles').select('*').eq('id', id).maybeSingle(); p = data; }
  if (!p) { $('view').innerHTML = `<div class="card">${emptyState('search', t('sp_not_found'))}</div>`; return hydrateIcons(); }
  const mine = p.author_id === ME.user.id, inQ = QUEUE.some(x => x.id === id);
  $('view').innerHTML = `<div class="bl-read"><p><a class="bl-back" href="#${inQ ? 'review' : mine ? 'mine' : 'all'}">← ${esc(t('ax_back'))}</a></p>
    ${p.status === 'rejected' && p.review_note ? `<p class="bl-note">${icon('reply', 14)} <b>${esc(t('ax_returned_note'))}:</b> ${esc(p.review_note)}</p>` : ''}
    ${articleHtml(p)}
    <div class="bl-read-acts">${mine ? `<a class="btn ghost" href="#edit/${p.id}">${icon('edit', 15)} ${esc(t('ax_edit'))}</a>` : ''}
      ${p.status === 'published' ? `<a class="btn ghost" href="${esc(artUrl(p))}" target="_blank" rel="noopener">${icon('globe', 15)} ${esc(t('ax_on_site'))}</a>` : ''}</div>
    ${inQ ? reviewBox(p) : ''}</div>`;
  hydrateIcons(); wireReview();
}

/* ---------- Review (admin) ---------- */
function reviewBox(p) {
  return `<div class="card bl-rev" data-rev="${p.id}">
    <textarea rows="2" maxlength="1000" placeholder="${esc(t('ax_note_ph'))}" aria-label="${esc(t('ax_note_ph'))}"></textarea>
    <div class="bl-rev-acts"><button class="btn" type="button" data-act="publish">${icon('check', 16)} ${esc(t('ax_approve'))}</button>
      <button class="btn ghost" type="button" data-act="return">${icon('reply', 16)} ${esc(t('ax_return'))}</button></div></div>`;
}
function viewReview() {
  $('view').innerHTML = QUEUE.length ? QUEUE.map(p => `<div class="bl-qitem">${articleHtml(p)}
      <p class="muted small bl-qwho">${icon('user', 13)} ${esc(NAMES[p.author_id] || '—')} · ${esc(t('ax_submitted_at'))} ${esc(fmtDateTime(p.submitted_at || p.updated_at))}</p>${reviewBox(p)}</div>`).join('')
    : `<div class="card">${emptyState('check', t('ax_none_review'))}</div>`;
  wireReview();
}
function wireReview() {
  document.querySelectorAll('[data-rev]').forEach(box => box.querySelectorAll('[data-act]').forEach(b => b.onclick = async () => {
    const note = box.querySelector('textarea').value.trim(), act = b.dataset.act;
    if (act === 'return' && note.length < 3) { toast(t('ax_note_need'), 'err'); return box.querySelector('textarea').focus(); }
    b.disabled = true;
    const { error } = await sb.rpc('art_review', { p_id: +box.dataset.rev, p_action: act, p_note: note || null });
    if (error) { b.disabled = false; return toast(niceError(error), 'err'); }
    toast(t('ax_done_' + act)); await load(); location.hash = 'review'; route();
  }));
}

/* ---------- Published ---------- */
function viewAll() {
  const views = PUB.reduce((a, p) => a + (p.views || 0), 0), authors = new Set(PUB.map(p => p.author_id)).size;
  const kpis = `<div class="bl-kpis">${[['check', PUB.length, 'ax_k_published'], ['users', authors, 'ax_tab_writers'], ['eye', views, 'ax_k_views']]
    .map(([ic, v, l]) => `<div class="bl-kpi"><span class="ic">${icon(ic, 18)}</span><b>${v}</b><small>${esc(t(l))}</small></div>`).join('')}</div>`;
  $('view').innerHTML = (CAN ? '' : `<p class="bl-warn">${icon('alert', 16)} ${esc(t('ax_no_write'))}</p>`) + kpis + (PUB.length ? `<div class="bl-list">${PUB.map(p => `<div class="card bl-row">
        <a class="bl-thumb sm" href="#a${p.id}">${thumb(p)}</a>
        <div class="bl-row-b"><div class="bl-card-top">${p.featured ? `<span class="bl-feat">★ ${esc(t('ax_featured'))}</span>` : ''}${catChip(p.category)}${audChip(p.audience)}</div>
          <a class="bl-row-t" href="#a${p.id}">${esc(p.title)}</a>
          <small class="muted">${authorLine(p)} · ${esc(fmtDate(p.published_at))}</small> ${nums(p)}</div>
        <div class="bl-row-acts"><a class="btn ghost sm" href="${esc(artUrl(p))}" target="_blank" rel="noopener">${icon('globe', 14)}<span> ${esc(t('ax_on_site'))}</span></a>
          ${ADMIN ? `<button class="btn ghost sm" type="button" data-fa="${p.featured ? 'unfeature' : 'feature'}" data-id="${p.id}">★<span> ${esc(t(p.featured ? 'ax_unfeature' : 'ax_feature'))}</span></button>
          <button class="btn ghost sm" type="button" data-fa="hide" data-id="${p.id}">${icon('eye', 14)}<span> ${esc(t('ax_hide'))}</span></button>` : ''}</div></div>`).join('')}</div>`
    : `<div class="card">${emptyState('book', t('ax_none_all'))}</div>`);
  $('view').querySelectorAll('[data-fa]').forEach(b => b.onclick = async () => {
    if (b.dataset.fa === 'hide' && !confirm(t('ax_hide') + '?')) return;
    b.disabled = true;
    const { error } = await sb.rpc('art_review', { p_id: +b.dataset.id, p_action: b.dataset.fa, p_note: null });
    if (error) { b.disabled = false; return toast(niceError(error), 'err'); }
    await load(); viewAll(); hydrateIcons();
  });
}

/* ---------- Extra writers (admin) ---------- */
function viewWriters() {
  $('view').innerHTML = `<div class="card ax-wr"><p class="muted">${esc(t('ax_writers_p'))}</p>
    <div class="search">${icon('search', 16)}<input id="axWq" type="search" placeholder="${esc(t('ax_writer_add'))}" aria-label="${esc(t('ax_writer_add'))}"></div>
    <div id="axWres" class="ax-wres"></div>
    <ul class="ax-wlist">${WRITERS.length ? WRITERS.map(w => `<li><span>${icon('user', 15)} ${esc(NAMES[w.profile_id] || '—')}</span><button class="btn ghost sm" type="button" data-rm="${w.profile_id}">${esc(t('ax_writer_rm'))}</button></li>`).join('')
      : `<li class="muted">${esc(t('ax_writers_none'))}</li>`}</ul></div>`;
  hydrateIcons($('view'));
  let tm = null;
  $('axWq').oninput = () => { clearTimeout(tm); tm = setTimeout(async () => {
    const q = $('axWq').value.trim(); if (q.length < 2) { $('axWres').innerHTML = ''; return; }
    const { data } = await sb.from('profiles').select('id, full_name, role').ilike('full_name', '%' + q.replace(/[%_]/g, '') + '%').in('role', ['student']).limit(8);
    $('axWres').innerHTML = (data || []).filter(x => !WRITERS.some(w => w.profile_id === x.id)).map(x => `<button class="btn ghost sm" type="button" data-add="${x.id}" data-n="${esc(x.full_name)}">+ ${esc(x.full_name)}</button>`).join('');
    $('axWres').querySelectorAll('[data-add]').forEach(b => b.onclick = async () => {
      const { error } = await sb.from('article_writers').insert({ profile_id: b.dataset.add, added_by: ME.user.id });
      if (error) return toast(niceError(error), 'err');
      NAMES[b.dataset.add] = b.dataset.n; toast(t('ax_writer_added')); await load(); viewWriters();
    });
  }, 300); };
  $('view').querySelectorAll('[data-rm]').forEach(b => b.onclick = async () => {
    const { error } = await sb.from('article_writers').delete().eq('profile_id', b.dataset.rm);
    if (error) return toast(niceError(error), 'err');
    await load(); viewWriters();
  });
}
