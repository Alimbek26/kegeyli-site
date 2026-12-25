// ===== Certificate tracker: preparation groups (certs.html, sql/30-cert-groups.sql) =====
// A group is one preparation course: subject, teacher or outside tutor, days and time, room or outside centre,
// dates and exam date. Class teachers and admins create groups; the creator and admins edit them.
// Members: the group's creator, admins, or the class teacher of the student can add/remove.
// Loaded after certs.js and uses its globals (ME, ADMIN, MYHEAD, CLS, TEACH, GRP, CUR, S, colName, tName, fmtD).
let ALLMEM = null, ALLSTU = null;
const dayNames = () => TR.cg_days_short.map(x => x[LANG] || x.kaa);
const canCreateGroup = () => ADMIN || MYHEAD.length > 0;
const canEditGroup = (g) => ADMIN || (g && ME && g.created_by === ME.user.id);
const clsName = (id) => (CLS.find(c => c.id === id) || {}).name || '';

/* ---------- tabs: students · groups · import · data check · report ---------- */
const TABS = { s: 'viewS', g: 'viewG', o: 'viewO', d: 'viewD', u: 'viewU', i: 'viewI', c: 'viewC', t: 'viewT', r: 'viewR' };
const TAB_HASH = { g: '#groups', o: '#opps', d: '#dtm', u: '#uni', i: '#import', c: '#check', t: '#teachers', r: '#report' };
function showTab(which) {
  Object.entries(TABS).forEach(([k, v]) => {
    const on = k === which, b = $('tab' + k.toUpperCase());
    $(v).hidden = !on; b.classList.toggle('on', on); b.setAttribute('aria-selected', String(on));
  });
  try { history.replaceState(null, '', location.pathname + location.search + (TAB_HASH[which] || '')); } catch {}
  if (which === 'g') loadGroups();
  if (which === 'o' && typeof oppsView === 'function') oppsView();
  if (which === 'd' && typeof dtmView === 'function') dtmView();
  if (which === 'u' && typeof univView === 'function') univView();
  if (which === 'i' && typeof importView === 'function') importView();
  if (which === 'c' && typeof checkView === 'function') checkView();
  if (which === 't' && typeof certTeachView === 'function') certTeachView();
  if (which === 'r' && typeof reportView === 'function') reportView();
}
// after a save (openClass reads the same class again): the other tabs keep their own copy of the data, so they read it again too,
// at once when open, otherwise the next time they are opened
function tabsStale() {
  OP.stale = DT.stale = RP.stale = true;
  if (!$('viewO').hidden) oppsView(); else if (!$('viewD').hidden) dtmView(); else if (!$('viewU').hidden) univView(); else if (!$('viewR').hidden) reportView();
}
Object.keys(TABS).forEach(k => { $('tab' + k.toUpperCase()).onclick = () => showTab(k); });
$('gNew').onclick = () => (canCreateGroup() ? groupEditor(null) : toast(t('cg_cant_create'), 'err'));
$('gSubj').onchange = renderGroups;

async function loadGroups() {
  $('groups').innerHTML = '<div class="skel" style="height:140px"></div>';
  const [g, m, s] = await Promise.all([
    sb.from('cert_groups').select('*').order('subject').order('title'),
    fetchAll(() => sb.from('cert_group_members').select('group_id, student_id').order('group_id').order('student_id')),
    ALLSTU ? { data: ALLSTU } : sb.from('students').select('id, full_name, current_class_id').eq('status', 'studying').order('full_name')
  ]);
  if (g.error) { $('groups').innerHTML = emptyState('shield', (tableMissing(g.error) || g.error.code === '42501') ? t('ct_not_ready') : niceError(g.error)); return; }
  if (m.error || s.error) { $('groups').innerHTML = emptyState('shield', niceError(m.error || s.error)); return; }   // never keep an empty list of students after a failed request
  GRP = g.data || []; ALLMEM = m.data || []; ALLSTU = s.data || [];
  $('gNew').hidden = !canCreateGroup();
  const keep = $('gSubj').value;
  $('gSubj').innerHTML = `<option value="">${esc(t('cg_all_subj'))}</option>` + CERT.COLS.map(k => `<option value="${k}">${esc(colName(k))}</option>`).join('');
  $('gSubj').value = keep;
  renderGroups();
}

function placeText(g) {
  if (g.place === 'outside') return [g.centre || t('cg_outside'), g.address].filter(Boolean).join(', ');
  return g.room ? `${t('cg_school')}, ${t('cg_room').toLowerCase()} ${g.room}` : t('cg_school');
}
function groupCard(g) {
  const n = ALLMEM.filter(m => m.group_id === g.id).length;
  const who = g.teacher_slug ? tName(g.teacher_slug) : g.tutor;
  const sched = CERT.schedule({ days: g.days, start: g.start_time, end: g.end_time }, dayNames());
  const row = (ic, v) => (v ? `<div class="ct-grow">${icon(ic, 15)}<span>${v}</span></div>` : '');
  const per = [fmtD(g.starts_on), fmtD(g.ends_on)].filter(Boolean).join(' – ');
  const map = g.map_url ? ` · <a href="${esc(g.map_url)}" target="_blank" rel="noopener">${esc(t('cg_open_map'))}</a>` : '';
  return `<article class="card ct-gcard${g.active ? '' : ' off'}" data-g="${g.id}">
    <div class="ct-gtop"><span class="ct-gsub">${esc(colName(g.subject))}</span>${g.active ? '' : `<span class="ct-goff">${esc(t('cg_inactive'))}</span>`}</div>
    <h3>${esc(g.title)}</h3>
    ${row('clock', esc(sched))}${row('home', esc(placeText(g)) + map)}${row('user', who ? esc(who) : '')}
    ${row('calendar', esc([per, g.exam_date ? t('cg_exam') + ': ' + fmtD(g.exam_date) : ''].filter(Boolean).join(' · ')))}
    ${g.note ? `<p class="muted small">${esc(g.note)}</p>` : ''}
    <div class="ct-gact"><button type="button" class="btn ghost" data-mem="${g.id}">${icon('users', 16)} ${esc(t('cg_members_n', { n }))}</button>
      ${canEditGroup(g) ? `<button type="button" class="btn ghost" data-edit="${g.id}">${icon('edit', 16)} ${esc(t('cg_edit'))}</button>` : ''}</div>
  </article>`;
}
function renderGroups() {
  const f = $('gSubj').value;
  const list = GRP.filter(g => !f || g.subject === f);
  $('groups').innerHTML = list.length ? list.map(groupCard).join('') : emptyState('calendar', t('cg_none'));
  $('groups').querySelectorAll('[data-edit]').forEach(b => { b.onclick = () => groupEditor(GRP.find(g => g.id === +b.dataset.edit)); });
  $('groups').querySelectorAll('[data-mem]').forEach(b => { b.onclick = () => membersDialog(GRP.find(g => g.id === +b.dataset.mem)); });
}

/* ---------- create / edit a group ---------- */
function groupEditor(g) {
  const d = $('dlg'), v = g || { subject: $('gSubj').value || 'ma', days: [], place: 'school', active: true };
  const days = new Set(v.days || []);
  const tOpts = `<option value="">${esc(t('cg_noteacher'))}</option>` + TEACH.map(x => `<option value="${esc(x)}"${x === v.teacher_slug ? ' selected' : ''}>${esc(tName(x))}</option>`).join('');
  const val = (x) => esc(x == null ? '' : String(x));
  d.innerHTML = `<form method="dialog" novalidate>
    <div class="ct-dh"><small>${esc(t('cg_tab_groups'))}</small><h2>${esc(g ? t('cg_edit') : t('cg_new'))}</h2></div>
    <div class="ct-db">
      <div class="ct-2"><div><label for="gs">${esc(t('cg_subject'))}</label><select id="gs">${CERT.COLS.map(k => `<option value="${k}"${k === v.subject ? ' selected' : ''}>${esc(colName(k))}</option>`).join('')}</select></div>
        <div><label for="gt">${esc(t('cg_title'))}</label><input id="gt" maxlength="80" value="${val(v.title)}" placeholder="${esc(t('cg_title_ph'))}"></div></div>
      <div class="ct-2"><div><label for="gte">${esc(t('cg_teacher'))}</label><select id="gte">${tOpts}</select></div>
        <div><label for="gtu">${esc(t('cg_tutor'))}</label><input id="gtu" maxlength="80" value="${val(v.tutor)}"></div></div>
      <div><label>${esc(t('cg_days'))}</label>
        <div class="ct-days">${dayNames().map((n, i) => `<label><input type="checkbox" name="gd" value="${i + 1}"${days.has(i + 1) ? ' checked' : ''}><span>${esc(n)}</span></label>`).join('')}
          <button type="button" class="ct-pair" id="godd">${esc(t('cg_odd'))}</button><button type="button" class="ct-pair" id="geven">${esc(t('cg_even'))}</button></div></div>
      <div class="ct-2"><div><label for="g1">${esc(t('cg_from'))}</label><input type="time" id="g1" value="${val(v.start_time && String(v.start_time).slice(0, 5))}"></div>
        <div><label for="g2">${esc(t('cg_to'))}</label><input type="time" id="g2" value="${val(v.end_time && String(v.end_time).slice(0, 5))}"></div></div>
      <div><label>${esc(t('cg_place'))}</label><div class="seg">${['school', 'outside'].map(p => `<label><input type="radio" name="gp" value="${p}"${p === v.place ? ' checked' : ''}><span class="pill">${esc(t('cg_' + p))}</span></label>`).join('')}</div></div>
      <div id="gSchool"><label for="gr">${esc(t('cg_room'))}</label><input id="gr" maxlength="40" value="${val(v.room)}" placeholder="${esc(t('cg_room_ph'))}"></div>
      <div id="gOut" class="ct-out">
        <div><label for="gc">${esc(t('cg_centre'))}</label><input id="gc" maxlength="80" value="${val(v.centre)}"></div>
        <div><label for="ga">${esc(t('cg_address'))}</label><input id="ga" maxlength="160" value="${val(v.address)}"></div>
      </div>
      <div><label for="gm">${esc(t('cg_map'))}</label><input id="gm" type="url" maxlength="500" value="${val(v.map_url)}" placeholder="https://"></div>
      <div class="ct-3"><div><label for="gso">${esc(t('cg_starts'))}</label><input type="date" id="gso" value="${val(v.starts_on)}"></div>
        <div><label for="geo">${esc(t('cg_ends'))}</label><input type="date" id="geo" value="${val(v.ends_on)}"></div>
        <div><label for="gex">${esc(t('cg_exam'))}</label><input type="date" id="gex" value="${val(v.exam_date)}"></div></div>
      <div><label for="gn">${esc(t('cg_note'))}</label><textarea id="gn" rows="2" maxlength="300">${esc(v.note || '')}</textarea></div>
      <label class="ct-check"><input type="checkbox" id="ga2"${v.active ? ' checked' : ''}> ${esc(t('cg_active'))}</label>
      <p class="ct-err" id="gerr" hidden></p>
    </div>
    <div class="ct-df">${g ? `<button type="button" class="btn danger" id="gdel">${icon('trash', 16)} ${esc(t('cg_delete'))}</button>` : ''}<span class="grow"></span>
      <button type="button" class="btn ghost" id="gcan">${esc(t('ct_cancel'))}</button><button type="submit" class="btn" id="gsave">${esc(t('ct_save'))}</button></div>
  </form>`;
  const place = () => (d.querySelector('[name=gp]:checked') || {}).value || 'school';
  const sync = () => { $('gSchool').hidden = place() !== 'school'; $('gOut').hidden = place() !== 'outside'; };
  d.querySelectorAll('[name=gp]').forEach(r => { r.onchange = sync; }); sync();
  const setDays = (arr) => d.querySelectorAll('[name=gd]').forEach(c => { c.checked = arr.includes(+c.value); });
  $('godd').onclick = () => setDays([1, 3, 5]); $('geven').onclick = () => setDays([2, 4, 6]);
  $('gcan').onclick = () => d.close();
  if ($('gdel')) $('gdel').onclick = async () => {
    if (!(await ask(t('cg_delete_ask', { t: g.title })))) return;
    const { error } = await sb.from('cert_groups').delete().eq('id', g.id);
    if (error) return toast(niceError(error), 'err');
    d.close(); toast(t('ct_saved')); afterGroupChange();
  };
  d.querySelector('form').onsubmit = async (e) => {
    e.preventDefault();
    const er = $('gerr'), fail = (m) => { er.textContent = m; er.hidden = false; };
    const row = {
      subject: $('gs').value, title: $('gt').value.trim(), teacher_slug: $('gte').value || null, tutor: $('gtu').value.trim() || null,
      days: [...d.querySelectorAll('[name=gd]:checked')].map(c => +c.value), start_time: $('g1').value || null, end_time: $('g2').value || null,
      place: place(), room: place() === 'school' ? ($('gr').value.trim() || null) : null,
      centre: place() === 'outside' ? ($('gc').value.trim() || null) : null, address: place() === 'outside' ? ($('ga').value.trim() || null) : null,
      map_url: $('gm').value.trim() || null, starts_on: $('gso').value || null, ends_on: $('geo').value || null, exam_date: $('gex').value || null,
      note: $('gn').value.trim() || null, active: $('ga2').checked
    };
    if (!row.title) return fail(t('cg_need_title'));
    if (row.start_time && row.end_time && row.end_time <= row.start_time) return fail(t('cg_time_bad'));
    if (row.map_url && !/^https:\/\//.test(row.map_url)) return fail(t('cg_map_bad'));
    $('gsave').disabled = true;
    const { error } = g ? await sb.from('cert_groups').update(row).eq('id', g.id) : await sb.from('cert_groups').insert(row);
    $('gsave').disabled = false;
    if (error) return fail(niceError(error));
    d.close(); toast(t('ct_saved')); afterGroupChange();
  };
  d.showModal();
}

/* ---------- members ---------- */
function membersDialog(g) {
  const d = $('dlg');
  const draw = () => {
    const ids = ALLMEM.filter(m => m.group_id === g.id).map(m => m.student_id);
    const mem = ALLSTU.filter(s => ids.includes(s.id)).sort((a, b) => clsName(a.current_class_id).localeCompare(clsName(b.current_class_id)) || a.full_name.localeCompare(b.full_name));
    d.innerHTML = `<form method="dialog">
      <div class="ct-dh"><small>${esc(colName(g.subject))}</small><h2>${esc(g.title)}</h2><p>${esc(t('cg_members_n', { n: mem.length }))}</p></div>
      <div class="ct-db">
        <div class="search"><span>${icon('search', 16)}</span><input id="mq" type="search" autocomplete="off" placeholder="${esc(t('cg_add_student'))}"></div>
        <div class="ct-mres" id="mres"></div>
        <ul class="ct-mem">${mem.map(s => `<li><span><b>${esc(s.full_name)}</b><small>${esc(clsName(s.current_class_id))}</small></span>
          <button type="button" class="btn ghost sm" data-rm="${s.id}" title="${esc(t('cg_remove'))}" aria-label="${esc(t('cg_remove') + ': ' + s.full_name)}">${icon('x', 16)}</button></li>`).join('')}</ul>
      </div>
      <div class="ct-df"><span class="grow"></span><button type="button" class="btn" id="mdone">${esc(t('cg_done'))}</button></div>
    </form>`;
    $('mdone').onclick = () => { d.close(); afterGroupChange(); };
    d.querySelectorAll('[data-rm]').forEach(b => {
      b.onclick = async () => {
        const { error } = await sb.from('cert_group_members').delete().eq('group_id', g.id).eq('student_id', b.dataset.rm);
        if (error) return toast(niceError(error), 'err');
        ALLMEM = ALLMEM.filter(m => !(m.group_id === g.id && m.student_id === b.dataset.rm)); draw();
      };
    });
    $('mq').oninput = () => {
      const q = normName($('mq').value || '');
      const res = q.length < 2 ? [] : ALLSTU.filter(s => !ids.includes(s.id) && normName(s.full_name).includes(q)).slice(0, 8);
      $('mres').innerHTML = res.map(s => `<button type="button" class="ct-madd" data-add="${s.id}">${icon('plus', 15)} ${esc(s.full_name)} <small>${esc(clsName(s.current_class_id))}</small></button>`).join('');
      $('mres').querySelectorAll('[data-add]').forEach(b => {
        b.onclick = async () => {
          const { error } = await sb.from('cert_group_members').insert({ group_id: g.id, student_id: b.dataset.add });
          if (error) return toast(niceError(error), 'err');
          ALLMEM.push({ group_id: g.id, student_id: b.dataset.add }); toast(t('cg_added')); draw(); $('mq').focus();
        };
      });
    };
  };
  draw();
  d.showModal();
}

function afterGroupChange() {
  if (!$('viewG').hidden) loadGroups();
  if (CUR) openClass(CUR.id);
}

/* ---------- inside a student's cell (certs.js cellDialog) ---------- */
function groupBlock(s, k) {
  const mine = (s.groups[k] || []);
  const open = GRP.filter(g => g.active && g.subject === k && !mine.some(m => m.id === g.id));
  const list = mine.map(g => `<div class="ct-gin"><span><b>${esc(g.title)}</b><small>${esc(CERT.schedule(g, dayNames()))}${g.room ? ' · ' + esc(t('cg_room')) + ' ' + esc(g.room) : g.centre ? ' · ' + esc(g.centre) : ''}</small></span>
    ${CAN ? `<button type="button" class="btn ghost sm" data-grm="${g.id}" title="${esc(t('cg_remove'))}" aria-label="${esc(t('cg_remove'))}">${icon('x', 15)}</button>` : ''}</div>`).join('');
  const add = CAN && open.length ? `<select id="gadd"><option value="">${esc(t('cg_add_to'))}</option>${open.map(g => `<option value="${g.id}">${esc(g.title)}</option>`).join('')}</select>` : '';
  const none = !mine.length && !open.length ? `<p class="muted small">${esc(t('cg_no_groups_subj'))}</p>` : '';
  return `<div class="ct-gblock"><label>${esc(t('cg_in_cell'))}</label>${list}${add}${none}</div>`;
}
function bindGroupBlock(s, k) {
  const d = $('dlg');
  if ($('gadd')) $('gadd').onchange = async () => {
    const gid = +$('gadd').value; if (!gid) return;
    const { error } = await sb.from('cert_group_members').insert({ group_id: gid, student_id: s.id });
    if (error) return toast(niceError(error), 'err');
    d.close(); toast(t('cg_added')); openClass(CUR.id);
  };
  d.querySelectorAll('[data-grm]').forEach(b => {
    b.onclick = async () => {
      const { error } = await sb.from('cert_group_members').delete().eq('group_id', +b.dataset.grm).eq('student_id', s.id);
      if (error) return toast(niceError(error), 'err');
      d.close(); toast(t('ct_saved')); openClass(CUR.id);
    };
  });
}
