// ?next=/teachers/... sends the user back to the site page they came from (same site only)
const okNext = (n) => /^\/(?!\/)[\w\-\/.%#?=&]*$/.test(n) ? n : '';
function safeNext() { return okNext(new URLSearchParams(location.search).get('next') || ''); }
// the page kept before going to Google (below): used once, for 10 minutes
function keptNext() {
  try {
    const [n, at] = JSON.parse(sessionStorage.getItem('kq-next') || '[]'); sessionStorage.removeItem('kq-next');
    return n && Date.now() - at < 600000 ? okNext(String(n)) : '';
  } catch { return ''; }
}

// Send the user to the right page for their role
async function goToHome() {
  const me = await getMe();
  if (!me) return false;
  // temporary password from the admin → choose your own first
  if (me.user.user_metadata?.pw_temp) { location.replace('reset.html'); return true; }
  if (me.profile.role === 'guest' || (me.profile.role === 'pending' && me.user.user_metadata?.gx_school)) { location.replace('dtm.html'); return true; }   // teachers of other schools (sql/116)
  if (me.profile.role === 'dastur' || (me.profile.role === 'pending' && me.user.user_metadata?.kq_md)) { location.replace('dastur.html'); return true; }   // students of the national programme (sql/198)
  if (me.profile.role === 'parent' || (me.profile.role === 'pending' && me.user.user_metadata?.kq_parent)) { location.replace('parent.html'); return true; }   // parents (sql/147)
  // a new Google account has no role yet: the dashboard asks for it first (finishReg)
  const fresh = me.profile.role === 'pending' && !me.profile.requested_role;
  location.replace((!fresh && (safeNext() || keptNext())) || 'dashboard.html');
  return true;
}

// Already logged in? Skip the form.
goToHome();

document.getElementById('pwToggle').addEventListener('click', () => {
  const pw = document.getElementById('password');
  pw.type = pw.type === 'password' ? 'text' : 'password';
});

// "Forgot password?" carries the email already typed
document.getElementById('forgotLink').addEventListener('click', (e) => {
  const em = document.getElementById('email').value.trim();
  if (em) e.currentTarget.href = 'forgot.html?email=' + encodeURIComponent(em);
});

document.getElementById('loginForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const btn = document.getElementById('loginBtn');
  const err = document.getElementById('err');
  showError(err, '');
  btn.disabled = true;
  btn.textContent = t('logging_in');

  const { error } = await sb.auth.signInWithPassword({
    email: document.getElementById('email').value.trim(),
    password: document.getElementById('password').value
  });

  if (error) {
    btn.disabled = false;
    btn.textContent = t('login_btn');
    const kind = prErrKind(error);
    if (kind === 'rate') return showError(err, t('pr_too_many'));
    if (kind === 'unconfirmed') {
      // registered but never opened the confirmation email: offer to send it again
      showError(err, t('pr_not_confirmed'));
      err.insertAdjacentHTML('beforeend', ` <button type="button" class="pr-link" id="resendConf" data-label="${esc(t('pr_resend_confirm'))}">${esc(t('pr_resend_confirm'))}</button>`);
      const rb = document.getElementById('resendConf');
      rb.addEventListener('click', async () => { if (await prResendConfirm(document.getElementById('email').value.trim())) prCooldown(rb, 60); });
      return;
    }
    return showError(err, t('wrong_login'));
  }
  await goToHome();
});


// Google cannot carry ?next= along: keep it in this tab, come back to this page, and goToHome() goes on from there (the Claude approval page needs this)
if (safeNext()) document.querySelectorAll('[data-pr-google]').forEach(b => {
  b.dataset.prGoogle = 'index.html';
  b.addEventListener('click', (e) => { if (e.target.closest('button[data-provider]')) try { sessionStorage.setItem('kq-next', JSON.stringify([safeNext(), Date.now()])); } catch {} }, true);
});
prMountGoogle();
