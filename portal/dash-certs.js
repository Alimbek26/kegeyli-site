/* ===== Dashboard: certificates "This week" (staff) and "My certificates" (students) =====
   Reads the same data as the website (cert_matrix) and the shared colour rules (cert-core.js).
   Staff: exams in the next 14 days, certificates running out within 30 days, new certificates of the last 7 days —
   admins for the whole school, teachers for their classes and the students they are responsible for.
   Students: their field and required certificates, groups (time, place, attendance, last mock), next exam. */
Object.assign(TR, {
  dw_title: L('Sertifikatlar · usı hápte', 'Certificates · this week', 'Sertifikatlar · shu hafta', 'Сертификаты · эта неделя'),
  dw_open: L('Sertifikat baqlawı', 'Certificate tracker', 'Sertifikat nazorati', 'Контроль сертификатов'),
  dw_exams: L('Jaqın imtixanlar', 'Upcoming exams', 'Yaqin imtihonlar', 'Ближайшие экзамены'),
  dw_exp: L('Múddeti pitiwge jaqın', 'Expiring soon', 'Muddati tugashiga yaqin', 'Скоро истекают'),
  dw_new: L('Jańa sertifikatlar', 'New certificates', 'Yangi sertifikatlar', 'Новые сертификаты'),
  dw_none_ex: L('14 kún ishinde imtixan joq.', 'No exams in the next 14 days.', '14 kun ichida imtihon yo‘q.', 'В ближайшие 14 дней экзаменов нет.'),
  dw_none_exp: L('30 kún ishinde pitetuǵın sertifikat joq.', 'Nothing expires in the next 30 days.', '30 kun ichida tugaydigan sertifikat yo‘q.', 'В ближайшие 30 дней ничего не истекает.'),
  dw_none_new: L('Sońǵı 7 kúnde jańa sertifikat joq.', 'No new certificates in the last 7 days.', 'Oxirgi 7 kunda yangi sertifikat yo‘q.', 'За 7 дней новых сертификатов нет.'),
  dw_today: L('búgin', 'today', 'bugun', 'сегодня'),
  dw_tomorrow: L('erteń', 'tomorrow', 'ertaga', 'завтра'),
  dw_in: L('{n} kúnnen keyin', 'in {n} days', '{n} kundan keyin', 'через {n} дн.'),
  dw_ago: L('{n} kún aldın', '{n} days ago', '{n} kun oldin', '{n} дн. назад'),
  dw_group: L('topar', 'group', 'guruh', 'группа'),
  mc_title: L('Meniń sertifikatlarım', 'My certificates', 'Mening sertifikatlarim', 'Мои сертификаты'),
  mc_field: L('Baǵdarım', 'My field', 'Yo‘nalishim', 'Моё направление'),
  mc_nofield: L('Baǵdar ele tańlanbaǵan: klass basshıńızǵa aytıń.', 'No field chosen yet: tell your class teacher.', 'Yo‘nalish hali tanlanmagan: sinf rahbaringizga ayting.', 'Направление не выбрано: скажите классному руководителю.'),
  mc_done: L('{a}/{b} kerekli sertifikat bar', '{a} of {b} required certificates done', '{a}/{b} kerakli sertifikat bor', 'Есть {a} из {b} нужных'),
  mc_groups: L('Tayarlıq toparlarım', 'My preparation groups', 'Tayyorlov guruhlarim', 'Мои группы подготовки'),
  mc_att: L('qatnasıw {p}%', 'attendance {p}%', 'davomat {p}%', 'посещаемость {p}%'),
  mc_mock: L('sońǵı sınaq: {s}/{m}', 'last mock: {s}/{m}', 'oxirgi sinov: {s}/{m}', 'последний пробный: {s}/{m}'),
  mc_next: L('Keyingi imtixan', 'Next exam', 'Keyingi imtihon', 'Следующий экзамен'),
  mc_site: L('Profilimdi saytta kóriw', 'See my profile on the website', 'Profilimni saytda ko‘rish', 'Мой профиль на сайте'),
});
(function () {
  const DN = { kaa: ['Dú', 'Si', 'Sá', 'Pi', 'Ju', 'Sh', 'Ek'], en: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'], uz: ['Du', 'Se', 'Ch', 'Pa', 'Ju', 'Sh', 'Ya'], ru: ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс'] };
  const SUBJ = { ma: L('Matematika', 'Maths', 'Matematika', 'Математика'), en: L('Ingliz tili', 'English', 'Ingliz tili', 'Английский'), fiz: L('Fizika', 'Physics', 'Fizika', 'Физика'),
    kim: L('Ximiya', 'Chemistry', 'Kimyo', 'Химия'), bio: L('Biologiya', 'Biology', 'Biologiya', 'Биология'), tar: L('Tariyx', 'History', 'Tarix', 'История'), geo: L('Geografiya', 'Geography', 'Geografiya', 'География'),
    kaa: L('Qaraqalpaq tili', 'Karakalpak', 'Qoraqalpoq tili', 'Каракалпакский'), uz: L('Ózbek tili', 'Uzbek', 'O‘zbek tili', 'Узбекский'), ru: L('Rus tili', 'Russian', 'Rus tili', 'Русский'), ielts: 'IELTS', sat: 'SAT' };
  const sn = (k) => { const v = SUBJ[k]; return !v ? k : typeof v === 'string' ? v : (v[LANG] || v.kaa); };
  const days = (d) => Math.round((new Date(String(d).slice(0, 10) + 'T00:00:00') - new Date(localDay() + 'T00:00:00')) / 864e5);
  const when = (n) => (n === 0 ? t('dw_today') : n === 1 ? t('dw_tomorrow') : n > 0 ? t('dw_in', { n }) : t('dw_ago', { n: -n }));
  const fd = (d) => (d ? String(d).slice(0, 10).split('-').reverse().join('.') : '');

  async function staff(p) {
    const [{ data: raw, error }, mine, hc] = await Promise.all([
      sb.rpc('cert_matrix'),
      sb.from('teachers').select('slug').eq('profile_id', p.id).maybeSingle(),
      sb.from('teacher_classes').select('classes(name)').eq('profile_id', p.id).eq('role', 'head')
    ]);
    if (error || !raw) return;
    const S = CERT.build(raw), slug = mine.data && mine.data.slug, heads = new Set((hc.data || []).map(x => x.classes && x.classes.name).filter(Boolean));
    const admin = p.role === 'admin';
    const mineS = (s, k) => admin || heads.has(s.cls) || (slug && ((s.tracks[k] || {}).teacher === slug || (s.tracks[k] || {}).helped === slug || (s.groups[k] || []).some(g => g.teacher === slug)));
    const ex = [], exp = [], nw = [];
    S.forEach(s => {
      Object.entries(s.tracks).forEach(([k, tr]) => { if (tr.status === 'registered' && tr.exam_date) { const n = days(tr.exam_date); if (n >= 0 && n <= 14 && mineS(s, k)) ex.push({ n, a: s.name, b: s.cls + ' · ' + sn(k), d: tr.exam_date }); } });
      s.all.forEach(c => {
        const k = c.col;
        if (c.valid_to) { const n = days(c.valid_to); if (n >= 0 && n <= 30 && mineS(s, k)) exp.push({ n, a: s.name, b: s.cls + ' · ' + (c.subject || '') + (c.level ? ' ' + c.level : ''), d: c.valid_to }); }
        if (c.from) { const n = days(c.from); if (n <= 0 && n >= -7 && mineS(s, k)) nw.push({ n, a: s.name, b: s.cls + ' · ' + (c.subject || '') + ' ' + CERT.label(c), d: c.from }); }
      });
    });
    (S.groups || []).forEach(g => { if (g.exam) { const n = days(g.exam); if (n >= 0 && n <= 14 && (admin || g.teacher === slug)) ex.push({ n, a: g.title, b: t('dw_group') + ' · ' + g.members.length, d: g.exam, grp: 1 }); } });
    if (!ex.length && !exp.length && !nw.length && !admin && !heads.size && !slug) return;
    ex.sort((a, b) => a.n - b.n); exp.sort((a, b) => a.n - b.n); nw.sort((a, b) => b.n - a.n);
    const col = (ic, cls, title, list, none, hot) => `<div class="dw-col ${cls}"><h3>${icon(ic, 16)} ${esc(title)} <em>${list.length}</em></h3>
      ${list.length ? `<ul>${list.slice(0, 6).map(x => `<li><span class="dw-d${hot(x) ? ' hot' : ''}">${esc(when(x.n))}</span><b>${esc(x.a)}</b><small>${esc(x.b)} · ${esc(fd(x.d))}</small></li>`).join('')}</ul>${list.length > 6 ? `<a class="dw-more" href="certs.html">+${list.length - 6} →</a>` : ''}` : `<p class="muted small">${esc(none)}</p>`}</div>`;
    const box = $('certWeek');
    box.innerHTML = `<div class="card-h"><h2><span class="ic">${icon('award', 18)}</span>${esc(t('dw_title'))}</h2><a class="btn ghost sm" href="certs.html">${esc(t('dw_open'))} →</a></div>
      <div class="dw-grid">${col('calendar', 'ex', t('dw_exams'), ex, t('dw_none_ex'), x => x.n <= 2)}${col('clock', 'exp', t('dw_exp'), exp, t('dw_none_exp'), x => x.n <= 7)}${col('star', 'nw', t('dw_new'), nw, t('dw_none_new'), () => false)}</div>`;
    box.hidden = false;
  }

  async function student() {
    const { data: { session } } = await sb.auth.getSession(); const uid = session && session.user && session.user.id; if (!uid) return;
    const { data: me } = await sb.from('students').select('id, full_name, current_class_id, classes:current_class_id(name)').eq('profile_id', uid).maybeSingle();
    if (!me) return;
    const { data: raw, error } = await sb.rpc('cert_matrix'); if (error || !raw) return;
    const S = CERT.build(raw), cls = me.classes && me.classes.name;
    const bj = await fetch('data/cert-teachers.json', { cache: 'no-cache' }).then(r => (r.ok ? r.json() : {})).catch(() => ({}));
    const bn = (k) => { const v = (bj.blocks || {})[k]; return v ? (Array.isArray(v) ? v[{ kaa: 0, en: 1, uz: 2, ru: 3 }[LANG] || 0] : v) : sn(k); };
    const s = S.find(x => x.name === me.full_name && x.cls === cls) || S.find(x => x.name === me.full_name); if (!s) return;
    const gs = []; Object.values(s.groups).forEach(l => l.forEach(g => { if (!gs.includes(g)) gs.push(g); }));
    const gids = gs.map(g => g.id).filter(Boolean);
    let att = {}, mock = {};
    if (gids.length) {
      const [ses, mk] = await Promise.all([sb.from('cert_group_sessions').select('id, group_id').in('group_id', gids), sb.from('cert_mocks').select('id, group_id, max_score, taken_on').in('group_id', gids).order('taken_on')]);
      const sids = (ses.data || []).map(x => x.id), mids = (mk.data || []).map(x => x.id);
      const [a, sc] = await Promise.all([sids.length ? sb.from('cert_group_attendance').select('session_id, status').eq('student_id', me.id).in('session_id', sids) : { data: [] },
        mids.length ? sb.from('cert_mock_scores').select('mock_id, score').eq('student_id', me.id).in('mock_id', mids) : { data: [] }]);
      const sg = {}; (ses.data || []).forEach(x => { sg[x.id] = x.group_id; });
      (a.data || []).forEach(r => { const g = sg[r.session_id]; att[g] = att[g] || [0, 0]; if (r.status !== 'excused') { att[g][1]++; if (r.status !== 'absent') att[g][0]++; } });
      const mg = {}; (mk.data || []).forEach(m => { mg[m.id] = m; });
      (sc.data || []).forEach(r => { const m = mg[r.mock_id]; if (m && (!mock[m.group_id] || m.taken_on >= mock[m.group_id].d)) mock[m.group_id] = { s: +r.score, m: +m.max_score, d: m.taken_on }; });
    }
    const req = s.req ? Object.keys(s.req).sort((a, b) => CERT.COLS.indexOf(a) - CERT.COLS.indexOf(b)) : [];
    const next = Object.entries(s.tracks).filter(([, tr]) => tr.status === 'registered' && tr.exam_date && days(tr.exam_date) >= 0).map(([k, tr]) => ({ k, d: tr.exam_date }))
      .concat(gs.filter(g => g.exam && days(g.exam) >= 0).map(g => ({ k: g.subject, d: g.exam }))).sort((a, b) => a.d.localeCompare(b.d))[0];
    const box = $('myCerts');
    box.innerHTML = `<div class="card-h"><h2><span class="ic">${icon('award', 18)}</span>${esc(t('mc_title'))}</h2></div>
      ${next ? `<div class="mc-next"><span>${icon('calendar', 18)}</span><div><small>${esc(t('mc_next'))}</small><b>${esc(sn(next.k))} · ${esc(fd(next.d))}</b></div><em>${esc(when(days(next.d)))}</em></div>` : ''}
      <div class="mc-f"><small>${esc(t('mc_field'))}</small>${s.req ? `<b>${esc([s.plan.block1, s.plan.block2].filter(Boolean).map(bn).join(' + '))}</b>
        <div class="mc-bar"><i style="width:${Math.round(s.got / (s.need || 1) * 100)}%"></i></div><small>${esc(t('mc_done', { a: s.got, b: s.need }))}</small>
        <ul class="mc-req">${req.map(k => `<li class="k-${s.st[k]}"><i></i>${esc(sn(k))}${s.st[k] === 'g' ? ' · ' + esc(CERT.label(CERT.best(s.certs[k], CERT.today()))) : ''}</li>`).join('')}</ul>` : `<p class="muted small">${esc(t('mc_nofield'))}</p>`}</div>
      ${gs.length ? `<div class="mc-g"><small>${esc(t('mc_groups'))}</small>${gs.map(g => { const a = att[g.id], m = mock[g.id];
        return `<div class="mc-gi"><b>${esc(g.title)}</b><span>${esc(CERT.schedule(g, DN[LANG] || DN.kaa))}${g.room ? ' · ' + esc(g.room) : ''}</span>
          <span class="mc-tags">${a && a[1] ? `<em class="${a[0] / a[1] >= .8 ? 'ok' : 'lo'}">${esc(t('mc_att', { p: Math.round(a[0] / a[1] * 100) }))}</em>` : ''}${m ? `<em>${esc(t('mc_mock', { s: m.s, m: m.m }))}</em>` : ''}</span></div>`; }).join('')}</div>` : ''}`;
    box.hidden = false;
  }

  (async function wait() {
    for (let i = 0; i < 60 && document.getElementById('mainView').hidden; i++) await new Promise(r => setTimeout(r, 150));
    const me = await getMe(); if (!me || !me.profile) return;
    const p = { ...me.profile, id: me.user.id };
    try { if (isStaff(p)) await staff(p); else if (p.role === 'student') await student(); } catch (e) { console.warn('cert card', e); }
    hydrateIcons();
  })();
})();
