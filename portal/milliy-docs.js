// Milliy dástúr: documents of a student (md_docs, sql/200). Files live privately in Cloudflare R2 (purpose "student-docs": only admins upload and open them, link for 10 minutes).
// "Add a folder" takes the owner's folder with one folder per student: MDOC.plan() finds the student by the folder's name and the kind by the file's name; nothing is sent before the list
// is shown and the button pressed. Files already in the portal (same name, same student) are skipped. Loaded BEFORE milliy.js, uses its helpers. MDOC.rows = null while sql/200 is not run.
const MDOC = (() => {
  const M = { rows: null, sent: [] }, KINDS = ['photo', 'id', 'transcript', 'exam', 'award', 'other'], IC = { photo: 'user', id: 'lock', transcript: 'book', exam: 'chart', award: 'star', other: 'file' };
  const EXT = /\.(pdf|jpe?g|png|webp|heic|docx?|xlsx?|pptx?)$/i, MIME = { pdf: 'application/pdf', jpg: 'image/jpeg', jpeg: 'image/jpeg', png: 'image/png', webp: 'image/webp', heic: 'image/heic', doc: 'application/msword', docx: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', xls: 'application/vnd.ms-excel', xlsx: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', ppt: 'application/vnd.ms-powerpoint', pptx: 'application/vnd.openxmlformats-officedocument.presentationml.presentation' };
  M.load = async () => { const { data, error } = await fetchAll(() => sb.from('md_docs').select('*').order('id')); M.rows = error ? null : data || []; const r = await fetchAll(() => sb.from('md_sent').select('*').eq('state', 'waiting').order('id')); M.sent = r.error ? [] : r.data || []; };
  // documents students sent (sql/201): who waits for an answer
  M.waiting = () => [...new Set(M.sent.filter(x => stu(x.student_id)).map(x => x.student_id))];
  /* ---- rules ---- */
  // words of a name in any order, without signs and doubled letters: "Sundetbaaeva Manshuk" = "Manshuk Sundetbaeva"
  const key = (n) => String(n || '').toLowerCase().replace(/ı/g, 'i').normalize('NFD').replace(/[^a-z\s]/g, '').replace(/(.)\1+/g, '$1').split(/\s+/).filter(Boolean).sort().join(' ');
  M.who = (name, list) => { const k = key(name), hit = k.includes(' ') ? list.filter(s => key(s.full_name) === k) : []; return hit.length === 1 ? hit[0].id : null; };
  M.kind = (name, dir = '') => (/^photo\b/i.test(name) ? 'photo' : /\b(id (document|card)|passport|birth cert)/i.test(name) ? 'id' : /transcript|shahodatnoma/i.test(name) ? 'transcript' : /achievement|diplom|olympiad|academy|award/i.test(name + ' ' + dir) ? 'award' : /\b(ielts|sat|toefl|cefr)\b/i.test(name) ? 'exam' : /certificate|sertifikat/i.test(name) ? 'award' : 'other');
  M.date = (name) => { const m = /^(\d{4}-\d\d-\d\d)\b/.exec(name); return m && !isNaN(new Date(m[1])) && new Date(m[1]).toISOString().slice(0, 10) === m[1] ? m[1] : null; };
  M.title = (name, person) => { let x = name.replace(/\.\w+$/, '').replace(/^\d{4}-\d\d-\d\d\s*-\s*/, '').replace(/^Achievements?\s*-\s*/i, ''); const i = x.lastIndexOf(' - '); if (i > 0 && person && key(x.slice(i + 3)) === key(person)) x = x.slice(0, i); return x.trim().slice(0, 200) || name.slice(0, 200); };
  // files → groups, one per student folder; {dir, sid, files: [{f, name, kind, title, date, size, state: new | have | bad}]}
  M.plan = (files, list, rows, one) => {
    const g = new Map();
    for (const f of files) {
      const path = (f.webkitRelativePath || f.name).split('/'), name = path.pop().normalize('NFC'); if (/^[.~]/.test(name) || name === 'Thumbs.db') continue;
      const at = one ? null : path.find(p => M.who(p, list)) || path[1] || '', dir = one ? '' : at;
      if (!g.has(dir)) g.set(dir, { dir, sid: one || M.who(at, list), files: [] });
      const saved = name.length > 200 ? name.slice(0, 190) + name.slice(-10) : name;
      g.get(dir).files.push({ f, name: saved, kind: M.kind(name, path[path.length - 1] === at ? '' : path[path.length - 1]), date: M.date(name), size: f.size, bad: !EXT.test(name) || !f.size || f.size > 190 * 1024 * 1024 });
    }
    return [...g.values()].sort((a, b) => !a.sid - !b.sid || a.dir.localeCompare(b.dir)).map(x => ({ ...x, files: x.files.sort((a, b) => KINDS.indexOf(a.kind) - KINDS.indexOf(b.kind) || a.name.localeCompare(b.name)) }));
  };
  M.have = (sid, name) => (M.rows || []).some(r => r.student_id === sid && r.file_name === name);
  const mb = (n) => (n >= 1048576 ? (n / 1048576).toFixed(1) + ' MB' : Math.max(1, Math.round(n / 1024)) + ' KB');
  /* ---- smaller without a visible difference: only scans saved without any compression are re-saved (JPEG 92); text, layout and pictures that are JPEG already stay as they are ---- */
  async function small(f, name) {
    const ext = name.split('.').pop().toLowerCase(), type = f.type || MIME[ext] || 'application/octet-stream', same = f.type ? f : new File([f], name, { type });
    if (ext !== 'pdf' || f.size < 300 * 1024) return same;
    const b = new Uint8Array(await f.arrayBuffer()), out = await compressPdf(b, .92); return out.length < b.length ? new File([out], name, { type }) : same;
  }
  async function send(sid, x) {
    const s = stu(sid), f = await small(x.f, x.name), up = await r2Upload(f, { purpose: 'student-docs', name: x.name });
    const { data, error } = await sb.from('md_docs').insert({ student_id: sid, kind: x.kind, title: M.title(x.name, s.full_name), on_date: x.date, file_path: 'r2:' + up.id, file_name: x.name, size_kb: Math.round(f.size / 1024) }).select().single();
    if (error) { filesApi({ action: 'delete', id: up.id }).catch(() => {}); throw error; }
    M.rows.push(data);
    // the first photo also becomes the small picture on the cards (sql/194)
    if (x.kind === 'photo' && 'photo' in s && !okPhoto(s.photo)) { try { const p = await shrinkPhoto(f), r = await sb.from('md_students').update({ photo: p }).eq('id', sid); if (!r.error) s.photo = p; } catch { /* the photo stays in the documents */ } }
    return f.size;
  }
  /* ---- the window: choose → see the list → send ---- */
  function open(one) {
    const d = document.createElement('dialog'); d.className = 'un-dlg mq-dlg mq-dc'; let G = [], busy = false, done = false;
    d.innerHTML = `<div class="un-dlg-h"><h2>${icon('upload', 18)} ${esc(one ? t('mq_dc_add') + ' · ' + stu(one).full_name : t('mq_dc_folder'))}</h2><button type="button" class="iconbtn" data-x aria-label="${esc(t('mq_leave_ok'))}">${icon('x', 18)}</button></div>
      <p>${esc(t(one ? 'mq_dc_how1' : 'mq_dc_how'))}</p><p class="mq-hint">${icon('lock', 14)} ${esc(t('mq_dc_priv'))}</p>
      <label class="btn">${icon(one ? 'plus' : 'upload', 16)} ${esc(t(one ? 'mq_dc_pick1' : 'mq_dc_pick'))}<input type="file" multiple ${one ? '' : 'webkitdirectory'} data-f></label><div data-l></div><p class="err" role="alert" hidden></p><div class="mq-dc-f" data-b hidden></div>`;
    document.body.appendChild(d); d.showModal();
    const q = (s) => d.querySelector(s), hold = (e) => { e.preventDefault(); e.returnValue = ''; };
    const close = async () => { if (busy) return toast(t('mq_dc_wait'), 'err'); d.close(); d.remove(); if (done) await reload(); }; q('[data-x]').onclick = close; d.addEventListener('cancel', (e) => { e.preventDefault(); close(); });
    const todo = () => G.flatMap(g => (g.sid ? g.files.filter(x => x.on && !x.bad && !x.ok && !M.have(g.sid, x.name)).map(x => ({ g, x })) : []));
    const draw = () => {
      q('[data-l]').innerHTML = G.map((g, i) => `<section class="mq-dc-g${g.sid ? '' : ' no'}"><div class="mq-dc-h">${one ? '' : `<b>${esc(g.dir || t('mq_dc_loose'))}</b><select data-g="${i}" aria-label="${esc(t('mq_tab_students'))}"><option value="">${esc(t('mq_dc_skip'))}</option>${STU.map(s => `<option value="${s.id}"${s.id === g.sid ? ' selected' : ''}>${esc(s.full_name)}</option>`).join('')}</select>`}</div>
        <ul>${g.files.map((x, j) => { const have = g.sid && !x.ok && M.have(g.sid, x.name); return `<li class="${x.ok ? 'ok' : x.err ? 'bad' : ''}"><label><input type="checkbox" data-c="${i},${j}"${x.on && !have && !x.bad ? ' checked' : ''}${have || x.bad || x.ok || !g.sid ? ' disabled' : ''}><span>${esc(x.name)}</span></label><select data-k="${i},${j}"${x.ok || have ? ' disabled' : ''} aria-label="${esc(t('mq_kind'))}">${KINDS.map(k => `<option value="${k}"${k === x.kind ? ' selected' : ''}>${esc(t('mq_dc_k_' + k))}</option>`).join('')}</select><small>${x.ok ? '✓ ' + mb(x.ok) : x.err ? esc(x.err) : x.now ? esc(t('mq_dc_now')) : have ? esc(t('mq_dc_have')) : x.bad ? esc(t('mq_dc_bad')) : mb(x.size)}</small></li>`; }).join('')}</ul></section>`).join('');
      const l = todo(), n = l.length; q('[data-b]').hidden = !G.length;
      q('[data-b]').innerHTML = `<span>${busy ? `<progress max="${busy.n}" value="${busy.i}"></progress> ${busy.i} / ${busy.n}` : done && !n ? '✓ ' + esc(t('mq_dc_done')) : esc(t('mq_dc_sum', { n, s: mb(l.reduce((a, y) => a + y.x.size, 0)) }))}</span>${done && !n && !busy ? `<button type="button" class="btn" data-end>${esc(t('mq_leave_ok'))}</button>` : `<button type="button" class="btn" data-go${n && !busy ? '' : ' disabled'}>${icon('upload', 16)} ${esc(t('mq_dc_go'))}</button>`}`;
      if (q('[data-go]')) q('[data-go]').onclick = go; if (q('[data-end]')) q('[data-end]').onclick = close;
      const at = (s) => { const [i, j] = s.split(',').map(Number); return G[i].files[j]; };
      d.querySelectorAll('[data-g]').forEach(s => { s.disabled = !!busy; s.onchange = () => { G[+s.dataset.g].sid = +s.value || null; draw(); }; });
      d.querySelectorAll('[data-c]').forEach(c => { if (busy) c.disabled = true; c.onchange = () => { at(c.dataset.c).on = c.checked; draw(); }; }); d.querySelectorAll('[data-k]').forEach(k => { if (busy) k.disabled = true; k.onchange = () => { at(k.dataset.k).kind = k.value; }; });
    };
    q('[data-f]').onchange = (e) => { if (busy) return; G = M.plan([...e.target.files], STU, M.rows, one); G.forEach(g => g.files.forEach(x => { x.on = true; })); e.target.value = ''; done = false; q('.err').hidden = !!G.length; q('.err').textContent = G.length ? '' : t('mq_dc_none'); draw(); };
    async function go() {
      const l = todo(); busy = { i: 0, n: l.length }; window.addEventListener('beforeunload', hold); let bad = 0;
      for (const { g, x } of l) { x.now = true; x.err = null; draw(); try { x.ok = await send(g.sid, x); } catch (e) { x.err = errText(e); bad++; } x.now = false; busy.i++; draw(); }
      busy = false; done = true; window.removeEventListener('beforeunload', hold); draw(); toast(bad ? t('mq_dc_some', { n: bad }) : t('mq_dc_done'), bad ? 'err' : undefined);
    }
  }
  M.button = () => (M.rows ? `<button class="btn ghost" id="aDoc">${icon('upload', 16)} ${esc(t('mq_dc_folder'))}</button>` : ''); M.mount = () => { if ($('aDoc')) $('aDoc').onclick = () => open(); };
  /* ---- the card on a student's page ---- */
  const sentBox = (s) => { const w = M.sent.filter(x => x.student_id === s.id); return w.length ? `<div class="mq-sd"><h3>${icon('inbox', 16)} ${esc(t('mq_sd_t'))} <small>${w.length}</small></h3>${w.map(x => `<div class="mq-sd-r"><div><b>${esc(x.title)}</b><small>${[t('dk_sd_k_' + x.kind), x.on_date ? fmtDate(x.on_date) : '', fmtDate(x.created_at)].filter(Boolean).map(esc).join(' · ')}</small></div><button type="button" class="btn sm" data-ds="${x.id}">${esc(t('mq_sd_chk'))}</button></div>`).join('')}</div>` : ''; };
  M.card = (s) => {
    if (!M.rows) return ''; const l = M.rows.filter(r => r.student_id === s.id).sort((a, b) => (b.on_date || '').localeCompare(a.on_date || '') || a.title.localeCompare(b.title));
    const li = (r) => `<li><span class="mq-dc-i ${r.kind}">${icon(IC[r.kind], 16)}</span><button type="button" class="mq-dc-t" data-do="${r.id}"><b>${esc(r.title)}</b><small>${[r.on_date ? fmtDate(r.on_date) : '', r.size_kb ? mb(r.size_kb * 1024) : ''].filter(Boolean).join(' · ')}</small></button><button type="button" class="iconbtn sm" data-dd="${r.id}" title="${esc(t('fl_download'))}" aria-label="${esc(t('fl_download'))}: ${esc(r.title)}">${icon('download', 15)}</button><button type="button" class="iconbtn sm" data-dx="${r.id}" title="${esc(t('delete'))}" aria-label="${esc(t('delete'))}: ${esc(r.title)}">${icon('trash', 15)}</button></li>`;
    return `<div class="card" id="dcCard"><div class="card-h"><h2>${icon('file', 18)} ${esc(t('mq_dc_t'))}${l.length ? ` <small class="muted">${l.length}</small>` : ''}</h2><button type="button" class="btn ghost sm" data-da>${icon('plus', 14)} ${esc(t('mq_dc_add'))}</button></div>${sentBox(s)}${l.length ? `<div class="mq-dc-ks">${KINDS.map(k => [k, l.filter(r => r.kind === k)]).filter(x => x[1].length).map(([k, x]) => `<div><h3>${esc(t('mq_dc_k_' + k))} <small class="muted">${x.length}</small></h3><ul class="mq-dc-l">${x.map(li).join('')}</ul></div>`).join('')}</div>` : `<p class="muted">${esc(t('mq_dc_empty'))}</p>`}<p class="muted mq-dc-n">${icon('lock', 13)} ${esc(t('mq_dc_priv'))}</p></div>`;
  };
  M.wire = (s) => {
    const c = $('dcCard'); if (!c) return; const row = (id) => M.rows.find(r => r.id === +id);
    c.querySelector('[data-da]').onclick = () => open(s.id);
    const get = async (r, download, w) => { try { const j = await filesApi({ action: 'sign-download', id: r.file_path.slice(3), download }); if (w) w.location.href = j.url; else location.href = j.url; } catch (e) { w?.close(); toast(errText(e), 'err'); } };
    c.querySelectorAll('[data-do]').forEach(b => { b.onclick = () => get(row(b.dataset.do), false, window.open('', '_blank')); });   // opened at once, so pop-up blockers allow it
    c.querySelectorAll('[data-dd]').forEach(b => { b.onclick = () => get(row(b.dataset.dd), true); });
    c.querySelectorAll('[data-ds]').forEach(b => { b.onclick = () => check(M.sent.find(x => x.id === +b.dataset.ds), get); });
    c.querySelectorAll('[data-dx]').forEach(b => { b.onclick = async () => { const r = row(b.dataset.dx); if (!await ask(t('mq_dc_del', { n: r.title }), { danger: true })) return; b.disabled = true; const { error } = await M.drop([r]); if (error) { b.disabled = false; return toast(errText(error), 'err'); } toast(t('saved')); route(); }; });
  };
  function check(x, get) {
    const d = document.createElement('dialog'); d.className = 'un-dlg mq-dlg'; const K = ['exam', 'award', 'transcript', 'other'];
    d.innerHTML = `<div class="un-dlg-h"><h2>${icon('inbox', 18)} ${esc(stu(x.student_id).full_name)}</h2><button type="button" class="iconbtn" data-x aria-label="${esc(t('cancel'))}">${icon('x', 18)}</button></div><button type="button" class="btn ghost" data-see>${icon('eye', 16)} ${esc(t('mq_sd_see'))}</button><div class="un-f">${inp('title', 'dk_sd_name', x.title, 'maxlength="120"', true)}${pick('kind', 'mq_kind', K, x.kind, k => t('dk_sd_k_' + k))}${inp('on_date', 'mq_day', x.on_date, 'type="date"')}
      <label class="un-wide">${esc(t('mq_sd_why'))}<textarea name="reply" maxlength="500" rows="2"></textarea></label><div class="un-wide mq-btns">${[1, 2, 3].map(i => `<button type="button" class="mq-chip" data-w="${i}">${esc(t('mq_sd_w' + i))}</button>`).join('')}</div></div><p class="err" role="alert" hidden></p><div class="un-dlg-f"><button type="button" class="btn danger ghost" data-no>${esc(t('mq_sd_no'))}</button><button type="button" class="btn" data-yes>${icon('check', 16)} ${esc(t('mq_sd_yes'))}</button></div>`;
    document.body.appendChild(d); d.showModal(); const q = (s) => d.querySelector(s), close = () => { d.close(); d.remove(); }; q('[data-x]').onclick = close; d.addEventListener('cancel', (e) => { e.preventDefault(); close(); });
    q('[data-see]').onclick = () => get({ file_path: 'r2:' + x.file_id }, false, window.open('', '_blank')); d.querySelectorAll('[data-w]').forEach(b => { b.onclick = () => { q('[name=reply]').value = b.textContent; }; });
    const go = async (yes) => {
      const e = q('.err'), why = q('[name=reply]').value.trim(); e.hidden = true; if (!yes && why.length < 3) { e.textContent = t('mq_sd_need'); e.hidden = false; q('[name=reply]').focus(); return; }
      d.querySelectorAll('[data-yes],[data-no]').forEach(b => { b.disabled = true; });
      const { data, error } = await sb.rpc('md_sent_decide', { p_id: x.id, p_ok: yes, p_kind: q('[name=kind]').value, p_title: q('[name=title]').value.trim() || null, p_date: q('[name=on_date]').value || null, p_reply: yes ? null : why });
      if (error) { e.textContent = errText(error); e.hidden = false; d.querySelectorAll('[data-yes],[data-no]').forEach(b => { b.disabled = false; }); return; }
      if (data) filesApi({ action: 'delete', id: data }).catch(() => {}); close(); toast(t('saved')); await reload();
    };
    q('[data-yes]').onclick = () => go(true); q('[data-no]').onclick = () => go(false);
  }
  // the file in R2 first, then its line: a file is never left behind without a line
  M.drop = async (list) => { for (const r of list) { try { await filesApi({ action: 'delete', id: r.file_path.slice(3) }); } catch (e) { if (e.message !== 'not found') return { error: e }; } const { error } = await sb.from('md_docs').delete().eq('id', r.id); if (error) return { error }; M.rows = M.rows.filter(x => x !== r); } return {}; };
  M.clear = async (sid) => { for (const x of M.sent.filter(y => y.student_id === sid)) { try { await filesApi({ action: 'delete', id: x.file_id }); } catch (e) { if (e.message !== 'not found') return { error: e }; } } return M.drop((M.rows || []).filter(r => r.student_id === sid)); };
  return M;
})();
