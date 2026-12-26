// Admin panel → "Who has joined" (admin.html#join, administrators only): who has a portal account, class by class and staff,
// choosing class teachers, and printable invitation sheets (QR code + school join code). No database part of its own: it reads
// students, teachers and classes with the admin's rights and saves a class teacher with assign_class_head() (like Students → Classes).
// Labels admin-join-i18n.js (aj_), styles admin-join.css (aj-). Loaded before admin.js; $ and ME come from there.
const AJN = (() => {
  const REG = 'https://kegeyliqm.uz/portal/register.html?lang=kaa';
  const SHORT = 'kegeyliqm.uz/portal/register.html';
  // The sheet hangs in the classroom, so it is always in Karakalpak, whatever language the admin uses
  const SHEET = {
    school: 'Kegeyli rayonı qánigelestirilgen mektebi', h: 'Mektep portalına qosılıń', staff: 'Muǵallimler hám xızmetkerler',
    cls: (c) => `${c} klass`, code: 'Mektep kodı',
    s1: 'Telefon kamerası menen QR-kodtı skanerleń.',
    s2: 'Mektep kodın jazıń. «Oqıwshı» degendi, klassıńızdı hám dizimnen óz atıńızdı saylań.',
    s2t: 'Mektep kodın jazıń. «Muǵallim» degendi saylań, familiya hám atıńızdı tolıq jazıń.',
    s3: 'Elektron pochtańızdı hám jańa parol jazıń. Soń pochtańızǵa kelgen xattaǵı siltemeni ashıń.',
    help: 'Járdem kerek bolsa, klass basshıńızǵa yamasa mektep másláhátshisine aytıń.',
    helpt: 'Járdem kerek bolsa, mektep másláhátshisine aytıń.',
    list: 'Ele portalǵa qosılmaǵan oqıwshılar', listt: 'Ele portalǵa qosılmaǵan xızmetkerler'
  };
  let D = null, CODE = null;
  const nm = (s) => nameCase(s || '');
  const byName = (a, b) => nm(a.full_name).localeCompare(nm(b.full_name));
  const bar = (a, b) => `<div class="aj-bar" aria-hidden="true"><i style="width:${b ? Math.round(100 * a / b) : 0}%"></i></div>`;
  const of = (a, b) => esc(t('aj_of', { a, b }));
  const head = (c) => D.staff.find(x => (x.head_classes || []).includes(c.name));
  const chip = (ok) => `<span class="aj-chip ${ok ? 'ok' : 'no'}">${icon(ok ? 'check' : 'x', 13)} ${esc(t(ok ? 'aj_in' : 'aj_out'))}</span>`;

  async function load() {
    const [y, c, s, tt, p, k] = await Promise.all([
      sb.from('academic_years').select('id, is_current').eq('is_current', true),
      sb.from('classes').select('id, year_id, name, grade, letter').order('grade').order('letter'),
      fetchAll(() => sb.from('students').select('id, full_name, current_class_id, profile_id, status').eq('status', 'studying').order('id')),
      sb.from('teachers').select('slug, full_name, subject, position, kind, head_classes, profile_id').neq('kind', 'left').order('full_name'),
      fetchAll(() => sb.from('profiles').select('id, full_name, role, class_name').in('role', ['student', 'teacher', 'admin']).order('id')),
      sb.rpc('reg_get_code')
    ]);
    const bad = [y, c, s, tt, p].find(r => r.error);
    if (bad) throw bad.error;
    const year = (y.data[0] || {}).id;
    const classes = c.data.filter(x => x.year_id === year).map(x => {
      const all = s.data.filter(z => z.current_class_id === x.id);
      return { ...x, total: all.length, missing: all.filter(z => !z.profile_id).sort(byName) };
    }).sort((a, b) => a.grade - b.grade || a.name.localeCompare(b.name));
    const linked = new Set([...s.data, ...tt.data].map(x => x.profile_id).filter(Boolean));
    CODE = k.error ? null : (k.data || '').trim();
    D = { classes, students: s.data, staff: tt.data,
      // graduates (class G2026) have no studying record, so they are not counted here
      loose: p.data.filter(x => !linked.has(x.id) && !/^G\d{4}$/.test(x.class_name || '')) };
  }

  const missBox = (id, list, row) => list.length
    ? `<details class="aj-miss"><summary>${esc(t('aj_missing', { n: list.length }))}${icon('chevDown', 15)}</summary><ol>${list.map(row).join('')}</ol>
       <div class="aj-acts"><button type="button" class="btn ghost sm" data-aj-copy="${id}">${icon('paste', 15)} ${esc(t('aj_copy'))}</button>
       <button type="button" class="btn ghost sm" data-aj-list="${id}">${icon('file', 15)} ${esc(t('aj_print'))}</button></div></details>`
    : `<p class="aj-done">${icon('check', 15)} ${esc(t('aj_all_in'))}</p>`;
  const sheetBtn = (id) => `<button type="button" class="btn sm" data-aj-sheet="${id}"${CODE ? '' : ' disabled'}>${icon('idcard', 15)} ${esc(t(id === 'all' ? 'aj_sheets' : 'aj_sheet'))}</button>`;

  function classRow(c) {
    const h = head(c), opt = (x) => `<option value="${esc(x.slug)}"${h && h.slug === x.slug ? ' selected' : ''}>${esc(nm(x.full_name))}</option>`;
    const n = c.total - c.missing.length;
    return `<article class="aj-row" data-aj-class="${c.id}">
      <div class="aj-top"><h3>${esc(c.name)}</h3><div class="aj-prog"><span>${of(n, c.total)}</span>${bar(n, c.total)}</div></div>
      <div class="aj-head"><label for="ajh${c.id}">${esc(t('aj_head'))}</label>
        <select id="ajh${c.id}" data-aj-head="${c.id}"><option value="">${esc(t('aj_nohead'))}</option>${D.staff.filter(x => x.kind !== 'leader').map(opt).join('')}
        <optgroup label="—">${D.staff.filter(x => x.kind === 'leader').map(opt).join('')}</optgroup></select>${h ? chip(!!h.profile_id) : ''}</div>
      ${missBox(c.id, c.missing, x => `<li>${esc(nm(x.full_name))}</li>`)}
      ${c.missing.length ? sheetBtn(c.id) : ''}</article>`;
  }
  // class teachers first: the rest of the portal depends on them
  const staffMissing = () => D.staff.filter(x => !x.profile_id).sort((a, b) => ((b.head_classes || []).length > 0) - ((a.head_classes || []).length > 0) || byName(a, b));
  const staffNote = (x) => [(x.head_classes || []).length ? x.head_classes.join(', ') : '', x.subject || x.position || ''].filter(Boolean).join(' · ');

  function draw(open) {
    const box = $('joinBox'), sj = D.students.filter(x => x.profile_id).length, fj = D.staff.filter(x => x.profile_id).length;
    const heads = D.classes.map(head), hj = heads.filter(h => h && h.profile_id).length, sm = staffMissing();
    const tile = (key, a, b) => `<div class="aj-tile"><span>${esc(t(key))}</span><b>${of(a, b)}</b>${bar(a, b)}</div>`;
    box.innerHTML = `<div class="aj-intro"><h1>${esc(t('aj_h'))}</h1><p class="muted">${esc(t('aj_p'))}</p></div>
      ${CODE ? '' : `<div class="aj-warn" role="status">${icon('alert', 20)}<div><b>${esc(t('aj_nocode_h'))}</b><p>${esc(t('aj_nocode_p'))}</p></div><a class="btn sm" href="#students" data-aj-code>${esc(t('aj_setcode'))}</a></div>`}
      <div class="aj-tiles">${tile('aj_heads', hj, D.classes.length)}${tile('aj_staff', fj, D.staff.length)}${tile('aj_students', sj, D.students.length)}</div>
      <section class="card"><div class="card-h"><h2><span class="ic">${icon('users', 18)}</span> ${esc(t('aj_classes'))}</h2>${D.classes.some(c => c.missing.length) ? sheetBtn('all') : ''}</div>
        <div class="aj-grid">${D.classes.map(classRow).join('')}</div></section>
      <section class="card"><div class="card-h"><h2><span class="ic">${icon('grad', 18)}</span> ${esc(t('aj_staff'))}</h2>${sm.length ? sheetBtn('staff') : ''}</div>
        <div class="aj-prog">${of(fj, D.staff.length)}${bar(fj, D.staff.length)}</div>
        ${missBox('staff', sm, x => `<li>${esc(nm(x.full_name))}${staffNote(x) ? ` <small>${esc(staffNote(x))}</small>` : ''}</li>`)}</section>
      ${D.loose.length ? `<section class="card"><h2 class="aj-h2">${esc(t('aj_loose_h', { n: D.loose.length }))}</h2><p class="muted small">${esc(t('aj_loose_p'))}</p>
        <ul class="aj-loose">${D.loose.sort(byName).map(x => `<li>${esc(nm(x.full_name) || '—')} <small>${esc(ROLE_LABEL(x.role))}${x.class_name ? ' · ' + esc(x.class_name) : ''}</small></li>`).join('')}</ul></section>` : ''}`;
    if (open) box.querySelector(`#ajh${open}`)?.focus();
  }

  // ---------- printing: the pages are put into #ajPrint, which is the only thing on paper (admin-join.css) ----------
  function print(pages) {
    let el = document.getElementById('ajPrint');
    if (!el) { el = document.createElement('div'); el.id = 'ajPrint'; el.lang = 'kaa'; document.body.appendChild(el); }
    el.innerHTML = pages.join('');
    document.body.classList.add('aj-printing');
    const done = () => document.body.classList.remove('aj-printing');
    window.addEventListener('afterprint', done, { once: true });
    // the logo must be there before the print window opens
    Promise.all([...el.querySelectorAll('img')].map(i => i.decode().catch(() => {}))).then(() => window.print());
  }
  const topLine = () => `<header><img src="/logo-512.png" alt=""><span>${esc(SHEET.school)}</span></header>`;
  const sheet = (title, staff) => `<section class="aj-page">${topLine()}<h1>${esc(SHEET.h)}</h1><h2>${esc(title)}</h2>
    <div class="aj-mid"><div class="aj-qr">${QR.svg(REG, { ecl: 'M', border: 2 })}<p>${esc(SHORT)}</p></div>
    <div class="aj-code"><span>${esc(SHEET.code)}</span><b>${esc(CODE)}</b></div></div>
    <ol><li>${esc(SHEET.s1)}</li><li>${esc(staff ? SHEET.s2t : SHEET.s2)}</li><li>${esc(SHEET.s3)}</li></ol><footer>${esc(staff ? SHEET.helpt : SHEET.help)}</footer></section>`;
  const names = (id) => id === 'staff' ? staffMissing().map(x => nm(x.full_name) + (staffNote(x) ? ` (${staffNote(x)})` : '')) : D.classes.find(c => String(c.id) === id).missing.map(x => nm(x.full_name));
  const titleOf = (id) => id === 'staff' ? SHEET.staff : SHEET.cls(D.classes.find(c => String(c.id) === id).name);

  document.addEventListener('click', async (e) => {
    const b = e.target.closest('[data-aj-sheet], [data-aj-list], [data-aj-copy], [data-aj-code]');
    if (!b || !D) return;
    const { ajSheet, ajList, ajCopy } = b.dataset;
    if (ajSheet) {
      if (!CODE) return;
      print(ajSheet === 'all' ? D.classes.filter(c => c.missing.length).map(c => sheet(SHEET.cls(c.name))) : [sheet(titleOf(ajSheet), ajSheet === 'staff')]);
    } else if (ajList) {
      const l = names(ajList);
      print([`<section class="aj-page aj-names">${topLine()}<h2>${esc(titleOf(ajList))}</h2><h3>${esc(ajList === 'staff' ? SHEET.listt : SHEET.list)}: ${l.length}</h3><ol>${l.map(x => `<li>${esc(x)}</li>`).join('')}</ol></section>`]);
    } else if (ajCopy) {
      const l = names(ajCopy);
      const text = `${titleOf(ajCopy)}. ${ajCopy === 'staff' ? SHEET.listt : SHEET.list} (${l.length}):\n${l.map((x, i) => `${i + 1}. ${x}`).join('\n')}\n\n${SHEET.h}: https://${SHORT}`;
      try { await navigator.clipboard.writeText(text); toast(t('aj_copied')); } catch { toast(t('aj_copy_bad'), 'err'); }
    } else setTimeout(() => { $('codeInput').scrollIntoView({ block: 'center' }); $('codeInput').focus(); }, 80);
  });
  document.addEventListener('change', async (e) => {
    const id = e.target.dataset && e.target.dataset.ajHead;
    if (!id || !D) return;
    const c = D.classes.find(x => String(x.id) === id), was = head(c), slug = e.target.value || null, who = D.staff.find(x => x.slug === slug);
    const back = () => { e.target.value = was ? was.slug : ''; };
    if (!(await ask(who ? t('aj_ask', { c: c.name, n: nm(who.full_name) }) : t('aj_ask_none', { c: c.name }), { danger: false }))) return back();
    const { error } = await sb.rpc('assign_class_head', { p_class: c.id, p_slug: slug });
    if (error) { back(); return toast(niceError(error), 'err'); }
    D.staff.forEach(x => { x.head_classes = (x.head_classes || []).filter(n => n !== c.name); });
    if (who) who.head_classes.push(c.name);
    toast(t('aj_saved', { c: c.name }));
    draw(id);
  });

  // Called by admin.js showTab() every time the tab opens: the numbers are read again
  async function open() {
    const box = $('joinBox');
    if (!D) box.innerHTML = '<div class="card skel" style="height:120px"></div>';
    try { await load(); draw(); }
    catch (err) { box.innerHTML = emptyState('alert', niceError(err)); }
  }
  return { open };
})();
