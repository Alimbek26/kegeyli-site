// Approval page of the Claude connector (prefix mc). Supabase Auth sends people here: connect.html?authorization_id=…
// Only school staff can approve, and only for Claude's own web addresses: any program may register itself as an "app",
// so the address the answer goes to is what is checked, never the app's name.
const MC_HOSTS = ['claude.ai', 'claude.com'];
const MC_T = {
  kaa: { title: 'Claude portalǵa jalǵansın ba?', who: 'Akkaunt:', can: 'Claude tómendegilerdi oqıy aladı:', a: 'oqıwshılardıń atı hám klası', b: 'sertifikatları', c: 'jurnaldaǵı kelmegen sabaqları', no: 'Claude hesh nárseni ózgerte almaydı. Tek siz óz akkauntıńızda kóre alatuǵın maǵlıwmat kórinedi.', only: 'Tek ózińiz házir Claude ishinde jalǵap atırǵan bolsańız ruxsat beriń.', yes: 'Ruxsat beriw', deny: 'Biykarlaw', staff: 'Bul tek mektep xızmetkerleri ushın.', bad: 'Bul soraw Claude-dan emes. Ruxsat berilmedi.', old: 'Soraw tabılmadı yamasa waqtı ótti. Claude ishinde qaytadan baslań.', wait: 'Kúte turıń…' },
  uz: { title: 'Claude portalga ulansinmi?', who: 'Akkaunt:', can: 'Claude quyidagilarni oʻqiy oladi:', a: 'oʻquvchilarning ismi va sinfi', b: 'sertifikatlari', c: 'jurnaldagi qoldirgan darslari', no: 'Claude hech narsani oʻzgartira olmaydi. Faqat siz oʻz akkauntingizda koʻra oladigan maʼlumot koʻrinadi.', only: 'Faqat oʻzingiz hozir Claude ichida ulayotgan boʻlsangiz ruxsat bering.', yes: 'Ruxsat berish', deny: 'Bekor qilish', staff: 'Bu faqat maktab xodimlari uchun.', bad: 'Bu soʻrov Claude’dan emas. Ruxsat berilmadi.', old: 'Soʻrov topilmadi yoki muddati oʻtdi. Claude ichida qaytadan boshlang.', wait: 'Kuting…' },
  ru: { title: 'Подключить Claude к порталу?', who: 'Аккаунт:', can: 'Claude сможет читать:', a: 'имена и классы учеников', b: 'их сертификаты', c: 'пропуски уроков из журнала', no: 'Claude ничего не может изменить. Видно только то, что доступно вашему аккаунту.', only: 'Разрешайте, только если вы сами сейчас подключаете портал в Claude.', yes: 'Разрешить', deny: 'Отмена', staff: 'Это только для сотрудников школы.', bad: 'Этот запрос не от Claude. Доступ не выдан.', old: 'Запрос не найден или устарел. Начните заново в Claude.', wait: 'Подождите…' },
  en: { title: 'Connect Claude to the portal?', who: 'Account:', can: 'Claude will be able to read:', a: 'students’ names and classes', b: 'their certificates', c: 'missed lessons in the journal', no: 'Claude cannot change anything. It only sees what your own account can see.', only: 'Allow this only if you are connecting the portal in Claude yourself right now.', yes: 'Allow', deny: 'Cancel', staff: 'This is only for school staff.', bad: 'This request is not from Claude. Access was not given.', old: 'The request was not found or is too old. Start again in Claude.', wait: 'Please wait…' },
};
const mcL = MC_T[document.documentElement.lang] || MC_T.kaa;
const mcBody = document.getElementById('mcBody');
document.getElementById('mcTitle').textContent = mcL.title;
const mcOk = (u) => { try { const x = new URL(u); return x.protocol === 'https:' && !x.port && !x.username && MC_HOSTS.includes(x.hostname); } catch { return false; } };
const mcSay = (m) => { mcBody.innerHTML = `<div class="err">${esc(m)}</div>`; };
const mcGo = (u) => mcOk(u) ? location.assign(u) : mcSay(mcL.bad);

(async function () {
  if (top !== self) return;
  mcBody.textContent = mcL.wait;
  const id = new URLSearchParams(location.search).get('authorization_id') || '';
  if (!/^[\w-]{8,200}$/.test(id)) return mcSay(mcL.old);
  const me = await getMe();
  if (!me) return location.replace('index.html?next=' + encodeURIComponent('/portal/connect.html?authorization_id=' + id));
  if (!['admin', 'teacher'].includes(me.profile?.role)) return mcSay(mcL.staff);
  const { data, error } = await sb.auth.oauth.getAuthorizationDetails(id);
  if (error || !data) return mcSay(mcL.old);
  if (!('authorization_id' in data)) return mcGo(data.redirect_url);   // already allowed before
  if (!mcOk(data.redirect_uri)) { await sb.auth.oauth.denyAuthorization(id, { skipBrowserRedirect: true }); return mcSay(mcL.bad); }
  mcBody.innerHTML = `<p>${esc(mcL.who)} <b>${esc(me.user.email || me.profile.full_name || '')}</b></p>
    <p style="margin-bottom:4px">${esc(mcL.can)}</p><ul style="margin:0 0 12px;padding-left:20px"><li>${esc(mcL.a)}</li><li>${esc(mcL.b)}</li><li>${esc(mcL.c)}</li></ul>
    <p>${esc(mcL.no)}</p><p><b>${esc(mcL.only)}</b></p>
    <div style="display:flex;gap:10px;margin-top:16px"><button class="btn" id="mcYes" style="flex:1">${esc(mcL.yes)}</button><button class="btn ghost" id="mcNo" style="flex:1">${esc(mcL.deny)}</button></div>`;
  const end = (fn) => async () => {
    document.querySelectorAll('#mcBody button').forEach(b => { b.disabled = true; });
    const r = await sb.auth.oauth[fn](id, { skipBrowserRedirect: true });
    if (r.error || !r.data) return mcSay(mcL.old);
    mcGo(r.data.redirect_url);
  };
  document.getElementById('mcYes').addEventListener('click', end('approveAuthorization'));
  document.getElementById('mcNo').addEventListener('click', end('denyAuthorization'));
})();
