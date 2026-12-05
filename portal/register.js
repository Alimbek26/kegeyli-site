// The school's classes (same names as on kegeyliqm.uz)

const $ = (id) => document.getElementById(id);

$('cls').insertAdjacentHTML('beforeend', CLASSES.map(c => `<option>${c}</option>`).join(''));

// Already logged in? Go to the dashboard.
getMe().then(me => { if (me) location.replace('dashboard.html'); });

// Teachers don't pick a class
document.querySelectorAll('input[name=role]').forEach(r => r.addEventListener('change', () => {
  $('classBox').style.visibility = role() === 'teacher' ? 'hidden' : 'visible';
}));
const role = () => document.querySelector('input[name=role]:checked').value;

document.querySelectorAll('.pwToggle').forEach(b => b.addEventListener('click', () => {
  const i = $(b.dataset.for); i.type = i.type === 'password' ? 'text' : 'password';
}));

$('regForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const err = $('err'); showError(err, '');
  const name = $('name').value.trim(), email = $('email').value.trim(), pw = $('pw').value;
  if (name.length < 3) { $('name').focus(); return showError(err, t('full_name') + '?'); }
  if (role() === 'student' && !$('cls').value) { $('cls').focus(); return showError(err, t('need_class')); }
  if (!/^\S+@\S+\.\S+$/.test(email)) { $('email').focus(); return showError(err, t('email') + '?'); }
  if (pw.length < 8) { $('pw').focus(); return showError(err, t('pw_short')); }
  if (pw !== $('pw2').value) { $('pw2').focus(); return showError(err, t('pw_mismatch')); }

  const btn = $('regBtn'); btn.disabled = true; btn.textContent = t('registering');
  const { data, error } = await sb.auth.signUp({
    email, password: pw,
    options: { data: {
      full_name: name,
      class_name: role() === 'student' ? $('cls').value : null,
      requested_role: role(),
      phone: $('phone').value.trim() || null
    } }
  });
  btn.disabled = false; btn.textContent = t('reg_btn');

  if (error) {
    const m = (error.message || '').toLowerCase();
    if (m.includes('registered') || m.includes('exists')) return showError(err, t('email_taken'));
    if (m.includes('signups not allowed') || m.includes('disabled')) return showError(err, t('signups_off'));
    if (m.includes('password')) return showError(err, t('pw_short'));
    return showError(err, niceError(error));
  }
  // Supabase returns no identities for an email that already exists (when confirmation is on)
  if (data.user && Array.isArray(data.user.identities) && data.user.identities.length === 0) return showError(err, t('email_taken'));

  if (data.session) return location.replace('dashboard.html');   // logged in straight away → waiting screen
  // Email confirmation is switched on in Supabase: ask them to check their inbox
  $('regForm').outerHTML = `<div class="done-box"><div class="big">${icon('check', 30)}</div>
    <h2 style="font-size:20px">${esc(t('submitted_h'))}</h2><p class="muted">${esc(t('check_email'))}</p></div>`;
});
