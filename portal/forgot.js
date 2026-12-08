// ===== Forgot password: send a reset link by email (labels pr_* in i18n.js, helpers in auth-tools.js) =====
const $ = (id) => document.getElementById(id);

// The login page passes the email it already has: forgot.html?email=...
const pre = new URLSearchParams(location.search).get('email');
if (pre) $('email').value = pre;
prMountEmailFix($('email'), $('emailFix'));

async function sendLink(email) {
  return sb.auth.resetPasswordForEmail(email, { redirectTo: prUrl('reset.html') });
}

$('forgotForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const err = $('err'); showError(err, '');
  const email = $('email').value.trim().toLowerCase();
  if (!/^\S+@\S+\.\S+$/.test(email)) { $('email').focus(); return showError(err, t('email') + '?'); }
  const btn = $('sendBtn'); btn.disabled = true; btn.textContent = t('pr_sending');
  const { error } = await sendLink(email);
  btn.disabled = false; btn.textContent = t('pr_send_btn');
  // Same answer whether the account exists or not, so nobody can test which emails are registered
  if (error && prErrKind(error) === 'rate') return showError(err, t('pr_too_many'));
  if (error && error.status !== 400 && error.status !== 404 && error.status !== 422) return showError(err, niceError(error));

  $('prBox').innerHTML = `<div class="done-box"><div class="big">${icon('send', 28)}</div>
    <h2 style="font-size:20px">${esc(t('pr_sent_h'))}</h2>
    <p class="muted">${esc(t('pr_sent_p', { e: email }))}</p>
    <p class="hint">${esc(t('pr_spam_tip'))}</p>
    <button type="button" class="btn ghost" id="againBtn" data-label="${esc(t('pr_resend'))}"></button></div>`;
  const again = $('againBtn');
  prCooldown(again, 60);
  again.addEventListener('click', async () => {
    const r = await sendLink(email);
    if (r.error && prErrKind(r.error) === 'rate') { toast(t('pr_too_many'), 'err'); return prCooldown(again, 60); }
    toast(t('pr_resent')); prCooldown(again, 60);
  });
});
