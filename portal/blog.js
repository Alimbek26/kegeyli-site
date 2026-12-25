/* ===== School blog (blog.html, sql/37) =====
   Everyone in the portal can write. A post goes to the website (kegeyliqm.uz/blog/) only after approval:
   a student's post by the admin or the student's class teacher, a staff post by the admin.
   Tabs: #mine · #write · #edit/<id> · #p<id> (read) · #review · #comments · #all.
   Text is Markdown, shown with BLOG.md() (blog-core.js), the same code the website uses. */
let ME = null, ADMIN = false, REVIEWER = false;
let MINE = [], QUEUE = [], PUB = [], PENDC = [], CCOUNT = {}, NAMES = {}, ERR = null;
let DIRTY = false, INSTANT = false;
const $ = (id) => document.getElementById(id);
const SITE = 'https://kegeyliqm.uz/';
const LPATH = { kaa: '', en: 'en/', uz: 'uz/', ru: 'ru/' };
const postUrl = (p) => SITE + (LPATH[LANG] || '') + 'blog/?p=' + encodeURIComponent(p.slug);
const STATUS_IC = { draft: 'edit', submitted: 'clock', published: 'check', rejected: 'reply', hidden: 'eye' };
const MB = 1024 * 1024;

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (!isMember(ME.profile)) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('bl_title', ME.profile);
  ADMIN = ME.profile.role === 'admin';
  if (!ADMIN && isStaff(ME.profile)) {
    const { data } = await sb.from('teacher_classes').select('class_id').eq('profile_id', ME.user.id).eq('role', 'head');
    REVIEWER = !!(data && data.length);
  }
  REVIEWER = REVIEWER || ADMIN;
  window.addEventListener('hashchange', (e) => { if (DIRTY && !confirm(t('bl_leave'))) { history.replaceState(null, '', e.oldURL); return; } DIRTY = false; route(); });
  window.addEventListener('beforeunload', (e) => { if (DIRTY) { e.preventDefault(); e.returnValue = ''; } });
  await load();
  route();
})();

async function load() {
  const me = ME.user.id;
  const jobs = [
    sb.from('blog_posts').select('*').eq('author_id', me).order('updated_at', { ascending: false }),
    fetchAll(() => sb.from('blog_posts').select('id, slug, title, summary, cover_url, category, tags, lang, status, published_at, author_id, author_name, author_class, author_role, featured, likes, views, updated_at').eq('status', 'published').order('published_at', { ascending: false }))
  ];
  if (REVIEWER) {
    jobs.push(sb.from('blog_posts').select('*').eq('status', 'submitted').order('submitted_at', { ascending: true }));
    jobs.push(sb.from('blog_comments').select('id, post_id, name, body, status, created_at').eq('status', 'pending').order('created_at', { ascending: true }));
  }
  const insJob = sb.rpc('blog_instant');
  const [[m, p, q, c], ins] = await Promise.all([Promise.all(jobs), insJob]);
  INSTANT = !!(ins && !ins.error && ins.data === true);
  ERR = m.error || p.error || null;
  MINE = m.data || []; PUB = p.data || [];
  QUEUE = q && q.data ? q.data.filter(x => x.author_id !== me || ADMIN) : [];
  PENDC = c && c.data ? c.data : [];
  // approved comments on my posts and on published posts (for counts)
  const ids = [...new Set(MINE.map(x => x.id).concat(PUB.map(x => x.id)))];
  CCOUNT = {};
  if (ids.length) {
    const { data } = await sb.from('blog_comments').select('post_id').in('post_id', ids).eq('status', 'approved');
    (data || []).forEach(r => { CCOUNT[r.post_id] = (CCOUNT[r.post_id] || 0) + 1; });
  }
  // names of authors waiting for review (staff can read names)
  const need = [...new Set(QUEUE.map(x => x.author_id))].filter(id => !NAMES[id]);
  if (need.length && isStaff(ME.profile)) {
    const { data } = await sb.rpc('task_names', { ids: need });
    (data || []).forEach(x => { NAMES[x.id] = x.full_name; });
  }
  NAMES[ME.user.id] = ME.profile.full_name;
}

/* ---------- routing and tabs ---------- */
function route() {
  const h = decodeURIComponent(location.hash.slice(1));
  const tabs = [['mine', 'bl_tab_mine', 0]].concat(REVIEWER ? [['review', 'bl_tab_review', QUEUE.length], ['comments', 'bl_tab_comments', PENDC.length]] : []).concat([['all', 'bl_tab_all', 0]]);
  let tab = tabs.some(x => x[0] === h) ? h : (h === 'write' || h.startsWith('edit/')) ? 'write' : h.startsWith('p') && /^\d+$/.test(h.slice(1)) ? 'post' : 'mine';
  $('tabs').innerHTML = tabs.map(([k, label, n]) => `<a href="#${k}" class="${k === tab ? 'on' : ''}">${esc(t(label))}${n ? ` <b class="tk-count">${n}</b>` : ''}</a>`).join('');
  $('acts').innerHTML = tab === 'write' ? '' : `<a class="btn" href="#write">${icon('edit', 16)} ${esc(t('bl_write'))}</a>`;
  if (ERR) { $('view').innerHTML = `<div class="card">${emptyState('shield', tableMissing(ERR) ? t('bl_not_ready') : niceError(ERR))}</div>`; return hydrateIcons(); }
  if (tab === 'write') editor(h.startsWith('edit/') ? MINE.find(x => String(x.id) === h.slice(5)) || null : null);
  else if (tab === 'review') viewReview();
  else if (tab === 'comments') viewComments();
  else if (tab === 'all') viewAll();
  else if (tab === 'post') viewPost(+h.slice(1));
  else viewMine();
  hydrateIcons();
  window.scrollTo(0, 0);
}

/* ---------- small pieces ---------- */
const badge = (s) => `<span class="bl-st bl-st-${s}">${icon(STATUS_IC[s] || 'edit', 12)} ${esc(t('bl_st_' + s))}</span>`;
const catChip = (c) => `<span class="bl-cat bl-c-${esc(c)}"><span aria-hidden="true">${BLOG.catIcon(c)}</span> ${esc(BLOG.catName(c, LANG))}</span>`;
const thumb = (p) => p.cover_url ? `<img src="${esc(p.cover_url)}" alt="" loading="lazy">` : `<span class="bl-thumb-ic bl-c-${esc(p.category)}" aria-hidden="true">${BLOG.catIcon(p.category)}</span>`;
const nums = (p) => `<span class="bl-nums"><span title="${esc(t('bl_likes', { n: p.likes || 0 }))}">♥ ${p.likes || 0}</span><span title="${esc(t('bl_views', { n: p.views || 0 }))}">${icon('eye', 13)} ${p.views || 0}</span><span title="${esc(t('bl_comments_n', { n: CCOUNT[p.id] || 0 }))}">${icon('chat', 13)} ${CCOUNT[p.id] || 0}</span></span>`;
const authorLine = (p) => esc(p.author_name || NAMES[p.author_id] || '—') + (p.author_class ? ` · ${esc(p.author_class)}` : '');

/* ---------- My posts ---------- */
function viewMine() {
  const pubN = MINE.filter(p => p.status === 'published').length, likes = MINE.reduce((a, p) => a + (p.likes || 0), 0), views = MINE.reduce((a, p) => a + (p.views || 0), 0);
  const stats = MINE.length ? `<div class="bl-kpis">${[['check', pubN, 'bl_k_published'], ['clock', MINE.filter(p => p.status === 'submitted').length, 'bl_k_waiting'], ['heart', likes, 'bl_k_likes'], ['eye', views, 'bl_k_views']]
    .map(([ic, v, l]) => `<div class="bl-kpi"><span class="ic">${icon(ic, 18)}</span><b>${v}</b><small>${esc(t(l))}</small></div>`).join('')}</div>` : '';
  const ideas = `<div class="bl-ideas"><b>💡 ${esc(t('bl_ideas'))}</b><div>${t('bl_idea_list').split(' · ').map(x => `<a class="bl-idea" href="#write" data-idea="${esc(x)}">${esc(x)}</a>`).join('')}</div></div>`;
  $('view').innerHTML = stats + (MINE.length ? `<div class="bl-grid">${MINE.map(p => `
    <article class="card bl-card">
      <a class="bl-thumb" href="#p${p.id}">${thumb(p)}</a>
      <div class="bl-card-b">
        <div class="bl-card-top">${badge(p.status)}${p.featured ? `<span class="bl-feat">★ ${esc(t('bl_featured'))}</span>` : ''}${catChip(p.category)}</div>
        <h2><a href="#p${p.id}">${esc(p.title)}</a></h2>
        ${p.status === 'rejected' && p.review_note ? `<p class="bl-note">${icon('reply', 14)} <b>${esc(t('bl_returned_note'))}:</b> ${esc(p.review_note)}</p>` : `<p class="muted bl-sum">${esc(p.summary || BLOG.plain(p.body).slice(0, 140))}</p>`}
        <div class="bl-card-f"><small class="muted">${esc(fmtDate(p.published_at || p.updated_at))}</small>${p.status === 'published' ? nums(p) : ''}</div>
        <div class="bl-card-acts">
          <a class="btn ghost sm" href="#edit/${p.id}">${icon('edit', 14)} ${esc(t('bl_edit'))}</a>
          ${p.status === 'published' ? `<a class="btn ghost sm" href="${esc(postUrl(p))}" target="_blank" rel="noopener">${icon('globe', 14)} ${esc(t('bl_on_site'))}</a>` : ''}
          ${p.status !== 'published' || ADMIN ? `<button class="iconbtn" type="button" data-del="${p.id}" title="${esc(t('bl_delete'))}" aria-label="${esc(t('bl_delete'))}">${icon('trash', 15)}</button>` : ''}
        </div>
      </div>
    </article>`).join('')}</div>${ideas}` : `<div class="card bl-empty">${emptyState('edit', t('bl_none_mine'))}<p class="center"><a class="btn" href="#write">${icon('edit', 16)} ${esc(t('bl_write'))}</a></p>${ideas}</div>`);
  $('view').querySelectorAll('[data-del]').forEach(b => b.onclick = () => delPost(MINE.find(p => p.id === +b.dataset.del)));
  $('view').querySelectorAll('[data-idea]').forEach(a => a.onclick = () => { sessionStorage.setItem('bl-idea', a.dataset.idea); });
}
async function delPost(p) {
  if (!p || !confirm(t('bl_delete_q', { x: p.title }))) return;
  const { error } = await sb.from('blog_posts').delete().eq('id', p.id);
  if (error) return toast(niceError(error), 'err');
  try { localStorage.removeItem('bl-draft-' + p.id); } catch (_) {}
  toast(t('bl_deleted')); await load(); route();
}

/* ---------- Editor ---------- */
function editor(p) {
  const key = 'bl-draft-' + (p ? p.id : 'new');
  const idea = !p && sessionStorage.getItem('bl-idea'); sessionStorage.removeItem('bl-idea');
  const v = { title: p ? p.title : idea || '', summary: p ? p.summary || '' : '', body: p ? p.body : '', category: p ? p.category : 'school', tags: p ? (p.tags || []).join(', ') : '',
    lang: p ? p.lang : LANG, cover: p ? p.cover_url || '' : '' };
  let saved = null;
  try { saved = JSON.parse(localStorage.getItem(key) || 'null'); } catch (_) { saved = null; }
  const newer = saved && (!p || new Date(saved.at) > new Date(p.updated_at)) && (saved.title || saved.body);
  $('view').innerHTML = `
  ${newer ? `<div class="bl-restore" id="blRestore">${icon('clock', 16)} <span>${esc(t('bl_restore', { t: fmtDateTime(saved.at) }))}</span>
     <button class="btn sm" type="button" id="blRestoreY">${esc(t('bl_restore_yes'))}</button><button class="btn ghost sm" type="button" id="blRestoreN">${esc(t('bl_restore_no'))}</button></div>` : ''}
  ${p && ['published', 'hidden'].includes(p.status) ? `<p class="bl-warn">${icon('alert', 16)} ${esc(t('bl_edit_pub'))}</p>` : ''}
  ${p && p.status === 'rejected' && p.review_note ? `<p class="bl-note">${icon('reply', 14)} <b>${esc(t('bl_returned_note'))}:</b> ${esc(p.review_note)}</p>` : ''}
  <div class="bl-ed">
    <div class="card bl-ed-main">
      <label class="bl-title-l" for="blTitle">${esc(t('bl_title_lbl'))}</label>
      <input class="bl-title-in" id="blTitle" maxlength="160" placeholder="${esc(t('bl_title_ph'))}" aria-label="${esc(t('bl_title_ph'))}">
      <textarea class="bl-sum-in" id="blSum" maxlength="300" rows="2" placeholder="${esc(t('bl_summary_ph'))}" aria-label="${esc(t('bl_summary'))}"></textarea>
      <div class="bl-modes" role="tablist"><button type="button" class="on" data-mode="write" role="tab">${icon('edit', 14)} ${esc(t('bl_editor'))}</button><button type="button" data-mode="preview" role="tab">${icon('eye', 14)} ${esc(t('bl_preview'))}</button>
        <span class="bl-count muted small" id="blCount"></span></div>
      <div class="bl-write" id="blWrite">
        <div class="bl-tools" role="toolbar">${[['h2', 'H2'], ['h3', 'H3'], ['b', '<b>B</b>'], ['i', '<i>I</i>'], ['ul', '•'], ['ol', '1.'], ['q', '❝'], ['link', icon('globe', 15)], ['img', icon('image', 15)], ['yt', '▶'], ['hr', '—']]
          .map(([k, lbl]) => `<button type="button" data-tool="${k}" title="${esc(t('bl_t_' + k))}" aria-label="${esc(t('bl_t_' + k))}">${lbl}</button>`).join('')}</div>
        <textarea class="bl-body-in" id="blBody" rows="18" placeholder="${esc(t('bl_body_ph'))}" aria-label="${esc(t('bl_editor'))}"></textarea>
      </div>
      <article class="bl-art bl-prev" id="blPrev" hidden></article>
      <p class="muted small bl-auto" id="blAuto" aria-live="polite"></p>
    </div>
    <aside class="bl-ed-side">
      <div class="card">
        <label>${esc(t('bl_category'))}</label>
        <div class="bl-cats" id="blCats">${Object.keys(BLOG.CATS).map(c => `<label class="bl-catpick"><input type="radio" name="blcat" value="${c}"><span>${BLOG.catIcon(c)} ${esc(BLOG.catName(c, LANG))}</span></label>`).join('')}</div>
        <label for="blTags">${esc(t('bl_tags'))}</label><input id="blTags" maxlength="250" placeholder="${esc(t('bl_tags_ph'))}">
        <label for="blLang">${esc(t('bl_lang'))}</label><select id="blLang">${['kaa', 'en', 'uz', 'ru'].map(l => `<option value="${l}">${esc(LANG_NAMES[l])}</option>`).join('')}</select>
        <label>${esc(t('bl_cover'))}</label>
        <div class="bl-cover" id="blCover"></div>
        <small class="muted">${esc(t('bl_pic_only'))}</small>
      </div>
      <div class="card bl-rules"><b>${icon('shield', 15)} ${esc(t('bl_rules_h'))}</b><ul>${t('bl_rules').split(' · ').map(x => `<li>${esc(x)}</li>`).join('')}</ul></div>
      <div class="bl-ed-acts">
        <p class="err-text" id="blErr" hidden></p>
        <button class="btn ghost" type="button" id="blDraft">${icon('file', 16)} ${esc(t('bl_save_draft'))}</button>
        <button class="btn" type="button" id="blSend">${icon('send', 16)} ${esc(t(ADMIN || INSTANT ? 'bl_publish_now' : 'bl_send'))}</button>
      </div>
    </aside>
  </div>`;
  const fill = (x) => {
    $('blTitle').value = x.title; $('blSum').value = x.summary; $('blBody').value = x.body; $('blTags').value = x.tags; $('blLang').value = x.lang;
    const r = document.querySelector(`#blCats input[value="${x.category}"]`) || document.querySelector('#blCats input'); r.checked = true;
    v.cover = x.cover; drawCover(); counts();
  };
  const read = () => ({ title: $('blTitle').value, summary: $('blSum').value, body: $('blBody').value, category: (document.querySelector('#blCats input:checked') || {}).value || 'school',
    tags: $('blTags').value, lang: $('blLang').value, cover: v.cover });
  const counts = () => { $('blCount').textContent = t('bl_words', { n: BLOG.words($('blBody').value), m: BLOG.readMin($('blBody').value) }); };
  function drawCover() {
    $('blCover').innerHTML = v.cover ? `<img src="${esc(v.cover)}" alt=""><button class="btn ghost sm" type="button" id="blCoverRm">${icon('x', 14)} ${esc(t('bl_cover_rm'))}</button>`
      : `<button class="bl-cover-add" type="button" id="blCoverAdd">${icon('image', 22)}<span>${esc(t('bl_cover_add'))}</span></button>`;
    hydrateIcons($('blCover'));
    if ($('blCoverRm')) $('blCoverRm').onclick = () => { v.cover = ''; changed(); drawCover(); };
    if ($('blCoverAdd')) $('blCoverAdd').onclick = () => pickPic(async (url) => { v.cover = url; changed(); drawCover(); });
  }
  fill(v);
  // autosave on this device while typing
  let tm = null;
  const changed = () => {
    DIRTY = true; counts(); if ($('blErr')) $('blErr').hidden = true;
    clearTimeout(tm);
    tm = setTimeout(() => { try { localStorage.setItem(key, JSON.stringify({ ...read(), at: new Date().toISOString() })); $('blAuto').textContent = t('bl_autosaved', { t: new Date().toTimeString().slice(0, 5) }); } catch (_) {} }, 700);
    if (!$('blPrev').hidden) preview();
  };
  ['blTitle', 'blSum', 'blBody', 'blTags', 'blLang'].forEach(id => $(id).addEventListener('input', changed));
  $('blTitle').addEventListener('input', () => $('blTitle').classList.remove('bad'));
  $('blCats').addEventListener('change', changed);
  if (newer) {
    $('blRestoreY').onclick = () => { fill({ ...v, ...saved }); $('blRestore').remove(); DIRTY = true; };
    $('blRestoreN').onclick = () => { try { localStorage.removeItem(key); } catch (_) {} $('blRestore').remove(); };
  }
  // write / preview
  const preview = () => {
    const x = read();
    $('blPrev').innerHTML = (x.cover ? `<img class="bl-art-cover" src="${esc(x.cover)}" alt="">` : '') + catChip(x.category) +
      `<h1>${esc(x.title || t('bl_title_ph'))}</h1>${x.summary ? `<p class="bl-art-lead">${esc(x.summary)}</p>` : ''}<div class="bl-art-meta">${esc(ME.profile.full_name)} · ${esc(t('bl_words', { n: BLOG.words(x.body), m: BLOG.readMin(x.body) }))}</div>` +
      `<div class="bl-art-body">${BLOG.md(x.body)}</div>`;
  };
  document.querySelectorAll('.bl-modes [data-mode]').forEach(b => b.onclick = () => {
    const pv = b.dataset.mode === 'preview';
    document.querySelectorAll('.bl-modes [data-mode]').forEach(x => { x.classList.toggle('on', x === b); x.setAttribute('aria-selected', String(x === b)); });
    $('blWrite').hidden = pv; $('blPrev').hidden = !pv;
    if (pv) preview(); else $('blBody').focus();
  });
  // toolbar
  const ta = $('blBody');
  const wrap = (a, b, ph) => { const s = ta.selectionStart, e = ta.selectionEnd, sel = ta.value.slice(s, e) || ph; ta.setRangeText(a + sel + b, s, e, 'end'); if (s === e) { ta.selectionStart = s + a.length; ta.selectionEnd = s + a.length + sel.length; } ta.focus(); changed(); };
  const lines = (pre) => { const s = ta.value.lastIndexOf('\n', ta.selectionStart - 1) + 1, e0 = ta.value.indexOf('\n', ta.selectionEnd), e = e0 < 0 ? ta.value.length : e0;
    const chunk = ta.value.slice(s, e).split('\n').map((l, i) => (typeof pre === 'function' ? pre(i) : pre) + l.replace(/^(#{2,3}\s|[-*]\s|\d+\.\s|>\s?)/, '')).join('\n');
    ta.setRangeText(chunk, s, e, 'end'); ta.focus(); changed(); };
  const block = (txt) => { const s = ta.selectionStart, before = ta.value.slice(0, s), pad = before && !before.endsWith('\n\n') ? (before.endsWith('\n') ? '\n' : '\n\n') : ''; ta.setRangeText(pad + txt + '\n\n', s, ta.selectionEnd, 'end'); ta.focus(); changed(); };
  $('blWrite').querySelector('.bl-tools').onclick = (e) => {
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
  document.onkeydown = (e) => { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 's' && $('blDraft')) { e.preventDefault(); save(false); } };
  // pictures dropped or pasted into the text
  ta.addEventListener('paste', (e) => { const f = [...(e.clipboardData?.files || [])].find(x => /^image\//.test(x.type)); if (f) { e.preventDefault(); uploadPic(f).then(r => r && block(`![${r.name}](${r.url})`)); } });
  ta.addEventListener('drop', (e) => { const f = [...(e.dataTransfer?.files || [])].find(x => /^image\//.test(x.type)); if (f) { e.preventDefault(); uploadPic(f).then(r => r && block(`![${r.name}](${r.url})`)); } });

  async function save(send) {
    if ($('blDraft').disabled) return;   // Ctrl+S pressed again while it is saving: a new post was saved twice
    let x = read();
    const err = (m) => { $('blErr').textContent = m; $('blErr').hidden = !m; };
    // title written as the first line of the text ("## My title"): move it into the title box
    if (x.title.trim().length < 3) {
      const m = x.body.match(/^\s*#{1,3}[ \t]+(.{3,160})[ \t]*(?:\n+|$)/);
      if (m && m[1].trim().length >= 3) {
        $('blTitle').value = m[1].replace(/[*_`]/g, '').trim(); $('blBody').value = x.body.slice(m[0].length);
        changed(); toast(t('bl_title_moved')); x = read();
      }
    }
    $('blTitle').classList.toggle('bad', x.title.trim().length < 3);
    if (x.title.trim().length < 3) { $('blTitle').focus(); $('blTitle').scrollIntoView({ block: 'center', behavior: 'smooth' }); return err(t('bl_need_title')); }
    if (send && BLOG.words(x.body) < 30) return err(t('bl_need_body'));
    err('');
    const row = { title: x.title.trim(), summary: x.summary.trim() || null, body: x.body, category: x.category, lang: x.lang, cover_url: x.cover || null,
      tags: x.tags.split(/[,،\n]/).map(s => s.trim()).filter(Boolean).slice(0, 8), status: send ? 'submitted' : (p && p.status === 'submitted' ? 'submitted' : 'draft') };
    $('blDraft').disabled = $('blSend').disabled = true;
    const isNew = key === 'bl-draft-new';
    try {
      const r = p ?await sb.from('blog_posts').update(row).eq('id', p.id).select('*').single() : await sb.from('blog_posts').insert(row).select('*').single();
      if (r.error) throw r.error;
      p = r.data;   // the post exists now: another try after an error below must not add a second one
      if (send && ADMIN) { const pr = await sb.rpc('blog_review', { p_id: r.data.id, p_action: 'publish', p_note: null }); if (pr.error) throw pr.error; }
      clearTimeout(tm); try { localStorage.removeItem(key); } catch (_) {}
      DIRTY = false;
      toast(send ? t(ADMIN || (r.data && r.data.status === 'published') ? 'bl_published' : 'bl_sent') : t('bl_saved'));
      await load();
      if (!send && ta.isConnected && JSON.stringify(read()) !== JSON.stringify(x)) {   // typed while it was saving: kept on this device, the editor offers it at once
        clearTimeout(tm);
        try { localStorage.removeItem(key); localStorage.setItem('bl-draft-' + p.id, JSON.stringify({ ...read(), at: new Date(Math.max(Date.now(), Date.parse(p.updated_at) + 1)).toISOString() })); } catch (_) {}
        DIRTY = false;
      }
      if (send || isNew) location.hash = send ? 'mine' : 'edit/' + r.data.id; else route();
    } catch (ex) { err(niceError(ex)); }
    finally { if ($('blDraft')) $('blDraft').disabled = $('blSend').disabled = false; }
  }
  $('blDraft').onclick = () => save(false);
  $('blSend').onclick = () => save(true);
  if (!v.title) $('blTitle').focus();
}

/* ---------- pictures: made smaller, then stored publicly in Cloudflare (folder "blog") ---------- */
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

/* ---------- Read one post (my posts, review queue, published) ---------- */
function article(p) {
  return `<article class="card bl-art">${p.cover_url ? `<img class="bl-art-cover" src="${esc(p.cover_url)}" alt="">` : ''}
    <div class="bl-art-top">${badge(p.status)}${p.featured ? `<span class="bl-feat">★ ${esc(t('bl_featured'))}</span>` : ''}${catChip(p.category)}</div>
    <h1>${esc(p.title)}</h1>${p.summary ? `<p class="bl-art-lead">${esc(p.summary)}</p>` : ''}
    <div class="bl-art-meta">${authorLine(p)} · ${esc(fmtDate(p.published_at || p.submitted_at || p.updated_at))} · ${esc(t('bl_words', { n: BLOG.words(p.body || ''), m: BLOG.readMin(p.body || '') }))}</div>
    <div class="bl-art-body">${BLOG.md(p.body || '')}</div>
    ${(p.tags || []).length ? `<div class="bl-tags">${p.tags.map(x => `<span>#${esc(x)}</span>`).join('')}</div>` : ''}</article>`;
}
async function viewPost(id) {
  let p = MINE.find(x => x.id === id) || QUEUE.find(x => x.id === id);
  if (!p) { const { data } = await sb.from('blog_posts').select('*').eq('id', id).maybeSingle(); p = data; }
  if (!p) { $('view').innerHTML = `<div class="card">${emptyState('search', t('sp_not_found'))}</div>`; return; }
  const mine = p.author_id === ME.user.id, inQ = QUEUE.some(x => x.id === id);
  $('view').innerHTML = `<div class="bl-read"><p><a class="bl-back" href="#${inQ ? 'review' : mine ? 'mine' : 'all'}">← ${esc(t('bl_back'))}</a></p>
    ${p.status === 'rejected' && p.review_note ? `<p class="bl-note">${icon('reply', 14)} <b>${esc(t('bl_returned_note'))}:</b> ${esc(p.review_note)}</p>` : ''}
    ${article(p)}
    <div class="bl-read-acts">${mine ? `<a class="btn ghost" href="#edit/${p.id}">${icon('edit', 15)} ${esc(t('bl_edit'))}</a>` : ''}
      ${p.status === 'published' ? `<a class="btn ghost" href="${esc(postUrl(p))}" target="_blank" rel="noopener">${icon('globe', 15)} ${esc(t('bl_on_site'))}</a>` : ''}</div>
    ${inQ ? reviewBox(p) : ''}</div>`;
  hydrateIcons(); wireReview();
}

/* ---------- Review (admin, class teachers) ---------- */
function reviewBox(p) {
  return `<div class="card bl-rev" data-rev="${p.id}">
    <textarea rows="2" maxlength="1000" placeholder="${esc(t('bl_note_ph'))}" aria-label="${esc(t('bl_note_ph'))}"></textarea>
    <div class="bl-rev-acts"><button class="btn" type="button" data-act="publish">${icon('check', 16)} ${esc(t('bl_approve'))}</button>
      <button class="btn ghost" type="button" data-act="return">${icon('reply', 16)} ${esc(t('bl_return'))}</button></div></div>`;
}
function viewReview() {
  $('view').innerHTML = (ADMIN ? `<div class="card bl-mode"><b>${icon('tool', 16)} ${esc(t('bl_mode_h'))}</b>
      <div class="bl-mode-opts" role="radiogroup">${[[true, 'bl_mode_on'], [false, 'bl_mode_off']].map(([v, k]) => `<label><input type="radio" name="blMode" value="${v}" ${INSTANT === v ? 'checked' : ''}><span><b>${esc(t(k))}</b><small>${esc(t(k + '_p'))}</small></span></label>`).join('')}</div></div>` : '') +
    (QUEUE.length ? QUEUE.map(p => `<div class="bl-qitem">${article(p)}
      <p class="muted small bl-qwho">${icon('user', 13)} ${esc(NAMES[p.author_id] || '—')} · ${esc(t('bl_submitted_at'))} ${esc(fmtDateTime(p.submitted_at || p.updated_at))}</p>${reviewBox(p)}</div>`).join('')
    : `<div class="card">${emptyState('check', t(INSTANT ? 'bl_none_review_on' : 'bl_none_review'))}</div>`);
  document.querySelectorAll('input[name=blMode]').forEach(r => r.onchange = async () => {
    const { error } = await sb.from('blog_settings').update({ instant: r.value === 'true', updated_at: new Date().toISOString() }).eq('id', 1);
    if (error) { toast(tableMissing(error) ? t('bl_mode_missing') : niceError(error), 'err'); return viewReview(); }
    INSTANT = r.value === 'true'; toast(t('bl_mode_saved')); viewReview(); hydrateIcons();
  });
  wireReview();
}
function wireReview() {
  document.querySelectorAll('[data-rev]').forEach(box => box.querySelectorAll('[data-act]').forEach(b => b.onclick = async () => {
    const note = box.querySelector('textarea').value.trim(), act = b.dataset.act;
    if (act === 'return' && note.length < 3) { toast(t('bl_note_need'), 'err'); return box.querySelector('textarea').focus(); }
    b.disabled = true;
    const { error } = await sb.rpc('blog_review', { p_id: +box.dataset.rev, p_action: act, p_note: note || null });
    if (error) { b.disabled = false; return toast(niceError(error), 'err'); }
    toast(t('bl_done_' + act)); await load(); location.hash = 'review'; route();
  }));
}

/* ---------- Comments waiting for approval ---------- */
function viewComments() {
  const title = (id) => (PUB.find(p => p.id === id) || MINE.find(p => p.id === id) || {}).title || '—';
  $('view').innerHTML = PENDC.length ? `<div class="bl-cmts">${PENDC.map(c => `<div class="card bl-cmt" data-c="${c.id}">
      <div class="bl-cmt-h"><b>${esc(c.name)}</b> <span class="muted small">${esc(t('bl_c_on'))} <a href="#p${c.post_id}">${esc(title(c.post_id))}</a> · ${esc(fmtDateTime(c.created_at))}</span></div>
      <p>${esc(c.body).replace(/\n/g, '<br>')}</p>
      <div class="bl-rev-acts"><button class="btn sm" type="button" data-ca="approve">${icon('check', 14)} ${esc(t('bl_c_approve'))}</button>
        <button class="btn ghost sm" type="button" data-ca="reject">${icon('x', 14)} ${esc(t('bl_c_reject'))}</button>
        <button class="iconbtn" type="button" data-ca="delete" title="${esc(t('bl_delete'))}" aria-label="${esc(t('bl_delete'))}">${icon('trash', 15)}</button></div></div>`).join('')}</div>`
    : `<div class="card">${emptyState('chat', t('bl_none_comments'))}</div>`;
  $('view').querySelectorAll('[data-ca]').forEach(b => b.onclick = async () => {
    b.disabled = true;
    const { error } = await sb.rpc('blog_comment_review', { p_id: +b.closest('[data-c]').dataset.c, p_action: b.dataset.ca });
    if (error) { b.disabled = false; return toast(niceError(error), 'err'); }
    b.closest('[data-c]').remove(); PENDC = PENDC.filter(c => c.id !== +b.closest('[data-c]')?.dataset.c);
    await load(); route();
  });
}

/* ---------- All published posts (+ statistics; the admin can feature or hide) ---------- */
function viewAll() {
  const q = sessionStorage.getItem('bl-q') || '';
  const authors = new Set(PUB.map(p => p.author_id)).size;
  const kpis = `<div class="bl-kpis">${[['check', PUB.length, 'bl_k_published'], ['users', authors, 'bl_k_authors'], ['heart', PUB.reduce((a, p) => a + (p.likes || 0), 0), 'bl_k_likes'], ['eye', PUB.reduce((a, p) => a + (p.views || 0), 0), 'bl_k_views']]
    .map(([ic, v, l]) => `<div class="bl-kpi"><span class="ic">${icon(ic, 18)}</span><b>${v}</b><small>${esc(t(l))}</small></div>`).join('')}</div>`;
  $('view').innerHTML = kpis + `<div class="search bl-search">${icon('search', 16)}<input id="blQ" type="search" value="${esc(q)}" placeholder="${esc(t('bl_search'))}" aria-label="${esc(t('bl_search'))}"></div><div id="blAll"></div>`;
  const draw = () => {
    const w = normName($('blQ').value).split(' ').filter(Boolean);
    const list = PUB.filter(p => !w.length || w.every(x => normName([p.title, p.summary, p.author_name, p.author_class, (p.tags || []).join(' '), BLOG.catName(p.category, LANG)].join(' ')).includes(x)));
    $('blAll').innerHTML = list.length ? `<div class="bl-list">${list.map(p => `<div class="card bl-row">
        <a class="bl-thumb sm" href="#p${p.id}">${thumb(p)}</a>
        <div class="bl-row-b"><div class="bl-card-top">${p.featured ? `<span class="bl-feat">★ ${esc(t('bl_featured'))}</span>` : ''}${catChip(p.category)}</div>
          <a class="bl-row-t" href="#p${p.id}">${esc(p.title)}</a>
          <small class="muted">${authorLine(p)} · ${esc(fmtDate(p.published_at))}</small> ${nums(p)}</div>
        <div class="bl-row-acts"><a class="btn ghost sm" href="${esc(postUrl(p))}" target="_blank" rel="noopener">${icon('globe', 14)}<span> ${esc(t('bl_on_site'))}</span></a>
          ${ADMIN ? `<button class="btn ghost sm" type="button" data-fa="${p.featured ? 'unfeature' : 'feature'}" data-id="${p.id}">★<span> ${esc(t(p.featured ? 'bl_unfeature' : 'bl_feature'))}</span></button>
          <button class="btn ghost sm" type="button" data-fa="hide" data-id="${p.id}">${icon('eye', 14)}<span> ${esc(t('bl_hide'))}</span></button>` : ''}</div></div>`).join('')}</div>`
      : `<div class="card">${emptyState('edit', t(PUB.length ? 'sr_none' : 'bl_none_all'))}</div>`;
    hydrateIcons($('blAll'));
    $('blAll').querySelectorAll('[data-fa]').forEach(b => b.onclick = async () => {
      if (b.dataset.fa === 'hide' && !confirm(t('bl_hide') + '?')) return;
      b.disabled = true;
      const { error } = await sb.rpc('blog_review', { p_id: +b.dataset.id, p_action: b.dataset.fa, p_note: null });
      if (error) { b.disabled = false; return toast(niceError(error), 'err'); }
      await load(); viewAll(); hydrateIcons();
    });
  };
  $('blQ').addEventListener('input', () => { sessionStorage.setItem('bl-q', $('blQ').value); draw(); });
  draw();
}
