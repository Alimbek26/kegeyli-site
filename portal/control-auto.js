// Control panel → "Automatic posts" (control.html#auto, sql/202): a switch for each kind of automatic website post and for each person.
// Loaded BEFORE control.js, uses its helpers when the tab opens. Who and what: data/auto-posts.json (made by every website build,
// write_panel() in _src/bdaypost.py); switches: auto_post_home() / auto_post_set(). Labels cp_au_* here, styles cpa- in control.css.
// A new kind of post = a row in KINDS + auto_post_kinds() in SQL + its part in the build.
Object.assign(TR, {
  cp_tab_auto: L('Avtomat postlar', 'Automatic posts', 'Avtomatik postlar', 'Автопосты'), cp_tool_auto: L('Avtomat postlar', 'Automatic posts', 'Avtomatik postlar', 'Автопосты'),
  cp_au_p: L('Saytta ózi shıǵatuǵın jańalıqlar. Ózgeris keyingi túnnen baslap isleydi; shıqqan postlar saytta qaladı.', 'News that appears on the website by itself. A change works from the next night; posts already made stay on the website.', 'Saytda o‘zi chiqadigan yangiliklar. O‘zgarish keyingi tundan ishlaydi; chiqqan postlar saytda qoladi.', 'Новости, которые появляются на сайте сами. Изменение действует со следующей ночи; вышедшие посты остаются.'),
  cp_au_k_teacher_bday: L('Muǵallimlerdiń tuwılǵan kúni', 'Teachers’ birthdays', 'O‘qituvchilarning tug‘ilgan kuni', 'Дни рождения учителей'),
  cp_au_kp_teacher_bday: L('Tuwılǵan kúni túnde 4 tilde post shıǵadı', 'A post in 4 languages just after midnight on the day', 'Tug‘ilgan kuni tunda 4 tilda post chiqadi', 'Пост на 4 языках сразу после полуночи'),
  cp_au_on: L('Qosılǵan', 'On', 'Yoqilgan', 'Включено'), cp_au_off: L('Óshirilgen', 'Off', 'O‘chirilgan', 'Выключено'),
  cp_au_alloff: L('Barlıq tuwılǵan kún postları óshirilgen. Tómendegi tańlawlar saqlanadı.', 'All birthday posts are off. The choices below are kept.', 'Barcha tug‘ilgan kun postlari o‘chirilgan. Quyidagi tanlovlar saqlanadi.', 'Все посты о днях рождения выключены. Выбор ниже сохранён.'),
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
  cp_au_log: L('Kim ózgertti', 'Who changed what', 'Kim o‘zgartirdi', 'Кто что менял'), cp_au_everyone: L('Barlıq postlar', 'All posts', 'Barcha postlar', 'Все посты'),
  cp_au_e_sql: L('Bul bólim ushın portal/sql/202-auto-posts.sql faylın iske túsiriw kerek.', 'This tab needs the file portal/sql/202-auto-posts.sql to be run.', 'Bu bo‘lim uchun portal/sql/202-auto-posts.sql faylini ishga tushirish kerak.', 'Для этого раздела нужно выполнить файл portal/sql/202-auto-posts.sql.'),
  cp_au_e_data: L('Muǵallimler dizimi júklenbedi. Sayt qayta qurılǵannan keyin kóriń.', 'The list of teachers could not be loaded. Look again after the website is rebuilt.', 'O‘qituvchilar ro‘yxati yuklanmadi. Sayt qayta qurilgach ko‘ring.', 'Список учителей не загрузился. Проверьте после пересборки сайта.'),
});
const CAU = (() => {
  const KINDS = ['teacher_bday'];
  const LI = { kaa: 0, en: 1, uz: 2, ru: 3 };
  let D = null, S = null, F = 'all', Q = '';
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
      <div class="cpn-two">
        <section class="card cpn-card"><h2>${ci('check', 19)} ${esc(t('cp_au_posts'))}</h2>${D.posts.length ? `<ul class="cpn-log">${D.posts.slice(0, 30).map(x => `<li><time>${esc(date(x.d.slice(5)))} ${esc(x.d.slice(0, 4))}</time><a href="${esc(/^\/news\//.test(x.u) ? x.u : '/news/')}" target="_blank" rel="noopener">${esc(person(x.s)?.n || x.s)}</a></li>`).join('')}</ul>` : `<p class="muted">${esc(t('cp_au_noposts'))}</p>`}</section>
        <section class="card cpn-card"><h2>${ci('history', 19)} ${esc(t('cp_au_log'))}</h2>${S.log.length ? `<ul class="cpn-log">${S.log.map(l => `<li><time>${esc(fmtDateTime(l.at))}</time><span><b>${esc(l.by || '—')}</b> ${esc(t(l.on ? 'cp_au_saved_on' : 'cp_au_saved_off', { n: l.w ? person(l.w)?.n || l.w : t('cp_au_everyone') }))}</span></li>`).join('')}</ul>` : '<p class="muted">—</p>'}</section>
      </div>`;
    wire(P);
  }
  function wire(P) {
    const list = P.querySelector('.cpa-list');
    P.querySelectorAll('[data-f]').forEach(b => { b.onclick = () => { F = b.dataset.f; draw(P); P.querySelector(`[data-f="${F}"]`).focus(); }; });
    $('cpaQ').oninput = (e) => { Q = e.target.value.trim(); list.innerHTML = rows(); };
    P.onclick = (e) => { const b = e.target.closest('[data-see]'); if (b) see(person(b.dataset.see)); };
    P.onchange = async (e) => {
      const i = e.target.closest('[data-k]'); if (!i) return;
      const k = i.dataset.k, w = i.dataset.w, on = i.checked, p = w && person(w), y = window.scrollY;
      i.disabled = true;
      try {
        await rpc('auto_post_set', { p_kind: k, p_who: w, p_on: on });
        S = await rpc('auto_post_home');
        toast(p && left(p.md) === 0 ? t('cp_au_late') : t(on ? 'cp_au_saved_on' : 'cp_au_saved_off', { n: p ? p.n : t('cp_au_k_' + k) }));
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
    try { const r = await fetch('data/auto-posts.json', { cache: 'no-cache' }); if (!r.ok) throw 0; D = await r.json(); }
    catch { if (TAB === 'auto') P.innerHTML = `<div class="card">${emptyState('alert', t('cp_au_e_data'))}</div>`; return; }
    if (TAB === 'auto') draw(P);
  }
  return { tab };
})();
