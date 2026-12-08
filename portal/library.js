// School library (library.html, sql/42). Labels in library-i18n.js (prefix lb_), styles in library.css (prefix lb-).
// Everyone: catalogue (search, free copies), ask for a book, "My books". Librarian (library_staff) and the admin:
// add / edit / import books, give out, take back, extend, lost, requests, statistics, Excel. Admin: names the librarians.
const $ = (id) => document.getElementById(id);
let ME = null, LIB = false, ADMIN = false;
let BOOKS = [], AV = {}, LOANS = [], REQS = [], NAMES = {}, STAFF = [], MY_SID = null;
const Q = { q: '', cat: '', lang: '', free: false, old: false, sort: 'title', n: 60 };
const LF = { st: 'out', q: '', n: 150 };
const LANGS = ['kaa', 'uz', 'ru', 'en', 'other'];
const DEF_CATS = ['lb_c_textbook', 'lb_c_fiction', 'lb_c_science', 'lb_c_reference', 'lb_c_history', 'lb_c_children', 'lb_c_languages', 'lb_c_method'];
const norm = (s) => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[‘’ʻʼ'`]/g, '').toLowerCase().trim();
const bookById = (id) => BOOKS.find(b => b.id === id);
const free = (b) => Math.max((b.copies || 0) - (AV[b.id]?.out_n || 0), 0);
const daysBetween = (a, b) => Math.round((new Date(b + 'T00:00:00') - new Date(a + 'T00:00:00')) / 86400000);
const isLate = (l) => l.status === 'out' && l.due_on < localDay();
const fmtD = (d) => (d ? fmtDate(d + 'T00:00:00') : '—');
const langName = (l) => t('lb_l_' + (l || 'other'));
const hue = (s) => { let h = 0; for (const ch of s || '') h = (h * 31 + ch.charCodeAt(0)) % 360; return h; };
const myLoan = (l) => l.profile_id === ME.user.id || (MY_SID && l.student_id === MY_SID);
const openReq = (r) => r.status === 'waiting' || r.status === 'ready';

function errText(e) {
  const m = String(e?.message || e || '');
  const map = [['no free copies', 'lb_e_nofree'], ['return date is in the past', 'lb_e_past'], ['new date is in the past', 'lb_e_past'],
    ['write who takes', 'lb_e_who'], ['already asked', 'lb_e_asked'], ['at most 5', 'lb_e_five'], ['already closed', 'lb_e_closed'],
    ['too late to undo', 'lb_e_undo'], ['violates foreign key', 'lb_e_history'], ['only the librarian', 'lb_e_rights'],
    ['row-level security', 'lb_e_rights'], ['does not exist', 'lb_e_setup']];
  const hit = map.find(([k]) => m.includes(k));
  return hit ? t(hit[1]) : niceError(e);
}

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (!isMember(ME.profile)) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('lb_title', ME.profile);
  ADMIN = ME.profile.role === 'admin';
  const [lib, sid] = await Promise.all([sb.rpc('lib_is_librarian'), sb.rpc('lib_my_student')]);
  if (lib.error) { $('view').innerHTML = `<div class="card">${emptyState('book', errText(lib.error))}</div>`; return; }
  LIB = !!lib.data; MY_SID = sid.data || null;
  await load();
  window.addEventListener('hashchange', route);
  route();
})();

async function load() {
  const [b, a, l, r] = await Promise.all([
    fetchAll(() => sb.from('library_books').select('*').order('id')),
    sb.rpc('lib_avail'),
    fetchAll(() => sb.from('library_loans').select('*').order('id', { ascending: false })),
    sb.from('library_requests').select('*').order('created_at', { ascending: false }).limit(2000)
  ]);
  if (b.error) { $('view').innerHTML = `<div class="card">${emptyState('book', errText(b.error))}</div>`; return false; }
  BOOKS = b.data || []; LOANS = l.data || []; REQS = r.data || [];
  AV = Object.fromEntries((a.data || []).map(x => [x.book_id, x]));
  const ids = new Set(REQS.map(x => x.profile_id));
  if (LIB) {
    const s = await sb.from('library_staff').select('*');
    STAFF = s.data || [];
    STAFF.forEach(x => ids.add(x.profile_id));
  }
  const need = [...ids].filter(i => i && !NAMES[i]);
  if (need.length) { const { data } = await sb.rpc('member_cards', { ids: need }); (data || []).forEach(p => { NAMES[p.id] = p; }); }
  return true;
}
async function reload() { await load(); route(); }

/* ---------------- routing ---------------- */
function tabsFor() { return LIB ? ['books', 'loans', 'requests', 'stats', 'mine'].concat(ADMIN ? ['staff'] : []) : ['books', 'mine']; }
function route() {
  const h = location.hash.slice(1);
  const tabs = tabsFor();
  const tab = h.startsWith('b') && /^b\d+$/.test(h) ? 'books' : (tabs.includes(h) ? h : (h === 'requests' ? 'mine' : 'books'));
  const late = LOANS.filter(isLate).length, waiting = REQS.filter(openReq).length;
  const mineN = LOANS.filter(l => l.status === 'out' && myLoan(l)).length;
  const badge = (k) => k === 'loans' && late ? ` <b class="lb-count red">${late}</b>` : k === 'requests' && waiting ? ` <b class="lb-count">${waiting}</b>`
    : k === 'mine' && mineN ? ` <b class="lb-count">${mineN}</b>` : '';
  $('tabs').innerHTML = tabs.map(k => `<a href="#${k}" class="${k === tab ? 'on' : ''}"${k === tab ? ' aria-current="page"' : ''}>${esc(t('lb_tab_' + k))}${badge(k)}</a>`).join('');
  $('sub').textContent = t(LIB ? 'lb_sub_lib' : 'lb_sub');
  $('acts').innerHTML = LIB ? `
    <button type="button" class="btn sm" id="aIssue">${icon('arrowRight', 16)} ${esc(t('lb_issue'))}</button>
    <button type="button" class="btn sm ghost" id="aAdd">${icon('plus', 16)} ${esc(t('lb_add'))}</button>
    <button type="button" class="btn sm ghost" id="aImp">${icon('upload', 16)} ${esc(t('lb_import'))}</button>
    <button type="button" class="btn sm ghost" id="aXls">${icon('download', 16)} Excel</button>` : '';
  if (LIB) {
    $('aIssue').onclick = () => issueDlg();
    $('aAdd').onclick = () => editBook(null);
    $('aImp').onclick = importDlg;
    $('aXls').onclick = exportXlsx;
  }
  if (tab === 'books') viewBooks(); else if (tab === 'loans') viewLoans(); else if (tab === 'requests') viewRequests();
  else if (tab === 'stats') viewStats(); else if (tab === 'staff') viewStaff(); else viewMine();
  if (/^b\d+$/.test(h)) { history.replaceState(null, '', '#books'); const b = bookById(+h.slice(1)); if (b) openBook(b.id); }
}

/* ---------------- covers ---------------- */
function cover(b, cls = '') {
  const ini = (b.title || '?').replace(/[^\p{L}\p{N} ]/gu, '').split(/\s+/).filter(Boolean).slice(0, 2).map(w => w[0]).join('').toUpperCase();
  const src = b.cover_url || (b.isbn ? `https://covers.openlibrary.org/b/isbn/${encodeURIComponent(b.isbn)}-M.jpg?default=false` : '');
  return `<div class="lb-cv ${cls}" style="--h:${hue(b.title)}"><span>${esc(ini || '📖')}</span>${src ? `<img src="${esc(src)}" alt="" loading="lazy" onerror="this.remove()">` : ''}</div>`;
}
function freeBadge(b) {
  if (b.archived) return `<span class="badge lb-b-off">${esc(t('lb_archived'))}</span>`;
  const f = free(b);
  return `<span class="badge ${f ? 'lb-b-ok' : 'lb-b-no'}">${esc(f ? t('lb_free_n', { n: f, m: b.copies }) : t('lb_none_free'))}</span>`;
}

/* ---------------- catalogue ---------------- */
function catOptions(sel) {
  const have = [...new Set(BOOKS.filter(b => !b.archived).map(b => (b.category || '').trim()).filter(Boolean))].sort((a, b) => a.localeCompare(b));
  return `<option value="">${esc(t('lb_all_cats'))}</option>` + have.map(c => `<option${c === sel ? ' selected' : ''}>${esc(c)}</option>`).join('');
}
function viewBooks() {
  const canScan = 'BarcodeDetector' in window;
  $('view').innerHTML = `<div class="lb-filters">
      <label class="search lb-q"><span>${icon('search', 16)}</span><input id="fQ" type="search" value="${esc(Q.q)}" placeholder="${esc(t('lb_search_ph'))}" aria-label="${esc(t('lb_search_ph'))}"></label>
      ${canScan ? `<button type="button" class="btn ghost sm" id="fScan" title="${esc(t('lb_scan'))}">${icon('camera', 16)}</button>` : ''}
      <select id="fCat" aria-label="${esc(t('lb_f_cat'))}">${catOptions(Q.cat)}</select>
      <select id="fLang" aria-label="${esc(t('lb_f_lang'))}"><option value="">${esc(t('lb_all_langs'))}</option>${LANGS.map(l => `<option value="${l}"${l === Q.lang ? ' selected' : ''}>${esc(langName(l))}</option>`).join('')}</select>
      <select id="fSort" aria-label="${esc(t('lb_sort'))}">${['title', 'author', 'new', 'popular'].map(s => `<option value="${s}"${s === Q.sort ? ' selected' : ''}>${esc(t('lb_sort_' + s))}</option>`).join('')}</select>
      <button type="button" class="chip${Q.free ? ' on' : ''}" id="fFree">${esc(t('lb_only_free'))}</button>
      ${LIB ? `<button type="button" class="chip${Q.old ? ' on' : ''}" id="fOld">${esc(t('lb_show_archived'))}</button>` : ''}
    </div>
    <p class="muted small" id="fCount"></p>
    <div class="lb-grid" id="bGrid"></div>
    <div class="lb-more" id="bMore"></div>`;
  let tm;
  $('fQ').oninput = (e) => { clearTimeout(tm); tm = setTimeout(() => { Q.q = e.target.value; Q.n = 60; drawBooks(); }, 150); };
  $('fCat').onchange = (e) => { Q.cat = e.target.value; Q.n = 60; drawBooks(); };
  $('fLang').onchange = (e) => { Q.lang = e.target.value; Q.n = 60; drawBooks(); };
  $('fSort').onchange = (e) => { Q.sort = e.target.value; drawBooks(); };
  $('fFree').onclick = (e) => { Q.free = !Q.free; e.target.classList.toggle('on', Q.free); drawBooks(); };
  if ($('fOld')) $('fOld').onclick = (e) => { Q.old = !Q.old; e.target.classList.toggle('on', Q.old); drawBooks(); };
  if ($('fScan')) $('fScan').onclick = () => scanDlg((code) => {
    const c = code.replace(/[^0-9Xx]/g, '');
    const b = BOOKS.find(x => x.isbn && x.isbn === c);
    if (b) openBook(b.id); else { Q.q = c; $('fQ').value = c; drawBooks(); toast(t('lb_scan_none'), 'err'); }
  });
  drawBooks();
}
function filteredBooks() {
  const words = norm(Q.q).split(/\s+/).filter(Boolean);
  const cnt = {}; LOANS.forEach(l => { cnt[l.book_id] = (cnt[l.book_id] || 0) + 1; });
  const list = BOOKS.filter(b => (Q.old ? b.archived : !b.archived)
    && (!Q.cat || (b.category || '').trim() === Q.cat) && (!Q.lang || b.lang === Q.lang) && (!Q.free || free(b) > 0)
    && (!words.length || words.every(w => norm([b.title, b.author, b.isbn, b.inv_no, b.shelf, b.publisher, b.category].join(' ')).includes(w))));
  const by = { title: (a, b) => a.title.localeCompare(b.title), author: (a, b) => (a.author || '~').localeCompare(b.author || '~') || a.title.localeCompare(b.title),
    new: (a, b) => b.id - a.id, popular: (a, b) => (cnt[b.id] || 0) - (cnt[a.id] || 0) || a.title.localeCompare(b.title) }[Q.sort];
  return list.sort(by);
}
function drawBooks() {
  const list = filteredBooks();
  const copies = list.reduce((s, b) => s + (b.copies || 0), 0);
  $('fCount').textContent = t('lb_count', { n: list.length, m: copies });
  if (!BOOKS.length) {
    $('bGrid').innerHTML = `<div class="card lb-wide">${emptyState('book', t(LIB ? 'lb_empty_lib' : 'lb_empty'))}</div>`;
    $('bMore').innerHTML = '';
    return;
  }
  $('bGrid').innerHTML = list.slice(0, Q.n).map(b => `<button type="button" class="lb-book" data-b="${b.id}">
      ${cover(b)}
      <span class="lb-bi"><b>${esc(b.title)}</b><span class="muted">${esc(b.author || t('lb_no_author'))}</span>
      <span class="lb-meta">${[b.category, b.grade ? t('lb_grade_n', { n: b.grade }) : '', langName(b.lang)].filter(Boolean).map(x => `<span>${esc(x)}</span>`).join('')}</span>
      ${freeBadge(b)}</span></button>`).join('') || `<div class="card lb-wide">${emptyState('search', t('lb_nothing'))}</div>`;
  $('bMore').innerHTML = list.length > Q.n ? `<button type="button" class="btn ghost" id="bMoreBtn">${esc(t('lb_more', { n: list.length - Q.n }))}</button>` : '';
  if ($('bMoreBtn')) $('bMoreBtn').onclick = () => { Q.n += 120; drawBooks(); };
  $('bGrid').querySelectorAll('[data-b]').forEach(el => { el.onclick = () => openBook(+el.dataset.b); });
}

/* ---------------- dialogs (shared) ---------------- */
function dlg(html, cls = '') {
  const d = document.createElement('dialog');
  d.className = 'lb-dlg ' + cls;
  d.innerHTML = html;
  document.body.appendChild(d);
  d.addEventListener('close', () => d.remove());
  d.addEventListener('click', (e) => { if (e.target === d || e.target.closest('[data-close]')) d.close(); });
  d.showModal();
  return d;
}
async function act(btn, fn, okMsg) {
  if (btn) btn.disabled = true;
  try { await fn(); if (okMsg) toast(okMsg); await reload(); return true; }
  catch (e) { toast(errText(e), 'err'); return false; }
  finally { if (btn) btn.disabled = false; }
}
const rpc = async (name, args) => { const { data, error } = await sb.rpc(name, args); if (error) throw error; return data; };

/* ---------------- one book ---------------- */
function openBook(id) {
  const b = bookById(id);
  if (!b) return;
  const out = LOANS.filter(l => l.book_id === id && l.status === 'out');
  const reqs = REQS.filter(r => r.book_id === id && openReq(r));
  const mine = REQS.find(r => r.book_id === id && openReq(r) && r.profile_id === ME.user.id);
  const iHave = LOANS.some(l => l.book_id === id && l.status === 'out' && myLoan(l));
  const ever = LOANS.some(l => l.book_id === id);
  const row = (k, v) => v ? `<div><dt>${esc(t(k))}</dt><dd>${esc(v)}</dd></div>` : '';
  const d = dlg(`<div class="lb-dlg-in">
    <button type="button" class="iconbtn lb-x" data-close aria-label="${esc(t('lb_close'))}">${icon('x', 18)}</button>
    <div class="lb-one">${cover(b, 'big')}
      <div><h2>${esc(b.title)}</h2><p class="muted">${esc(b.author || t('lb_no_author'))}</p>${freeBadge(b)}
        ${reqs.length ? `<p class="small muted">${esc(t('lb_waiting_n', { n: reqs.length }))}</p>` : ''}</div></div>
    ${b.description ? `<p class="lb-desc">${esc(b.description)}</p>` : ''}
    <dl class="lb-dl">${row('lb_f_cat', b.category)}${row('lb_f_grade', b.grade)}${row('lb_f_lang', langName(b.lang))}${row('lb_f_year', b.pub_year)}
      ${row('lb_f_publisher', b.publisher)}${row('lb_f_isbn', b.isbn)}${row('lb_f_shelf', b.shelf)}${LIB ? row('lb_f_inv', b.inv_no) + row('lb_f_copies', String(b.copies)) : ''}</dl>
    ${LIB && out.length ? `<h3 class="lb-h3">${esc(t('lb_who_has'))}</h3><ul class="lb-holders">${out.map(l => `<li class="${isLate(l) ? 'late' : ''}">
        <span><b>${esc(l.borrower_name)}</b>${l.borrower_class ? ` · ${esc(l.borrower_class)}` : ''}<small>${esc(t('lb_due', { d: fmtD(l.due_on) }))}</small></span>
        <button type="button" class="btn sm ghost" data-ret="${l.id}">${icon('check', 14)} ${esc(t('lb_return'))}</button></li>`).join('')}</ul>` : ''}
    ${LIB && reqs.length ? `<h3 class="lb-h3">${esc(t('lb_queue'))}</h3><ul class="lb-holders">${reqs.map(r => `<li><span><b>${esc(NAMES[r.profile_id]?.full_name || '—')}</b>${NAMES[r.profile_id]?.class_name ? ` · ${esc(NAMES[r.profile_id].class_name)}` : ''}<small>${esc(fmtD(r.created_at.slice(0, 10)))} · ${esc(t('lb_rs_' + r.status))}</small></span></li>`).join('')}</ul>` : ''}
    <div class="dlg-actions lb-acts">
      ${LIB ? `${!b.archived ? `<button type="button" class="btn" id="bIssue"${free(b) ? '' : ' disabled'}>${icon('arrowRight', 16)} ${esc(t('lb_issue'))}</button>` : ''}
        <button type="button" class="btn ghost" id="bEdit">${icon('edit', 16)} ${esc(t('edit'))}</button>
        <button type="button" class="btn ghost" id="bArch">${esc(t(b.archived ? 'lb_unarchive' : 'lb_archive'))}</button>
        ${!ever ? `<button type="button" class="btn danger" id="bDel">${icon('trash', 16)} ${esc(t('delete'))}</button>` : ''}` : ''}
      ${!b.archived && !iHave ? (mine ? `<button type="button" class="btn ghost" id="bCancel">${esc(t('lb_req_cancel'))}</button>`
        : `<button type="button" class="btn${LIB ? ' ghost' : ''}" id="bReq">${icon('bell', 16)} ${esc(t(free(b) ? 'lb_req' : 'lb_req_queue'))}</button>`) : ''}
    </div>
    ${!LIB && !b.archived && !iHave && !mine ? `<p class="small muted">${esc(t('lb_req_hint'))}</p>` : ''}
    ${mine ? `<p class="small lb-note">${icon('clock', 14)} ${esc(t(mine.status === 'ready' ? 'lb_req_ready_me' : 'lb_req_wait_me'))}</p>` : ''}
    ${iHave ? `<p class="small lb-note">${icon('book', 14)} ${esc(t('lb_you_have'))}</p>` : ''}
  </div>`);
  d.querySelectorAll('[data-ret]').forEach(btn => { btn.onclick = async () => { if (await act(btn, () => rpc('lib_return', { p_loan: +btn.dataset.ret }), t('lb_returned_ok'))) d.close(); }; });
  if ($('bIssue')) $('bIssue').onclick = () => { d.close(); issueDlg({ book: b.id }); };
  if ($('bEdit')) $('bEdit').onclick = () => { d.close(); editBook(b); };
  if ($('bArch')) $('bArch').onclick = async (e) => {
    if (!b.archived && out.length) return toast(t('lb_archive_out'), 'err');
    if (!b.archived && !(await ask(t('lb_archive_q', { x: b.title }), { danger: true }))) return;
    if (await act(e.currentTarget, async () => { const { error } = await sb.from('library_books').update({ archived: !b.archived }).eq('id', b.id); if (error) throw error; }, t('saved'))) d.close();
  };
  if ($('bDel')) $('bDel').onclick = async (e) => {
    if (!(await ask(t('lb_del_q', { x: b.title })))) return;
    const btn = e.currentTarget;
    if (await act(btn, async () => {
      const { error } = await sb.from('library_books').delete().eq('id', b.id); if (error) throw error;
    }, t('lb_deleted'))) d.close();
  };
  if ($('bReq')) $('bReq').onclick = async (e) => { if (await act(e.currentTarget, () => rpc('lib_request', { p_book: b.id }), t('lb_req_ok'))) d.close(); };
  if ($('bCancel')) $('bCancel').onclick = async (e) => { if (await act(e.currentTarget, () => rpc('lib_request_set', { p_id: mine.id, p_status: 'cancelled' }), t('lb_req_cancelled'))) d.close(); };
}

/* ---------------- add / edit a book ---------------- */
function editBook(b) {
  const v = b || { lang: 'uz', copies: 1 };
  const cats = [...new Set(BOOKS.map(x => (x.category || '').trim()).filter(Boolean).concat(DEF_CATS.map(k => t(k))))];
  const scan = 'BarcodeDetector' in window;
  const d = dlg(`<form method="dialog" class="lb-form" novalidate>
    <h2>${esc(t(b ? 'lb_edit_t' : 'lb_add_t'))}</h2>
    <label>${esc(t('lb_f_isbn'))}</label>
    <div class="lb-row"><input name="isbn" inputmode="numeric" value="${esc(v.isbn || '')}" placeholder="978…" autocomplete="off">
      <button type="button" class="btn ghost sm" id="eLook">${icon('search', 15)} ${esc(t('lb_isbn_fill'))}</button>
      ${scan ? `<button type="button" class="btn ghost sm" id="eScan" title="${esc(t('lb_scan'))}">${icon('camera', 15)}</button>` : ''}</div>
    <p class="small muted">${esc(t('lb_isbn_hint'))}</p>
    <label>${esc(t('lb_f_title'))} *</label><input name="title" required maxlength="300" value="${esc(v.title || '')}">
    <label>${esc(t('lb_f_author'))}</label><input name="author" maxlength="200" value="${esc(v.author || '')}">
    <div class="two">
      <div><label>${esc(t('lb_f_cat'))}</label><input name="category" list="eCats" maxlength="60" value="${esc(v.category || '')}"><datalist id="eCats">${cats.map(c => `<option value="${esc(c)}">`).join('')}</datalist></div>
      <div><label>${esc(t('lb_f_lang'))}</label><select name="lang">${LANGS.map(l => `<option value="${l}"${l === v.lang ? ' selected' : ''}>${esc(langName(l))}</option>`).join('')}</select></div>
      <div><label>${esc(t('lb_f_grade'))}</label><input name="grade" maxlength="20" value="${esc(v.grade || '')}" placeholder="7, 10-11…"></div>
      <div><label>${esc(t('lb_f_copies'))} *</label><input name="copies" type="number" min="0" max="9999" value="${esc(v.copies ?? 1)}"></div>
      <div><label>${esc(t('lb_f_shelf'))}</label><input name="shelf" maxlength="40" value="${esc(v.shelf || '')}"></div>
      <div><label>${esc(t('lb_f_year'))}</label><input name="pub_year" type="number" min="1800" max="2100" value="${esc(v.pub_year || '')}"></div>
    </div>
    <label>${esc(t('lb_f_publisher'))}</label><input name="publisher" maxlength="200" value="${esc(v.publisher || '')}">
    <label>${esc(t('lb_f_inv'))}</label><input name="inv_no" maxlength="200" value="${esc(v.inv_no || '')}">
    <label>${esc(t('lb_f_desc'))}</label><textarea name="description" rows="3" maxlength="2000">${esc(v.description || '')}</textarea>
    <label>${esc(t('lb_f_cover'))}</label>
    <div class="lb-row lb-cover-row"><div id="ePrev">${cover(v.title ? v : { title: '?', ...v })}</div>
      <div><input type="file" id="eFile" accept="image/*"><input name="cover_url" type="url" value="${esc(v.cover_url || '')}" placeholder="https://…" class="mt"></div></div>
    <p class="ask-err" id="eErr" hidden></p>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="eSave">${esc(t('save'))}</button></div>
  </form>`);
  const f = d.querySelector('form'), F = f.elements;
  const prev = () => { $('ePrev').innerHTML = cover({ title: F.title.value || '?', isbn: F.isbn.value.replace(/[^0-9Xx]/g, ''), cover_url: F.cover_url.value }); };
  F.cover_url.onchange = prev;
  $('eLook').onclick = async () => {
    const isbn = F.isbn.value.replace(/[^0-9Xx]/g, '');
    if (isbn.length < 10) return toast(t('lb_isbn_short'), 'err');
    $('eLook').disabled = true;
    try {
      const r = await fetch(`https://openlibrary.org/api/books?bibkeys=ISBN:${isbn}&format=json&jscmd=data`);
      const j = (await r.json())['ISBN:' + isbn];
      if (!j) throw new Error('none');
      if (!F.title.value) F.title.value = [j.title, j.subtitle].filter(Boolean).join(': ').slice(0, 300);
      if (!F.author.value && j.authors?.length) F.author.value = j.authors.map(a => a.name).join(', ').slice(0, 200);
      if (!F.publisher.value && j.publishers?.length) F.publisher.value = j.publishers[0].name.slice(0, 200);
      const y = String(j.publish_date || '').match(/\d{4}/); if (!F.pub_year.value && y) F.pub_year.value = y[0];
      if (!F.cover_url.value && j.cover?.medium) F.cover_url.value = j.cover.medium.replace(/^http:/, 'https:');
      prev(); toast(t('lb_isbn_found'));
    } catch { toast(t('lb_isbn_none'), 'err'); }
    finally { $('eLook').disabled = false; }
  };
  if ($('eScan')) $('eScan').onclick = () => scanDlg((code) => { F.isbn.value = code; $('eLook').click(); });
  $('eFile').onchange = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    try {
      const small = await compressImage(file, 800, 0.82);
      const up = await r2Upload(small, { visibility: 'public', purpose: 'library', name: 'cover.' + ((small.type || '').split('/')[1] || 'jpg') });
      if (!up.public_url) throw new Error(t('something_wrong'));
      F.cover_url.value = up.public_url; prev(); toast(t('lb_cover_ok'));
    } catch (err) { toast(niceError(err), 'err'); }
  };
  f.onsubmit = async (e) => {
    e.preventDefault();
    const fd = Object.fromEntries(new FormData(f));
    const row = {
      title: fd.title.trim(), author: fd.author.trim() || null, isbn: fd.isbn.trim() || null, publisher: fd.publisher.trim() || null,
      pub_year: fd.pub_year ? +fd.pub_year : null, lang: fd.lang, category: fd.category.trim() || null, grade: fd.grade.trim() || null,
      shelf: fd.shelf.trim() || null, inv_no: fd.inv_no.trim() || null, copies: Math.max(0, +fd.copies || 0),
      description: fd.description.trim() || null, cover_url: /^https:\/\//.test(fd.cover_url.trim()) ? fd.cover_url.trim() : null
    };
    const err = (k) => { $('eErr').textContent = t(k); $('eErr').hidden = false; };
    if (!row.title) return err('lb_need_title');
    if (b && row.copies < (AV[b.id]?.out_n || 0)) return err('lb_copies_low');
    const ok = await act($('eSave'), async () => {
      const q = b ? sb.from('library_books').update(row).eq('id', b.id) : sb.from('library_books').insert(row);
      const { error } = await q; if (error) throw error;
    }, t('saved'));
    if (ok) d.close();
  };
  setTimeout(() => (b ? F.title : F.isbn).focus(), 50);
}

/* ---------------- barcode scanner (phones with Chrome: ISBN on the back of the book) ---------------- */
async function scanDlg(onCode) {
  let stream = null, alive = true;
  const d = dlg(`<div class="lb-dlg-in"><h2>${esc(t('lb_scan'))}</h2><video id="sv" playsinline muted class="lb-video"></video>
    <p class="small muted">${esc(t('lb_scan_hint'))}</p><div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button></div></div>`);
  d.addEventListener('close', () => { alive = false; stream?.getTracks().forEach(x => x.stop()); });
  try {
    stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } });
    const v = d.querySelector('#sv'); v.srcObject = stream; await v.play();
    const det = new BarcodeDetector({ formats: ['ean_13', 'ean_8', 'upc_a', 'code_128'] });
    while (alive) {
      const codes = await det.detect(v).catch(() => []);
      if (codes.length) { const c = codes[0].rawValue; d.close(); onCode(c); return; }
      await new Promise(r => setTimeout(r, 250));
    }
  } catch { if (alive) { toast(t('lb_scan_fail'), 'err'); d.close(); } }
}

/* ---------------- give a book out ---------------- */
function issueDlg(pre = {}) {
  let book = pre.book ? bookById(pre.book) : null, who = pre.who || null;   // who: {kind, id, name, cls}
  const d = dlg(`<form method="dialog" class="lb-form" novalidate>
    <h2>${esc(t('lb_issue_t'))}</h2>
    <label>${esc(t('lb_f_book'))}</label><div id="iBook"></div>
    <label class="mt">${esc(t('lb_f_reader'))}</label><div id="iWho"></div>
    <div class="two mt">
      <div><label>${esc(t('lb_f_due'))}</label><input type="date" name="due" value="${localDay(14)}" min="${localDay()}"></div>
      <div><label>&nbsp;</label><div class="filters">${[7, 14, 30, 90].map(n => `<button type="button" class="chip" data-days="${n}">${esc(t('lb_days', { n }))}</button>`).join('')}</div></div>
    </div>
    <label>${esc(t('lb_f_note'))}</label><input name="note" maxlength="300" placeholder="${esc(t('lb_note_ph'))}">
    <p class="ask-err" id="iErr" hidden></p>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="iSave">${icon('arrowRight', 16)} ${esc(t('lb_issue'))}</button></div>
  </form>`);
  const f = d.querySelector('form');
  d.querySelectorAll('[data-days]').forEach(c => { c.onclick = () => { f.due.value = localDay(+c.dataset.days); }; });
  function drawBook() {
    if (book) {
      $('iBook').innerHTML = `<div class="lb-pick">${cover(book, 'sm')}<span><b>${esc(book.title)}</b><small class="muted">${esc(book.author || '')} · ${esc(t('lb_free_n', { n: free(book), m: book.copies }))}</small></span>
        ${pre.book ? '' : `<button type="button" class="iconbtn" id="iBookX" aria-label="${esc(t('lb_change'))}">${icon('x', 16)}</button>`}</div>`;
      if ($('iBookX')) $('iBookX').onclick = () => { book = null; drawBook(); };
      return;
    }
    $('iBook').innerHTML = `<div class="lb-row"><input id="iBookQ" type="search" placeholder="${esc(t('lb_book_ph'))}" autocomplete="off">
      ${'BarcodeDetector' in window ? `<button type="button" class="btn ghost sm" id="iBookScan">${icon('camera', 15)}</button>` : ''}</div><div class="lb-res" id="iBookRes"></div>`;
    const draw = () => {
      const w = norm($('iBookQ').value).split(/\s+/).filter(Boolean);
      const res = w.length ? BOOKS.filter(b => !b.archived && w.every(x => norm([b.title, b.author, b.isbn, b.inv_no].join(' ')).includes(x))).slice(0, 8) : [];
      $('iBookRes').innerHTML = res.map(b => `<button type="button" data-id="${b.id}"${free(b) ? '' : ' disabled'}><b>${esc(b.title)}</b><small>${esc(b.author || '')} · ${esc(free(b) ? t('lb_free_n', { n: free(b), m: b.copies }) : t('lb_none_free'))}</small></button>`).join('');
      $('iBookRes').querySelectorAll('[data-id]').forEach(x => { x.onclick = () => { book = bookById(+x.dataset.id); drawBook(); }; });
    };
    $('iBookQ').oninput = draw;
    if ($('iBookScan')) $('iBookScan').onclick = () => scanDlg((code) => {
      const b = BOOKS.find(x => x.isbn && x.isbn === code.replace(/[^0-9Xx]/g, '') && !x.archived);
      if (b) { book = b; drawBook(); } else toast(t('lb_scan_none'), 'err');
    });
    setTimeout(() => $('iBookQ')?.focus(), 30);
  }
  let other = false, tm;
  function drawWho() {
    if (who) {
      $('iWho').innerHTML = `<div class="lb-pick">${icon(who.kind === 'staff' ? 'shield' : 'user', 18)}<span><b>${esc(who.name)}</b><small class="muted">${esc(who.cls || t(who.kind === 'staff' ? 'lb_staff' : 'lb_pupil'))}</small></span>
        <button type="button" class="iconbtn" id="iWhoX" aria-label="${esc(t('lb_change'))}">${icon('x', 16)}</button></div>`;
      $('iWhoX').onclick = () => { who = null; drawWho(); };
      return;
    }
    if (other) {
      $('iWho').innerHTML = `<div class="two"><input id="iName" maxlength="120" placeholder="${esc(t('lb_name_ph'))}"><input id="iCls" maxlength="20" placeholder="${esc(t('lb_cls_ph'))}"></div>
        <button type="button" class="lb-link" id="iBack">${esc(t('lb_find_reader'))}</button>`;
      $('iBack').onclick = () => { other = false; drawWho(); };
      setTimeout(() => $('iName').focus(), 30);
      return;
    }
    $('iWho').innerHTML = `<input id="iWhoQ" type="search" placeholder="${esc(t('lb_reader_ph'))}" autocomplete="off"><div class="lb-res" id="iWhoRes"></div>
      <button type="button" class="lb-link" id="iOther">${esc(t('lb_other_person'))}</button>`;
    $('iOther').onclick = () => { other = true; drawWho(); };
    $('iWhoQ').oninput = (e) => {
      clearTimeout(tm);
      const q = e.target.value.trim();
      if (q.length < 2) { $('iWhoRes').innerHTML = ''; return; }
      tm = setTimeout(async () => {
        const { data } = await sb.rpc('lib_readers', { q });
        if ($('iWhoQ')?.value.trim() !== q) return;
        const outBy = (x) => LOANS.filter(l => l.status === 'out' && (x.kind === 'student' ? l.student_id === x.id : l.profile_id === x.id));
        $('iWhoRes').innerHTML = (data || []).map((x, i) => { const o = outBy(x); return `<button type="button" data-i="${i}"><b>${esc(nameCase(x.name))}</b><small>${esc(x.cls || t(x.kind === 'staff' ? 'lb_staff' : 'lb_pupil'))}${o.length ? ' · ' + esc(t('lb_has_n', { n: o.length })) : ''}${o.some(isLate) ? ' · ⚠ ' + esc(t('lb_has_late')) : ''}</small></button>`; }).join('')
          || `<p class="small muted">${esc(t('lb_nobody'))}</p>`;
        $('iWhoRes').querySelectorAll('[data-i]').forEach(b => { b.onclick = () => { const x = data[+b.dataset.i]; who = { kind: x.kind, id: x.id, name: nameCase(x.name), cls: x.cls }; drawWho(); }; });
      }, 220);
    };
  }
  drawBook(); drawWho();
  f.onsubmit = async (e) => {
    e.preventDefault();
    const err = (k) => { $('iErr').textContent = t(k); $('iErr').hidden = false; };
    if (!book) return err('lb_need_book');
    const args = { p_book: book.id, p_due: f.due.value || null, p_note: f.note.value.trim() || null };
    if (who) { if (who.kind === 'student') args.p_student = who.id; else args.p_profile = who.id; }
    else if (other && $('iName').value.trim().length >= 2) { args.p_name = $('iName').value.trim(); args.p_class = $('iCls').value.trim() || null; }
    else return err('lb_need_reader');
    if (await act($('iSave'), () => rpc('lib_issue', args), t('lb_issued_ok', { x: book.title }))) d.close();
  };
}

/* ---------------- loans (librarian) ---------------- */
function viewLoans() {
  const n = { out: LOANS.filter(l => l.status === 'out').length, late: LOANS.filter(isLate).length, done: LOANS.filter(l => l.status !== 'out').length };
  $('view').innerHTML = `<div class="lb-filters">
      ${['out', 'late', 'done'].map(k => `<button type="button" class="chip${LF.st === k ? ' on' : ''}${k === 'late' && n.late ? ' lb-chip-red' : ''}" data-st="${k}">${esc(t('lb_ls_' + k))} · ${n[k]}</button>`).join('')}
      <label class="search lb-q"><span>${icon('search', 16)}</span><input id="lQ" type="search" value="${esc(LF.q)}" placeholder="${esc(t('lb_loans_ph'))}" aria-label="${esc(t('lb_loans_ph'))}"></label>
    </div><div class="card lb-card" id="lList"></div>`;
  $('view').querySelectorAll('[data-st]').forEach(c => { c.onclick = () => { LF.st = c.dataset.st; LF.n = 150; viewLoans(); }; });
  let tm; $('lQ').oninput = (e) => { clearTimeout(tm); tm = setTimeout(() => { LF.q = e.target.value; drawLoans(); }, 150); };
  drawLoans();
}
function drawLoans() {
  const w = norm(LF.q).split(/\s+/).filter(Boolean);
  let list = LOANS.filter(l => LF.st === 'out' ? l.status === 'out' : LF.st === 'late' ? isLate(l) : l.status !== 'out');
  if (w.length) list = list.filter(l => { const b = bookById(l.book_id); return w.every(x => norm([l.borrower_name, l.borrower_class, b?.title, b?.author].join(' ')).includes(x)); });
  if (LF.st !== 'done') list.sort((a, b) => a.due_on.localeCompare(b.due_on));
  if (!list.length) { $('lList').innerHTML = emptyState('check', t(LF.st === 'late' ? 'lb_no_late' : 'lb_no_loans')); return; }
  const today = localDay();
  $('lList').innerHTML = `<div class="lb-loans">${list.slice(0, LF.n).map(l => {
    const b = bookById(l.book_id) || { title: '—' };
    const late = isLate(l), left = daysBetween(today, l.due_on);
    const when = l.status === 'out'
      ? `<span class="${late ? 'lb-red' : left <= 2 ? 'lb-gold' : ''}">${esc(late ? t('lb_late_n', { n: -left }) : t('lb_due', { d: fmtD(l.due_on) }))}</span>`
      : `<span class="muted">${esc(t(l.status === 'lost' ? 'lb_lost_on' : 'lb_back_on', { d: fmtD(l.returned_on) }))}</span>`;
    const canUndo = l.status !== 'out' && daysBetween(l.returned_on, today) <= 7;
    return `<div class="lb-loan${late ? ' late' : ''}">
      <button type="button" class="lb-loan-b" data-b="${l.book_id}">${cover(b, 'xs')}<span><b>${esc(b.title)}</b><small class="muted">${esc(b.author || '')}</small></span></button>
      <span class="lb-loan-w"><b>${esc(l.borrower_name)}</b><small class="muted">${esc(l.borrower_class || (l.profile_id ? t('lb_staff') : ''))} · ${esc(t('lb_out_on', { d: fmtD(l.issued_on) }))}</small>${l.note ? `<small class="muted">${esc(l.note)}</small>` : ''}</span>
      <span class="lb-loan-d">${when}</span>
      <span class="lb-loan-a">${l.status === 'out' ? `
        <button type="button" class="btn sm" data-ret="${l.id}">${icon('check', 14)} ${esc(t('lb_return'))}</button>
        <button type="button" class="btn sm ghost" data-ext="${l.id}">${esc(t('lb_extend'))}</button>
        <button type="button" class="btn sm danger" data-lost="${l.id}">${esc(t('lb_lost'))}</button>`
        : canUndo ? `<button type="button" class="btn sm ghost" data-undo="${l.id}">${esc(t('lb_undo'))}</button>` : ''}</span></div>`;
  }).join('')}</div>${list.length > LF.n ? `<div class="lb-more"><button type="button" class="btn ghost" id="lMore">${esc(t('lb_more', { n: list.length - LF.n }))}</button></div>` : ''}`;
  if ($('lMore')) $('lMore').onclick = () => { LF.n += 300; drawLoans(); };
  const L1 = (id) => LOANS.find(x => x.id === +id);
  $('lList').querySelectorAll('[data-b]').forEach(x => { x.onclick = () => openBook(+x.dataset.b); });
  $('lList').querySelectorAll('[data-ret]').forEach(x => { x.onclick = () => act(x, () => rpc('lib_return', { p_loan: +x.dataset.ret }), t('lb_returned_ok')); });
  $('lList').querySelectorAll('[data-undo]').forEach(x => { x.onclick = () => act(x, () => rpc('lib_reopen', { p_loan: +x.dataset.undo }), t('lb_undone')); });
  $('lList').querySelectorAll('[data-lost]').forEach(x => { x.onclick = async () => {
    const l = L1(x.dataset.lost);
    if (await ask(t('lb_lost_q', { x: bookById(l.book_id)?.title || '', p: l.borrower_name }), { danger: true })) act(x, () => rpc('lib_return', { p_loan: l.id, p_lost: true }), t('saved'));
  }; });
  $('lList').querySelectorAll('[data-ext]').forEach(x => { x.onclick = () => extendDlg(L1(x.dataset.ext)); });
}
function extendDlg(l) {
  const base = l.due_on > localDay() ? l.due_on : localDay();
  const plus = (n) => { const d = new Date(base + 'T12:00:00'); d.setDate(d.getDate() + n); return d.toISOString().slice(0, 10); };
  const d = dlg(`<form method="dialog" class="lb-form"><h2>${esc(t('lb_extend_t'))}</h2>
    <p class="muted">${esc(l.borrower_name)} · ${esc(bookById(l.book_id)?.title || '')}</p>
    <label>${esc(t('lb_f_due'))}</label><input type="date" name="due" value="${plus(14)}" min="${localDay()}">
    <div class="filters mt">${[7, 14, 30].map(n => `<button type="button" class="chip" data-days="${n}">+${esc(t('lb_days', { n }))}</button>`).join('')}</div>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="xSave">${esc(t('save'))}</button></div></form>`);
  const f = d.querySelector('form');
  d.querySelectorAll('[data-days]').forEach(c => { c.onclick = () => { f.due.value = plus(+c.dataset.days); }; });
  f.onsubmit = async (e) => { e.preventDefault(); if (await act($('xSave'), () => rpc('lib_extend', { p_loan: l.id, p_due: f.due.value }), t('saved'))) d.close(); };
}

/* ---------------- requests (librarian) ---------------- */
function viewRequests() {
  const open = REQS.filter(openReq).sort((a, b) => a.created_at.localeCompare(b.created_at));
  const closed = REQS.filter(r => !openReq(r)).slice(0, 40);
  const row = (r) => {
    const b = bookById(r.book_id) || { title: '—' }, p = NAMES[r.profile_id] || {};
    return `<div class="lb-loan">
      <button type="button" class="lb-loan-b" data-b="${r.book_id}">${cover(b, 'xs')}<span><b>${esc(b.title)}</b><small class="muted">${esc(freeBadgeText(b))}</small></span></button>
      <span class="lb-loan-w"><b>${esc(p.full_name || '—')}</b><small class="muted">${esc(p.class_name || (p.role && p.role !== 'student' ? t('lb_staff') : ''))} · ${esc(fmtDateTime(r.created_at))}</small>${r.note ? `<small class="muted">${esc(r.note)}</small>` : ''}</span>
      <span class="lb-loan-d"><span class="badge lb-rs-${r.status}">${esc(t('lb_rs_' + r.status))}</span></span>
      <span class="lb-loan-a">${openReq(r) ? `
        <button type="button" class="btn sm" data-give="${r.id}"${free(b) ? '' : ' disabled'}>${icon('arrowRight', 14)} ${esc(t('lb_issue'))}</button>
        ${r.status === 'waiting' ? `<button type="button" class="btn sm ghost" data-ready="${r.id}"${free(b) ? '' : ' disabled'}>${esc(t('lb_mark_ready'))}</button>` : ''}
        <button type="button" class="btn sm danger" data-decl="${r.id}">${esc(t('lb_decline'))}</button>` : ''}</span></div>`;
  };
  $('view').innerHTML = `<div class="card lb-card"><div class="card-h"><h2>${icon('bell', 18)} ${esc(t('lb_req_open'))}</h2></div>
      ${open.length ? `<div class="lb-loans">${open.map(row).join('')}</div>` : emptyState('check', t('lb_req_none'))}</div>
    ${closed.length ? `<details class="card lb-card mt"><summary>${esc(t('lb_req_closed'))} · ${closed.length}</summary><div class="lb-loans mt">${closed.map(row).join('')}</div></details>` : ''}`;
  const R = (id) => REQS.find(x => x.id === +id);
  $('view').querySelectorAll('[data-b]').forEach(x => { x.onclick = () => openBook(+x.dataset.b); });
  $('view').querySelectorAll('[data-give]').forEach(x => { x.onclick = () => {
    const r = R(x.dataset.give), p = NAMES[r.profile_id] || {};
    issueDlg({ book: r.book_id, who: { kind: 'profile', id: r.profile_id, name: p.full_name || '—', cls: p.class_name } });
  }; });
  $('view').querySelectorAll('[data-ready]').forEach(x => { x.onclick = () => act(x, () => rpc('lib_request_set', { p_id: +x.dataset.ready, p_status: 'ready' }), t('lb_ready_ok')); });
  $('view').querySelectorAll('[data-decl]').forEach(x => { x.onclick = () => {
    const d = dlg(`<form method="dialog" class="lb-form"><h2>${esc(t('lb_decline'))}</h2><label>${esc(t('lb_decline_why'))}</label>
      <input name="note" maxlength="300"><div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn danger" id="dSave">${esc(t('lb_decline'))}</button></div></form>`);
    const f = d.querySelector('form');
    f.onsubmit = async (e) => { e.preventDefault(); if (await act($('dSave'), () => rpc('lib_request_set', { p_id: +x.dataset.decl, p_status: 'declined', p_note: f.note.value.trim() || null }), t('saved'))) d.close(); };
  }; });
}
const freeBadgeText = (b) => (b.copies == null ? '' : free(b) ? t('lb_free_n', { n: free(b), m: b.copies }) : t('lb_none_free'));

/* ---------------- my books (everyone) ---------------- */
function viewMine() {
  const mine = LOANS.filter(myLoan);
  const out = mine.filter(l => l.status === 'out').sort((a, b) => a.due_on.localeCompare(b.due_on));
  const past = mine.filter(l => l.status !== 'out');
  const reqs = REQS.filter(r => r.profile_id === ME.user.id);
  const today = localDay();
  const loanRow = (l) => { const b = bookById(l.book_id) || { title: '—' }, left = daysBetween(today, l.due_on);
    return `<div class="lb-mine${isLate(l) ? ' late' : ''}">${cover(b, 'sm')}<span><b>${esc(b.title)}</b><small class="muted">${esc(b.author || '')}</small>
      ${l.status === 'out' ? `<small class="${isLate(l) ? 'lb-red' : left <= 2 ? 'lb-gold' : 'muted'}">${esc(isLate(l) ? t('lb_late_me', { n: -left }) : t('lb_due_left', { d: fmtD(l.due_on), n: left }))}</small>`
        : `<small class="muted">${esc(t('lb_out_on', { d: fmtD(l.issued_on) }))} · ${esc(t(l.status === 'lost' ? 'lb_lost_on' : 'lb_back_on', { d: fmtD(l.returned_on) }))}</small>`}</span></div>`; };
  $('view').innerHTML = `
    <div class="card lb-card"><div class="card-h"><h2>${icon('book', 18)} ${esc(t('lb_mine_now'))}</h2></div>
      ${out.length ? out.map(loanRow).join('') : emptyState('book', t('lb_mine_none'))}
      ${out.some(isLate) ? `<p class="lb-warn">${icon('alert', 16)} ${esc(t('lb_mine_late'))}</p>` : ''}</div>
    <div class="card lb-card mt"><div class="card-h"><h2>${icon('bell', 18)} ${esc(t('lb_mine_reqs'))}</h2><a class="btn sm ghost" href="#books">${icon('search', 14)} ${esc(t('lb_find_book'))}</a></div>
      ${reqs.length ? reqs.map(r => { const b = bookById(r.book_id) || { title: '—' };
        return `<div class="lb-mine">${cover(b, 'sm')}<span><b>${esc(b.title)}</b><small class="muted">${esc(fmtDateTime(r.created_at))}${r.note ? ' · ' + esc(r.note) : ''}</small>
          <span><span class="badge lb-rs-${r.status}">${esc(t('lb_rs_' + r.status))}</span>${r.status === 'ready' ? ` <small>${esc(t('lb_req_ready_me'))}</small>` : ''}</span></span>
          ${openReq(r) ? `<button type="button" class="btn sm ghost" data-cancel="${r.id}">${esc(t('lb_req_cancel'))}</button>` : ''}</div>`; }).join('')
        : `<p class="muted small">${esc(t('lb_mine_reqs_none'))}</p>`}</div>
    ${past.length ? `<details class="card lb-card mt"><summary>${esc(t('lb_mine_past'))} · ${past.length}</summary><div class="mt">${past.map(loanRow).join('')}</div></details>` : ''}`;
  $('view').querySelectorAll('[data-cancel]').forEach(x => { x.onclick = () => act(x, () => rpc('lib_request_set', { p_id: +x.dataset.cancel, p_status: 'cancelled' }), t('lb_req_cancelled')); });
}

/* ---------------- statistics (librarian) ---------------- */
function viewStats() {
  const live = BOOKS.filter(b => !b.archived);
  const copies = live.reduce((s, b) => s + (b.copies || 0), 0);
  const out = LOANS.filter(l => l.status === 'out').length, late = LOANS.filter(isLate).length;
  const month = localDay().slice(0, 7);
  const thisMonth = LOANS.filter(l => l.issued_on.startsWith(month));
  const readers = new Set(thisMonth.map(l => l.student_id || l.profile_id || l.borrower_name)).size;
  const lost = LOANS.filter(l => l.status === 'lost').length;
  const count = (arr, key) => { const m = {}; arr.forEach(x => { const k = key(x); if (k) m[k] = (m[k] || 0) + 1; }); return Object.entries(m).sort((a, b) => b[1] - a[1]); };
  const topBooks = count(LOANS, l => l.book_id).slice(0, 10).map(([id, n]) => [bookById(+id)?.title || '—', n]);
  const byClass = count(LOANS.filter(l => l.student_id), l => l.borrower_class).slice(0, 20);
  const byCat = count(live, b => (b.category || '').trim() || t('lb_no_cat')).slice(0, 12);
  const byMonth = []; { const d = new Date(); d.setDate(1); for (let i = 0; i < 6; i++) { const k = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0'); byMonth.unshift([monShort(d.getMonth()) + ' ' + String(d.getFullYear()).slice(2), LOANS.filter(l => l.issued_on.startsWith(k)).length]); d.setMonth(d.getMonth() - 1); } }
  const bars = (rows, cls = '') => { const max = Math.max(1, ...rows.map(r => r[1])); return rows.length ? `<div class="lb-bars ${cls}">${rows.map(([k, n]) => `<div class="lb-bar"><span class="lb-bar-k">${esc(k)}</span><span class="lb-bar-t"><i style="width:${Math.round(n / max * 100)}%"></i></span><b>${n}</b></div>`).join('')}</div>` : `<p class="muted small">${esc(t('lb_no_data'))}</p>`; };
  const tile = (ic, k, v, c = '') => `<div class="card stat"><div class="ic ${c}">${icon(ic, 22)}</div><div><div class="k">${esc(t(k))}</div><div class="v">${v}</div></div></div>`;
  $('view').innerHTML = `<div class="lb-tiles">
      ${tile('book', 'lb_st_titles', live.length)}${tile('file', 'lb_st_copies', copies)}${tile('arrowRight', 'lb_st_out', out, 'gold')}
      ${tile('alert', 'lb_st_late', late, late ? 'red' : 'green')}${tile('users', 'lb_st_readers', readers)}${tile('chart', 'lb_st_month', thisMonth.length)}</div>
    <div class="lb-two mt">
      <div class="card"><div class="card-h"><h2>${icon('chart', 18)} ${esc(t('lb_st_by_month'))}</h2></div>${bars(byMonth)}</div>
      <div class="card"><div class="card-h"><h2>${icon('star', 18)} ${esc(t('lb_st_top'))}</h2></div>${bars(topBooks)}</div>
      <div class="card"><div class="card-h"><h2>${icon('users', 18)} ${esc(t('lb_st_classes'))}</h2></div>${bars(byClass)}</div>
      <div class="card"><div class="card-h"><h2>${icon('book', 18)} ${esc(t('lb_st_cats'))}</h2></div>${bars(byCat)}</div>
    </div>
    <p class="muted small mt">${esc(t('lb_st_lost', { n: lost }))}</p>`;
}

/* ---------------- librarians (admin) ---------------- */
function viewStaff() {
  $('view').innerHTML = `<div class="card lb-card"><div class="card-h"><h2>${icon('shield', 18)} ${esc(t('lb_staff_t'))}</h2></div>
    <p class="muted small">${esc(t('lb_staff_p'))}</p>
    <div class="lb-staff">${STAFF.length ? STAFF.map(s => `<div class="lb-mine">${icon('user', 18)}<span><b>${esc(NAMES[s.profile_id]?.full_name || '—')}</b><small class="muted">${esc(t('lb_since', { d: fmtDate(s.created_at) }))}</small></span>
      <button type="button" class="btn sm danger" data-rm="${s.profile_id}">${esc(t('lb_staff_rm'))}</button></div>`).join('') : `<p class="muted">${esc(t('lb_staff_none'))}</p>`}</div>
    <label class="mt">${esc(t('lb_staff_add'))}</label><input id="sQ" type="search" placeholder="${esc(t('lb_staff_ph'))}" autocomplete="off"><div class="lb-res" id="sRes"></div></div>`;
  $('view').querySelectorAll('[data-rm]').forEach(x => { x.onclick = async () => {
    if (!(await ask(t('lb_staff_rm_q', { x: NAMES[x.dataset.rm]?.full_name || '' }), { danger: true }))) return;
    act(x, async () => { const { error } = await sb.from('library_staff').delete().eq('profile_id', x.dataset.rm); if (error) throw error; }, t('saved'));
  }; });
  let tm;
  $('sQ').oninput = (e) => {
    clearTimeout(tm); const q = e.target.value.trim();
    if (q.length < 2) { $('sRes').innerHTML = ''; return; }
    tm = setTimeout(async () => {
      const { data } = await sb.rpc('lib_readers', { q });
      const staff = (data || []).filter(x => x.kind === 'staff' && !STAFF.some(s => s.profile_id === x.id));
      $('sRes').innerHTML = staff.map(x => `<button type="button" data-add="${x.id}"><b>${esc(x.name)}</b></button>`).join('') || `<p class="small muted">${esc(t('lb_nobody'))}</p>`;
      $('sRes').querySelectorAll('[data-add]').forEach(b => { b.onclick = () => act(b, async () => {
        const { error } = await sb.from('library_staff').insert({ profile_id: b.dataset.add, added_by: ME.user.id }); if (error) throw error;
      }, t('lb_staff_added')); });
    }, 220);
  };
}

/* ---------------- import (Excel / CSV / pasted table) ---------------- */
const IMP_COLS = {
  title: ['title', 'name', 'nomi', 'kitob nomi', 'kitob', 'ati', 'kitap ati', 'kitap', 'название', 'наименование', 'книга'],
  author: ['author', 'authors', 'muallif', 'avtor', 'avtori', 'автор', 'авторы'],
  isbn: ['isbn'],
  publisher: ['publisher', 'nashriyot', 'baspa', 'издательство'],
  pub_year: ['year', 'yil', 'jil', 'nashr yili', 'shiqqan jili', 'год', 'год издания'],
  lang: ['language', 'lang', 'til', 'tili', 'язык'],
  category: ['category', 'subject', 'fan', 'predmet', 'kategoriya', 'turkum', 'bolim', 'tur', 'категория', 'предмет', 'раздел'],
  grade: ['grade', 'sinf', 'klass', 'класс'],
  shelf: ['shelf', 'javon', 'tokcha', 'polka', 'sore', 'полка'],
  copies: ['copies', 'count', 'qty', 'nusxa', 'soni', 'dana', 'sani', 'nusxasi', 'количество', 'экземпляры', 'кол-во'],
  inv_no: ['inventory', 'inv', 'inv no', 'inventar', 'inventar raqami', 'инвентарный номер', 'инв'],
  description: ['description', 'izoh', 'tusindirme', 'описание', 'note', 'notes']
};
const ORDER = ['title', 'author', 'isbn', 'pub_year', 'lang', 'category', 'grade', 'shelf', 'copies'];
function langOf(v) {
  const s = norm(v);
  if (!s) return 'uz';
  if (/qaraq|karak|kaa|кара/.test(s)) return 'kaa';
  if (/^uz|ozbek|uzbek|узб/.test(s)) return 'uz';
  if (/^ru|rus|рус/.test(s)) return 'ru';
  if (/^en|ingl|engl|англ/.test(s)) return 'en';
  return 'other';
}
function parseTable(rows) {   // rows: array of arrays (first row may be a header)
  rows = rows.map(r => r.map(c => String(c ?? '').trim())).filter(r => r.some(Boolean));
  if (!rows.length) return [];
  const head = rows[0].map(h => norm(h).replace(/[^\p{L}\p{N} ]/gu, ' ').replace(/\s+/g, ' ').trim());
  const map = {};
  head.forEach((h, i) => { for (const [k, al] of Object.entries(IMP_COLS)) if (!(k in map) && al.map(norm).includes(h)) map[k] = i; });
  const hasHead = 'title' in map;
  if (!hasHead) ORDER.forEach((k, i) => { map[k] = i; });
  const ck = (s) => { let h = 0; for (const ch of s) h = (Math.imul(h, 31) + ch.charCodeAt(0)) | 0; return (h >>> 0).toString(36); };
  return rows.slice(hasHead ? 1 : 0).map(r => {
    const g = (k) => (k in map ? r[map[k]] || '' : '');
    const title = g('title').slice(0, 300);
    if (!title) return null;
    const isbn = g('isbn').replace(/[^0-9Xx]/g, '').slice(0, 20) || null;
    const author = g('author').slice(0, 200) || null;
    const y = parseInt(g('pub_year'), 10), c = parseInt(g('copies'), 10);
    return { title, author, isbn, publisher: g('publisher').slice(0, 200) || null, pub_year: y >= 1800 && y <= 2100 ? y : null,
      lang: langOf(g('lang')), category: g('category').slice(0, 60) || null, grade: g('grade').slice(0, 20) || null,
      shelf: g('shelf').slice(0, 40) || null, copies: c >= 0 && c <= 9999 ? c : 1, inv_no: g('inv_no').slice(0, 200) || null,
      description: g('description').slice(0, 2000) || null,
      import_key: 'imp:' + ck(norm(title) + '|' + norm(author) + '|' + (isbn || '')) };
  }).filter(Boolean);
}
const XLSXJS = 'https://cdn.jsdelivr.net/npm/xlsx@0.18.5/dist/xlsx.full.min.js';
async function readSheetFile(f) {
  if (!window.XLSX) await new Promise((ok, no) => { const s = document.createElement('script'); s.src = XLSXJS; s.onload = ok; s.onerror = no; document.head.appendChild(s); });
  const wb = XLSX.read(await f.arrayBuffer(), { type: 'array' });
  return XLSX.utils.sheet_to_json(wb.Sheets[wb.SheetNames[0]], { header: 1, defval: '', raw: false });
}
function importDlg() {
  let rows = [];
  const d = dlg(`<div class="lb-dlg-in lb-form"><h2>${esc(t('lb_imp_t'))}</h2>
    <p class="muted small">${esc(t('lb_imp_p'))}</p>
    <p class="small"><button type="button" class="lb-link" id="mTpl">${icon('download', 14)} ${esc(t('lb_imp_tpl'))}</button></p>
    <label>${esc(t('lb_imp_file'))}</label><input type="file" id="mFile" accept=".xlsx,.xls,.csv,.ods">
    <label class="mt">${esc(t('lb_imp_paste'))}</label><textarea id="mPaste" rows="5" placeholder="${esc(t('lb_imp_paste_ph'))}"></textarea>
    <div id="mPrev" class="mt"></div>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button type="button" class="btn" id="mGo" disabled>${esc(t('lb_import'))}</button></div></div>`);
  const show = () => {
    const known = new Set(BOOKS.map(b => b.import_key));
    const fresh = rows.filter(r => !known.has(r.import_key));
    $('mPrev').innerHTML = rows.length ? `<p><b>${esc(t('lb_imp_found', { n: rows.length }))}</b>${rows.length - fresh.length ? ` · <span class="muted">${esc(t('lb_imp_skip', { n: rows.length - fresh.length }))}</span>` : ''}</p>
      <div class="table-wrap lb-imp-t"><table><thead><tr><th>${esc(t('lb_f_title'))}</th><th>${esc(t('lb_f_author'))}</th><th>${esc(t('lb_f_lang'))}</th><th>${esc(t('lb_f_copies'))}</th></tr></thead>
      <tbody>${rows.slice(0, 8).map(r => `<tr><td>${esc(r.title)}</td><td>${esc(r.author || '')}</td><td>${esc(langName(r.lang))}</td><td>${r.copies}</td></tr>`).join('')}</tbody></table></div>
      ${rows.length > 8 ? `<p class="muted small">… +${rows.length - 8}</p>` : ''}` : '';
    $('mGo').disabled = !fresh.length;
  };
  $('mTpl').onclick = () => downloadXlsx('Kitapxana shablon.xlsx', [{ name: 'Kitaplar', widths: [36, 26, 16, 8, 12, 18, 8, 10, 8],
    rows: [['Title', 'Author', 'ISBN', 'Year', 'Language', 'Category', 'Grade', 'Shelf', 'Copies'],
      ['Algebra 7-klass', 'Sh. Alimov', '9789943000000', 2022, 'uz', t('lb_c_textbook'), '7', 'A-3', 25]] }]);
  $('mFile').onchange = async (e) => {
    const f = e.target.files[0]; if (!f) return;
    try { rows = parseTable(await readSheetFile(f)); show(); if (!rows.length) toast(t('lb_imp_empty'), 'err'); }
    catch (err) { toast(niceError(err), 'err'); }
  };
  $('mPaste').oninput = (e) => {
    const txt = e.target.value;
    const sep = txt.includes('\t') ? '\t' : (txt.split('\n')[0].split(';').length > txt.split('\n')[0].split(',').length ? ';' : ',');
    rows = parseTable(txt.split(/\r?\n/).map(l => l.split(sep).map(c => c.replace(/^"|"$/g, ''))));
    show();
  };
  $('mGo').onclick = async () => {
    const known = new Set(BOOKS.map(b => b.import_key));
    const seen = new Set();
    const todo = rows.filter(r => !known.has(r.import_key) && !seen.has(r.import_key) && seen.add(r.import_key));
    const btn = $('mGo'); btn.disabled = true;
    let done = 0;
    try {
      for (let i = 0; i < todo.length; i += 200) {
        const { error } = await sb.from('library_books').upsert(todo.slice(i, i + 200), { onConflict: 'import_key', ignoreDuplicates: true });
        if (error) throw error;
        done += Math.min(200, todo.length - i);
        btn.textContent = `${done} / ${todo.length}`;
      }
      toast(t('lb_imp_ok', { n: done }));
      d.close(); await reload();
    } catch (err) { toast(errText(err), 'err'); btn.disabled = false; btn.textContent = t('lb_import'); }
  };
}

/* ---------------- Excel ---------------- */
function exportXlsx() {
  const books = BOOKS.filter(b => !b.archived).sort((a, b) => a.title.localeCompare(b.title));
  const sheets = [
    { name: t('lb_x_books'), widths: [40, 28, 16, 8, 12, 18, 8, 10, 8, 8, 24], rows: [[t('lb_f_title'), t('lb_f_author'), 'ISBN', t('lb_f_year'), t('lb_f_lang'), t('lb_f_cat'), t('lb_f_grade'), t('lb_f_shelf'), t('lb_f_copies'), t('lb_x_free'), t('lb_f_inv')],
      ...books.map(b => [b.title, b.author || '', b.isbn || '', b.pub_year || '', langName(b.lang), b.category || '', b.grade || '', b.shelf || '', b.copies, free(b), b.inv_no || ''])] },
    { name: t('lb_x_out'), widths: [40, 30, 8, 12, 12, 10], rows: [[t('lb_f_book'), t('lb_f_reader'), t('lb_x_class'), t('lb_x_out_on'), t('lb_f_due'), t('lb_x_late')],
      ...LOANS.filter(l => l.status === 'out').sort((a, b) => a.due_on.localeCompare(b.due_on)).map(l => [bookById(l.book_id)?.title || '', l.borrower_name, l.borrower_class || '', l.issued_on, l.due_on, isLate(l) ? daysBetween(l.due_on, localDay()) : ''])] },
    { name: t('lb_x_all'), widths: [40, 30, 8, 12, 12, 12, 10], rows: [[t('lb_f_book'), t('lb_f_reader'), t('lb_x_class'), t('lb_x_out_on'), t('lb_f_due'), t('lb_x_back'), t('lb_x_status')],
      ...LOANS.map(l => [bookById(l.book_id)?.title || '', l.borrower_name, l.borrower_class || '', l.issued_on, l.due_on, l.returned_on || '', t('lb_s_' + l.status)])] }
  ];
  downloadXlsx('Kitapxana ' + localDay() + '.xlsx', sheets);
}
