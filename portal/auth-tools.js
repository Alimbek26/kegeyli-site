// ===== Login / registration / password-recovery helpers (prefix pr) =====
// Used by index.html (login), register.html, forgot.html and reset.html. Labels: pr_* in i18n.js.

// Page address for links inside emails (works on kegeyliqm.uz and on a local test server).
// Supabase only follows addresses listed under Auth → URL Configuration → Redirect URLs.
const prUrl = (page) => new URL(page, location.href).href.split(/[?#]/)[0];

// "name@gmial.com" → "name@gmail.com". Returns the fixed address or ''.
const PR_DOMAINS = ['gmail.com', 'mail.ru', 'yandex.ru', 'yandex.com', 'icloud.com', 'outlook.com', 'hotmail.com',
  'yahoo.com', 'inbox.ru', 'list.ru', 'bk.ru', 'rambler.ru', 'umail.uz', 'proton.me'];
const PR_FIX = { 'gmail.ru': 'gmail.com', 'gmail.uz': 'gmail.com', 'g.mail.com': 'gmail.com', 'gmail': 'gmail.com',
  'mail.com.ru': 'mail.ru', 'yandex': 'yandex.ru', 'mail': 'mail.ru' };
function prEditDistance(a, b) {
  const d = Array.from({ length: a.length + 1 }, (_, i) => [i]);
  for (let j = 1; j <= b.length; j++) d[0][j] = j;
  for (let i = 1; i <= a.length; i++) for (let j = 1; j <= b.length; j++) {
    d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) d[i][j] = Math.min(d[i][j], d[i - 2][j - 2] + 1);
  }
  return d[a.length][b.length];
}
function prEmailFix(email) {
  const m = String(email || '').trim().toLowerCase().match(/^([^@\s]+)@([^@\s]+)$/);
  if (!m) return '';
  const dom = m[2].replace(/\.+$/, '');
  if (PR_DOMAINS.includes(dom)) return '';
  if (PR_FIX[dom]) return m[1] + '@' + PR_FIX[dom];
  if (dom.length < 5) return '';
  let best = '', bd = 9;
  for (const x of PR_DOMAINS) { const k = prEditDistance(dom, x); if (k < bd) { bd = k; best = x; } }
  return bd <= (dom.length >= 8 ? 2 : 1) ? m[1] + '@' + best : '';
}

// Very common passwords that should never be used
const PR_WEAK = ['12345678', '123456789', '1234567890', '87654321', '11111111', '00000000', '12341234', '11223344',
  'password', 'password1', 'qwerty123', 'qwertyui', 'qwerty12', 'asdfghjk', 'parol123', 'iloveyou', 'abcd1234',
  'abc12345', '1q2w3e4r', '1qaz2wsx', 'kegeyli1', 'kegeyliqm', 'uzbekistan', 'karakalpak'];
const prIsWeak = (pw) => PR_WEAK.includes(String(pw).toLowerCase()) || /^(.)\1+$/.test(pw);
// 0 weak · 1 fair · 2 good · 3 strong
function prStrength(pw) {
  if (!pw || pw.length < 8 || prIsWeak(pw)) return 0;
  const kinds = [/[a-z]/, /[A-Z]/, /\d/, /[^A-Za-z0-9]/].filter(r => r.test(pw)).length;
  let s = (pw.length >= 12 ? 1 : 0) + (kinds >= 2 ? 1 : 0) + (kinds >= 3 ? 1 : 0);
  return Math.min(3, s);
}
// Draws the strength bar under a password box: <div class="pr-meter" data-pr-meter="pw"></div>
function prMountMeter(input, box) {
  const draw = () => {
    const v = input.value, s = prStrength(v);
    box.hidden = !v;
    box.className = 'pr-meter s' + s;
    box.innerHTML = `<span class="pr-bar"><i></i><i></i><i></i><i></i></span><b>${esc(t('pr_strength_' + s))}</b>`;
  };
  input.addEventListener('input', draw); draw();
}

// Shows "Did you mean …?" under an email box: <div class="pr-fix" hidden></div>
function prMountEmailFix(input, box) {
  const check = () => {
    const fix = prEmailFix(input.value);
    box.hidden = !fix;
    if (fix) box.innerHTML = `${esc(t('pr_did_you_mean', { e: fix }))} <button type="button" class="pr-link">${esc(t('pr_yes_fix'))}</button>`;
    box.dataset.fix = fix;
  };
  input.addEventListener('blur', check);
  input.addEventListener('input', () => { if (!box.hidden) check(); });
  box.addEventListener('click', (e) => {
    if (!e.target.closest('button')) return;
    input.value = box.dataset.fix; box.hidden = true; input.focus();
  });
}

// A button that can be pressed again only after `sec` seconds (sending emails)
function prCooldown(btn, sec = 60) {
  let left = sec; btn.disabled = true;
  const tick = () => {
    if (left <= 0) { btn.disabled = false; btn.textContent = btn.dataset.label || t('pr_resend'); return; }
    btn.textContent = t('pr_resend_in', { n: left-- }); setTimeout(tick, 1000);
  };
  tick();
}

// Supabase error → kind of problem
function prErrKind(error) {
  if (!error) return '';
  const code = String(error.code || ''), m = String(error.message || '').toLowerCase();
  if (error.status === 429 || code.includes('rate_limit') || m.includes('rate limit') || m.includes('security purposes')) return 'rate';
  if (code === 'email_not_confirmed' || m.includes('not confirmed')) return 'unconfirmed';
  if (code === 'same_password' || m.includes('different from the old')) return 'same';
  if (code === 'weak_password' || m.includes('weak')) return 'weak';
  if (code === 'invalid_credentials' || m.includes('invalid login')) return 'wrong';
  return '';
}

// Send the "confirm your email" letter again (registration and login pages)
async function prResendConfirm(email) {
  const { error } = await sb.auth.resend({ type: 'signup', email, options: { emailRedirectTo: prUrl('dashboard.html') } });
  if (error) { toast(prErrKind(error) === 'rate' ? t('pr_too_many') : niceError(error), 'err'); return false; }
  toast(t('pr_resent')); return true;
}

// Show / hide password (also for boxes added later)
document.addEventListener('click', (e) => {
  const b = e.target.closest('.pwToggle,[data-pr-toggle]'); if (!b) return;
  const i = document.getElementById(b.dataset.for || b.dataset.prToggle); if (i) i.type = i.type === 'password' ? 'text' : 'password';
});

/* ---------- Part 2: Google sign-in, name from the class list (sql/56) ---------- */
// Switch off here if Google sign-in is ever turned off in Supabase (Auth → Sign In / Providers → Google)
const PR_GOOGLE_ON = true;
const PR_GOOGLE_SVG = '<svg width="18" height="18" viewBox="0 0 48 48" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.4-.4-3.5z"/><path fill="#FF3D00" d="m6.3 14.7 6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2c-2 1.5-4.5 2.4-7.2 2.4-5.2 0-9.6-3.3-11.3-7.9l-6.5 5C9.5 39.6 16.2 44 24 44z"/><path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z"/></svg>';

// Apple sign-in (Part 4): the button shows only when Apple is switched on in Supabase (Auth → Sign In / Providers →
// Apple). The page asks Supabase's public /auth/v1/settings once per tab, so nothing has to be changed here later.
// Set PR_APPLE_ON = false to hide the button even when Supabase has Apple on.
const PR_APPLE_ON = true;
const PR_APPLE_SVG = '<svg width="17" height="20" viewBox="0 0 814 1000" aria-hidden="true"><path fill="currentColor" d="M788.1 340.9c-5.8 4.5-108.2 62.2-108.2 190.5 0 148.4 130.3 200.9 134.2 202.2-.6 3.2-20.7 71.9-68.7 141.9-42.8 61.6-87.5 123.1-155.5 123.1s-85.5-39.5-164-39.5c-76.5 0-103.7 40.8-165.9 40.8s-105.6-57-155.5-127C46.7 790.7 0 663 0 541.8c0-194.4 126.4-297.5 250.8-297.5 66.1 0 121.2 43.4 162.7 43.4 39.5 0 101.1-46 176.3-46 28.5 0 130.9 2.6 198.3 99.2zm-234-181.5c31.1-36.9 53.1-88.1 53.1-139.3 0-7.1-.6-14.3-1.9-20.1-50.6 1.9-110.8 33.7-147.1 75.8-28.5 32.4-55.1 83.6-55.1 135.5 0 7.8 1.3 15.6 1.9 18.1 3.2.6 8.4 1.3 13.6 1.3 45.4 0 102.5-30.4 135.5-71.3z"/></svg>';
// Telegram sign-in (Part 5): Supabase custom provider `custom:telegram` (Auth → Sign In / Providers → New Provider).
// 'auto' = show when Supabase's public settings list it; true = always show; false = never.
const PR_TELEGRAM_ON = 'auto';
const PR_TELEGRAM_ID = 'custom:telegram';
const PR_TELEGRAM_SVG = '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="12" fill="#fff"/><path fill="#229ED9" d="M5.4 11.8 17 7.3c.6-.2 1.1.1.9 1l-2 9.3c-.1.7-.5.8-1.1.5l-2.9-2.1-1.4 1.3c-.2.2-.3.3-.6.3l.2-3 5.4-4.9c.2-.2 0-.3-.4-.1l-6.6 4.2-2.9-.9c-.6-.2-.6-.6.1-.9z"/></svg>';

// Which sign-in services are switched on in Supabase (public /auth/v1/settings), asked once per tab
async function prProviders() {
  try { const kept = sessionStorage.getItem('kq-auth-ext'); if (kept) return JSON.parse(kept); } catch (e) {}
  try {
    const r = await fetch(SUPABASE_URL + '/auth/v1/settings', { headers: { apikey: SUPABASE_KEY } });
    if (!r.ok) return {};
    const ext = (await r.json())?.external || {};
    try { sessionStorage.setItem('kq-auth-ext', JSON.stringify(ext)); } catch (e) {}
    return ext;
  } catch (e) { return {}; }                          // offline: show only the fixed buttons, ask again next time
}
const prHas = (ext, re) => Object.keys(ext).some(k => re.test(k) && ext[k]);

// <div data-pr-google></div> → Telegram / Google / Apple buttons (each only when on) + "or" line
function prMountGoogle() {
  document.querySelectorAll('[data-pr-google]').forEach(box => {
    if (!PR_GOOGLE_ON && !PR_APPLE_ON && !PR_TELEGRAM_ON) { box.remove(); return; }
    box.className = 'pr-google-box';
    box.innerHTML = `<button type="button" class="pr-telegram" data-provider="${PR_TELEGRAM_ID}"${PR_TELEGRAM_ON === true ? '' : ' hidden'}>${PR_TELEGRAM_SVG}<span>${esc(t('pr_telegram'))}</span></button>
      ${PR_GOOGLE_ON ? `<button type="button" class="pr-google" data-provider="google">${PR_GOOGLE_SVG}<span>${esc(t('pr_google'))}</span></button>` : ''}
      <button type="button" class="pr-apple" data-provider="apple" hidden>${PR_APPLE_SVG}<span>${esc(t('pr_apple'))}</span></button>
      <div class="pr-or"><span>${esc(t('pr_or'))}</span></div>`;
    const tidy = () => {
      const any = [...box.querySelectorAll('button[data-provider]')].some(x => !x.hidden);
      box.querySelector('.pr-or').hidden = !any;
    };
    tidy();
    box.querySelectorAll('button[data-provider]').forEach(btn => btn.addEventListener('click', async (e) => {
      const b = e.currentTarget, provider = b.dataset.provider; b.disabled = true;
      const options = { redirectTo: prUrl(box.dataset.prGoogle || 'dashboard.html') };   // dtm.html returns to itself
      if (provider === 'google') options.queryParams = { prompt: 'select_account' };
      const { error } = await sb.auth.signInWithOAuth({ provider, options });
      if (error) { b.disabled = false; toast(niceError(error), 'err'); }
    }));
    prProviders().then(ext => {
      if (PR_APPLE_ON && ext.apple) box.querySelector('.pr-apple').hidden = false;
      if (PR_TELEGRAM_ON === 'auto' && prHas(ext, /telegram/i)) box.querySelector('.pr-telegram').hidden = false;
      tidy();
    });
  });
}

// Class → list of students without an account (reg_class_students). Elements: class <select>, name <select>,
// typed-name box (wrapper) and its <input>, hint, code() → the join code (sql/59: no list without it).
// ready() → the code is right or not needed: without it the list is not asked for (a wrong question counts, see prMountCode).
// Returns { pick() → {id, name} | {missing:true}, reload }.
function prNamePicker({ cls, pick, typedBox, typed, hint, isStudent = () => true, code = () => '', ready = async () => true }) {
  let list = null, reqNo = 0;
  const show = () => {
    const student = isStudent();
    const hasList = student && list && list.length > 0;
    pick.closest('[data-pr-pickbox]').hidden = !hasList;
    hint.hidden = !hasList;
    typedBox.hidden = hasList && pick.value !== '__none';
    const taken = pick.closest('[data-pr-pickbox]').querySelector('.pr-taken');
    if (taken) taken.hidden = !(hasList && pick.value === '__none');      // "my name is not here / is taken" help
  };
  async function load() {
    list = null; show();
    const c = cls.value; if (!c || !isStudent()) return;
    const my = ++reqNo;
    if (!(await ready()) || my !== reqNo) return;
    const { data, error } = await sb.rpc('reg_class_students', { p_class: c, p_code: code() });
    if (my !== reqNo) return;
    list = error ? null : (data || []);          // function not installed yet → typed name, as before
    pick.innerHTML = `<option value="">${esc(t('pr_pick_ph'))}</option>` +
      (list || []).map(s => `<option value="${esc(s.id)}">${esc(s.name)}</option>`).join('') +
      `<option value="__none">${esc(t('pr_not_listed'))}</option>`;
    show();
  }
  cls.addEventListener('change', load);
  pick.addEventListener('change', () => { show(); if (pick.value === '__none') typed.focus(); });
  show();
  return {
    reload: load, show,
    pick() {
      if (!isStudent() || !list || !list.length) return { id: null, name: typed.value.trim() };
      if (pick.value === '__none') return { id: null, name: typed.value.trim() };
      if (!pick.value) return { missing: true };
      return { id: pick.value, name: pick.selectedOptions[0].textContent };
    }
  };
}

// Graduates (sql/61): add "Graduate of <year>" options (value G<year>) under the classes of a class <select>
async function prAddGradYears(sel) {
  const { data, error } = await sb.rpc('reg_grad_years');
  if (error || !data || !data.length) return;
  sel.insertAdjacentHTML('beforeend', `<optgroup label="${esc(t('pr_grads'))}">` +
    data.map(r => `<option value="G${r.grad_year}">${esc(t('pr_grad_y', { y: r.grad_year }))}</option>`).join('') + '</optgroup>');
}

// Join code box (sql/59): checked when the box is left; returns check() → true/false.
// The school may have no code (Admin → People: left empty). The page cannot know that beforehand, and every wrong question counts
// against the whole internet address (sql/61: 10 in 10 minutes, a classroom shares one), so it asks with an empty code only once,
// when the person goes on without one: accepted → no code is needed and the box disappears; refused → "write the code".
function prMountCode(input, msg) {
  let last = null, asked = null, needed = false, free = false;
  const say = (key) => { msg.textContent = t(key); msg.hidden = false; };
  async function ask(v) {
    const { data, error } = await sb.rpc('reg_check_code', { p_code: v });
    if (error && /too_many/.test(error.message || '')) { last = null; say('pr_too_many'); return false; }   // sql/61
    if (!v) {
      if (error) { last = null; say('pr_code_need'); return false; }
      if (data === true) { free = true; msg.hidden = true; input.closest('div').hidden = true; return true; }
      needed = true; say('pr_code_need'); return false;
    }
    const ok = error ? true : data === true;                            // function not installed yet → don't block
    if (ok) msg.hidden = true; else say('pr_code_bad');
    input.classList.toggle('bad', !ok);
    return ok;
  }
  function check() {
    if (free) return Promise.resolve(true);
    const v = input.value.trim();
    if (!v && needed) { say('pr_code_need'); return Promise.resolve(false); }
    if (v !== last) { last = v; asked = ask(v); }                       // the same code is asked once
    return asked;
  }
  input.addEventListener('blur', () => { if (input.value.trim()) check(); });
  input.addEventListener('input', () => { msg.hidden = true; input.classList.remove('bad'); });
  return { check };
}

/* ---------- Phone box: tidied into +998 XX XXX XX XX ---------- */
function prPhoneFormat(v) {
  let d = String(v || '').replace(/\D/g, '');
  if (!d) return '';
  if (d.length <= 9 && !d.startsWith('998')) d = '998' + d;           // 90 123 45 67 → +998 90 123 45 67
  d = d.slice(0, 12);
  const p = [d.slice(0, 3), d.slice(3, 5), d.slice(5, 8), d.slice(8, 10), d.slice(10, 12)].filter(Boolean);
  return '+' + p.join(' ');
}
const prPhoneOk = (v) => !v || String(v).replace(/\D/g, '').length === 12;
function prMountPhone(input) {
  // only digits, spaces, + ( ) - while typing; tidied into +998 XX XXX XX XX when the box is left
  input.addEventListener('input', () => { const c = input.value.replace(/[^\d+\s()-]/g, ''); if (c !== input.value) input.value = c; });
  input.addEventListener('blur', () => { input.value = prPhoneFormat(input.value); });
}
