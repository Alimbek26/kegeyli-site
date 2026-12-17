// Seminars of the Professional Development Day (seminars.html, sql/101). Labels in seminars-i18n.js (prefix sem_), styles sem-.
// Managers (admins, the director) keep the schedule and attendance; a trainer writes topic, description and files of the own seminar;
// other staff read. All rules live in the database; the page only mirrors them.
// Views: #  schedule · #s<id> one seminar · #my · #people (managers)
const $ = (id) => document.getElementById(id);
let ME = null, HOME = null, S = null, YEAR = null, FIND = '', ALL = false, SORT = 'name', dirty = false, lastHash = location.hash;
const fill = (s, v) => Object.entries(v).reduce((a, [k, x]) => a.split('{' + k + '}').join(x), s);
const tf = (k, v) => fill(t(k), v);
const norm = (s) => String(s || '').normalize('NFD').replace(/[̀-ͯ‘’ʻʼ'`]/g, '').replace(/ı/g, 'i').toLowerCase().trim();
const inLang = (s, k) => (LANG !== 'kaa' && s[k + '_tr']?.[LANG]) || s[k] || '';
const held = (s) => !s.cancelled && (s.held_on < HOME.today || (s.held_on === HOME.today && s.count > 0));
const isPast = (s) => s.held_on < HOME.today || held(s);
const counted = (s) => held(s) && s.count > 0;                       // attendance was entered
const ofYear = () => HOME.seminars.filter(s => s.year === YEAR);
const trainers = (s) => s.trainers.map(x => nameCase(x.name)).join(', ');
const canWrite = (s) => HOME.manage || s.lead;
const dayLong = (s) => { const d = new Date(s.held_on + 'T00:00:00'); return `${fmtDate(s.held_on)}, ${WEEKDAYS[LANG][d.getDay()]}, ${s.held_at}`; };

function errText(e) {
  const m = String(e?.message || e || '');
  const hit = [['no rights', 'rights'], ['not found', 'found'], ['date', 'date'], ['sunday', 'sunday'], ['trainer', 'trainer'], ['marked', 'marked'], ['future', 'future'], ['cancelled', 'cancelled']]
    .find(([k]) => m.includes('sem: ' + k));
  return hit ? t('sem_e_' + hit[1]) : niceError(e);
}
async function call(fn, args) { const { data, error } = await sb.rpc(fn, args); if (error) throw error; return data; }

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (!isStaff(ME.profile) || !requireFeature('seminars')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('sem_title', ME.profile);
  window.addEventListener('hashchange', async () => {
    if (location.hash === lastHash) return;
    if (dirty && !await ask(t('sem_leave'), { danger: false })) { history.replaceState(null, '', lastHash || location.pathname); return; }
    dirty = false; lastHash = location.hash; await route(); window.scrollTo(0, 0);
  });
  window.addEventListener('beforeunload', (e) => { if (dirty) e.preventDefault(); });
  route();
})();

async function route() {
  try {
    await MARK.wait();
    HOME = await call('sem_home');
    const years = [...new Set(HOME.seminars.map(s => s.year))].sort();
    if (!years.includes(YEAR)) YEAR = years.filter(y => HOME.seminars.some(s => s.year === y && s.held_on <= HOME.today)).pop() || years[0] || null;
    const id = location.hash.match(/^#s(\d+)$/)?.[1];
    S = id ? HOME.seminars.find(s => s.id === +id) : null;
    if (id && !S) throw new Error('sem: not found');
    if (S) return viewOne();
    if (location.hash === '#my') return viewMy();
    if (location.hash === '#people' && HOME.manage) return viewPeople();
    viewList();
  } catch (e) {
    $('view').innerHTML = `<div class="card">${emptyState('alert', errText(e))}<p class="sem-center"><a class="btn ghost" href="#">${esc(t('sem_back'))}</a></p></div>`;
  }
}

/* ---------- shared pieces ---------- */
function head(tab) {
  const years = [...new Set(HOME.seminars.map(s => s.year))].sort().reverse();
  const tabs = [['', 'all'], ['#my', 'my'], ...(HOME.manage ? [['#people', 'people']] : [])];
  return `<div class="sem-head"><div><h1>${esc(t('sem_title'))}</h1><p class="muted">${esc(t('sem_sub'))}</p></div>
    <div class="sem-acts">${years.length > 1 ? `<select id="semYear" aria-label="${esc(t('sem_year'))}">${years.map(y => `<option value="${esc(y)}"${y === YEAR ? ' selected' : ''}>${esc(y.replace('-', '–'))}</option>`).join('')}</select>` : ''}
    ${HOME.manage ? `<button type="button" class="btn" id="semNew">${icon('plus', 17)} ${esc(t('sem_new'))}</button>` : ''}</div></div>
    <nav class="sem-tabs" aria-label="${esc(t('sem_title'))}">${tabs.map(([h, k]) => `<a href="${h || '#'}"${k === tab ? ' class="on" aria-current="page"' : ''}>${esc(t('sem_tab_' + k))}</a>`).join('')}</nav>`;
}
function wireHead() {
  if ($('semYear')) $('semYear').onchange = (e) => { YEAR = e.target.value; ALL = false; route(); };
  if ($('semNew')) $('semNew').onclick = () => editDlg(null);
}
const dateBox = (s) => { const d = new Date(s.held_on + 'T00:00:00');
  return `<time class="sem-day" datetime="${esc(s.held_on)}"><b>${d.getDate()}</b><span>${esc(MONTHS[LANG][d.getMonth()].slice(0, 3))}</span></time>`; };
const badge = (kind, text) => `<span class="sem-badge sem-b-${kind}">${esc(text)}</span>`;
function badges(s) {
  const b = [];
  if (s.cancelled) return badge('off', t('sem_cancelled'));
  if (s.lead) b.push(badge('lead', t(held(s) ? 'sem_youled' : 'sem_youlead')));
  if (s.mine && !s.lead) b.push(badge('ok', t('sem_youcame')));
  if (s.count) b.push(badge('n', tf('sem_n', { n: s.count })));
  else if (HOME.manage && s.held_on < HOME.today) b.push(badge('warn', t('sem_noatt')));
  if (s.files.length) b.push(badge('n', tf('sem_files_n', { n: s.files.length })));
  return b.join('');
}
const topicHtml = (s) => (inLang(s, 'topic') ? esc(inLang(s, 'topic')) : `<span class="sem-tba">${esc(t('sem_tba'))}</span>`);
const row = (s) => `<a class="sem-row${s.cancelled ? ' off' : ''}" href="#s${s.id}">${dateBox(s)}<span class="sem-row-t"><b>${topicHtml(s)}</b><small>${esc([trainers(s), s.trainers[0]?.role].filter(Boolean).join(' · '))}</small></span><span class="sem-bs">${badges(s)}</span></a>`;
const listCard = (l) => `<div class="card sem-list">${l.map(row).join('')}</div>`;

/* ---------- schedule ---------- */
function viewList() {
  const list = ofYear(), next = list.find(s => !s.cancelled && !isPast(s));
  $('view').innerHTML = `${head('all')}
    ${next ? `<section class="card sem-next">${dateBox(next)}<div class="sem-next-t"><p class="sem-kick">${esc(t(next.held_on === HOME.today ? 'sem_todaylbl' : 'sem_next'))}</p><h2>${topicHtml(next)}</h2><p>${esc(trainers(next))}</p><p class="muted">${esc(dayLong(next))}</p></div>
      <a class="btn${canWrite(next) && !next.topic ? '' : ' ghost'}" href="#s${next.id}">${esc(t(canWrite(next) && !next.topic ? 'sem_write' : 'sem_open'))}</a></section>` : ''}
    <input id="semFind" type="search" class="sem-find" value="${esc(FIND)}" aria-label="${esc(t('sem_find'))}" placeholder="${esc(t('sem_find'))}"><div id="semList"></div>`;
  wireHead();
  const draw = () => {
    const q = norm(FIND), ok = list.filter(s => !q || norm([trainers(s), s.topic, inLang(s, 'topic')].join(' ')).includes(q));
    const up = ok.filter(s => !isPast(s) && (q || s !== next)), past = ok.filter(isPast).reverse(), cut = ALL || q ? up : up.slice(0, 6);
    $('semList').innerHTML = (up.length ? `<h2 class="sem-h">${esc(t('sem_up'))} <span>${up.length}</span></h2>${listCard(cut)}${cut.length < up.length ? `<p class="sem-center"><button type="button" class="btn ghost" id="semAll">${esc(tf('sem_show', { n: up.length }))}</button></p>` : ''}` : '')
      + (past.length ? `<h2 class="sem-h">${esc(t('sem_past'))} <span>${past.length}</span></h2>${listCard(past)}` : '')
      || `<div class="card">${emptyState('calendar', t('sem_none'))}</div>`;
    if ($('semAll')) $('semAll').onclick = () => { ALL = true; draw(); };
  };
  draw();
  $('semFind').oninput = (e) => { FIND = e.target.value; draw(); };
}

/* ---------- my seminars ---------- */
function viewMy() {
  if (!HOME.me) { $('view').innerHTML = head('my') + `<div class="card">${emptyState('user', t('sem_my_nolink'))}</div>`; return wireHead(); }
  const l = ofYear(), led = l.filter(s => s.lead && held(s)), base = l.filter(s => counted(s) && !s.lead), came = base.filter(s => s.mine), next = l.find(s => s.lead && !s.cancelled && !isPast(s));
  const block = (title, list) => `<h2 class="sem-h">${esc(title)} <span>${list.length}</span></h2>${list.length ? listCard(list) : `<div class="card"><p class="muted sem-nil">${esc(t('sem_my_none'))}</p></div>`}`;
  $('view').innerHTML = `${head('my')}<div class="sem-stats">
      <div class="card"><b>${led.length}</b><span>${esc(t('sem_my_led'))}</span></div>
      <div class="card"><b>${came.length}<small> / ${base.length}</small></b><span>${esc(t('sem_my_came'))}</span></div>
      ${next ? `<a class="card" href="#s${next.id}"><b class="sem-date">${esc(fmtDate(next.held_on))}</b><span>${esc(t('sem_my_next'))}</span></a>` : `<div class="card"><b class="sem-date">${esc(t('sem_nonext'))}</b><span>${esc(t('sem_my_next'))}</span></div>`}</div>
    <p class="muted sem-small">${esc(tf('sem_count_help', { n: l.filter(counted).length }))}</p>
    ${block(t('sem_my_led'), led.slice().reverse())}${block(t('sem_my_came'), came.slice().reverse())}`;
  wireHead();
}

/* ---------- totals by person (managers) ---------- */
function totals() {
  const l = ofYear(), cnt = l.filter(counted);
  return HOME.people.map(p => {
    const leads = (s) => s.trainers.some(x => x.slug === p.slug), base = cnt.filter(s => !leads(s));
    return { ...p, led: l.filter(s => held(s) && leads(s)).length, came: base.filter(s => s.came.includes(p.slug)).length, of: base.length, next: l.find(s => leads(s) && !s.cancelled && !isPast(s)) };
  });
}
function viewPeople() {
  const all = totals(); let q = '';
  $('view').innerHTML = `${head('people')}<p class="muted sem-small">${esc(tf('sem_count_help', { n: ofYear().filter(counted).length }))}</p>
    <div class="sem-tools"><input id="semPF" type="search" aria-label="${esc(t('sem_att_find'))}" placeholder="${esc(t('sem_att_find'))}">
      <label for="semSort">${esc(t('sem_sort'))}</label><select id="semSort">${['name', 'low'].map(k => `<option value="${k}"${SORT === k ? ' selected' : ''}>${esc(t('sem_s_' + k))}</option>`).join('')}</select></div>
    <div class="card sem-tablecard"><table class="sem-table"><thead><tr><th scope="col">${esc(t('sem_c_name'))}</th><th scope="col" class="num">${esc(t('sem_c_led'))}</th><th scope="col">${esc(t('sem_c_came'))}</th><th scope="col">${esc(t('sem_c_next'))}</th></tr></thead><tbody id="semTB"></tbody></table></div>`;
  wireHead();
  const draw = () => {
    const rate = (p) => (p.of ? p.came / p.of : 2);
    const l = all.filter(p => !q || norm(p.name + ' ' + (p.role || '')).includes(q)).sort((a, b) => (SORT === 'low' ? rate(a) - rate(b) : 0) || a.name.localeCompare(b.name));
    $('semTB').innerHTML = l.map(p => `<tr><td><b>${esc(nameCase(p.name))}</b><small>${esc(p.role || '')}</small></td><td class="num" data-l="${esc(t('sem_c_led'))}">${p.led}</td>
      <td data-l="${esc(t('sem_c_came'))}">${p.of ? `<span class="sem-rate"><i aria-hidden="true"><s style="width:${p.came / p.of * 100}%"></s></i>${p.came} / ${p.of}</span>` : '—'}</td>
      <td data-l="${esc(t('sem_c_next'))}">${p.next ? `<a href="#s${p.next.id}">${esc(fmtDate(p.next.held_on))}</a>` : '—'}</td></tr>`).join('') || `<tr><td colspan="4">${esc(t('sem_none'))}</td></tr>`;
  };
  draw();
  $('semPF').oninput = (e) => { q = norm(e.target.value); draw(); };
  $('semSort').onchange = (e) => { SORT = e.target.value; draw(); };
}

/* ---------- one seminar ---------- */
const fileRow = (f, i, edit) => `<div class="file-chip">${isR2(f.path) ? `<button type="button" class="fc-open" data-open="${esc(f.path)}" data-name="${esc(f.name)}">` : `<a class="fc-open" href="${esc(/^https:\/\//.test(f.path) ? f.path : '#')}" target="_blank" rel="noopener">`}
    <span class="fc-ic ${fileIconName(f)}">${icon(fileIconName(f) === 'image' ? 'image' : 'file', 18)}</span><span class="fc-name">${esc(f.name)}</span><span class="fc-size">${f.size ? fmtSize(f.size) : ''}</span>${isR2(f.path) ? '</button>' : '</a>'}
    ${edit ? `<button type="button" class="iconbtn sm" data-rmf="${i}" aria-label="${esc(t('delete'))}: ${esc(f.name)}" title="${esc(t('delete'))}">${icon('x', 15)}</button>` : ''}</div>`;

function viewOne() {
  const w = canWrite(S) && !S.cancelled, people = new Map((HOME.people || []).map(p => [p.slug, p]));
  const noacc = HOME.manage && !S.cancelled ? S.trainers.filter(x => people.get(x.slug)?.account === false) : [];
  $('view').innerHTML = `<a class="sem-backl" href="#">${icon('arrowLeft', 16)} ${esc(t('sem_back'))}</a>
    <div class="sem-head"><div class="sem-one">${dateBox(S)}<div><h1 id="semH">${topicHtml(S)}</h1><p>${S.trainers.map(x => `<b>${esc(nameCase(x.name))}</b>${x.role ? ` · ${esc(x.role)}` : ''}`).join('<br>')}</p><p class="muted">${esc(dayLong(S))}</p><p class="sem-bs" id="semBs">${badges(S)}</p></div></div>
      ${HOME.manage ? `<button type="button" class="btn ghost" id="semEdit">${icon('edit', 17)} ${esc(t('sem_edit'))}</button>` : ''}</div>
    ${noacc.map(x => `<p class="sem-note">${esc(tf('sem_noacc', { x: nameCase(x.name) }))}</p>`).join('')}
    <div class="${HOME.manage && !S.cancelled ? 'sem-cols' : ''}"><div>
      <section class="card sem-card"><h2>${esc(t('sem_about_h'))}</h2>
      ${w ? `<form id="semForm" novalidate><div><label for="semTopic">${esc(t('sem_topic'))}</label><input id="semTopic" maxlength="300" value="${esc(S.topic)}">${S.topic_tr ? `<p class="muted sem-small">${esc(t('sem_tr_note'))}</p>` : ''}</div>
        <div><label for="semAbout">${esc(t('sem_about'))}</label><textarea id="semAbout" rows="6" maxlength="3000" placeholder="${esc(t('sem_about_ph'))}">${esc(S.about)}</textarea></div>
        <p class="muted sem-small">${icon('globe', 14)} ${esc(t('sem_public_note'))}</p>
        <div><button type="submit" class="btn" id="semSave">${esc(t('sem_save'))}</button></div></form>`
      : `<p class="${S.about ? 'sem-pre' : 'muted'}">${esc(inLang(S, 'about') || t('sem_noabout'))}</p>`}</section>
      <section class="card sem-card"><h2>${esc(t('sem_files'))}</h2><div id="semFiles"></div>
      ${w ? `<div><input type="file" id="semFile" multiple hidden accept=".pdf,.ppt,.pptx,.doc,.docx,.xls,.xlsx,.jpg,.jpeg,.png,.webp,.zip,.mp4"><button type="button" class="btn ghost" id="semUp">${icon('upload', 17)} <span>${esc(t('sem_addfile'))}</span></button> <span class="muted sem-small">${esc(t('sem_max'))}</span></div>` : ''}</section></div>
      ${HOME.manage && !S.cancelled ? `<section class="card sem-card" id="semAtt"></section>` : ''}</div>
    ${HOME.manage ? `<div class="sem-foot">${S.cancelled ? `<button type="button" class="btn ghost" id="semBack">${esc(t('sem_restore'))}</button>` : `<button type="button" class="btn ghost" id="semOff">${icon('calOff', 17)} ${esc(t('sem_cancel'))}</button>`}
      ${S.count ? '' : `<button type="button" class="btn danger" id="semDel">${icon('trash', 17)} ${esc(t('sem_del'))}</button>`}</div>` : ''}`;
  drawFiles(w);
  if (w) {
    const f = $('semForm'), id = S.id;
    f.oninput = () => { dirty = true; };
    f.onsubmit = async (e) => {
      e.preventDefault(); const b = $('semSave'), p = {}, a = $('semTopic').value.trim(), c = $('semAbout').value.trim();
      if (a !== (S.topic || '')) p.topic = a;
      if (c !== (S.about || '')) p.about = c;
      b.disabled = true;
      try { if (Object.keys(p).length) await call('sem_save', { p_id: id, p }); dirty = false; toast(t('sem_saved')); await route(); } catch (x) { b.disabled = false; toast(errText(x), 'err'); }
    };
    $('semUp').onclick = () => $('semFile').click();
    $('semFile').onchange = async (e) => {
      const list = [...e.target.files]; e.target.value = ''; if (!list.length) return;
      if (S.files.length + list.length > 10) return toast(t('sem_max'), 'err');
      const b = $('semUp'), s = S; b.disabled = true; b.querySelector('span').textContent = t('sem_uploading');
      const up = await uploadFiles('seminars', list);
      try { if (up.length) { await call('sem_save', { p_id: s.id, p: { files: [...s.files, ...up] } }); s.files.push(...up); toast(t('sem_saved')); } } catch (x) { removeFiles(up.map(y => y.path)); toast(errText(x), 'err'); }
      if (S === s && b.isConnected) { b.disabled = false; b.querySelector('span').textContent = t('sem_addfile'); drawFiles(w); $('semBs').innerHTML = badges(S); }
    };
  }
  if (!HOME.manage) return;
  $('semEdit').onclick = () => editDlg(S);
  if (!S.cancelled) drawAtt();
  const act = async (fn, args, go) => { try { await MARK.wait(); await call(fn, args); dirty = false; if (go) location.hash = ''; else route(); } catch (e) { toast(errText(e), 'err'); } };
  if ($('semOff')) $('semOff').onclick = async () => { if (await ask(t('sem_cancel_q'), { danger: true, ok: t('sem_cancel') })) act('sem_save', { p_id: S.id, p: { cancelled: true } }); };
  if ($('semBack')) $('semBack').onclick = () => act('sem_save', { p_id: S.id, p: { cancelled: false } });
  if ($('semDel')) $('semDel').onclick = async () => { if (await ask(t('sem_del_q'), { danger: true, ok: t('sem_del') })) act('sem_delete', { p_id: S.id }, true); };
}
function drawFiles(edit) {
  $('semFiles').innerHTML = S.files.map((f, i) => fileRow(f, i, edit)).join('') || `<p class="muted sem-nil">${esc(t('sem_nofiles'))}</p>`;
  $('semFiles').querySelectorAll('[data-rmf]').forEach(b => { b.onclick = async () => {
    const s = S, f = s.files[+b.dataset.rmf]; if (!await ask(t('sem_rmfile'), { danger: true })) return;
    const left = s.files.filter(x => x !== f);
    try { await call('sem_save', { p_id: s.id, p: { files: left } }); s.files = left; if (isR2(f.path)) removeFiles([f.path]); drawFiles(edit); $('semBs').innerHTML = badges(S); } catch (e) { toast(errText(e), 'err'); }
  }; });
}

/* ---------- attendance: every tap is sent in order; a refused one is taken back ---------- */
const MARK = (() => { let chain = Promise.resolve(); return { add: (run) => (chain = chain.then(run)), wait: () => chain }; })();
function drawAtt() {
  const box = $('semAtt');
  if (S.held_on > HOME.today) { box.innerHTML = `<h2>${esc(t('sem_att'))}</h2><p class="muted sem-nil">${esc(t('sem_att_wait'))}</p>`; return; }
  box.innerHTML = `<h2>${esc(t('sem_att'))}</h2><p class="sem-big" role="status"><b id="semCnt"></b> ${esc(tf('sem_of', { n: HOME.people.length }))}</p><p class="muted sem-small">${esc(t('sem_att_help'))}</p>
    <input id="semAF" type="search" aria-label="${esc(t('sem_att_find'))}" placeholder="${esc(t('sem_att_find'))}"><div id="semPeople"></div>
    <div><label for="semGuests">${esc(t('sem_guests'))}</label><input id="semGuests" maxlength="1000" placeholder="${esc(t('sem_guests_ph'))}" value="${esc(S.guests)}"></div>`;
  const s = S, count = () => { s.count = s.came.length; if (S === s && $('semCnt')) { $('semCnt').textContent = s.count; $('semBs').innerHTML = badges(s); if ($('semDel')) $('semDel').hidden = s.count > 0; } };
  const draw = (q = '') => {
    $('semPeople').innerHTML = HOME.people.filter(p => !q || norm(p.name + ' ' + (p.role || '')).includes(q)).map(p => { const on = s.came.includes(p.slug), led = s.trainers.some(x => x.slug === p.slug);
      return `<button type="button" class="sem-person" data-s="${esc(p.slug)}" aria-pressed="${on}"><span><b>${esc(nameCase(p.name))}</b><small>${esc(led ? t('sem_trainer') : p.role || '')}</small></span>${badge(on ? 'ok' : 'n', t(on ? 'sem_came' : 'sem_notmarked'))}</button>`; }).join('') || `<p class="muted">${esc(t('sem_none'))}</p>`;
    $('semPeople').querySelectorAll('button').forEach(b => { b.onclick = () => {
      const slug = b.dataset.s, on = !s.came.includes(slug);
      const set = (v) => { s.came = v ? [...new Set([...s.came, slug])] : s.came.filter(x => x !== slug); count();
        const el = document.querySelector(`.sem-person[data-s="${slug}"]`); if (S === s && el) { el.setAttribute('aria-pressed', String(v)); el.querySelector('.sem-badge').outerHTML = badge(v ? 'ok' : 'n', t(v ? 'sem_came' : 'sem_notmarked')); } };
      set(on);
      MARK.add(async () => { try { await call('sem_mark', { p_id: s.id, p_slug: slug, p_came: on }); } catch (e) { set(!on); toast(errText(e), 'err'); } });
    }; });
  };
  draw(); count();
  $('semAF').oninput = (e) => draw(norm(e.target.value));
  $('semGuests').onchange = async (e) => { const v = e.target.value; try { await call('sem_save', { p_id: s.id, p: { guests: v } }); s.guests = v.trim(); toast(t('sem_saved')); } catch (x) { toast(errText(x), 'err'); } };
}

/* ---------- new seminar / date and trainer ---------- */
function editDlg(s) {
  const d = document.createElement('dialog'); d.className = 'sem-dlg';
  const opts = (cur) => `<option value="">${esc(t('sem_pick'))}</option>` + HOME.people.map(p => `<option value="${esc(p.slug)}"${p.slug === cur ? ' selected' : ''}>${esc(nameCase(p.name))}${p.role ? ' · ' + esc(p.role) : ''}</option>`).join('');
  d.innerHTML = `<form method="dialog" novalidate><h2>${esc(t(s ? 'sem_edit' : 'sem_new'))}</h2>
    <div class="sem-grid"><div><label for="dDay">${esc(t('sem_date'))}</label><input id="dDay" type="date" value="${esc(s?.held_on)}"></div><div><label for="dAt">${esc(t('sem_time'))}</label><input id="dAt" type="time" value="${esc(s?.held_at || '10:00')}"></div></div>
    <label for="dT1">${esc(t('sem_trainer'))}</label><select id="dT1">${opts(s?.trainers[0]?.slug)}</select>
    <label for="dT2">${esc(t('sem_trainer2'))}</label><select id="dT2">${opts(s?.trainers[1]?.slug)}</select>
    ${s ? '' : `<label for="dTopic">${esc(t('sem_topic'))}</label><input id="dTopic" maxlength="300">`}
    <p class="sem-err" role="alert" hidden></p>
    <div class="sem-acts sem-end"><button type="button" class="btn ghost" id="dX">${esc(t('cancel'))}</button><button type="submit" class="btn">${esc(t('sem_save'))}</button></div></form>`;
  document.body.appendChild(d); d.showModal();
  const q = (x) => d.querySelector(x);
  q('#dX').onclick = () => d.close(); d.addEventListener('close', () => d.remove());
  q('form').onsubmit = async (e) => {
    e.preventDefault(); const b = q('button[type=submit]'); b.disabled = true;
    const p = { held_on: q('#dDay').value, held_at: q('#dAt').value, trainers: [q('#dT1').value, q('#dT2').value, ...(s?.trainers.slice(2).map(x => x.slug) || [])].filter(Boolean) };
    if (!s) p.topic = q('#dTopic').value;
    try {
      const id = await call('sem_save', { p_id: s ? s.id : null, p }); d.close(); toast(t('sem_saved'));
      if (!s) { location.hash = '#s' + id; return; }
      const keep = dirty && $('semForm') ? [$('semTopic').value, $('semAbout').value] : null;   // text being written stays in the form
      await route(); if (keep && $('semForm')) { [$('semTopic').value, $('semAbout').value] = keep; }
    } catch (x) { b.disabled = false; const m = q('.sem-err'); m.textContent = errText(x); m.hidden = false; }
  };
}
