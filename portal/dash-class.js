// Dashboard for teachers: "My class" card for class heads (teacher_classes role 'head') and a Telegram reminder
// for staff who have not connected the bot yet. Labels live here (prefix dc_, styles dc-), like dash-study.js.
(function () {
  const L = (kaa, en, uz, ru) => ({ kaa, en, uz, ru })[LANG] ?? en;
  const T = {
    h: L('Meniń klasım', 'My class', 'Mening sinfim', 'Мой класс'),
    open: L('Klass dizimi', 'Class list', 'Sinf ro‘yxati', 'Список класса'),
    pupils: L('oqıwshı', 'students', 'o‘quvchi', 'учеников'),
    split: L('{g} qız · {b} ul', '{g} girls · {b} boys', '{g} qiz · {b} o‘g‘il', 'девочек: {g} · мальчиков: {b}'),
    certs: L('Sertifikatı bar', 'With certificates', 'Sertifikati bor', 'С сертификатами'),
    acc: L('Portalda akkauntı bar', 'Have a portal account', 'Portalda hisobi bor', 'Есть аккаунт в портале'),
    full: L('Maǵlıwmatı tolıq', 'Records complete', 'Ma’lumoti to‘liq', 'Данные заполнены'),
    fill: L('Tolıqtırıw', 'Fill in', 'To‘ldirish', 'Заполнить'),
    fillHint: L('Telefon, ata-ana telefonı, tuwılǵan kún hám jınısı. Tek siz hám administrator kóresiz.', 'Phone, parent’s phone, birthday and gender. Only you and the administrator see them.', 'Telefon, ota-ona telefoni, tug‘ilgan kun va jinsi. Faqat siz va administrator ko‘rasiz.', 'Телефон, телефон родителя, дата рождения и пол. Видите только вы и администратор.'),
    bday: L('Jaqın tuwılǵan kúnler', 'Birthdays this week', 'Yaqin tug‘ilgan kunlar', 'Дни рождения на неделе'),
    today: L('búgin', 'today', 'bugun', 'сегодня'), tomorrow: L('erteń', 'tomorrow', 'ertaga', 'завтра'),
    inN: L('{n} kúnnen keyin', 'in {n} days', '{n} kundan keyin', 'через {n} дн.'),
    noBday: L('Usı hápte tuwılǵan kún joq.', 'No birthdays this week.', 'Bu hafta tug‘ilgan kun yo‘q.', 'На этой неделе дней рождения нет.'),
    tgH: L('Tapsırmalardı Telegramda alıń', 'Get your tasks on Telegram', 'Topshiriqlarni Telegramda oling', 'Получайте поручения в Telegram'),
    tgP: L('Jańa tapsırma yamasa xat sorawı kelgende telefonıńızǵa xabar keledi.', 'A message comes to your phone when a new task or letter request arrives.', 'Yangi topshiriq yoki xat so‘rovi kelganda telefoningizga xabar keladi.', 'Когда приходит новое поручение или запрос письма, на телефон придёт сообщение.'),
    tgGo: L('Jalǵaw', 'Connect', 'Ulash', 'Подключить'),
    later: L('Keyin', 'Later', 'Keyinroq', 'Позже'),
    todayH: L('Búgin', 'Today', 'Bugun', 'Сегодня'),
    away: L('Búgin joq: {n}', 'Away today: {n}', 'Bugun yo‘q: {n}', 'Сегодня нет: {n}'),
    noAway: L('Búginge sebep arzası joq.', 'No absence requests for today.', 'Bugunga sabab arizasi yo‘q.', 'На сегодня заявлений об отсутствии нет.'),
    wait: L('kútilmekte', 'waiting', 'kutilmoqda', 'ожидает'),
    parents: L('Ata-anası portalda', 'Parents on the portal', 'Ota-onasi portalda', 'Родители на портале'),
    desk: L('Arzalar', 'Requests', 'Arizalar', 'Заявления')
  };
  if (typeof sb === 'undefined') return;
  const pad = (n) => String(n).padStart(2, '0');

  async function myClass(me) {
    const { data: hc } = await sb.from('teacher_classes').select('class_id').eq('profile_id', me).eq('role', 'head');
    const box = document.getElementById('classCard');
    if (!hc || !hc.length || !box) return;
    // only this year's classes (teacher_classes keeps old years too)
    const { data: cy } = await sb.from('academic_years').select('id').eq('is_current', true).maybeSingle();
    const { data: cl } = await sb.from('classes').select('id, name, year_id').in('id', hc.map(x => x.class_id));
    const cls = (cl || []).filter(c => !cy || c.year_id === cy.id).sort((a, b) => a.name.localeCompare(b.name));
    if (!cls.length) return;
    const ids = cls.map(c => c.id);
    const { data: st } = await sb.from('students').select('id, full_name, gender, profile_id, current_class_id').in('current_class_id', ids).eq('status', 'studying').order('full_name');
    const list = st || [], sid = list.map(s => s.id);
    const [pv, ce] = sid.length ? await Promise.all([
      sb.from('student_private').select('student_id, birth_date, phone, guardian1_phone').in('student_id', sid),
      sb.from('student_exam_certificates').select('student_id').in('student_id', sid)
    ]) : [{ data: [] }, { data: [] }];
    const P = Object.fromEntries((pv.data || []).map(r => [r.student_id, r])), C = new Set((ce.data || []).map(r => r.student_id));
    const today = new Date(localDay() + 'T00:00:00');
    const blocks = cls.map(c => {
      const ss = list.filter(s => s.current_class_id === c.id), n = ss.length || 1;
      const girls = ss.filter(s => s.gender === 'female').length, boys = ss.filter(s => s.gender === 'male').length;
      const full = ss.filter(s => { const p = P[s.id] || {}; return p.phone && p.guardian1_phone && p.birth_date && s.gender; }).length;
      const withC = ss.filter(s => C.has(s.id)).length, acc = ss.filter(s => s.profile_id).length;
      const bd = ss.map(s => {
        const b = (P[s.id] || {}).birth_date; if (!b) return null;
        const [, m, d] = b.split('-').map(Number);
        let next = new Date(today.getFullYear(), m - 1, d); if (next < today) next = new Date(today.getFullYear() + 1, m - 1, d);
        const k = Math.round((next - today) / 864e5);
        return k <= 7 ? { s, k, d: pad(d) + '.' + pad(m) } : null;
      }).filter(Boolean).sort((a, b) => a.k - b.k);
      const pc = (x) => Math.round(x / n * 100);
      const stat = (label, v, href, warn) => `<a class="dc-st${warn ? ' warn' : ''}" href="${href}"><b>${v}<small> / ${ss.length}</small></b><span>${esc(label)}</span><i class="dc-bar"><i style="width:${pc(typeof v === 'number' ? v : 0)}%"></i></i></a>`;
      const base = 'students.html?class=' + c.id;
      return `<div class="dc-cls">
        <div class="dc-top"><div><b class="dc-name">${esc(c.name)}</b> <span class="muted small">${ss.length} ${esc(T.pupils)} · ${esc(T.split.replace('{g}', girls).replace('{b}', boys))}</span></div>
          <a class="btn ghost sm" href="${base}">${esc(T.open)} →</a></div>
        <div class="dc-stats">${stat(T.full, full, base + '&miss=any', full < ss.length)}${stat(T.certs, withC, base)}${stat(T.acc, acc, base)}</div>
        ${full < ss.length ? `<p class="dc-hint small">${icon('alert', 14)} ${esc(T.fillHint)} <a href="${base}&miss=any">${esc(T.fill)} →</a></p>` : ''}
        <div class="dc-today" data-dc-today="${esc(c.id)}"></div>
        <h3 class="dc-sub">${icon('star', 15)} ${esc(T.bday)}</h3>
        ${bd.length ? `<ul class="dc-bd">${bd.map(x => `<li><a href="student.html?id=${encodeURIComponent(x.s.id)}"><b>${esc(x.s.full_name)}</b><small>${esc(x.d)} · ${esc(x.k === 0 ? T.today : x.k === 1 ? T.tomorrow : T.inN.replace('{n}', x.k))}</small></a></li>`).join('')}</ul>`
          : `<p class="muted small">${esc(T.noBday)}</p>`}</div>`;
    }).join('');
    box.innerHTML = `<div class="card-h"><h2><span class="ic">${icon('users', 18)}</span> ${esc(T.h)}</h2></div>${blocks}`;
    box.hidden = false;
    todayLine(cls, list).catch(e => console.warn('class card today', e));
  }

  // "Today" line: who is away today (absence requests of the class, not rejected) and how many pupils have a parent linked
  // (sql/147; one parent_links_list call per pupil, kept 10 minutes in sessionStorage kq-dc-par)
  async function todayLine(cls, list) {
    const day = localDay();
    const r = await sb.rpc('abs_desk', { p_action: 'list', p_req: {} });
    const items = (r.data && r.data.ok && Array.isArray(r.data.items)) ? r.data.items : [];
    let par = null;
    if (typeof FEATURES !== 'undefined' && FEATURES.parents && list.length) {
      try { const c = JSON.parse(sessionStorage.getItem('kq-dc-par') || 'null'); if (c && Date.now() - c.at < 6e5) par = c.v; } catch {}
      if (!par) {
        par = {};
        for (let i = 0; i < list.length; i += 6) await Promise.all(list.slice(i, i + 6).map(async s => { const q = await sb.rpc('parent_links_list', { p_student: s.id }); par[s.id] = Array.isArray(q.data) && q.data.length > 0; }));
        try { sessionStorage.setItem('kq-dc-par', JSON.stringify({ at: Date.now(), v: par })); } catch {}
      }
    }
    cls.forEach(c => {
      const el = document.querySelector(`[data-dc-today="${c.id}"]`); if (!el) return;
      const ss = list.filter(s => s.current_class_id === c.id);
      const away = items.filter(a => a.cls === c.name && a.status !== 'Rejected' && a.from <= day && (a.to || a.from) >= day);
      const pn = par ? ss.filter(s => par[s.id]).length : null;
      el.innerHTML = `<h3 class="dc-sub">${icon('calendar', 15)} ${esc(T.todayH)}</h3>
        ${away.length ? `<p class="dc-away"><b>${esc(T.away.replace('{n}', away.length))}</b> ${away.map(a => `<span>${esc(a.student)}${a.status === 'Approved' ? '' : ` <small class="muted">(${esc(T.wait)})</small>`}</span>`).join(', ')} <a class="small" href="absence-desk.html">${esc(T.desk)} →</a></p>`
          : `<p class="muted small">${esc(T.noAway)}</p>`}
        ${pn != null ? `<a class="dc-st" href="parents.html#${encodeURIComponent(c.name)}"><b>${pn}<small> / ${ss.length}</small></b><span>${esc(T.parents)}</span><i class="dc-bar"><i style="width:${ss.length ? Math.round(pn / ss.length * 100) : 0}%"></i></i></a>` : ''}`;
    });
  }

  async function tgNudge(me) {
    const key = 'kq-tg-later-' + me;
    try { const v = +localStorage.getItem(key); if (v && Date.now() - v < 7 * 864e5) return; } catch { return; }
    const { data, error } = await sb.from('telegram_links').select('profile_id').eq('profile_id', me).maybeSingle();
    if (error || data) return;
    const box = document.getElementById('tgNudge');
    if (!box) return;
    box.innerHTML = `<span class="dc-tg-ic">${icon('send', 20)}</span><div class="dc-tg-tx"><b>${esc(T.tgH)}</b><small>${esc(T.tgP)}</small></div>
      <a class="btn sm" href="profile.html#notify">${esc(T.tgGo)}</a><button type="button" class="btn ghost sm" id="tgLater">${esc(T.later)}</button>`;
    box.hidden = false;
    document.getElementById('tgLater').onclick = () => { try { localStorage.setItem(key, String(Date.now())); } catch {} box.hidden = true; };
  }

  (async () => {
    const { data: { session } } = await sb.auth.getSession();
    if (!session) return;
    const { data: p } = await sb.from('profiles').select('role').eq('id', session.user.id).maybeSingle();
    if (!isStaff(p)) return;
    myClass(session.user.id).catch(e => console.warn('class card', e));
    tgNudge(session.user.id).catch(e => console.warn('telegram nudge', e));
  })();
})();
