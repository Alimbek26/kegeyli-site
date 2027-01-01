// chat unread number (top-bar icon and phone bottom bar), set by chatUnread() below
let CHAT_T = null, CHAT_N = 0;
// numbers in the menu (menuCounts below); the last known ones are drawn at once so the menu does not jump
let MENU_N = {}; try { MENU_N = JSON.parse(sessionStorage.getItem('kq-mn') || '{}') || {}; } catch {}
const drawChatN = () => document.querySelectorAll('.chat-n').forEach(b => { b.hidden = !CHAT_N; b.textContent = CHAT_N > 99 ? '99+' : CHAT_N; });
// ===== Kegeyli portal: shared settings and helpers =====
// The publishable key is safe to keep here. NEVER put the secret/service_role key in any file.
const SUPABASE_URL = 'https://giktgjvhfsijthmogjna.supabase.co';
const SUPABASE_KEY = 'sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp';

/* ---------- Thin loading bar at the top while the database answers (design round 3) ----------
   Installed before createClient, because supabase-js keeps the fetch it finds at that moment. */
(function () {
  if (typeof window === 'undefined' || !window.fetch || window.__kqLoadBar) return;
  window.__kqLoadBar = true;
  let busy = 0, tm = null, bar = null;
  const show = () => { bar = bar || document.body.appendChild(Object.assign(document.createElement('div'), { className: 'kq-load', role: 'progressbar' })); bar.classList.add('on'); };
  const hide = () => { clearTimeout(tm); tm = null; if (bar) bar.classList.remove('on'); };
  const f0 = window.fetch;
  window.fetch = function (input, init) {
    const url = String(input && input.url || input || '');
    if (!/supabase\.co|\/rest\/v1\/|\/functions\/v1\//.test(url) || /realtime/.test(url)) return f0.apply(this, arguments);
    busy++; if (!tm && !(bar && bar.classList.contains('on'))) tm = setTimeout(show, 250);
    const done = () => { busy = Math.max(0, busy - 1); if (!busy) hide(); };
    return f0.apply(this, arguments).then((r) => { done(); return r; }, (e) => { done(); throw e; });
  };
})();

const sb = supabase.createClient(SUPABASE_URL, SUPABASE_KEY);

/* Errors on portal pages go to the control panel's error list (sql/153, cp_err_report): signed-in people only, at most 5 per page,
   only this site's own scripts (not browser add-ons or other sites), never failed downloads or a lost internet connection. */
(function errWatch() {
  let n = 0; const seen = new Set();
  const send = (msg, src, line) => {
    msg = String(msg || '').trim();
    if (n >= 5 || !msg || msg === 'Script error.') return;
    const k = msg + '|' + src + '|' + line; if (seen.has(k)) return; seen.add(k); n++;
    setTimeout(async () => {
      try {
        const { data } = await sb.auth.getSession(); if (!data?.session) return;
        await sb.rpc('cp_err_report', { p_page: location.pathname, p_msg: msg.slice(0, 300), p_src: src ? String(src).slice(0, 200) : null, p_line: line || null });
      } catch { /* the error list is never worth a second error */ }
    }, 0);
  };
  window.addEventListener('error', (e) => {
    if (e.target && e.target !== window) return;   // an image or script that did not load: not a code error
    if (e.filename && !e.filename.startsWith(location.origin)) return;
    send(e.message, e.filename, e.lineno);
  });
  window.addEventListener('unhandledrejection', (e) => {
    const r = e.reason, m = r?.message || String(r);
    if (/Failed to fetch|NetworkError|Load failed|AbortError|network/i.test(m)) return;
    send('Unhandled: ' + m, (r?.stack || '').split('\n').find(l => l.includes(location.origin))?.trim() || null, null);
  });
})();

const STATUS_LABELS = {
  planning: t('st_planning'),
  in_progress: t('st_in_progress'),
  submitted: t('st_submitted'),
  accepted: t('st_accepted'),
  rejected: t('st_rejected'),
  waitlisted: t('st_waitlisted')
};
const ROLE_LABEL = (r) => t('role_' + r);
const MONTHS = {
  kaa: ['yanvar', 'fevral', 'mart', 'aprel', 'may', 'iyun', 'iyul', 'avgust', 'sentyabr', 'oktyabr', 'noyabr', 'dekabr'],
  en: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
  uz: ['yanvar', 'fevral', 'mart', 'aprel', 'may', 'iyun', 'iyul', 'avgust', 'sentabr', 'oktabr', 'noyabr', 'dekabr'],
  ru: ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря']
};
const WEEKDAYS = {
  kaa: ['Ekshembi', 'Dúyshembi', 'Siyshembi', 'Sárshembi', 'Piyshembi', 'Juma', 'Shembi'],
  en: ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'],
  uz: ['Yakshanba', 'Dushanba', 'Seshanba', 'Chorshanba', 'Payshanba', 'Juma', 'Shanba'],
  ru: ['Воскресенье', 'Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота']
};
const monShort = (i) => (LANG === 'en' ? MONTHS.en[i] : MONTHS[LANG][i].slice(0, 3));

// Escape text before putting it into HTML (prevents broken pages / script injection)
function esc(value) {
  return String(value ?? '').replace(/[&<>"']/g, c => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[c]));
}

function fmtDate(d) {
  if (!d) return '—';
  const x = new Date(String(d).length === 10 ? d + 'T00:00:00' : d);
  return `${x.getDate()} ${MONTHS[LANG][x.getMonth()]} ${x.getFullYear()}`;
}
function fmtLongToday() {
  const x = new Date();
  return `${WEEKDAYS[LANG][x.getDay()]}, ${x.getDate()} ${MONTHS[LANG][x.getMonth()]}`;
}

function daysLeft(d) {
  if (!d) return null;
  const today = new Date(); today.setHours(0, 0, 0, 0);
  return Math.round((new Date(d + 'T00:00:00') - today) / 86400000);
}

function isStaff(profile) {
  return profile && (profile.role === 'teacher' || profile.role === 'admin');
}

// Page-open count for admins (sql/148): no person is stored, one count per page and day from this browser (localStorage kq-pu)
function pageUse(profile) {
  if (!profile?.role) return;
  const page = (location.pathname.split('/').pop() || 'dashboard.html').replace(/\.html$/, '') || 'dashboard';
  if (!/^[a-z0-9-]{1,40}$/.test(page)) return;
  try {
    const day = localDay(), was = JSON.parse(localStorage.getItem('kq-pu') || '{}');
    const seen = was.day === day && Array.isArray(was.p) ? was.p : [];
    if (seen.includes(page)) return;
    localStorage.setItem('kq-pu', JSON.stringify({ day, p: [...seen, page] }));
  } catch { return; }
  sb.rpc('pu_hit', { p_page: page }).then(() => {}, () => {});
}
// Returns { user, profile } or null if not logged in
async function getMe() {
  const { data: { session } } = await sb.auth.getSession();
  if (!session) return null;
  const { data: profile } = await sb.from('profiles').select('*').eq('id', session.user.id).maybeSingle();
  if (profile && profile.role === 'admin' && await mfaGate()) return new Promise(() => {});   // on the way to mfa.html
  rememberMe(profile);
  pageUse(profile);
  return { user: session.user, profile: profile || {} };
}

// Two-factor login for administrators (sql/153): while the rule is on, an admin signed in with the password only is sent to mfa.html
// for the 6-digit code. The database is the real lock (is_admin() needs the code); this only saves a page full of errors.
// A "not needed" answer is kept for 5 minutes per tab (sessionStorage kq-mfa-n); without sql/153 the answer is always "not needed".
async function mfaGate() {
  if (/\/mfa\.html$/.test(location.pathname)) return false;
  try { const a = await sb.auth.mfa?.getAuthenticatorAssuranceLevel?.(); if (a?.data?.currentLevel === 'aal2') return false; } catch { /* old library */ }
  try { const c = +sessionStorage.getItem('kq-mfa-n'); if (c && Date.now() - c < 300000) return false; } catch { /* private mode */ }
  const { data, error } = await sb.rpc('cp_mfa_needed');
  if (error || !data) { try { sessionStorage.setItem('kq-mfa-n', String(Date.now())); } catch { /* private mode */ } return false; }
  location.replace('mfa.html?next=' + encodeURIComponent((location.pathname.split('/').pop() || 'dashboard.html') + location.search + location.hash));
  return true;
}

async function logout() {
  rememberMe(null);
  try { sessionStorage.removeItem('kq-mn'); sessionStorage.removeItem('kq-mfa-n'); } catch {}
  await sb.auth.signOut();
  location.replace('index.html');
}

function showError(el, msg) {
  el.textContent = msg;
  el.hidden = !msg;
}

/* ---------- Icons (kept in JS so the site build leaves them alone) ---------- */
const ICONS = {
  mic: '<rect x="9" y="2.5" width="6" height="12" rx="3"/><path d="M5 11.5a7 7 0 0 0 14 0M12 18.5v3"/>',
  home: '<path d="m3 10 9-7 9 7v10a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
  megaphone: '<path d="m3 11 18-5v12L3 14v-3z"/><path d="M11.6 16.8a3 3 0 1 1-5.8-1.6"/>',
  grad: '<path d="M22 10 12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/>',
  users: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',
  calendar: '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
  logout: '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="m16 17 5-5-5-5M21 12H9"/>',
  eye: '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
  check: '<path d="M20 6 9 17l-5-5"/>',
  alert: '<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/>',
  filter: '<path d="M22 3H2l8 9.5V19l4 2v-8.5z"/>',
  gift: '<rect x="3" y="8" width="18" height="4" rx="1"/><path d="M12 8v13M19 12v7a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-7"/><path d="M7.5 8a2.5 2.5 0 0 1 0-5C11 3 12 8 12 8s1-5 4.5-5a2.5 2.5 0 0 1 0 5"/>',
  clock: '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
  trash: '<path d="M3 6h18M8 6V4h8v2M19 6l-1 14H6L5 6"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  medal: '<circle cx="12" cy="15" r="6"/><path d="M8.5 10.2 5 3h4l3 6 3-6h4l-3.5 7.2"/>',
  award: '<circle cx="12" cy="8" r="6"/><path d="M15.5 13 17 22l-5-3-5 3 1.5-9"/>',
  book: '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V2H6.5A2.5 2.5 0 0 0 4 4.5v15z"/><path d="M6.5 17H20v5H6.5a2.5 2.5 0 0 1 0-5z"/>',
  globe: '<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15 15 0 0 1 0 20 15 15 0 0 1 0-20"/>',
  search: '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
  chart: '<path d="M3 3v18h18"/><path d="m7 15 4-4 3 3 6-6"/>',
  edit: '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
  arrowLeft: '<path d="M19 12H5M12 19l-7-7 7-7"/>',
  arrowRight: '<path d="M5 12h14M12 5l7 7-7 7"/>',
  phone: '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6 19.8 19.8 0 0 1-3.1-8.7A2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.8 2.1z"/>',
  mail: '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/>',
  pin: '<path d="M21 10c0 7-9 13-9 13S3 17 3 10a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/>',
  lang: '<path d="m5 8 6 6M4 14l6-6 2-3M2 5h12M7 2h1M22 22l-5-10-5 10M14 18h6"/>',
  shield: '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
  quiz: '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h8M8 16h5"/>',
  up: '<path d="m18 15-6-6-6 6"/>',
  down: '<path d="m6 9 6 6 6-6"/>',
  x: '<path d="M18 6 6 18M6 6l12 12"/>',
  download: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5M12 15V3"/>',
  paste: '<rect x="8" y="2" width="8" height="4" rx="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/>',
  play: '<path d="m6 3 14 9-14 9z"/>',
  lock: '<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
  image: '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-5-5L5 21"/>',
  file: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/>',
  camera: '<path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/>',
  upload: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m17 8-5-5-5 5M12 3v12"/>',
  send: '<path d="m22 2-7 20-4-9-9-4z"/><path d="M22 2 11 13"/>',
  star: '<path d="m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"/>',
  chat: '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
  family: '<circle cx="8" cy="6" r="3"/><path d="M2 21v-3a6 6 0 0 1 12 0v3"/><circle cx="17.5" cy="10.5" r="2.2"/><path d="M14.5 21v-2a3 3 0 0 1 6 0v2"/>',
  heart: '<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1 1.1L12 21l7.8-7.5 1-1.1a5.5 5.5 0 0 0 0-7.8z"/>',
  flag: '<path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/><path d="M4 22v-7"/>',
  user: '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
  key: '<circle cx="7.5" cy="15.5" r="5.5"/><path d="m21 2-9.6 9.6M15.5 7.5l3 3L22 7l-3-3"/>',
  pinIcon: '<path d="M12 17v5M9 10.8V5h6v5.8l3 3.2H6z"/>',
  eyeOff: '<path d="M17.9 17.9A10 10 0 0 1 12 19c-6.5 0-10-7-10-7a18 18 0 0 1 4.1-5.1M9.9 4.2A9 9 0 0 1 12 4c6.5 0 10 7 10 7a18 18 0 0 1-2.2 3.2M1 1l22 22"/>',
  reply: '<path d="m9 17-5-5 5-5"/><path d="M20 18v-2a4 4 0 0 0-4-4H4"/>',
  mute: '<path d="M11 5 6 9H2v6h4l5 4zM23 9l-6 6M17 9l6 6"/>',
  menu: '<path d="M4 6h16M4 12h16M4 18h16"/>',
  notebook: '<path d="M2 6h4M2 10h4M2 14h4M2 18h4"/><rect x="4" y="2" width="16" height="20" rx="2"/><path d="M16 2v20"/>',
  calOff: '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18M10 14l4 4M14 14l-4 4"/>',
  certDoc: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h1M14 2l6 6v2M14 2v6h6"/><circle cx="15" cy="15" r="3"/><path d="m13 17.5-1 4.5 3-1.5 3 1.5-1-4.5"/>',
  chats: '<path d="M14 9a2 2 0 0 1-2 2H6l-4 4V4a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2z"/><path d="M18 9h2a2 2 0 0 1 2 2v11l-4-4h-6a2 2 0 0 1-2-2v-1"/>',
  compass: '<circle cx="12" cy="12" r="10"/><path d="m16.2 7.8-2.1 6.3-6.3 2.1 2.1-6.3z"/>',
  inbox: '<path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>',
  stamp: '<path d="M5 22h14"/><path d="M19.27 13.73A2.5 2.5 0 0 0 17.5 13h-11A2.5 2.5 0 0 0 4 15.5V17a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-1.5c0-.66-.26-1.3-.73-1.77Z"/><path d="M14 13V8.5C14 7 15 7 15 5a3 3 0 0 0-6 0c0 2 1 2 1 3.5V13"/>',
  database: '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14a9 3 0 0 0 18 0V5"/><path d="M3 12a9 3 0 0 0 18 0"/>',
  layers: '<path d="m12 2 10 5-10 5L2 7z"/><path d="m2 17 10 5 10-5M2 12l10 5 10-5"/>',
  article: '<path d="M4 4h16v16H4zM8 8h8M8 12h8M8 16h5"/>',
  bell: '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/>',
  chevDown: '<path d="m6 9 6 6 6-6"/>',
  chevLeft: '<path d="m15 18-6-6 6-6"/>',
  chevRight: '<path d="m9 18 6-6-6-6"/>',
  sliders: '<path d="M4 6h9M17 6h3M4 12h3M11 12h9M4 18h11M19 18h1"/><circle cx="15" cy="6" r="2"/><circle cx="9" cy="12" r="2"/><circle cx="17" cy="18" r="2"/>',
  tool: '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-7.9 7.9l-6.9 6.9a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-7.9z"/>',
  idcard: '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="11" r="2"/><path d="M6 16c.6-1.4 1.7-2 3-2s2.4.6 3 2M14 10h4M14 13h3"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
  moon: '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
  cloud: '<path d="M17.5 19H8a5 5 0 1 1 1-9.9A6 6 0 0 1 20.6 12 3.5 3.5 0 0 1 17.5 19z"/>',
  cloudSun: '<path d="M12 2v2M4.9 4.9l1.4 1.4M2 12h2M19.1 4.9l-1.4 1.4"/><path d="M15.9 8.6A4 4 0 0 0 8.2 10"/><path d="M17 20H9a4 4 0 1 1 .9-7.9A5 5 0 0 1 19.7 15 2.5 2.5 0 0 1 17 20z"/>',
  rain: '<path d="M17.5 15H8a5 5 0 1 1 1-9.9A6 6 0 0 1 20.6 8 3.5 3.5 0 0 1 17.5 15z"/><path d="M8 18l-1 3M12 18l-1 3M16 18l-1 3"/>',
  snow: '<path d="M17.5 15H8a5 5 0 1 1 1-9.9A6 6 0 0 1 20.6 8 3.5 3.5 0 0 1 17.5 15z"/><path d="M8 19h.01M12 19h.01M16 19h.01M10 22h.01M14 22h.01"/>',
  fog: '<path d="M4 10h16M4 14h16M6 18h12M7 6h10"/>',
  storm: '<path d="M17.5 15H8a5 5 0 1 1 1-9.9A6 6 0 0 1 20.6 8 3.5 3.5 0 0 1 17.5 15z"/><path d="m13 14-3 4h4l-3 4"/>',
  help: '<circle cx="12" cy="12" r="10"/><path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3M12 17h.01"/>',
  table: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 10h18M9 10v10M15 10v10"/>'
};
function icon(name, size = 20) {
  return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name] || ''}</svg>`;
}
// Fill every <span data-icon="name" data-size="18"></span> on the page
function hydrateIcons(root = document) {
  root.querySelectorAll('[data-icon]').forEach(el => {
    el.innerHTML = icon(el.dataset.icon, +el.dataset.size || 20);
  });
}
hydrateIcons();

function initials(name) {
  const parts = String(name || '?').replace(/@.*/, '').split(/[\s._-]+/).filter(Boolean);
  return ((parts[0] || '?')[0] + (parts[1] ? parts[1][0] : '')).toUpperCase();
}
function greeting() {
  const h = new Date().getHours();
  return t(h < 12 ? 'good_morning' : h < 18 ? 'good_afternoon' : 'good_evening');
}
// Friendly empty box: a soft picture, the text, and (optional) a hint line and one button {hint, href, label}
function emptyState(iconName, text, o = {}) {
  return `<div class="empty"><div class="ic">${icon(iconName, 26)}</div><p class="empty-t">${esc(text)}</p>` +
    (o.hint ? `<p class="empty-h">${esc(o.hint)}</p>` : '') +
    (o.href && o.label ? `<a class="btn ghost sm" href="${esc(o.href)}">${esc(o.label)}</a>` : '') + '</div>';
}
// Grey placeholder lines while something loads: skel(3) = three rows of different lengths
function skel(n = 3, h = 18) {
  return '<div class="skel-list" aria-busy="true" aria-label="' + esc(t('loading')) + '">' +
    Array.from({ length: n }, (_, i) => `<div class="skel" style="height:${h}px;width:${[92, 76, 84, 64, 88][i % 5]}%"></div>`).join('') + '</div>';
}
function toast(msg, type = 'ok') {
  let box = document.getElementById('toasts');
  if (!box) { box = document.createElement('div'); box.id = 'toasts'; document.body.appendChild(box); }
  const el = document.createElement('div');
  el.className = 'toast' + (type === 'err' ? ' err' : '');
  el.innerHTML = icon(type === 'err' ? 'shield' : 'check', 18) + '<span></span>';
  el.querySelector('span').textContent = msg;
  box.appendChild(el);
  setTimeout(() => el.remove(), 3200);
}
// In-portal confirm box (replaces the browser's grey confirm() pop-up). Resolves true / false.
// Destructive questions (delete, cancel, reject, unlink…) get a red button automatically.
function ask(msg, opts = {}) {
  return new Promise((resolve) => {
    const danger = opts.danger ?? /del|cancel|reject|unlink|mute|logout|demote|biykar|óshir|delete|удал|отмен|o‘chir|bekor/i.test((opts.key || '') + ' ' + msg);
    const d = document.createElement('dialog');
    d.className = 'ask';
    d.innerHTML = `<div class="ask-ic ${danger ? 'red' : ''}">${icon(danger ? 'trash' : 'check', 22)}</div>
      <p class="ask-msg"></p>
      <div class="ask-btns"><button type="button" class="btn ghost" value="0">${esc(t('cancel'))}</button>
        <button type="button" class="btn ${danger ? 'danger' : ''}" value="1">${esc(opts.ok || t('yes'))}</button></div>`;
    d.querySelector('.ask-msg').textContent = msg;
    let done = false;
    const end = (v) => { if (done) return; done = true; d.close(); d.remove(); resolve(v); };
    d.addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) end(b.value === '1'); else if (e.target === d) end(false); });
    d.addEventListener('cancel', (e) => { e.preventDefault(); end(false); });
    document.body.appendChild(d);
    d.showModal();
    d.querySelector(danger ? 'button[value="0"]' : 'button[value="1"]').focus();   // deleting needs a deliberate click
  });
}
// Administrators: delete an accepted document. The database checks the admin's own password and keeps a record,
// so the public QR check then says "withdrawn". Resolves true when deleted.
function askDeleteDocument(no, title) {
  return new Promise((resolve) => {
    const d = document.createElement('dialog');
    d.className = 'ask ask-form';
    d.innerHTML = `<form method="dialog" novalidate>
      <div class="ask-ic red">${icon('trash', 22)}</div>
      <h2 class="ask-title">${esc(t('dd_title'))}</h2>
      <p class="ask-doc"><code>${esc(no)}</code> ${esc(title || '')}</p>
      <p class="ask-warn">${icon('shield', 16)} <span>${esc(t('dd_warn'))}</span></p>
      <label for="ddReason">${esc(t('dd_reason'))}</label>
      <textarea id="ddReason" rows="2" maxlength="500" required placeholder="${esc(t('dd_reason_ph'))}"></textarea>
      <label for="ddPass">${esc(t('dd_pass'))}</label>
      <input id="ddPass" type="password" autocomplete="current-password" required>
      <p class="ask-err" hidden></p>
      <div class="ask-btns"><button type="button" class="btn ghost" value="0">${esc(t('cancel'))}</button>
        <button type="submit" class="btn danger" value="1">${icon('trash', 16)} ${esc(t('dd_go'))}</button></div></form>`;
    document.body.appendChild(d); d.showModal();
    const err = d.querySelector('.ask-err'), go = d.querySelector('button[value="1"]');
    const end = (v) => { d.close(); d.remove(); resolve(v); };
    d.querySelector('button[value="0"]').onclick = () => end(false);
    d.addEventListener('cancel', (e) => { e.preventDefault(); end(false); });
    d.querySelector('form').onsubmit = async (e) => {
      e.preventDefault();
      const reason = d.querySelector('#ddReason').value.trim(), pass = d.querySelector('#ddPass').value;
      const show = (m) => { err.textContent = m; err.hidden = false; };
      if (reason.length < 5) return show(t('dd_need_reason'));
      if (!pass) return show(t('dd_need_pass'));
      go.disabled = true; err.hidden = true;
      const { error } = await sb.rpc('document_delete', { p_no: no, p_password: pass, p_reason: reason });
      go.disabled = false;
      if (error) { d.querySelector('#ddPass').value = ''; return show(/password/i.test(error.message || '') ? t('dd_wrong_pass') : niceError(error)); }
      toast(t('dd_done', { no }));
      end(true);
    };
    d.querySelectorAll('textarea, input').forEach(x => x.addEventListener('input', () => { err.hidden = true; }));
    d.querySelector('#ddReason').focus();
  });
}
function fmtDateTime(d) {
  if (!d) return '—';
  const x = new Date(d);
  return `${x.getDate()} ${MONTHS[LANG][x.getMonth()]}, ${String(x.getHours()).padStart(2, '0')}:${String(x.getMinutes()).padStart(2, '0')}`;
}
const daysText = (n) => (n === 0 ? t('today') : n === 1 ? t('day_left') : t('days_left', { n }));
const isMember = (p) => p && ['student', 'teacher', 'admin'].includes(p.role);
// Clean up database error messages for people
function niceError(error) {
  const m = (error && (error.message || error.toString())) || t('something_wrong');
  return m.replace(/^.*?ERROR:\s*/, '');
}
// Signed photo URLs are cached for 50 minutes so pages don't ask again and again
async function avatarUrls(paths) {
  const want = [...new Set(paths.filter(Boolean))];
  const out = {}, missing = [];
  let cache = {};
  try { cache = JSON.parse(sessionStorage.getItem('kq-av') || '{}'); } catch {}
  for (const p of want) { const c = cache[p]; if (c && c.exp > Date.now()) out[p] = c.url; else missing.push(p); }
  if (missing.length) {
    const { data } = await sb.storage.from(BUCKET).createSignedUrls(missing, 3600);
    (data || []).forEach(d => { if (d.signedUrl) { out[d.path] = d.signedUrl; cache[d.path] = { url: d.signedUrl, exp: Date.now() + 50 * 60000 }; } });
    try { sessionStorage.setItem('kq-av', JSON.stringify(cache)); } catch {}
  }
  return out;
}
// Avatar HTML: photo if there is one, otherwise initials (data-av is filled in by fillAvatars)
function avatarHtml(person, cls = '') {
  const name = person?.full_name || '?';
  return `<span class="avatar ${cls}" ${person?.avatar_path ? `data-av="${esc(person.avatar_path)}"` : ''} title="${esc(name)}">${esc(initials(name))}</span>`;
}
async function fillAvatars(root = document) {
  const els = [...root.querySelectorAll('[data-av]')];
  if (!els.length) return;
  const urls = await avatarUrls(els.map(e => e.dataset.av));
  els.forEach(e => { const u = urls[e.dataset.av]; if (u) e.innerHTML = `<img src="${u}" alt="">`; e.removeAttribute('data-av'); });
}

// Header: avatar button with a dropdown menu (profile, certificates, password, log out)
function fillUser(profile, user) {
  CURRENT_PROFILE = profile;
  headerTools(profile);
  if (isMember(profile)) loadNotes().catch(() => {});
  if (isStaff(profile)) menuCounts().catch(() => {}); else MENU_N = {};
  ordAccess(profile).catch(() => {});
  qbAccess(profile).catch(() => {});
  voAccess(profile).catch(() => {});
  ixAccess(profile).catch(() => {});
  const name = profile.full_name || user.email;
  const av = document.getElementById('avatar');
  if (!av) return;
  const wrap = document.createElement('div');
  wrap.className = 'user-menu';
  wrap.innerHTML = `<button type="button" class="avatar-btn" aria-haspopup="true" aria-expanded="false">${avatarHtml(profile)}</button>
    <div class="menu-pop" hidden>
      <div class="menu-head">${avatarHtml(profile, 'sm')}<div><b>${esc(name)}</b><small>${esc(ROLE_LABEL(profile.role || 'pending'))}${profile.class_name ? ' · ' + esc(profile.class_name) : ''}</small></div></div>
      ${isMember(profile) ? `<a href="profile.html">${icon('user', 17)} ${esc(t('my_profile'))}</a>
      ${profile.role === 'teacher' ? `<a href="teacher.html">${icon('grad', 17)} ${esc(t('te_my'))}</a>` : ''}
      ${profile.role === 'admin' ? `<a href="teacher.html">${icon('idcard', 17)} ${esc(t('my_staff_page'))}</a>` : ''}
      <a href="profile.html#certificates">${icon('award', 17)} ${esc(t('my_certificates'))}</a>
      <a href="profile.html#security">${icon('key', 17)} ${esc(t('password'))}</a>` : ''}
      <a href="help.html">${icon('help', 17)} ${esc(t('hlp_title'))}</a>
      <button type="button" class="thm-mi"></button>
      <button type="button" class="thm-auto" data-theme-auto${themeSaved() ? '' : ' hidden'}>${icon('sun', 17)} ${esc(t('thm_auto'))}</button>
      <button type="button" onclick="logout()">${icon('logout', 17)} ${esc(t('logout'))}</button>
    </div>`;
  av.replaceWith(wrap);
  document.querySelectorAll('.user > .iconbtn[onclick="logout()"]').forEach(b => b.remove());
  const btn = wrap.querySelector('.avatar-btn'), pop = wrap.querySelector('.menu-pop');
  btn.addEventListener('click', (e) => { e.stopPropagation(); pop.hidden = !pop.hidden; btn.setAttribute('aria-expanded', String(!pop.hidden)); });
  document.addEventListener('click', (e) => { if (!wrap.contains(e.target)) { pop.hidden = true; btn.setAttribute('aria-expanded', 'false'); } });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') pop.hidden = true; });
  fillAvatars(wrap);
}

/* =====================================================================
   Files (private "portal" bucket) and rich text — used by lessons & homework
   ===================================================================== */
const BUCKET = 'portal';
const MAX_FILE = 20 * 1024 * 1024;
const fmtSize = (b) => (b > 1048576 ? (b / 1048576).toFixed(1) + ' MB' : Math.max(1, Math.round(b / 1024)) + ' KB');
const isImage = (f) => /^image\//.test(f.type || '') || /\.(jpe?g|png|webp|gif|heic)$/i.test(f.name || '');
function fileIconName(f) {
  if (isImage(f)) return 'image';
  if (/pdf/.test(f.type || '') || /\.pdf$/i.test(f.name || '')) return 'pdf';
  return 'file';
}

// Phone photos are 3–8 MB; shrink them to ~300 KB before uploading
function compressImage(file, maxSide = 1600, quality = 0.82) {
  return new Promise((resolve) => {
    if (!/^image\/(jpeg|png|webp|heic)/.test(file.type) || file.size < 400 * 1024) return resolve(file);
    const img = new Image();
    const url = URL.createObjectURL(file);
    img.onload = () => {
      const k = Math.min(1, maxSide / Math.max(img.width, img.height));
      const c = document.createElement('canvas');
      c.width = Math.round(img.width * k); c.height = Math.round(img.height * k);
      c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
      URL.revokeObjectURL(url);
      c.toBlob(b => {
        if (!b || b.size >= file.size) return resolve(file);
        resolve(new File([b], file.name.replace(/\.\w+$/, '') + '.jpg', { type: 'image/jpeg' }));
      }, 'image/jpeg', quality);
    };
    img.onerror = () => { URL.revokeObjectURL(url); resolve(file); };
    img.src = url;
  });
}

/* ---------- Cloudflare R2 file storage (through the Supabase Edge Function "files") ----------
   New uploads go to R2 (10 GB free, free downloads). Their path is saved as "r2:<file id>".
   Older paths without "r2:" still open from the Supabase bucket, so nothing breaks. */
const FILES_FN = SUPABASE_URL + '/functions/v1/files';
const isR2 = (p) => typeof p === 'string' && p.startsWith('r2:');
async function filesApi(body) {
  const { data: { session } } = await sb.auth.getSession();
  if (!session) throw new Error(t('something_wrong'));
  const r = await fetch(FILES_FN, {
    method: 'POST',
    headers: { 'Authorization': 'Bearer ' + session.access_token, 'apikey': SUPABASE_KEY, 'Content-Type': 'application/json' },
    body: JSON.stringify(body)
  });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.error || ('HTTP ' + r.status));
  return j;
}
// Send one file to R2 with a progress callback (0–1). Returns {id, public_url}.
function putWithProgress(url, headers, file, onPct) {
  return new Promise((resolve, reject) => {
    const x = new XMLHttpRequest();
    x.open('PUT', url);
    Object.entries(headers || {}).forEach(([k, v]) => x.setRequestHeader(k, v));
    if (onPct) x.upload.onprogress = (e) => { if (e.lengthComputable) onPct(e.loaded / e.total); };
    x.onload = () => (x.status >= 200 && x.status < 300 ? resolve() : reject(new Error('HTTP ' + x.status)));
    x.onerror = () => reject(new Error(t('something_wrong')));
    x.send(file);
  });
}
async function r2Upload(file, { visibility = 'private', purpose = 'general', name, onPct } = {}) {
  const mime = file.type || 'application/octet-stream';
  const s = await filesApi({ action: 'sign-upload', name: name || file.name, mime, size: file.size, visibility, purpose });
  try { await putWithProgress(s.upload_url, s.headers, file, onPct); }
  catch (e) { filesApi({ action: 'delete', id: s.id }).catch(() => {}); throw e; }
  return filesApi({ action: 'confirm', id: s.id });
}

// Upload a list of File objects under a folder; returns [{path, name, size, type}]
async function uploadFiles(folder, fileList, onProgress) {
  const out = [];
  const purpose = String(folder).split('/')[0];
  let i = 0;
  for (const original of fileList) {
    i++;
    const f = await compressImage(original);
    if (f.size > MAX_FILE) { toast(t('file_too_big', { x: original.name }), 'err'); continue; }
    if (onProgress) onProgress(i, fileList.length);
    try {
      const up = await r2Upload(f, { purpose, name: f.name });
      out.push({ path: 'r2:' + up.id, name: original.name, size: f.size, type: f.type });
    } catch (e) { toast(original.name + ': ' + niceError(e), 'err'); }
  }
  return out;
}

async function signedUrl(path, download) {
  if (isR2(path)) {
    try { return (await filesApi({ action: 'sign-download', id: path.slice(3), download: !!download })).url; }
    catch (e) { toast(niceError(e), 'err'); return null; }
  }
  const { data, error } = await sb.storage.from(BUCKET).createSignedUrl(path, 3600, download ? { download: download } : undefined);
  if (error) { toast(niceError(error), 'err'); return null; }
  return data.signedUrl;
}
async function removeFiles(paths) {
  const r2 = paths.filter(isR2), old = paths.filter(p => p && !isR2(p));
  await Promise.all(r2.map(p => filesApi({ action: 'delete', id: p.slice(3) }).catch(() => {})));
  if (old.length) await sb.storage.from(BUCKET).remove(old);
}

// File chips; data-open="path" opens the file, data-rm="i" removes from a list
function fileChips(files, removable) {
  return (files || []).map((f, i) => `<div class="file-chip">
      <button type="button" class="fc-open" data-open="${esc(f.path)}" data-name="${esc(f.name)}">
        <span class="fc-ic ${fileIconName(f)}">${icon(fileIconName(f) === 'image' ? 'image' : 'file', 18)}</span>
        <span class="fc-name">${esc(f.name)}</span><span class="fc-size">${f.size ? fmtSize(f.size) : ''}</span></button>
      ${removable ? `<button type="button" class="iconbtn sm" data-rm="${i}" title="${esc(t('delete'))}">${icon('x', 15)}</button>` : ''}
    </div>`).join('');
}
// Image thumbnails (loads signed URLs after rendering)
function imageGallery(files) {
  const imgs = (files || []).filter(isImage);
  if (!imgs.length) return '';
  return `<div class="gallery">${imgs.map(f => `<button type="button" class="thumb" data-open="${esc(f.path)}" data-name="${esc(f.name)}"><img data-src-path="${esc(f.path)}" alt="${esc(f.name)}"></button>`).join('')}</div>`;
}
async function loadThumbs(root = document) {
  for (const img of root.querySelectorAll('img[data-src-path]')) {
    const url = await signedUrl(img.dataset.srcPath);
    if (url) img.src = url;
    img.removeAttribute('data-src-path');
  }
}
// One click handler for every [data-open] on the page
document.addEventListener('click', async (e) => {
  const b = e.target.closest('[data-open]');
  if (!b) return;
  e.preventDefault();
  const w = window.open('', '_blank');
  const url = await signedUrl(b.dataset.open);
  if (url && w) w.location = url; else if (w) w.close();
});

// YouTube link -> embed address (privacy-friendly domain)
function youtubeId(url) {
  const m = String(url || '').match(/(?:youtu\.be\/|youtube\.com\/(?:watch\?(?:.*&)?v=|embed\/|shorts\/|live\/))([\w-]{11})/);
  return m ? m[1] : null;
}
function videoEmbed(url) {
  const id = youtubeId(url);
  if (!id) return url ? `<a class="btn ghost sm" href="${esc(url)}" target="_blank" rel="noopener">${icon('play', 15)} ${esc(url)}</a>` : '';
  return `<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/${id}" title="Video" loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture; fullscreen" allowfullscreen></iframe></div>`;
}

// Simple formatting: # heading, - list, **bold**, links, paragraphs (everything escaped first)
function richText(src) {
  const inline = (s) => esc(s)
    .replace(/\*\*(.+?)\*\*/g, '<b>$1</b>')
    .replace(/(https?:\/\/[^\s<]+)/g, '<a href="$1" target="_blank" rel="noopener">$1</a>');
  const out = []; let list = null;
  const flush = () => { if (list) { out.push('<ul>' + list.join('') + '</ul>'); list = null; } };
  for (const block of String(src || '').split(/\n{2,}/)) {
    for (const line of block.split('\n')) {
      const l = line.trimEnd();
      if (/^\s*[-•*]\s+/.test(l)) { (list = list || []).push('<li>' + inline(l.replace(/^\s*[-•*]\s+/, '')) + '</li>'); continue; }
      flush();
      if (/^#{1,3}\s+/.test(l)) out.push('<h3>' + inline(l.replace(/^#{1,3}\s+/, '')) + '</h3>');
      else if (l.trim()) out.push('<p>' + inline(l) + '</p>');
    }
    flush();
  }
  return out.join('');
}

// Header menu shared by every page after login.
// Order = how often people use it. Personal pages (account, own staff page) live in the avatar menu, not here.
function navHtml(active, profile) {
  if (profile && profile.role === 'teacher') return navLinks(teacherNav(), active);
  const staff = isStaff(profile), member = isMember(profile);
  const items = [['dashboard.html', 'home', 'dashboard']];
  if (staff) items.push(['tasks.html', 'check', 'tk_title']);
  if (profile && profile.role === 'admin' && FEATURES.certUpload) items.push(['approvals.html', 'inbox', 'ap_title']);   // everything that waits for an administrator's yes (sql/205)
  if (staff && FEATURES.students) items.push(['students.html', 'users', 'students']);
  if (staff && FEATURES.students) items.push(['certs.html', 'award', 'ct_title']);   // certificate tracker (sql/28)
  if (staff && FEATURES.olympiads) items.push(['olympiads.html', 'medal', 'ol_title']);   // olympiad results shown on the website (sql/210)
  if (staff) items.push(['cert-desk.html', 'certDoc', 'cd_title']);   // certificate desk (sql/29): make, print, confirm school certificates
  if (staff) items.push(['absence-desk.html', 'calOff', 'ab_title']);
  if (staff && FEATURES.parents) items.push(['parents.html', 'family', 'par_menu']);   // parent accounts per class (sql/147)   // absence requests (sql/82): class teachers answer parents
  if (profile && profile.role === 'student' && FEATURES.students) items.push(['student.html', 'idcard', 'sp_my']);
  if (member && FEATURES.journal) items.push(['journal.html', 'notebook', 'jr_title']);   // PIIMA journal copy (sql/86)
  if (member && FEATURES.portfolio) items.push(['portfolio.html', 'star', 'po_title']);   // student portfolio (sql/93)
  if (staff) items.push(['reports.html', 'chart', 'rp_title']);
  if (member && FEATURES.universities) items.push(['universities.html', 'globe', 'un_title']);
  if (member && FEATURES.universities) items.push(['letters.html', 'send', 'lt_title']);   // recommendation letter desk (sql/45)
  if (profile && profile.role === 'admin' && FEATURES.schoolprofile) items.push(['schoolprofile.html', 'file', 'spr_title']);   // school profile for universities, PDF (sql/214); a counsellor without an administrator account can open the page by its address
  if (member) items.push(['articles.html', 'article', 'ax_title']);   // articles (sql/66)
  if (member) items.push(['blog.html', 'edit', 'bl_title']);   // school blog (sql/37)
  if (member && FEATURES.library) items.push(['library.html', 'book', 'lb_title']);   // school library (sql/42)
  if (member && FEATURES.psych) items.push(['psych.html', 'heart', 'py_title']);   // school psychologist (sql/43)
  if (profile && ['student', 'admin'].includes(profile.role) && FEATURES.counsel) items.push(['counsel.html', 'compass', 'cs_title']);   // meetings with the counsellor (sql/64)
  if (member && FEATURES.tests) items.push(['tests.html', 'quiz', 'tp_title']);   // test practice (sql/79)
  if (staff && FEATURES.observe) items.push(['observe.html', 'eye', 'ob_title']);   // lesson observations (sql/53)
  if (staff && FEATURES.seminars) items.push(['seminars.html', 'calendar', 'sem_title']);   // teachers' seminars (sql/101)
  if (staff && FEATURES.pedkenes) items.push(['pedkenes.html', 'megaphone', 'pk_title']);   // pedagogical council (sql/94)
  if (profile && profile.role === 'admin' && FEATURES.orders) items.push(['orders.html', 'stamp', 'or_title']);   // orders of the director (sql/103)
  if (profile && profile.role === 'admin' && FEATURES.inbox) items.push(['inbox.html', 'inbox', 'ix_title']);   // incoming letters (sql/179)
  if (profile && profile.role === 'admin' && FEATURES.spravka) items.push(['spravka.html', 'idcard', 'spv_title']);   // proof of study or work (sql/109), admins only
  if (profile && profile.role === 'admin' && FEATURES.admission) items.push(['admission.html', 'flag', 'ik_title']);   // admission requests from the website form (sql/146), admins only
  if (profile && profile.role === 'admin' && FEATURES.sitenews) items.push(['sitenews.html', 'megaphone', 'snw_title']);   // news and announcements of the website (sql/207); writers: teacherNav
  if (profile && profile.role === 'admin' && FEATURES.sitestaff) items.push(['sitestaff.html', 'idcard', 'sst_title']);   // teachers and staff of the website (sql/209), admins only
  if (profile && profile.role === 'admin' && FEATURES.sitetime) items.push(['sitetime.html', 'clock', 'stm_title']);   // timetable, bell times and calendar of the website (sql/212), admins only
  if (profile && profile.role === 'admin' && FEATURES.siteinfo) items.push(['siteinfo.html', 'pin', 'sif_title']);   // contact details and admission dates of the website (sql/208), admins only
  if (profile && profile.role === 'admin' && FEATURES.reviews) items.push(['reviews.html', 'star', 'rvp_title']);   // reviews of the school from the website (sql/204), admins only
  if (profile && profile.role === 'admin' && FEATURES.bank) items.push(['bank.html', 'layers', 'qb_title']);   // question bank for the DTM paper tests (sql/110)
  if (profile && profile.role === 'admin' && FEATURES.bank) items.push(['guests.html', 'users', 'gst_title']);   // guests from other schools: approve, university match, DTM booklets (sql/186)
  // students of the national programme (sql/192, milliy.html), admins only: one page, nine links of its own menu group
  if (profile && profile.role === 'admin' && FEATURES.milliy) items.push(['milliy.html', 'award', 'mq_title'], ['milliy.html#progress', 'chart', 'mq_nav_progress'], ['milliy.html#students', 'users', 'mq_nav_students'], ['milliy.html#rating', 'star', 'mq_nav_rating'], ['milliy.html#apps', 'globe', 'mq_nav_apps'], ['milliy.html#meetings', 'calendar', 'mq_nav_meetings'], ['milliy.html#tasks', 'check', 'mq_nav_tasks'], ['milliy.html#news', 'megaphone', 'mq_nav_news'], ['milliy.html#report', 'file', 'mq_nav_report']);
  if (profile && profile.role === 'admin' && FEATURES.control) items.push(['control.html', 'sliders', 'cp_title']);   // control panel: does everything work? (sql/150), admins only
  // Storage dashboard (sql/145): since sql/153 a tab of the control panel (control.html#storage); storage.html only sends people there
  if (FEATURES.lessons) items.push(['learn.html', 'play', 'lessons']);
  if (FEATURES.forum) items.push(['forum.html', 'chats', 'forum']);
  if (member && FEATURES.chat) items.push(['chat.html', 'chat', 'ch_title']);   // student chat (sql/40)
  if (member) items.push(['timetable.html', 'clock', 'tw_title'], ['calendar.html', 'calendar', 'kc_title']);   // design round 3: week timetable + school calendar (no SQL)
  if (member) items.push(['teachers.html', 'grad', 'te_title']);
  if (member) items.push(['workers.html', 'tool', 'wk_menu']);   // technical staff (sql/17)
  if (member) items.push(['help.html', 'help', 'hlp_title']);
  if (staff && FEATURES.voice && voRole()) items.push(['voice.html', 'mic', 'vo_title']);   // voice recorder (sql/216): only people in vo_readers
  if (staff) items.push(['files.html', 'upload', 'fl_title']);
  if (staff) items.push(['admin.html', 'shield', 'admin']);
  if (staff) items.push(...APP_LINKS(profile));
  // A personal page that is open right now stays visible in the bar, so you can see where you are
  if (active === 'te_my' || active === 'te_my_profile') items.push(['teacher.html', 'user', active]);
  return navLinks(pinFirst(items, profile), active);
}
// The everyday pages of each role come first: they stay in the bar on a laptop, at the top of the sidebar on a wide
// screen and in the phone's tab bar. Admins get their panel here (it used to be last, so always under "More").
const NAV_PIN = {
  admin: ['dashboard.html', 'approvals.html', 'tasks.html', 'students.html', 'journal.html', 'admin.html'],
  teacher: ['dashboard.html', 'tasks.html', 'journal.html', 'students.html', 'reports.html'],
  student: ['dashboard.html', 'student.html', 'journal.html', 'tests.html', 'chat.html']
};
// Own favourites (a star in the sidebar): kept on this device per role (localStorage kq-fav-<role>), shown right after the role's pins
const favKey = (profile) => 'kq-fav-' + (profile?.role || 'x');
function navFavs(profile) { try { const v = JSON.parse(localStorage.getItem(favKey(profile)) || '[]'); return Array.isArray(v) ? v.filter(h => typeof h === 'string' && /^[a-z-]+\.html$/.test(h)).slice(0, 12) : []; } catch { return []; } }
function navFavSet(profile, href, on) {
  const now = navFavs(profile).filter(h => h !== href); if (on) now.push(href);
  try { localStorage.setItem(favKey(profile), JSON.stringify(now)); } catch {}
}
const navPins = (profile) => { const base = NAV_PIN[profile?.role] || ['dashboard.html']; return [...base, ...navFavs(profile).filter(h => !base.includes(h))]; };
function pinFirst(items, profile) {
  const pins = navPins(profile), at = (h) => pins.indexOf(h);
  return [...items.filter(i => at(i[0]) >= 0).sort((a, b) => at(a[0]) - at(b[0])), ...items.filter(i => at(i[0]) < 0)];
}
// Teachers: the everyday pages first (they stay in the bar), the rest falls into "More". No admin panel:
// it is read-only for teachers and only confused them.
// Orders for the director and the HR specialist without an admin account (sql/107): asked once per tab, kept as "<profile id>:<role>"
function ordRole() { try { const [id, r] = (sessionStorage.getItem('kq-or') || '').split(':'); return id && (!CURRENT_PROFILE || id === CURRENT_PROFILE.id) ? r : ''; } catch { return ''; } }
async function ordAccess(p) {
  if (p.role !== 'teacher' || !FEATURES.orders) return;
  let was = null; try { was = sessionStorage.getItem('kq-or'); } catch {}
  if (was?.startsWith(p.id + ':')) return;
  const { data, error } = await sb.rpc('ord_access');
  if (error) return;
  try { sessionStorage.setItem('kq-or', p.id + ':' + (data || '')); } catch { return; }
  const nav = document.getElementById('nav');
  if (data && nav && nav.children.length) { nav.innerHTML = navHtml(pageNavKey(p), p); fitNav(); renderTabbar(); }
}
// Incoming letters for a teacher who is responsible for a task of a letter (sql/179): asked once per tab, kept as "<profile id>:<role>"
function ixRole() { try { const [id, r] = (sessionStorage.getItem('kq-ix') || '').split(':'); return id && (!CURRENT_PROFILE || id === CURRENT_PROFILE.id) ? r : ''; } catch { return ''; } }
async function ixAccess(p) {
  if (p.role !== 'teacher' || !FEATURES.inbox) return;
  let was = null; try { was = sessionStorage.getItem('kq-ix'); } catch {}
  if (was?.startsWith(p.id + ':')) return;
  const { data, error } = await sb.rpc('ix_role');
  if (error) return;
  try { sessionStorage.setItem('kq-ix', p.id + ':' + (data || '')); } catch { return; }
  const nav = document.getElementById('nav');
  if (data && nav && nav.children.length) { nav.innerHTML = navHtml(pageNavKey(p), p); fitNav(); renderTabbar(); }
}
// The question bank for a teacher who was given a subject (sql/110): asked once per tab, kept as "<profile id>:<1 or empty>"
function qbRole() { try { const [id, r] = (sessionStorage.getItem('kq-qb') || '').split(':'); return id && (!CURRENT_PROFILE || id === CURRENT_PROFILE.id) ? r : ''; } catch { return ''; } }
async function qbAccess(p) {
  if (p.role !== 'teacher' || !FEATURES.bank) return;
  let was = null; try { was = sessionStorage.getItem('kq-qb'); } catch {}
  if (was?.startsWith(p.id + ':')) return;
  const { data, error } = await sb.rpc('qb_access');
  if (error) return;
  const yes = Array.isArray(data) && data.length;
  try { sessionStorage.setItem('kq-qb', p.id + ':' + (yes ? 1 : '')); } catch { return; }
  const nav = document.getElementById('nav');
  if (yes && nav && nav.children.length) { nav.innerHTML = navHtml(pageNavKey(p), p); fitNav(); renderTabbar(); }
}
// The voice recorder (sql/216): asked once per tab, kept as "<profile id>:<1 or empty>", like the question bank
function voRole() { try { const [id, r] = (sessionStorage.getItem('kq-vo') || '').split(':'); return id && (!CURRENT_PROFILE || id === CURRENT_PROFILE.id) ? r : ''; } catch { return ''; } }
async function voAccess(p) {
  if (!isStaff(p) || !FEATURES.voice) return;
  let was = null; try { was = sessionStorage.getItem('kq-vo'); } catch {}
  if (was?.startsWith(p.id + ':')) return;
  const { data, error } = await sb.rpc('vo_access');
  if (error) return;
  try { sessionStorage.setItem('kq-vo', p.id + ':' + (data === true ? 1 : '')); } catch { return; }
  const nav = document.getElementById('nav');
  if (data === true && nav && nav.children.length) { nav.innerHTML = navHtml(pageNavKey(p), p); fitNav(); renderTabbar(); }
}
const snwRole = () => { try { return localStorage.getItem('kq-snw') === '1'; } catch { return false; } };   // menu_counts says who may write (snw)
function teacherNav() {
  const items = [['dashboard.html', 'home', 'dashboard'], ['tasks.html', 'check', 'tk_title']];
  if (FEATURES.journal) items.push(['journal.html', 'notebook', 'jr_title']);   // PIIMA journal copy (sql/86)
  if (FEATURES.students) items.push(['students.html', 'users', 'students']);
  items.push(['reports.html', 'chart', 'rp_title']);
  if (FEATURES.universities) items.push(['letters.html', 'send', 'lt_title'], ['universities.html', 'globe', 'un_title']);
  if (FEATURES.students) items.push(['certs.html', 'award', 'ct_title']);
  items.push(['cert-desk.html', 'certDoc', 'cd_title']);
  if (FEATURES.portfolio) items.push(['portfolio.html', 'star', 'po_title']);   // student portfolio (sql/93)
  if (FEATURES.olympiads) items.push(['olympiads.html', 'medal', 'ol_title']);   // a teacher sends in results, an administrator accepts them (sql/210)
  items.push(['absence-desk.html', 'calOff', 'ab_title']);
  if (FEATURES.parents) items.push(['parents.html', 'family', 'par_menu']);   // class teachers: parent accounts of the own class
  if (FEATURES.psych) items.push(['psych.html', 'heart', 'py_title']);
  if (FEATURES.observe) items.push(['observe.html', 'eye', 'ob_title']);
  if (FEATURES.seminars) items.push(['seminars.html', 'calendar', 'sem_title']);
  if (FEATURES.pedkenes) items.push(['pedkenes.html', 'megaphone', 'pk_title']);
  if (FEATURES.orders && ordRole()) items.push(['orders.html', 'stamp', 'or_title']);   // the director and the HR specialist (sql/107)
  if (FEATURES.inbox && (ordRole() || ixRole())) items.push(['inbox.html', 'inbox', 'ix_title']);   // incoming letters: office + staff with a task (sql/179)
  if (FEATURES.tests) items.push(['tests.html', 'quiz', 'tp_title']);
  if (FEATURES.bank && qbRole()) items.push(['bank.html', 'layers', 'qb_title']);   // teachers with a subject (sql/110)
  if (FEATURES.library) items.push(['library.html', 'book', 'lb_title']);
  items.push(['articles.html', 'article', 'ax_title']);
  if (FEATURES.sitenews && snwRole()) items.push(['sitenews.html', 'megaphone', 'snw_title']);   // named writers of the website's news (sql/207)
  if (FEATURES.voice && voRole()) items.push(['voice.html', 'mic', 'vo_title']);   // voice recorder (sql/216): only people in vo_readers
  items.push(['blog.html', 'edit', 'bl_title']);
  if (FEATURES.lessons) items.push(['learn.html', 'play', 'lessons']);
  if (FEATURES.forum) items.push(['forum.html', 'chats', 'forum']);
  if (FEATURES.chat) items.push(['chat.html', 'chat', 'ch_title']);
  items.push(['timetable.html', 'clock', 'tw_title'], ['calendar.html', 'calendar', 'kc_title']);
  items.push(['teachers.html', 'grad', 'te_title'], ['workers.html', 'tool', 'wk_menu'], ['help.html', 'help', 'hlp_title'], ['files.html', 'upload', 'fl_title']);
  items.push(...APP_LINKS({ role: 'teacher' }));
  return pinFirst(items, { role: 'teacher' });
}
// Pages that stand apart from the portal and can be put on the phone's Home Screen ("Apps" group). Each role sees only its own:
// phone journal + website check-in for staff, the AI checker phone page for admins (it is given out from the bank's AI tab).
const APP_LINKS = (profile) => {
  const r = profile?.role, out = [];
  if (r === 'teacher' || r === 'admin') out.push(['ejournal.html', 'notebook', 'nav_app_ej'], ['checkin.html', 'pin', 'nav_app_ci']);
  if (r === 'admin' && FEATURES.bank) out.push(['ai-worker.html', 'layers', 'nav_app_ai']);
  return out;
};
// The long menus ("More" on a computer, "Menu" on a phone) show the pages in groups. A new page: add its address to one group;
// a page that is in no group is shown first, without a heading, so nothing can get lost.
const NAV_GROUPS = [
  ['nav_g_learn', 'book', ['journal.html', 'library.html', 'learn.html']],
  ['nav_g_exam', 'quiz', ['tests.html', 'bank.html']],   // Dec 2026 round 3: term-exam practice + DTM question bank in one place
  ['nav_g_student', 'users', ['students.html', 'student.html', 'absence-desk.html', 'parents.html']],
  ['nav_g_uni', 'globe', ['universities.html', 'letters.html', 'schoolprofile.html', 'certs.html', 'olympiads.html', 'cert-desk.html', 'portfolio.html', 'counsel.html']],   // counselling: all the counsellor's pages together
  ['nav_g_md', 'award', ['milliy.html']],   // Milliy dástúr: its own group (the links milliy.html#… belong to it)
  ['nav_g_care', 'heart', ['psych.html']],
  ['nav_g_talk', 'chats', ['chat.html', 'forum.html', 'blog.html', 'articles.html']],
  ['nav_g_school', 'grad', ['timetable.html', 'calendar.html', 'teachers.html', 'workers.html', 'help.html']],
  ['nav_g_work', 'check', ['approvals.html', 'tasks.html', 'reports.html', 'observe.html', 'seminars.html', 'pedkenes.html', 'voice.html']],
  ['nav_g_office', 'stamp', ['inbox.html', 'orders.html', 'spravka.html', 'admission.html', 'reviews.html', 'sitenews.html', 'sitestaff.html', 'sitetime.html', 'siteinfo.html']],
  ['nav_g_manage', 'shield', ['control.html', 'guests.html', 'files.html', 'admin.html']],
  ['nav_g_apps', 'download', ['ejournal.html', 'checkin.html', 'ai-worker.html']]
];
// Two pages of one job share one line in the sidebar ("Certificates" opens to tracker + desk; teachers + technical staff = "Staff").
const NAV_PAIRS = [
  ['nav_certs', 'award', [['certs.html', 'nav_ct_sub'], ['cert-desk.html', 'nav_cd_sub']]],
  ['nav_people', 'users', [['teachers.html', 'te_title'], ['workers.html', 'wk_menu']]],
  ['nav_day', 'clock', [['timetable.html', 'tw_title'], ['calendar.html', 'kc_title']]],
  ['nav_writing', 'edit', [['blog.html', 'bl_title'], ['articles.html', 'ax_title']]]
  // nav_support (psychologist + counselor) ended in round 3: the counselor page moved to the counselling group
];
// Menu links -> [{ key, ic, links }], empty groups left out.
// Admins get one more group, "Website": the pages that change what visitors of kegeyliqm.uz see or send. It sits just before
// Management; its pages leave their usual groups for admins only (teachers and students keep the old groups).
const NAV_SITE = ['nav_g_site', 'article', ['sitenews.html', 'sitestaff.html', 'sitetime.html', 'siteinfo.html', 'blog.html', 'articles.html', 'forum.html', 'reviews.html', 'admission.html', 'files.html']];
function navGroupList() {
  let role = ''; try { role = (CURRENT_PROFILE || CACHED_ME || {}).role; } catch {}
  if (role !== 'admin') return NAV_GROUPS;
  const site = NAV_SITE[2], plain = NAV_GROUPS.map(([k, ic, pages]) => [k, ic, pages.filter(h => !site.includes(h))]);
  plain.splice(plain.findIndex(g => g[0] === 'nav_g_manage'), 0, NAV_SITE);
  return plain;
}
function navGroups(links) {
  const at = (a) => a.getAttribute('href').split(/[?#]/)[0];
  const groups = navGroupList().map(([key, ic, pages]) => ({ key, ic,
    links: pages.flatMap(h => links.filter(a => at(a) === h)) }));
  const rest = links.filter(a => !groups.some(g => g.links.includes(a)));
  return [{ key: '', ic: '', links: rest }, ...groups].filter(g => g.links.length);
}
function navLinks(items, active) {
  if (active === 'admin' && !items.some(i => i[2] === 'admin')) items.push(['admin.html', 'shield', 'admin']);
  if ((active === 'te_my' || active === 'te_my_profile') && !items.some(i => i[2] === active)) items.push(['teacher.html', 'user', active]);
  return items.map(([href, ic, key]) =>
    `<a href="${href}" class="${key === active ? 'active' : ''}" title="${esc(t(key))}"${TR[key + '_short'] ? ` data-short="${esc(t(key + '_short'))}"` : ''}${key === active ? ' aria-current="page"' : ''}>${icon(ic, 17)} <span>${esc(t(key))}</span></a>`).join('') +
    `<div class="nav-more" hidden><button type="button" class="nav-more-btn" aria-expanded="false">${icon('menu', 17)} <span>${esc(t('nav_more'))}</span>${icon('chevDown', 14)}</button>
      <div class="nav-more-pop" hidden></div></div>`;
}
// Menu fit ("priority+" menu): every item keeps its label. Items that do not fit move, from the end, into a
// "More" dropdown; the current page always stays in the bar. Only if even that is too narrow do labels turn into icons.
function fitNav() {
  const n = document.getElementById('nav');
  if (!n || n.hidden || document.body.classList.contains('has-side')) return;
  const more = n.querySelector('.nav-more');
  const links = [...n.querySelectorAll(':scope > a')];
  if (!more) return;
  const pop = more.querySelector('.nav-more-pop');
  const popOpen = !pop.hidden; pop.hidden = true;   // an open panel would count as width
  n.classList.add('measuring'); n.classList.remove('compact');
  links.forEach(a => { a.hidden = false; putMenuN(a); }); more.hidden = true;
  const over = () => n.scrollWidth > n.clientWidth + 1;
  if (over()) {
    more.hidden = false; putMenuDot(more.querySelector('.nav-more-btn'), links);   // the dot takes room too
    for (const a of links.filter(x => !x.classList.contains('active')).reverse()) { if (!over()) break; a.hidden = true; }
    if (over()) n.classList.add('compact');
  }
  const hiddenLinks = links.filter(a => a.hidden);
  const row = (a) => { const c = a.cloneNode(true); c.hidden = false; c.removeAttribute('title'); return c.outerHTML; };
  // A few pages: a plain list. Many: a wide panel with groups.
  const wide = hiddenLinks.length > 6;
  pop.classList.toggle('wide', wide);
  pop.innerHTML = !wide ? hiddenLinks.map(row).join('') : navGroups(hiddenLinks).map(g =>
    `<div class="nm-g" role="group"${g.key ? ` aria-label="${esc(t(g.key))}"` : ''}>${g.key ? `<div class="nm-h" data-g="${g.key}" aria-hidden="true">${icon(g.ic, 14)} ${esc(t(g.key))}</div>` : ''}${g.links.map(row).join('')}</div>`).join('');
  more.hidden = !hiddenLinks.length;
  putMenuDot(more.querySelector('.nav-more-btn'), hiddenLinks);
  n.classList.remove('measuring');
  if (popOpen && hiddenLinks.length) { pop.hidden = false; placeNavPop(pop); }
}
// Keeps the open panel under its button but always inside the window (it is wider than the space left of the button on small laptops)
function placeNavPop(pop) {
  pop.style.right = '';
  if (!pop.classList.contains('wide')) return;
  const box = pop.parentElement.getBoundingClientRect(), vw = document.documentElement.clientWidth;
  const left = Math.max(14, Math.min(box.right, vw - 14) - pop.offsetWidth);
  pop.style.right = (box.right - left - pop.offsetWidth) + 'px';
}
// "More" dropdown: open/close by click, Escape, or a click anywhere else
document.addEventListener('click', (e) => {
  const btn = e.target.closest('.nav-more-btn');
  if (!btn && e.target.closest('.nav-more-pop') && !e.target.closest('a')) return;   // a heading or the space between groups
  document.querySelectorAll('.nav-more-pop').forEach(p => {
    const b = p.parentElement.querySelector('.nav-more-btn');
    const open = btn === b ? p.hidden : false;
    p.hidden = !open; b.setAttribute('aria-expanded', String(open));
    if (open) { placeNavPop(p); const f = p.querySelector('a'); if (f && e.detail === 0) f.focus(); }
  });
});
document.addEventListener('keydown', (e) => {
  if (e.key !== 'Escape') return;
  document.querySelectorAll('.nav-more-pop:not([hidden])').forEach(p => { p.hidden = true; const b = p.parentElement.querySelector('.nav-more-btn'); b.setAttribute('aria-expanded', 'false'); b.focus(); });
});
(function watchNav() {
  const n = document.getElementById('nav');
  if (!n) return document.addEventListener('DOMContentLoaded', watchNav, { once: true });
  new MutationObserver((m) => { if (m.some(r => r.target === n)) requestAnimationFrame(fitNav); }).observe(n, { childList: true, attributes: true, attributeFilter: ['hidden'] });
  let tm; window.addEventListener('resize', () => { clearTimeout(tm); tm = setTimeout(fitNav, 80); });
  if (document.fonts) document.fonts.ready.then(fitNav);
})();

const CLASSES = ['5-A', '5-B', '6-A', '6-B', '7-A', '7-B', '7-C', '8-A', '8-B', '9-A', '9-B', '9-C', '10-A', '10-B', '10-C', '11-A', '11-B'];
const SUBJECTS = ['Mathematics', 'Algebra', 'Geometry', 'Physics', 'Chemistry', 'Biology', 'English', 'History',
  'Karakalpak language', 'Uzbek language', 'Russian language', 'Informatics', 'Geography', 'SAT', 'IELTS'];
const classOptions = (sel) => `<option value="">${esc(t('all_classes'))}</option>` +
  CLASSES.map(c => `<option ${c === sel ? 'selected' : ''}>${c}</option>`).join('');
function toLocalInput(iso) {
  if (!iso) return '';
  const d = new Date(iso);
  return new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
}
// The database returns at most 1000 rows per request: read every page of a growing table.
// makeQuery must build a fresh, stably ordered query each time.
async function fetchAll(makeQuery, pageSize = 1000) {
  const out = [];
  for (let from = 0; ; from += pageSize) {
    const { data, error } = await makeQuery().range(from, from + pageSize - 1);
    if (error) return { data: null, error };
    out.push(...data);
    if (data.length < pageSize) return { data: out, error: null };
  }
}
const fromLocalInput = (v) => (v ? new Date(v).toISOString() : null);
// Today's calendar date here (Tashkent, UTC+5) as YYYY-MM-DD, optionally N days ahead.
// new Date().toISOString() is UTC and gives yesterday's date before 05:00 local time.
const localDay = (addDays = 0) => { const d = new Date(); d.setDate(d.getDate() + addDays); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); };

/* ---------- Features switched on/off (hidden, not deleted: set to true to bring back) ---------- */
const FEATURES = {
  voice: true,           // voice recorder (sql/216, voice.html); only people in vo_readers see it
  universities: true,    // university applications tracker (sql/27, universities.html)
  lessons: false,        // lesson library (kept on purpose; 20 Dec 2026 removed the old applications tracker, SAT/IELTS tiles, admin Overview and the storage switch)
  forum: true,           // school discussion forum
  chat: true,            // student chat (sql/40, chat.html)
  library: true,         // school library (sql/42, library.html)
  psych: true,           // school psychologist (sql/43, psych.html)
  nextstep: true,        // "Keyingi qádem" tab on the student page, grades 9–11 (student-next.js)
  counsel: true,         // meetings with the school counsellor (sql/64, counsel.html)
  observe: true,         // lesson observations (sql/53, observe.html)
  pedkenes: true,        // pedagogical council: meetings, votes, minutes (sql/94, pedkenes.html)
  admission: true,       // admission requests from the website form (sql/146, admission.html; admins only)
  sitenews: true,        // news and announcements of the website, written in the portal (sql/207, sitenews.html)
  sitestaff: true,       // teachers and staff of the website, changed in the portal (sql/211, sitestaff.html)
  sitetime: true,        // timetable, bell times and school calendar, changed in the portal (sql/212, sitetime.html)
  siteinfo: true,        // contact details and admission dates of the website, changed in the portal (sql/208, siteinfo.html)
  reviews: true,         // reviews of the school from the website: check, publish, reply (sql/204, reviews.html; admins only)
  spravka: true,         // maǵlıwmatnama: proof of study or work, register, QR check (sql/109, spravka.html; admins only)
  orders: true,          // orders: class transfer, register, QR check (sql/103, orders.html; admins only)
  inbox: true,           // incoming letters: register, Claude reads the pages, tasks with deadlines, links (sql/179, inbox.html; office = Orders people, doers = responsible staff)
  seminars: true,        // teachers' seminars: schedule, attendance, totals (sql/101, seminars.html)
  tests: true,           // test practice for term exams (sql/79, tests.html)
  bank: true,            // question bank for the DTM paper tests (sql/110, bank.html)
  journal: true,         // copy of the PIIMA journal: grades, NB, topics, gaps (sql/86, journal.html)
  portfolio: true,       // student portfolio with PDF export (sql/93, portfolio.html)
  essay: true,           // essay coach: Claude's feedback on application essays, counsellors + admins (sql/174, student page tab "Essay"). ON since 21 Dec 2026
  schoolprofile: true,   // school profile for universities: numbers from the portal, PDF (sql/214, schoolprofile.html; counsellors + admins)
  letterHelp: true,      // recommendation letter helper: answers in the teacher's language → English letter, two approvals (sql/209, letters.html). Shows nothing until 209 is run
  milliy: true,          // students of the national programme "Prezident iqtidorli farzandlari" (sql/192, milliy.html; admins only)
  control: true,         // control panel: lights for website, backup, storage, server, jobs, Telegram, journal (sql/150, control.html; admins only)
  olympiads: true,       // olympiad results for the website: edit, attach diplomas (sql/210, olympiads.html; teachers send, admins accept)
  certUpload: true,      // students send in certificates, administrators approve them (sql/205, profile.html#certificates → approvals.html)
  students: true,        // school records: student database (staff only) — needs sql/06
  parents: true,         // parent accounts: own children's grades + homework (sql/147, parent.html; preview with ?preview=1). Also parent_settings.on in the database
  personal_data: false   // date of birth, phones, address, parents: OFF until the director approves the consent text
};
const LEARNING_ON = () => FEATURES.lessons;
// Send people away from a page whose feature is switched off
function requireFeature(name) {
  if (!FEATURES[name]) { location.replace('dashboard.html'); return false; }
  return true;
}

/* ---------- Names from Eduerp come in CAPITALS: show them as "Allanazarova Gulnara Polatbayevna" ---------- */
function nameCase(s) {
  const v = String(s || '');
  const letters = v.replace(/[^\p{L}]/gu, '');
  if (!letters || letters !== letters.toLocaleUpperCase()) return v;   // already mixed case: keep as written
  return v.toLocaleLowerCase().replace(/(^|[\s\-‘’'ʻʼ(])(\p{L})/gu, (m, a, b) => a + b.toLocaleUpperCase())
    .replace(/([‘’'ʻʼ])(\p{Lu})/gu, (m, a, b) => a + b.toLocaleLowerCase());   // O‘g‘li, not O‘G‘Li
}

/* ---------- Footer on every portal page with a header ---------- */
function portalFooter() {
  if (!document.querySelector('header.top') || document.querySelector('footer.pfoot')) return;
  const site = '/' + ({ kaa: '', en: 'en/', uz: 'uz/', ru: 'ru/' }[LANG] || '');
  const f = document.createElement('footer');
  f.className = 'pfoot';
  f.innerHTML = `<div class="pfoot-in">
    <div class="pfoot-brand"><img src="/logo-80.png" alt="" width="28" height="28"><span><b>${esc(t('ft_school'))}</b><small>${esc(t('portal'))} · © ${new Date().getFullYear()}</small></span></div>
    <p class="pfoot-note">${icon('lock', 14)} ${esc(t('ft_private'))}</p>
    <nav class="pfoot-links"><a href="${site}">${icon('globe', 14)} ${esc(t('ft_site'))}</a>
      <a href="teacher.html?a=alimbek-jumamuratov">${icon('chat', 14)} ${esc(t('ft_help'))}</a></nav></div>`;
  document.body.appendChild(f);
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', portalFooter); else portalFooter();


/* =====================================================================
   Shared header (every page): instant menu, search, notifications, phone tab bar, offline notice
   ===================================================================== */
let CURRENT_PROFILE = null;   // set by fillUser once the real login is known
// The header is drawn at once from the last visit (role and name only: what the menu needs). Pages still check
// the real login before showing any data; this only stops the menu from "jumping in" a second later.
function rememberMe(p) {
  try {
    if (p && p.role) localStorage.setItem('portal-me', JSON.stringify({ role: p.role, full_name: p.full_name || '', class_name: p.class_name || null }));
    else localStorage.removeItem('portal-me');
  } catch {}
}
const CACHED_ME = (() => { try { return JSON.parse(localStorage.getItem('portal-me') || 'null'); } catch { return null; } })();
function pageNavKey(p) {
  const f = (location.pathname.split('/').pop() || 'dashboard.html').replace('.html', '');
  return ({ dashboard: 'dashboard', tasks: 'tk_title', reports: 'rp_title', report: 'rp_title', students: 'students',
    student: isStaff(p) ? 'students' : 'sp_my', forum: 'forum', teachers: 'te_title', teacher: 'te_title', workers: 'wk_menu',
    worker: 'wk_menu', files: 'fl_title', admin: 'admin', learn: 'lessons', universities: 'un_title', letters: 'lt_title', certs: 'ct_title', library: 'lb_title', psych: 'py_title', observe: 'ob_title', tests: 'tp_title', bank: 'qb_title', pedkenes: 'pk_title', orders: 'or_title', inbox: 'ix_title', spravka: 'spv_title', admission: 'ik_title', reviews: 'rvp_title', seminars: 'sem_title', parents: 'par_menu', timetable: 'tw_title', calendar: 'kc_title', help: 'hlp_title', milliy: 'mq_title' })[f] || '';
}
(function instantHeader() {
  const nav = document.getElementById('nav');
  if (!nav || !CACHED_ME || !isMember(CACHED_ME)) return;
  if (!nav.children.length) { nav.innerHTML = navHtml(pageNavKey(CACHED_ME), CACHED_ME); nav.hidden = false; }
  const av = document.getElementById('avatar');
  if (av && !av.textContent) { av.textContent = initials(CACHED_ME.full_name || '?'); av.classList.add('ghost-av'); }
  headerTools(CACHED_ME);
})();

// Search button + notification bell, placed before the language buttons (once per page)
function headerTools(p) {
  const user = document.querySelector('header.top .user');
  if (!user || !isMember(p)) return;
  let box = user.querySelector('.htools');
  if (!box) {
    box = document.createElement('div');
    box.className = 'htools';
    user.prepend(box);
  }
  const key = /Mac|iPhone|iPad/.test(navigator.platform) ? '⌘K' : 'Ctrl K';
  if (!box.querySelector('.gs-btn')) box.insertAdjacentHTML('beforeend',
    `<button type="button" class="gs-btn" aria-label="${esc(t('gs_open'))}" title="${esc(t('gs_open'))} (${key})">${icon('search', 18)}<span>${esc(t('gs_open'))}</span><kbd>${key}</kbd></button>`);
  // chat icon with the number of unread messages (sql/40), always visible next to the bell
  if (FEATURES.chat && !box.querySelector('.chat-btn')) {
    const on = /chat\.html$/.test(location.pathname);
    box.insertAdjacentHTML('beforeend', `<a class="iconbtn chat-btn${on ? ' on' : ''}" href="chat.html" aria-label="${esc(t('ch_title'))}" title="${esc(t('ch_title'))}"${on ? ' aria-current="page"' : ''}>${icon('chat', 19)}<b class="chat-n" hidden></b></a>`);
    chatUnread();
  }
  if (!box.querySelector('.thm-btn')) box.insertAdjacentHTML('beforeend', `<button type="button" class="iconbtn thm-btn"></button>`), drawThemeBtn();
  if (!box.querySelector('.bell')) {
    box.insertAdjacentHTML('beforeend', `<div class="bell-wrap"><button type="button" class="iconbtn bell" aria-haspopup="true" aria-expanded="false" aria-label="${esc(t('tk_notifs'))}" title="${esc(t('tk_notifs'))}">${icon('bell', 19)}<b class="bell-n" hidden></b></button>
      <div class="menu-pop bell-pop" hidden></div></div>`);
  }
}

// unread chat messages for the chat icon; checked on load, every minute and when the page comes back into view
async function chatUnread() {
  if (!document.querySelector('.chat-btn')) return;
  const { data, error } = await sb.rpc('chat_rooms_list');
  if (error) { if (/chat_rooms_list|schema cache|does not exist/i.test(error.message || '')) document.querySelector('.chat-btn')?.remove(); return; }
  CHAT_N = (data || []).reduce((s, r) => s + (r.watch ? 0 : r.unread || 0), 0);
  drawChatN();
  clearTimeout(CHAT_T); CHAT_T = setTimeout(() => { if (!document.hidden) chatUnread(); }, 60000);
}
document.addEventListener('visibilitychange', () => { if (!document.hidden && document.querySelector('.chat-n')) chatUnread().catch(() => {}); });

/* ---------- Numbers in the menu: work that is waiting for this person (sql/95 menu_counts; staff only) ---------- */
// The number goes down when the work is done, not when a notice is read. MENU_N is declared near the top (the menu is drawn early).
const MENU_AT = { 'absence-desk.html': 'absence', 'portfolio.html': 'portfolio', 'cert-desk.html': 'certs', 'tests.html': 'tests', 'reports.html': 'reports', 'admin.html': 'accounts', 'admission.html': 'admission', 'guests.html': 'guests', 'reviews.html': 'reviews', 'sitenews.html': 'sitenews', 'approvals.html': 'uploads', 'olympiads.html': 'olympiads' };
const menuN = (a) => MENU_N[MENU_AT[a.getAttribute('href')]] || 0;
function putMenuN(a) {
  const n = menuN(a);
  a.querySelector(':scope > .mn')?.remove();
  if (n) a.insertAdjacentHTML('beforeend', `<b class="mn" role="img" aria-label="${esc(t('mn_wait', { n }))}" title="${esc(t('mn_wait', { n }))}">${n > 99 ? '99+' : n}</b>`);
}
// The dot means "someone is waiting". Unchecked test questions are a long-term pile: they have a number but do not light the dot.
function putMenuDot(el, links, before = 'svg:last-of-type') {
  el.querySelector(':scope > .mn-dot')?.remove();
  if (!links.some(a => a.getAttribute('href') !== 'tests.html' && menuN(a))) return;
  const dot = `<i class="mn-dot" role="img" aria-label="${esc(t('mn_more'))}" title="${esc(t('mn_more'))}"></i>`, ref = el.querySelector(':scope > ' + before);
  if (ref) ref.insertAdjacentHTML('beforebegin', dot); else el.insertAdjacentHTML('beforeend', dot);
}
let MENU_T = null, MENU_AT_MS = 0;
async function menuCounts() {
  if (!isStaff(CURRENT_PROFILE)) return;
  MENU_AT_MS = Date.now();
  clearTimeout(MENU_T); MENU_T = setTimeout(() => { if (!document.hidden) menuCounts().catch(() => {}); }, 120000);
  const { data, error } = await sb.rpc('menu_counts');
  if (error) return;
  try { localStorage.setItem('kq-snw', data && data.snw ? '1' : '0'); } catch {}   // seen by teacherNav on the next page
  const was = JSON.stringify(MENU_N), now = JSON.stringify(data || {});
  if (was !== now) {
    MENU_N = data || {};
    try { sessionStorage.setItem('kq-mn', now); } catch {}
    renderSide(); fitNav(); renderTabbar();
  }
  document.dispatchEvent(new Event('kq-menu-n'));   // the dashboard's "Waiting for you" card listens
}
let MENU_S = null;
function menuCountsSoon() { clearTimeout(MENU_S); MENU_S = setTimeout(() => menuCounts().catch(() => {}), 300); }
document.addEventListener('visibilitychange', () => { if (!document.hidden && Date.now() - MENU_AT_MS > 15000) menuCountsSoon(); });
// After an action that finishes waiting work, the numbers are read again
const MENU_WORK = ['abs_desk', 'ik_desk', 'rv_desk', 'sn_desk', 'cert_desk', 'portfolio_review', 'portfolio_save', 'portfolio_delete', 'tp_review_set', 'tp_review_save', 'report_review', 'gx_admin_set', 'cu_review', 'ol_save', 'ol_delete'];
(() => {
  const rpc = sb.rpc.bind(sb);
  sb.rpc = (name, args, ...rest) => {
    const q = rpc(name, args, ...rest);
    return MENU_WORK.includes(name) && args?.p_action !== 'list' ? Promise.resolve(q).then(r => { menuCountsSoon(); return r; }) : q;
  };
})();

/* ---------- Notifications (tasks, reports): bell on every page ---------- */
let NOTES = null;
async function loadNotes() {
  if (!document.querySelector('.bell')) return;
  const { data, error } = await sb.from('notifications').select('*').order('created_at', { ascending: false }).limit(20);
  if (error) { document.querySelector('.bell-wrap')?.remove(); return; }   // not available for this account
  NOTES = data || [];
  // reminders made by the database overnight (sql/27) reach Telegram when anyone opens the portal (once per visit)
  if (!sessionStorage.getItem('tg-flushed') && NOTES.some(x => !x.tg_sent_at && Date.now() - new Date(x.created_at) < 2 * 86400000)) {
    sessionStorage.setItem('tg-flushed', '1');
    sb.auth.getSession().then(({ data: s2 }) => { const tok = s2.session?.access_token; if (tok) fetch(SUPABASE_URL + '/functions/v1/notify', { method: 'POST', body: JSON.stringify({ action: 'flush' }), headers: { Authorization: 'Bearer ' + tok, apikey: SUPABASE_KEY, 'Content-Type': 'application/json' } }).catch(() => {}); });
  }
  const n = NOTES.filter(x => !x.read_at).length;
  document.querySelectorAll('.bell .bell-n').forEach(b => { b.hidden = !n; b.textContent = n > 9 ? '9+' : n; });
}
function drawNotes(pop) {
  pop.innerHTML = `<div class="bell-h"><b>${esc(t('tk_notifs'))}</b></div>` + (NOTES && NOTES.length
    ? NOTES.slice(0, 15).map(x => {
        const kind = TR['tk_n_' + x.kind] ? t('tk_n_' + x.kind) : '';
        return `<a class="bell-it ${x.read_at ? '' : 'new'}" href="${esc(x.link || '#')}"><span class="bell-dot"></span><span><b>${esc(kind || x.title)}</b>${kind ? `<span>${esc(x.title)}</span>` : ''}<small>${esc(fmtDateTime(x.created_at))}</small></span></a>`;
      }).join('')
    : `<div class="bell-empty">${icon('bell', 22)}<span>${esc(t('tk_notifs_none'))}</span></div>`);
}
document.addEventListener('click', async (e) => {
  const btn = e.target.closest('.bell');
  const pop = document.querySelector('.bell-pop');
  if (!pop) return;
  if (!btn) { if (!e.target.closest('.bell-pop')) { pop.hidden = true; document.querySelector('.bell')?.setAttribute('aria-expanded', 'false'); } return; }
  if (!pop.hidden) { pop.hidden = true; btn.setAttribute('aria-expanded', 'false'); return; }
  if (NOTES === null) await loadNotes();
  drawNotes(pop); pop.hidden = false; btn.setAttribute('aria-expanded', 'true');
  if (NOTES && NOTES.some(x => !x.read_at)) {
    const { error } = await sb.rpc('notifications_read', { p_ids: null });
    if (!error) { NOTES.forEach(x => { x.read_at = x.read_at || new Date().toISOString(); }); document.querySelectorAll('.bell .bell-n').forEach(b => { b.hidden = true; }); }
  }
});
document.addEventListener('keydown', (e) => { if (e.key === 'Escape') { const p = document.querySelector('.bell-pop'); if (p) p.hidden = true; } });
document.addEventListener('visibilitychange', () => { if (!document.hidden && NOTES !== null) loadNotes().catch(() => {}); });

/* ---------- Search everything (Ctrl+K, ⌘K or /) ---------- */
let GS = null;   // { pages, people: [{group, name, sub, href, key}] } once loaded
function needRecords() {
  if (typeof normName === 'function') return Promise.resolve();
  return new Promise((ok) => { const s = document.createElement('script'); s.src = 'records.js?v=20261204b'; s.onload = ok; s.onerror = ok; document.head.appendChild(s); });
}
async function gsLoad(p) {
  await needRecords();
  const norm = (x) => (typeof normName === 'function' ? normName(x) : String(x || '').toLowerCase());
  const tmp = document.createElement('div'); tmp.innerHTML = navHtml('', p);
  const items = [...tmp.querySelectorAll(':scope > a')].map(a => ({ group: 'gs_pages', name: a.textContent.trim(), href: a.getAttribute('href'), ic: 'file' }));
  items.push({ group: 'gs_pages', name: t('my_profile'), href: 'profile.html', ic: 'user' }, { group: 'gs_pages', name: t('my_certificates'), href: 'profile.html#certificates', ic: 'award' });
  const li = { kaa: 0, en: 1, uz: 2, ru: 3 }[LANG] ?? 0;
  const jobs = [];
  if (isMember(p)) jobs.push(fetch('data/teachers.json').then(r => r.ok ? r.json() : null).then(d => {
    if (!d) return;
    (d.leaders || []).forEach(x => items.push({ group: 'gs_teachers', name: (x.n || [])[li] || x.slug, sub: (x.pos || [])[li] || '', href: 'teacher.html?a=' + encodeURIComponent(x.slug), ic: 'shield', extra: x.cy }));
    (d.teachers || []).forEach(x => items.push({ group: 'gs_teachers', name: (x.n || [])[li] || x.slug, sub: (x.subj || [])[li] || '', href: 'teacher.html?s=' + encodeURIComponent(x.slug), ic: 'grad', extra: x.cy }));
  }).catch(() => {}));
  if (isMember(p)) jobs.push(sb.rpc('tech_staff').then(({ data }) => (data || []).forEach(x => items.push({ group: 'gs_staff', name: nameCase(x.full_name),
    sub: (x.positions || []).map(q => q.position || q.subject).filter(Boolean)[0] || '', href: 'worker.html?id=' + encodeURIComponent(x.id), ic: 'tool' }))).catch(() => {}));
  if (isStaff(p) && FEATURES.students) jobs.push((async () => {
    const [cl, st] = await Promise.all([sb.from('classes').select('id, name'), sb.from('students').select('id, full_name, student_code, current_class_id, status, left_on, left_reason').range(0, 4999)]);
    const cname = Object.fromEntries((cl.data || []).map(c => [c.id, c.name]));
    (st.data || []).forEach(s => {
      // a graduate: "Graduated 2025 · 11-A" (last class from the graduates import text)
      const m = s.status === 'graduated' && (s.left_reason || '').match(/^\s*(\d{1,2})\s*-?\s*([A-Za-zА-Яа-я])\s*klass/);
      const left = s.status !== 'studying' ? t('sr_st_' + s.status) + (s.left_on ? ' ' + s.left_on.slice(0, 4) : '') : '';
      items.push({ group: 'gs_students', name: s.full_name, sub: [cname[s.current_class_id] || (m ? m[1] + '-' + m[2].toUpperCase() : ''), s.student_code, left].filter(Boolean).join(' · '),
        href: 'student.html?id=' + encodeURIComponent(s.id), ic: s.status === 'graduated' ? 'grad' : 'user', extra: s.student_code, later: s.status !== 'studying' });
    });
  })().catch(() => {}));
  // staff: tasks (also by document number), reports, universities
  if (isStaff(p)) jobs.push((async () => {
    const [tk, as, rp] = await Promise.all([sb.from('staff_tasks').select('id, title, due_at').order('created_at', { ascending: false }).limit(500),
      sb.from('staff_task_assignees').select('task_id, report_no').not('report_no', 'is', null).limit(2000),
      sb.from('staff_reports').select('id, title, report_no, status, report_date').order('updated_at', { ascending: false }).limit(500)]);
    const nos = {}; (as.data || []).forEach(a => { (nos[a.task_id] = nos[a.task_id] || []).push(a.report_no); });
    (tk.data || []).forEach(x => items.push({ group: 'gs_tasks', name: x.title, sub: [(nos[x.id] || []).join(', '), x.due_at ? fmtDate(x.due_at) : ''].filter(Boolean).join(' · '),
      href: 'tasks.html#t' + x.id, ic: 'check', extra: (nos[x.id] || []).join(' ') }));
    (rp.data || []).forEach(x => items.push({ group: 'gs_reports', name: x.title, sub: [x.report_no, x.report_date ? fmtDate(x.report_date) : ''].filter(Boolean).join(' · '),
      href: 'reports.html#r' + x.id, ic: 'file', extra: x.report_no || '' }));
  })().catch(() => {}));
  if (FEATURES.universities) jobs.push(sb.from('universities').select('id, name, country, city').limit(1000).then(({ data }) => (data || []).forEach(x =>
    items.push({ group: 'gs_unis', name: x.name, sub: [x.country, x.city].filter(Boolean).join(', '), href: 'universities.html', ic: 'globe' }))).catch(() => {}));
  await Promise.all(jobs);
  items.forEach(x => { x.key = ' ' + norm([x.name, x.extra || '', x.sub || ''].join(' ')) + ' '; });
  return items;
}
function gsOpen() {
  const p = CURRENT_PROFILE || CACHED_ME;
  if (!isMember(p) || document.querySelector('dialog.gs')) return;
  const d = document.createElement('dialog');
  d.className = 'gs';
  d.innerHTML = `<div class="gs-in">${icon('search', 20)}<input type="search" autocomplete="off" spellcheck="false" placeholder="${esc(t('gs_ph'))}" aria-label="${esc(t('gs_open'))}"><kbd>Esc</kbd></div>
    <div class="gs-res" role="listbox"></div><div class="gs-foot">${esc(t('gs_hint'))}</div>`;
  document.body.appendChild(d); d.showModal();
  const inp = d.querySelector('input'), res = d.querySelector('.gs-res');
  let sel = 0, shown = [];
  const draw = () => {
    if (!GS) { res.innerHTML = `<div class="gs-empty">${esc(t('gs_loading'))}</div>`; return; }
    const q = inp.value.trim();
    const words = (typeof normName === 'function' ? normName(q) : q.toLowerCase()).split(' ').filter(Boolean);
    const groups = ['gs_pages', 'gs_students', 'gs_teachers', 'gs_staff', 'gs_tasks', 'gs_reports', 'gs_unis'];
    shown = [];
    let html = '';
    for (const g of groups) {
      const hits = GS.filter(x => x.group === g && (!words.length ? g === 'gs_pages' : words.every(w => x.key.includes(w))))
        .sort((a, b) => (words.length && b.key.startsWith(' ' + words[0]) ? 1 : 0) - (words.length && a.key.startsWith(' ' + words[0]) ? 1 : 0) || (a.later ? 1 : 0) - (b.later ? 1 : 0)).slice(0, g === 'gs_pages' ? 12 : 6);
      if (!hits.length) continue;
      html += `<div class="gs-g">${esc(t(g))}</div>` + hits.map(x => { shown.push(x); const i = shown.length - 1;
        return `<a class="gs-it" role="option" href="${esc(x.href)}" data-i="${i}"><span class="gs-ic">${icon(x.ic, 16)}</span><span class="gs-t"><b>${esc(x.name)}</b>${x.sub ? `<small>${esc(x.sub)}</small>` : ''}</span></a>`; }).join('');
    }
    res.innerHTML = html || `<div class="gs-empty">${icon('search', 22)}<span>${esc(t('gs_none'))}</span></div>`;
    sel = Math.min(sel, Math.max(0, shown.length - 1)); mark();
  };
  const mark = () => res.querySelectorAll('.gs-it').forEach(a => { const on = +a.dataset.i === sel; a.classList.toggle('on', on); a.setAttribute('aria-selected', String(on)); if (on) a.scrollIntoView({ block: 'nearest' }); });
  const close = () => { d.close(); d.remove(); };
  inp.addEventListener('input', () => { sel = 0; draw(); });
  inp.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowDown') { e.preventDefault(); sel = Math.min(sel + 1, shown.length - 1); mark(); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); sel = Math.max(sel - 1, 0); mark(); }
    else if (e.key === 'Enter' && shown[sel]) { e.preventDefault(); location.href = shown[sel].href; close(); }
  });
  res.addEventListener('mousemove', (e) => { const a = e.target.closest('.gs-it'); if (a && +a.dataset.i !== sel) { sel = +a.dataset.i; mark(); } });
  res.addEventListener('click', (e) => { if (e.target.closest('.gs-it')) setTimeout(close, 0); });
  d.addEventListener('click', (e) => { if (e.target === d) close(); });
  d.addEventListener('cancel', (e) => { e.preventDefault(); close(); });
  inp.focus(); draw();
  if (!GS) gsLoad(p).then(items => { GS = items; if (d.isConnected) draw(); });
}
document.addEventListener('click', (e) => { if (e.target.closest('.gs-btn')) gsOpen(); });
document.addEventListener('keydown', (e) => {
  const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName) || document.activeElement?.isContentEditable;
  if (((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') || (e.key === '/' && !typing)) {
    if (!document.querySelector('.gs-btn')) return;
    e.preventDefault(); gsOpen();
  }
});

/* ---------- Phone: bottom tab bar (4 main pages + "Menu" sheet with everything) ---------- */
function renderTabbar() {
  const nav = document.getElementById('nav');
  if (!nav || nav.hidden) return;
  const links = [...nav.querySelectorAll(':scope > a')];
  let bar = document.querySelector('.tabbar');
  if (!links.length) { bar?.remove(); document.body.classList.remove('has-tabbar'); return; }
  if (!bar) { bar = document.createElement('nav'); bar.className = 'tabbar'; bar.setAttribute('aria-label', t('nav_menu')); document.body.appendChild(bar); }
  // the chat always has a place in the bar (with its unread number); the other places: the first pages + the open one
  // (teachers: no pinned chat, it is the students' chat; their 4 places go to dashboard, tasks, students, reports)
  const who = (typeof CURRENT_PROFILE !== 'undefined' && CURRENT_PROFILE) || (typeof CACHED_ME !== 'undefined' && CACHED_ME) || {};
  const chat = who.role === 'teacher' ? null : links.find(a => a.getAttribute('href') === 'chat.html');
  const main = links.filter(a => a !== chat).slice(0, chat ? 3 : 4);
  const act = links.find(a => a.classList.contains('active'));
  if (act && act !== chat && !main.includes(act)) main[main.length - 1] = act;
  if (chat) main.push(chat);
  const item = (a) => `<a href="${a.getAttribute('href')}" class="${a.classList.contains('active') ? 'on' : ''}${a === chat ? ' tb-chat' : ''}"${a.classList.contains('active') ? ' aria-current="page"' : ''}>${a.querySelector('svg').outerHTML}${a === chat ? '<b class="chat-n" hidden></b>' : ''}<span>${esc(a.dataset.short || a.querySelector('span').textContent.trim())}</span></a>`;
  bar.innerHTML = main.map(item).join('') + (links.length > 4 ? `<button type="button" class="tb-more" aria-haspopup="true" aria-expanded="false">${icon('menu', 20)}<span>${esc(t('nav_menu'))}</span></button>` : '');
  document.body.classList.add('has-tabbar');
  drawChatN();
  const more = bar.querySelector('.tb-more');
  bar.querySelectorAll('a').forEach(putMenuN);
  if (more) putMenuDot(more, links.filter(a => !main.includes(a)));
  if (more) more.onclick = () => {
    const d = document.createElement('dialog');
    d.className = 'sheet';
    const tile = (a) => `<a href="${a.getAttribute('href')}" class="${a.classList.contains('active') ? 'on' : ''}"><span class="sheet-ic">${a.querySelector('svg').outerHTML}</span><span>${esc(a.querySelector('span').textContent.trim())}</span></a>`;
    const grid = (ls) => `<div class="sheet-grid">${ls.map(tile).join('')}</div>`;
    // Groups open with a tap; the group of the page you are on is open already
    d.innerHTML = `<div class="sheet-grab"></div>` + (links.length <= 9 ? grid(links) : navGroups(links).map(g => !g.key ? grid(g.links) :
      `<details class="sheet-g" name="sheet-g" data-g="${g.key}"${g.links.includes(act) ? ' open' : ''}><summary>${icon(g.ic, 19)}<span>${esc(t(g.key))}</span><small>${g.links.length}</small>${icon('chevDown', 16)}</summary>${grid(g.links)}</details>`).join(''));
    d.querySelectorAll('a').forEach(putMenuN);
    d.querySelectorAll('.sheet-g').forEach(g => putMenuDot(g.querySelector('summary'), [...g.querySelectorAll('a')], 'small'));
    document.body.appendChild(d); d.showModal(); more.setAttribute('aria-expanded', 'true');
    const close = () => { d.close(); d.remove(); more.setAttribute('aria-expanded', 'false'); };
    d.addEventListener('click', (e) => { if (e.target === d || e.target.closest('a')) close(); });
    d.addEventListener('cancel', (e) => { e.preventDefault(); close(); });
  };
}
/* ---------- Wide screens: left sidebar (from 1100 px; narrower screens keep the top bar + "More", phones the tab bar) ----------
   Built from the same #nav links as the bar, so roles and switches stay in one place (navHtml / teacherNav).
   Order: the role's everyday pages (NAV_PIN) without a heading, then the groups of NAV_GROUPS; NAV_PAIRS share one line.
   A group opens with a click and remembers it (localStorage kq-side); the group of the open page is always open. */
const SIDE_MQ = window.matchMedia ? window.matchMedia('(min-width: 1100px)') : { matches: false };
function sideOpen() { try { return JSON.parse(localStorage.getItem('kq-side') || '{}') || {}; } catch { return {}; } }
function renderSide() {
  const nav = document.getElementById('nav');
  const links = nav && !nav.hidden && SIDE_MQ.matches ? [...nav.querySelectorAll(':scope > a')] : [];
  let side = document.querySelector('aside.side');
  if (!links.length) {
    side?.remove();
    if (document.body.classList.contains('has-side')) { document.body.classList.remove('has-side'); requestAnimationFrame(fitNav); }
    return;
  }
  if (!side) {
    side = document.createElement('aside'); side.className = 'side'; side.setAttribute('aria-label', t('nav_menu'));
    document.body.appendChild(side);
    side.addEventListener('toggle', (e) => {
      const g = e.target.closest('details[data-g]'); if (!g || g.dataset.busy) return;
      const o = sideOpen(); o[g.dataset.g] = g.open; try { localStorage.setItem('kq-side', JSON.stringify(o)); } catch {}
    }, true);
  }
  document.body.classList.add('has-side');
  const who = (typeof CURRENT_PROFILE !== 'undefined' && CURRENT_PROFILE) || (typeof CACHED_ME !== 'undefined' && CACHED_ME) || {};
  const at = (a) => a.getAttribute('href').split(/[?#]/)[0];
  const pins = navPins(who);
  const part = (a) => a.getAttribute('href').includes('#');   // a link to one part of a page (milliy.html#tasks): never pinned, no star
  const pinned = pins.flatMap(h => links.filter(a => at(a) === h && !part(a)));
  const rest = links.filter(a => !pinned.includes(a));
  const saved = sideOpen();
  const base = NAV_PIN[who.role] || ['dashboard.html'], favs = navFavs(who);
  const star = (h) => base.includes(h) || !isMember(who) ? '' : `<button type="button" class="sd-fav" data-fav="${esc(h)}" aria-pressed="${favs.includes(h)}" title="${esc(t(favs.includes(h) ? 'nav_fav_off' : 'nav_fav_on'))}" aria-label="${esc(t(favs.includes(h) ? 'nav_fav_off' : 'nav_fav_on'))}">${icon('star', 14)}</button>`;
  const row = (a, label) => `<span class="sd-row"><a href="${a.getAttribute('href')}" class="sd-a${a.classList.contains('active') ? ' on' : ''}"${a.classList.contains('active') ? ' aria-current="page"' : ''}>${a.querySelector('svg').outerHTML}<span>${esc(label || a.querySelector('span').textContent.trim())}</span></a>${part(a) ? '' : star(at(a))}</span>`;
  const list = (ls) => {
    let out = '', done = new Set();
    for (const a of ls) {
      if (done.has(a)) continue;
      const pair = NAV_PAIRS.find(([, , pages]) => pages.some(([h]) => h === at(a)));
      const mates = pair ? pair[2].map(([h, k]) => [ls.find(x => at(x) === h), k]).filter(([x]) => x) : [];
      if (mates.length < 2) { out += row(a); continue; }
      mates.forEach(([x]) => done.add(x));
      const on = mates.some(([x]) => x.classList.contains('active'));
      out += `<details class="sd-sub" data-g="${pair[0]}"${on || saved[pair[0]] ? ' open' : ''}><summary class="sd-a${on ? ' on-in' : ''}">${icon(pair[1], 17)}<span>${esc(t(pair[0]))}</span>${icon('chevDown', 14)}</summary>${mates.map(([x, k]) => row(x, t(k))).join('')}</details>`;
    }
    return out;
  };
  const key = /Mac|iPhone|iPad/.test(navigator.platform) ? '⌘K' : 'Ctrl K';
  // search box = a visible door to the same search as Ctrl K (gsOpen); it is a button, nothing is typed here
  side.innerHTML = `<a class="sd-brand" href="/"><img src="/logo-80.png" alt=""><span><b>Kegeyli QM</b><small>${esc(t('portal'))}</small></span></a>
    ${isMember(who) ? `<button type="button" class="sd-search" aria-label="${esc(t('gs_open'))}">${icon('search', 16)}<span>${esc(t('gs_side'))}</span><kbd>${key}</kbd></button>` : ''}
    <nav class="sd-pin">${list(pinned)}</nav>` +
    navGroups(rest).map(g => !g.key ? `<nav class="sd-pin">${list(g.links)}</nav>` : (() => {
      const on = g.links.some(a => a.classList.contains('active'));
      const open = on || saved[g.key] === true;
      return `<details class="sd-g" data-g="${g.key}"${open ? ' open' : ''}><summary><i class="sd-gi">${icon(g.ic, 15)}</i><span>${esc(t(g.key))}</span><small>${g.links.length}</small>${icon('chevDown', 14)}</summary>${list(g.links)}</details>`;
    })()).join('');
  side.querySelector('.sd-search')?.addEventListener('click', () => gsOpen());
  side.querySelectorAll('.sd-fav').forEach(b => b.addEventListener('click', (e) => {
    e.preventDefault(); const on = b.getAttribute('aria-pressed') !== 'true';
    navFavSet(who, b.dataset.fav, on); renderSide(); toast(t(on ? 'nav_fav_added' : 'nav_fav_removed'));
    side.querySelector(`.sd-fav[data-fav="${CSS.escape(b.dataset.fav)}"]`)?.focus();
  }));
  side.querySelectorAll('a.sd-a').forEach(putMenuN);
  side.querySelectorAll('details').forEach(d => putMenuDot(d.querySelector('summary'), [...d.querySelectorAll('a')], d.classList.contains('sd-g') ? 'small' : 'svg:last-of-type'));
}
(function watchSide() {
  const n = document.getElementById('nav');
  if (!n) return document.addEventListener('DOMContentLoaded', watchSide, { once: true });
  new MutationObserver((m) => { if (m.some(r => r.target === n)) renderSide(); }).observe(n, { childList: true, attributes: true, attributeFilter: ['hidden'] });
  SIDE_MQ.addEventListener?.('change', () => { renderSide(); fitNav(); });
  renderSide();
})();
(function watchTabbar() {
  const n = document.getElementById('nav');
  if (!n) return;
  new MutationObserver((m) => { if (m.some(r => r.target === n)) renderTabbar(); }).observe(n, { childList: true, attributes: true, attributeFilter: ['hidden'] });
  renderTabbar();
})();

/* ---------- Faster on slow internet: the portal's service worker (sw.js: network first, a saved copy of the page files when the
   internet is gone or slower than 4 s; never Supabase data). Registered from every portal page since 20 Dec 2026. ---------- */
if ('serviceWorker' in navigator && location.protocol === 'https:' && /\/portal\//.test(location.pathname))
  addEventListener('load', () => { navigator.serviceWorker.register('sw.js', { scope: './' }).catch(() => {}); });

/* ---------- Offline notice ---------- */
function offlineBanner(on) {
  let b = document.getElementById('offline');
  if (on && !b) {
    b = document.createElement('div'); b.id = 'offline'; b.setAttribute('role', 'status');
    b.innerHTML = `${icon('globe', 16)} <span>${esc(t('off_banner'))}</span>`;
    document.body.prepend(b);
  } else if (!on && b) { b.remove(); toast(t('off_back')); }
}
window.addEventListener('offline', () => offlineBanner(true));
window.addEventListener('online', () => offlineBanner(false));
if (navigator.onLine === false) offlineBanner(true);


/* ---------- Accessibility: every search box and filter gets a name screen readers can read ---------- */
// Uses (in order) a nearby label, the placeholder, or the first option ("All classes", "All years"…).
function nameControls(root = document) {
  root.querySelectorAll('input:not([type=hidden]):not([type=checkbox]):not([type=radio]):not([aria-label]), select:not([aria-label]), textarea:not([aria-label])').forEach(e => {
    if ((e.id && document.querySelector(`label[for="${CSS.escape(e.id)}"]`)) || e.closest('label') || e.getAttribute('aria-labelledby')) return;
    const prev = e.previousElementSibling && e.previousElementSibling.tagName === 'LABEL' ? e.previousElementSibling.textContent.trim() : '';
    const name = prev || e.getAttribute('placeholder') || e.getAttribute('title') || (e.tagName === 'SELECT' && e.options[0] ? e.options[0].textContent.trim() : '');
    if (name) e.setAttribute('aria-label', name);
  });
}
(function watchControls() {
  let pending = false;
  const run = () => { pending = false; nameControls(); };
  const go = () => { if (!pending) { pending = true; requestAnimationFrame(run); } };
  if (document.body) { new MutationObserver(go).observe(document.body, { childList: true, subtree: true }); go(); }
  else document.addEventListener('DOMContentLoaded', watchControls, { once: true });
})();


/* ---------- Drafts: what people type is kept on this device until it is saved ----------
   A reload, a dropped connection or a wrong tap no longer loses a long task, report or note.
   keepDraft(key, ids)  — plain fields by id; returns { clear() }.
   draftStore(key)      — for custom editors: { get(), put(value), clear() }. Drafts older than 14 days are dropped. */
function draftStore(key) {
  const k = 'kqm-draft:' + key;
  return {
    get() { try { const d = JSON.parse(localStorage.getItem(k) || 'null'); return d && Date.now() - d.at < 14 * 864e5 ? d : null; } catch { return null; } },
    put(v) { try { localStorage.setItem(k, JSON.stringify({ at: Date.now(), v })); } catch {} },
    clear() { try { localStorage.removeItem(k); } catch {} }
  };
}
function draftNote(anchor, at, onDiscard) {
  if (!anchor) return;
  const n = document.createElement('div');
  n.className = 'draft-note'; n.setAttribute('role', 'status');
  n.innerHTML = `${icon('clock', 15)} <span>${esc(t('draft_restored', { d: fmtDateTime(new Date(at).toISOString()) }))}</span> <button type="button" class="btn ghost sm">${esc(t('draft_discard'))}</button>`;
  n.querySelector('button').onclick = () => { onDiscard(); n.remove(); };
  anchor.prepend(n);
}
function keepDraft(key, ids, anchor) {
  const store = draftStore(key);
  const els = ids.map(id => document.getElementById(id)).filter(Boolean);
  const original = Object.fromEntries(els.map(e => [e.id, e.value]));
  const d = store.get();
  if (d && d.v && els.some(e => d.v[e.id] && d.v[e.id] !== e.value)) {
    els.forEach(e => { if (d.v[e.id] != null) e.value = d.v[e.id]; });
    draftNote(anchor || els[0].closest('.card') || els[0].parentElement, d.at, () => { els.forEach(e => { e.value = original[e.id]; }); store.clear(); });
  }
  let tm;
  els.forEach(e => e.addEventListener('input', () => { clearTimeout(tm); tm = setTimeout(() => store.put(Object.fromEntries(els.map(x => [x.id, x.value]))), 400); }));
  return { clear() { clearTimeout(tm); store.clear(); } };
}

// Parent links on the login and registration pages: shown only while parent accounts are on (sql/147)
if (FEATURES.parents) document.querySelectorAll('[data-parents]').forEach(el => { el.hidden = false; });
// Guest way in (teachers of other schools, dtm.html, sql/116): shown while the question bank is on
if (FEATURES.bank) document.querySelectorAll('[data-guests]').forEach(el => { el.hidden = false; });

/* ---------- Light / dark mode (design round 3) ----------
   The look follows the device until somebody presses the moon/sun button in the header; the choice is kept in
   localStorage 'kq-theme' (light | dark) and set on <html data-theme> by a one-line script in the <head> of every page,
   so the page never flashes the wrong colours. All colours use light-dark(), which follows color-scheme. */
function themeSaved() { try { const v = localStorage.getItem('kq-theme'); return v === 'light' || v === 'dark' ? v : ''; } catch (e) { return ''; } }
function themeNow() {
  const v = document.documentElement.dataset.theme;
  return v === 'light' || v === 'dark' ? v : (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
}
function setTheme(v) {
  try { v ? localStorage.setItem('kq-theme', v) : localStorage.removeItem('kq-theme'); } catch (e) { /* private mode */ }
  document.documentElement.dataset.theme = v || '';
  drawThemeBtn();
}
function drawThemeBtn() {
  const dark = themeNow() === 'dark', lab = t(dark ? 'thm_light' : 'thm_dark');
  document.querySelectorAll('.thm-btn').forEach(b => { b.innerHTML = icon(dark ? 'sun' : 'moon', 19); b.title = lab; b.setAttribute('aria-label', lab); });
  document.querySelectorAll('.thm-mi').forEach(b => { b.innerHTML = `${icon(dark ? 'sun' : 'moon', 17)} ${esc(lab)}`; });   // phones: in the avatar menu
  document.querySelectorAll('[data-theme-auto]').forEach(b => { b.hidden = !themeSaved(); });
}
document.addEventListener('click', (e) => {
  if (e.target.closest('.thm-btn, .thm-mi')) { document.documentElement.classList.add('thm-swap'); setTheme(themeNow() === 'dark' ? 'light' : 'dark'); setTimeout(() => document.documentElement.classList.remove('thm-swap'), 400); }
  else if (e.target.closest('[data-theme-auto]')) setTheme('');
});
try { matchMedia('(prefers-color-scheme: dark)').addEventListener('change', drawThemeBtn); } catch (e) { /* old browser */ }

/* ---------- Wide tables become cards on phones (design round 3) ----------
   A table with a header row that does not fit the screen (≤ 640 px) gets class kq-tc: every row is drawn as a card and
   each cell shows its column name (data-label, taken from the header). Tables with class no-cards are left alone. */
function tableCards(root = document) {
  const narrow = innerWidth <= 640;
  root.querySelectorAll('table').forEach(tb => {
    if (tb.classList.contains('no-cards') || tb.closest('.no-cards')) return;
    const heads = [...tb.querySelectorAll(':scope > thead > tr:last-child > th')].map(th => th.textContent.trim());
    if (heads.length < 3) return;
    if (!narrow) { tb.classList.remove('kq-tc'); return; }
    if (tb.classList.contains('kq-tc')) { label(tb, heads); return; }
    const box = tb.parentElement; if (!box) return;
    if (tb.scrollWidth > box.clientWidth + 4 || tb.offsetWidth > innerWidth) { label(tb, heads); tb.classList.add('kq-tc'); }
  });
  function label(tb, heads) {
    tb.querySelectorAll(':scope > tbody > tr').forEach(tr => {
      let i = 0;
      [...tr.children].forEach(td => { if (!td.hasAttribute('data-label') && heads[i]) td.setAttribute('data-label', heads[i]); i += +td.colSpan || 1; });
    });
  }
}
(function () {
  if (typeof document === 'undefined' || typeof MutationObserver === 'undefined') return;
  let tm = null;
  const run = () => { clearTimeout(tm); tm = setTimeout(() => tableCards(), 180); };
  addEventListener('resize', run);
  const start = () => { new MutationObserver((m) => { if (innerWidth <= 640 || document.querySelector('table.kq-tc')) { if (m.some(x => x.target.closest && !x.target.closest('.kq-load'))) run(); } }).observe(document.body, { childList: true, subtree: true }); run(); };
  if (document.body) start(); else addEventListener('DOMContentLoaded', start);
})();
