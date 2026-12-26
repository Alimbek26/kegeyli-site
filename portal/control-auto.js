// Control panel → "Automatic posts" (control.html#auto, sql/202): a switch for each kind of automatic website post and for each person.
// Loaded BEFORE control.js, uses its helpers when the tab opens. Who and what: data/auto-posts.json (made by every website build,
// write_panel() in _src/bdaypost.py); switches: auto_post_home() / auto_post_set(). Labels cp_au_* here, styles cpa- in control.css.
// Certificate posts (sql/203): card certCard() ← auto_cert_next(); rules auto_cert_opts_set(), one result out of a made post auto_cert_show(); the words
// and the picture of the post are made by _src/certpost.py. C = null: 203 not run, the card is not shown.
// A new kind of post = a row in KINDS + auto_post_kinds() in SQL + its part in the build.
Object.assign(TR, {
  cp_tab_auto: L('Avtomat postlar', 'Automatic posts', 'Avtomatik postlar', 'Автопосты'), cp_tool_auto: L('Avtomat postlar', 'Automatic posts', 'Avtomatik postlar', 'Автопосты'),
  cp_au_p: L('Saytta ózi shıǵatuǵın jańalıqlar. Ózgeris keyingi túnnen baslap isleydi; shıqqan postlar saytta qaladı.', 'News that appears on the website by itself. A change works from the next night; posts already made stay on the website.', 'Saytda o‘zi chiqadigan yangiliklar. O‘zgarish keyingi tundan ishlaydi; chiqqan postlar saytda qoladi.', 'Новости, которые появляются на сайте сами. Изменение действует со следующей ночи; вышедшие посты остаются.'),
  cp_au_k_teacher_bday: L('Muǵallimlerdiń tuwılǵan kúni', 'Teachers’ birthdays', 'O‘qituvchilarning tug‘ilgan kuni', 'Дни рождения учителей'),
  cp_au_kp_teacher_bday: L('Tuwılǵan kúni túnde 4 tilde post shıǵadı', 'A post in 4 languages just after midnight on the day', 'Tug‘ilgan kuni tunda 4 tilda post chiqadi', 'Пост на 4 языках сразу после полуночи'),
  cp_au_on: L('Qosılǵan', 'On', 'Yoqilgan', 'Включено'), cp_au_off: L('Óshirilgen', 'Off', 'O‘chirilgan', 'Выключено'),
  cp_au_alloff: L('Bul postlar óshirilgen. Tómendegi tańlawlar saqlanadı.', 'These posts are off. The choices below are kept.', 'Bu postlar o‘chirilgan. Quyidagi tanlovlar saqlanadi.', 'Эти посты выключены. Выбор ниже сохранён.'),
  cp_au_f_all: L('Hámmesi', 'All', 'Hammasi', 'Все'), cp_au_f_soon: L('30 kún ishinde', 'Next 30 days', '30 kun ichida', 'Ближайшие 30 дней'),
  cp_au_f_off: L('Óshirilgenler', 'Switched off', 'O‘chirilganlar', 'Выключенные'), cp_au_f_miss: L('Maǵlıwmat jetispeydi', 'Something missing', 'Ma’lumot yetishmaydi', 'Не хватает данных'),
  cp_au_find: L('Muǵallimdi izlew', 'Find a teacher', 'O‘qituvchini qidirish', 'Найти учителя'), cp_au_none: L('Hesh kim tabılmadı', 'Nobody found', 'Hech kim topilmadi', 'Никого не найдено'),
  cp_au_today: L('búgin', 'today', 'bugun', 'сегодня'), cp_au_tom: L('erteń', 'tomorrow', 'ertaga', 'завтра'), cp_au_in: L('{n} kúnnen keyin', 'in {n} days', '{n} kundan keyin', 'через {n} дн.'),
  cp_au_nodate: L('Tuwılǵan kúni kiritilmegen, post shıqpaydı', 'No birthday on the site, so no post', 'Tug‘ilgan kuni kiritilmagan, post chiqmaydi', 'Нет даты рождения, поста не будет'),
  cp_au_noph: L('Súwreti joq', 'No photo', 'Surati yo‘q', 'Нет фото'), cp_au_see: L('Kóriw', 'Preview', 'Ko‘rish', 'Просмотр'), cp_au_close: L('Jabıw', 'Close', 'Yopish', 'Закрыть'),
  cp_au_sw: L('{n}: avtomat post', '{n}: automatic post', '{n}: avtomatik post', '{n}: автопост'),
  cp_au_saved_on: L('Qosıldı: {n}', 'Switched on: {n}', 'Yoqildi: {n}', 'Включено: {n}'), cp_au_saved_off: L('Óshirildi: {n}', 'Switched off: {n}', 'O‘chirildi: {n}', 'Выключено: {n}'),
  cp_au_late: L('Saqlandı. Búgingi postqa tásir etpeydi, keyingi jıldan isleydi.', 'Saved. It does not change today’s post; it works from next year.', 'Saqlandi. Bugungi postga ta’sir qilmaydi, keyingi yildan ishlaydi.', 'Сохранено. На сегодняшний пост не влияет, действует со следующего года.'),
  cp_au_posts: L('Shıqqan postlar', 'Posts made', 'Chiqqan postlar', 'Вышедшие посты'), cp_au_noposts: L('Ele avtomat post shıqqan joq', 'No automatic posts yet', 'Hali avtomatik post chiqmagan', 'Автопостов ещё не было'),
  cp_au_log: L('Kim ózgertti', 'Who changed what', 'Kim o‘zgartirdi', 'Кто что менял'),
  cp_au_k_cert: L('Sertifikat qutlıqlawları', 'Certificate congratulations', 'Sertifikat tabriklari', 'Поздравления с сертификатами'),
  cp_au_kp_cert: L('Hár dúyshembi: ótken háptede portalǵa qosılǵan jańa sertifikatlar ushın 4 tilde bir post', 'Every Monday: one post in 4 languages for the new certificates added to the portal in the past week', 'Har dushanba: o‘tgan haftada portalga qo‘shilgan yangi sertifikatlar uchun 4 tilda bitta post', 'Каждый понедельник: один пост на 4 языках о новых сертификатах, добавленных за прошлую неделю'),
  cp_au_c_intl: L('Xalıqaralıq sertifikatlar', 'International certificates', 'Xalqaro sertifikatlar', 'Международные сертификаты'), cp_au_c_intl_d: L('SAT, IELTS hám basqalar', 'SAT, IELTS and others', 'SAT, IELTS va boshqalar', 'SAT, IELTS и другие'),
  cp_au_c_nat: L('Milliy sertifikatlar', 'National certificates', 'Milliy sertifikatlar', 'Национальные сертификаты'), cp_au_c_nat_d: L('Mektep pánleri boyınsha', 'In school subjects', 'Maktab fanlari bo‘yicha', 'По школьным предметам'),
  cp_au_c_te: L('Ustazlardıń atı', 'Names of the teachers', 'Ustozlarning ismi', 'Имена учителей'), cp_au_c_te_d: L('Oqıwshıǵa usı pánnen sabaq bergen barlıq muǵallimler', 'All teachers who teach the student this subject', 'O‘quvchiga shu fandan dars bergan barcha o‘qituvchilar', 'Все учителя, которые ведут у ученика этот предмет'),
  cp_au_c_sat: L('SAT, eń kemi', 'SAT, at least', 'SAT, kamida', 'SAT, не ниже'), cp_au_c_ielts: L('IELTS, eń kemi', 'IELTS, at least', 'IELTS, kamida', 'IELTS, не ниже'), cp_au_c_lv: L('Eń tómengi dáreje', 'Lowest level', 'Eng past daraja', 'Самый низкий уровень'),
  cp_au_c_any: L('hár qanday', 'any score', 'har qanday', 'любой балл'), cp_au_c_ok: L('Saqlandı', 'Saved', 'Saqlandi', 'Сохранено'),
  cp_au_c_next: L('Keyingi post: {d}', 'Next post: {d}', 'Keyingi post: {d}', 'Следующий пост: {d}'), cp_au_c_empty: L('Ele jańa sertifikat joq. Jańası qosılsa, usı jerde kórinedi.', 'No new certificates yet. When one is added, it appears here.', 'Hali yangi sertifikat yo‘q. Yangisi qo‘shilsa, shu yerda ko‘rinadi.', 'Новых сертификатов пока нет. Когда появятся, они будут здесь.'),
  cp_au_c_done: L('Shıqqan postlardaǵı nátiyjeler', 'Results in posts already made', 'Chiqqan postlardagi natijalar', 'Результаты в вышедших постах'), cp_au_c_done_p: L('Óshirilse, keyingi túnde posttan alıp taslanadı.', 'Switched off, it leaves the post the next night.', 'O‘chirilsa, keyingi tunda postdan olib tashlanadi.', 'Если выключить, следующей ночью исчезнет из поста.'),
  cp_au_c_not: L('Muǵallimi tabılmadı', 'No teacher found', 'O‘qituvchisi topilmadi', 'Учитель не найден'),
  cp_au_e_sql: L('Bul bólim ushın portal/sql/202-auto-posts.sql faylın iske túsiriw kerek.', 'This tab needs the file portal/sql/202-auto-posts.sql to be run.', 'Bu bo‘lim uchun portal/sql/202-auto-posts.sql faylini ishga tushirish kerak.', 'Для этого раздела нужно выполнить файл portal/sql/202-auto-posts.sql.'),
  cp_au_e_data: L('Muǵallimler dizimi júklenbedi. Sayt qayta qurılǵannan keyin kóriń.', 'The list of teachers could not be loaded. Look again after the website is rebuilt.', 'O‘qituvchilar ro‘yxati yuklanmadi. Sayt qayta qurilgach ko‘ring.', 'Список учителей не загрузился. Проверьте после пересборки сайта.'),
});
const CAU = (() => {
  const KINDS = ['teacher_bday'];
  const LI = { kaa: 0, en: 1, uz: 2, ru: 3 };
  let D = null, S = null, C = null, F = 'all', Q = '';
  const isOn = (k, w = '') => { const r = S.now.find(x => x.k === k && x.w === w); return r ? r.on : true; };   // no line = on
  const today = () => new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Tashkent' }).format(new Date());
  function left(md) {   // days to the next birthday
    if (!md) return null;
    const now = Date.parse(today()), y = +today().slice(0, 4), at = (yy) => { const m = +md.slice(0, 2), d = +md.slice(3), leap = new Date(Date.UTC(yy, 1, 29)).getUTCMonth() === 1; return Date.UTC(yy, m - 1, m === 2 && d === 29 && !leap ? 28 : d); };
    let n = at(y); if (n < now) n = at(y + 1);
    return Math.round((n - now) / 864e5);
  }
  const MON = { kaa: ['yanvar', 'fevral', 'mart', 'aprel', 'may', 'iyun', 'iyul', 'avgust', 'sentyabr', 'oktyabr', 'noyabr', 'dekabr'], uz: ['yanvar', 'fevral', 'mart', 'aprel', 'may', 'iyun', 'iyul', 'avgust', 'sentabr', 'oktabr', 'noyabr', 'dekabr'] };
  const date = (md) => MON[LANG] ? `${+md.slice(3)}-${MON[LANG][+md.slice(0, 2) - 1]}` : new Intl.DateTimeFormat(LANG === 'ru' ? 'ru' : 'en-GB', { day: 'numeric', month: 'long', timeZone: 'UTC' }).format(new Date(`2028-${md}T00:00:00Z`));
  const inDays = (n) => n === 0 ? t('cp_au_today') : n === 1 ? t('cp_au_tom') : t('cp_au_in', { n });
  const person = (s) => D.people.find(p => p.s === s);
  const nice = (h) => esc(h).replace(/&lt;(\/?b|br)&gt;/g, '<$1>');   // the build's own bold and line breaks, nothing else
  const face = (p) => p.ph ? `<img class="cpa-face" src="/photos/teachers/${esc(p.s)}-s.jpg" alt="" width="44" height="44" loading="lazy">` : `<span class="cpa-face cpa-ini">${esc(initials(p.n))}</span>`;
  const sw = (k, w, on, name, dis) => `<label class="cpn-sw"><input type="checkbox" role="switch" data-k="${k}" data-w="${esc(w)}"${on ? ' checked' : ''}${dis ? ' disabled' : ''} aria-label="${esc(name)}"><i></i></label>`;

  const miss = (p) => !p.md || !p.ph;
  const FIL = { all: () => true, soon: (p) => p.md && left(p.md) <= 30, off: (p) => p.md && !isOn('teacher_bday', p.s), miss };
  function rows() {
    const q = Q.toLowerCase(), l = D.people.filter(FIL[F]).filter(p => !q || p.n.toLowerCase().includes(q) || p.s.replace(/-/g, ' ').includes(q))
      .sort((a, b) => (left(a.md) ?? 999) - (left(b.md) ?? 999) || a.n.localeCompare(b.n));
    if (!l.length) return `<li class="muted">${esc(t('cp_au_none'))}</li>`;
    return l.map(p => { const on = p.md && isOn('teacher_bday', p.s), n = left(p.md);
      return `<li class="cpa-row${on ? '' : ' cpa-off'}" data-s="${esc(p.s)}">${face(p)}
        <div class="cpa-who"><b>${esc(p.n)}</b><small class="muted">${p.md ? `${esc(date(p.md))} · ${esc(inDays(n))}` : esc(t('cp_au_nodate'))}</small>
          ${p.ph ? '' : `<span class="cpn-pill cpn-warn">${esc(t('cp_au_noph'))}</span>`}</div>
        ${p.t ? `<button type="button" class="btn ghost cpn-sm" data-see="${esc(p.s)}">${esc(t('cp_au_see'))}</button>` : ''}
        ${sw('teacher_bday', p.s, on, t('cp_au_sw', { n: p.n }), !p.md)}</li>`; }).join('');
  }
  // ---------- certificates ----------
  const SUBJ = { Matematika: ['Matematika', 'Mathematics', 'Matematika', 'Математика'], Fizika: ['Fizika', 'Physics', 'Fizika', 'Физика'], Kimyo: ['Ximiya', 'Chemistry', 'Kimyo', 'Химия'], Biologiya: ['Biologiya', 'Biology', 'Biologiya', 'Биология'],
    Geografiya: ['Geografiya', 'Geography', 'Geografiya', 'География'], Tarix: ['Tariyx', 'History', 'Tarix', 'История'], 'Qoraqalpoq tili va adabiyoti': ['Qaraqalpaq tili', 'Karakalpak', 'Qoraqalpoq tili', 'Каракалпакский язык'],
    'Ona tili va adabiyot (O‘zb)': ['Ózbek tili', 'Uzbek', 'O‘zbek tili', 'Узбекский язык'], 'Rus tili va adabiyoti (rus)': ['Rus tili', 'Russian', 'Rus tili', 'Русский язык'] };
  const res = (x) => x.k === 'nat' ? `${SUBJ[x.s] ? SUBJ[x.s][LI[LANG] ?? 0] : x.s} · ${x.l} · ${x.r}` : `${{ sat: 'SAT', ielts: 'IELTS' }[x.k] || x.y} ${x.r || x.l || ''}`;
  const dayOf = (d) => date(d.slice(5));
  const certLi = (x, box) => `<li class="cpa-row cpa-cert${x.on ? '' : ' cpa-off'}"><div class="cpa-who"><b>${esc(x.n)} <span class="muted">${esc(x.c || '')}</span></b><span class="cpa-res">${esc(res(x))}</span>
      <small class="muted">${x.t.length ? esc(x.t.map(s => person(s)?.n || s).join(', ')) : C.opts.teachers ? esc(t('cp_au_c_not')) : ''}</small></div>${box}</li>`;
  const certName = (w) => { const id = +w.slice(1), x = C?.rows.find(r => r.w === w) || C?.done.find(r => r.id === id); return x ? `${x.n}, ${res(x)}` : w; };
  function certCard() {
    const o = C.opts, on = isOn('cert'), opt = (id, v, name) => `<label class="cpn-sw"><input type="checkbox" role="switch" data-o="${id}"${v ? ' checked' : ''} aria-label="${esc(name)}"><i></i></label>`;
    const sel = (id, l, vals, cur) => { if (!vals.some(v => String(v[0]) === String(cur))) vals.push([cur, cur]); return `<label class="cpa-sel"><span>${esc(t(l))}</span><select data-o="${id}">${vals.map(([v, n]) => `<option value="${esc(v)}"${String(v) === String(cur) ? ' selected' : ''}>${esc(n)}</option>`).join('')}</select></label>`; };
    const any = [0, t('cp_au_c_any')], nums = (a, b, st, f) => { const l = [any]; for (let v = a; v <= b; v += st) l.push([v, f(v)]); return l; };
    const row = (id, l, more) => `<li><div class="cpa-who"><b>${esc(t(l))}</b><small class="muted">${esc(t(l + '_d'))}</small>${more && o[id] ? `<div class="cpa-sels">${more}</div>` : ''}</div>${opt(id, o[id], t(l))}</li>`;
    return `<section class="card cpn-card cpa-kind" data-kind="cert">
      <header class="cpa-head"><div><h2>${esc(t('cp_au_k_cert'))}</h2><p class="muted small">${esc(t('cp_au_kp_cert'))}</p></div>
        <span class="cpn-pill ${on ? 'cpn-ok' : 'cpn-none'}">${esc(t(on ? 'cp_au_on' : 'cp_au_off'))}</span>${sw('cert', '', on, t('cp_au_k_cert'))}</header>
      ${on ? '' : `<p class="cpn-note">${ci('pause', 16)} <span>${esc(t('cp_au_alloff'))}</span></p>`}
      <ul class="cpa-list cpa-opts${on ? '' : ' cpa-dim'}">
        ${row('intl_on', 'cp_au_c_intl', sel('sat_min', 'cp_au_c_sat', nums(1000, 1500, 100, String), +o.sat_min) + sel('ielts_min', 'cp_au_c_ielts', nums(5, 8, .5, v => v.toFixed(1)), +o.ielts_min))}
        ${row('nat_on', 'cp_au_c_nat', sel('nat', 'cp_au_c_lv', ['A+', 'A', 'B+', 'B', 'C+', 'C'].map(v => [v, v]), o.nat))}
        ${row('teachers', 'cp_au_c_te')}</ul>
      <h3 class="cpa-h3">${esc(t('cp_au_c_next', { d: dayOf(C.day) }))}</h3>
      ${C.rows.length ? `<ul class="cpa-list${on ? '' : ' cpa-dim'}">${C.rows.map(x => certLi(x, sw('cert', x.w, x.on, `${x.n}, ${res(x)}`))).join('')}</ul>` : `<p class="muted">${esc(t('cp_au_c_empty'))}</p>`}
      ${C.done.length ? `<details class="cpa-done"${DONE ? ' open' : ''}><summary>${esc(t('cp_au_c_done'))} (${C.done.length})</summary><p class="muted small">${esc(t('cp_au_c_done_p'))}</p>
        <ul class="cpa-list">${C.done.map(x => certLi(x, `<label class="cpn-sw"><input type="checkbox" role="switch" data-done="${+x.id}"${x.on ? ' checked' : ''} aria-label="${esc(`${x.n}, ${res(x)}`)}"><i></i></label>`)).join('')}</ul></details>` : ''}</section>`;
  }
  let DONE = false;
  async function certChange(i, P) {   // a rule, or one result of a made post
    const y = window.scrollY, key = i.dataset.o ? `[data-o="${i.dataset.o}"]` : `[data-done="${i.dataset.done}"]`; i.disabled = true;
    try {
      if (i.dataset.done) await rpc('auto_cert_show', { p_id: +i.dataset.done, p_on: i.checked });
      else await rpc('auto_cert_opts_set', { p_opts: { ...C.opts, [i.dataset.o]: i.type === 'checkbox' ? i.checked : i.dataset.o === 'nat' ? i.value : +i.value } });
      C = await rpc('auto_cert_next'); toast(t('cp_au_c_ok'));
    } catch (er) { toast(niceError(er), 'err'); }
    if (TAB === 'auto') { draw(P); window.scrollTo(0, y); P.querySelector(key)?.focus({ preventScroll: true }); }
  }
  function draw(P) {
    const cnt = (f) => D.people.filter(FIL[f]).length;
    P.innerHTML = `${paneHead('page', 'cp_tab_auto', 'cp_au_p')}
      ${KINDS.map(k => { const on = isOn(k); return `<section class="card cpn-card cpa-kind" data-kind="${k}">
        <header class="cpa-head"><div><h2>${esc(t('cp_au_k_' + k))}</h2><p class="muted small">${esc(t('cp_au_kp_' + k))}</p></div>
          <span class="cpn-pill ${on ? 'cpn-ok' : 'cpn-none'}">${esc(t(on ? 'cp_au_on' : 'cp_au_off'))}</span>${sw(k, '', on, t('cp_au_k_' + k))}</header>
        ${on ? '' : `<p class="cpn-note">${ci('pause', 16)} <span>${esc(t('cp_au_alloff'))}</span></p>`}
        <div class="cpn-stats cpa-fil">${Object.keys(FIL).map(f => `<button type="button" class="cpn-stat" data-f="${f}" aria-pressed="${F === f}"><b>${cnt(f)}</b><span>${esc(t('cp_au_f_' + f))}</span></button>`).join('')}</div>
        <label class="cpn-search cpa-find">${ci('search', 16)}<input id="cpaQ" type="search" value="${esc(Q)}" placeholder="${esc(t('cp_au_find'))}" aria-label="${esc(t('cp_au_find'))}"></label>
        <ul class="cpa-list${on ? '' : ' cpa-dim'}">${rows()}</ul></section>`; }).join('')}
      ${C ? certCard() : ''}
      <div class="cpn-two">
        <section class="card cpn-card"><h2>${ci('check', 19)} ${esc(t('cp_au_posts'))}</h2>${D.posts.length ? `<ul class="cpn-log">${D.posts.slice(0, 30).map(x => `<li><time>${esc(date(x.d.slice(5)))} ${esc(x.d.slice(0, 4))}</time><a href="${esc(/^\/news\//.test(x.u) ? x.u : '/news/')}" target="_blank" rel="noopener">${esc(person(x.s)?.n || x.n || x.s)}</a></li>`).join('')}</ul>` : `<p class="muted">${esc(t('cp_au_noposts'))}</p>`}</section>
        <section class="card cpn-card"><h2>${ci('history', 19)} ${esc(t('cp_au_log'))}</h2>${S.log.length ? `<ul class="cpn-log">${S.log.map(l => `<li><time>${esc(fmtDateTime(l.at))}</time><span><b>${esc(l.by || '—')}</b> ${esc(t(l.on ? 'cp_au_saved_on' : 'cp_au_saved_off', { n: l.w ? (l.k === 'cert' ? certName(l.w) : person(l.w)?.n || l.w) : t('cp_au_k_' + l.k) }))}</span></li>`).join('')}</ul>` : '<p class="muted">—</p>'}</section>
      </div>`;
    wire(P);
  }
  function wire(P) {
    const list = P.querySelector('.cpa-list');
    P.querySelectorAll('[data-f]').forEach(b => { b.onclick = () => { F = b.dataset.f; draw(P); P.querySelector(`[data-f="${F}"]`).focus(); }; });
    $('cpaQ').oninput = (e) => { Q = e.target.value.trim(); list.innerHTML = rows(); };
    P.onclick = (e) => { const b = e.target.closest('[data-see]'); if (b) see(person(b.dataset.see)); };
    P.querySelector('.cpa-done')?.addEventListener('toggle', (e) => { DONE = e.target.open; });
    P.onchange = async (e) => {
      const c = e.target.closest('[data-o], [data-done]'); if (c) return certChange(c, P);
      const i = e.target.closest('[data-k]'); if (!i) return;
      const k = i.dataset.k, w = i.dataset.w, on = i.checked, p = k === 'teacher_bday' && w && person(w), y = window.scrollY;
      i.disabled = true;
      try {
        await rpc('auto_post_set', { p_kind: k, p_who: w, p_on: on });
        S = await rpc('auto_post_home'); if (k === 'cert') C = await rpc('auto_cert_next');
        toast(p && left(p.md) === 0 ? t('cp_au_late') : t(on ? 'cp_au_saved_on' : 'cp_au_saved_off', { n: p ? p.n : w ? certName(w) : t('cp_au_k_' + k) }));
      } catch (er) { toast(niceError(er), 'err'); }
      if (TAB === 'auto') { draw(P); window.scrollTo(0, y); P.querySelector(`[data-k="${k}"][data-w="${w}"]`)?.focus({ preventScroll: true }); }
    };
  }
  function see(p, li = LI[LANG] ?? 0) {
    let d = $('cpaDlg');
    if (!d) { d = document.createElement('dialog'); d.id = 'cpaDlg'; d.className = 'cpa-dlg'; document.body.appendChild(d); d.addEventListener('click', (e) => { if (e.target === d) d.close(); }); }
    d.setAttribute('aria-label', p.n);
    d.innerHTML = `<div class="cpa-in"><div class="cpa-top"><div class="cpa-lang">${['kaa', 'en', 'uz', 'ru'].map((l, i) => `<button type="button" data-li="${i}" aria-pressed="${i === li}">${LANG_SHORT[l]}</button>`).join('')}</div>
      <button type="button" class="btn ghost cpn-sm" data-x>${ci('x', 15)} ${esc(t('cp_au_close'))}</button></div>
      ${p.pic ? `<img src="data/auto/${esc(p.s)}.jpg?v=${esc(D.made)}" alt="" width="640" height="360">` : ''}
      <h3>${esc(p.t[li])}</h3>${p.x[li].split('\n\n').map(x => `<p>${nice(x)}</p>`).join('')}</div>`;
    d.querySelector('[data-x]').onclick = () => d.close();
    d.querySelectorAll('[data-li]').forEach(b => { b.onclick = () => { see(p, +b.dataset.li); d.querySelector(`[data-li="${b.dataset.li}"]`).focus(); }; });
    if (!d.open) d.showModal();
  }
  async function tab(P) {
    P.innerHTML = skelPane();
    try { S = await rpc('auto_post_home'); }
    catch (e) { if (TAB === 'auto') P.innerHTML = isSql(e) ? `<div class="card">${emptyState('alert', t('cp_au_e_sql'))}</div>` : errHtml(e); return; }
    try { C = await rpc('auto_cert_next'); } catch (e) { C = null; if (!isSql(e)) toast(niceError(e), 'err'); }
    try { const r = await fetch('data/auto-posts.json', { cache: 'no-cache' }); if (!r.ok) throw 0; D = await r.json(); }
    catch { if (TAB === 'auto') P.innerHTML = `<div class="card">${emptyState('alert', t('cp_au_e_data'))}</div>`; return; }
    if (TAB === 'auto') draw(P);
  }
  return { tab };
})();
