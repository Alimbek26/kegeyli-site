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
