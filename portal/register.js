// The school's classes (same names as on kegeyliqm.uz)

const $ = (id) => document.getElementById(id);

$('cls').insertAdjacentHTML('beforeend', CLASSES.map(c => `<option>${c}</option>`).join(''));
prAddGradYears($('cls'));

// Already logged in? Go to the dashboard.
getMe().then(me => { if (me) location.replace('dashboard.html'); });

const role = () => document.querySelector('input[name=role]:checked').value;
// Students pick their name from the class list (sql/56); teachers and "not in the list" type it
const codeBox = prMountCode($('code'), $('codeBad'));
const picker = prNamePicker({ cls: $('cls'), pick: $('namePick'), typedBox: $('nameBox'), typed: $('name'),
  hint: $('pickHint'), isStudent: () => role() === 'student', code: () => $('code').value.trim(), ready: () => codeBox.check() });
// the class name list appears only after a right code (sql/59)
$('code').addEventListener('change', async () => { if (await codeBox.check()) picker.reload(); });
prMountGoogle();
prMountPhone($('phone'));

// Teachers don't pick a class
document.querySelectorAll('input[name=role]').forEach(r => r.addEventListener('change', () => {
  $('classBox').style.visibility = role() === 'teacher' ? 'hidden' : 'visible';
  picker.show();
}));

// show/hide password buttons: auth-tools.js
prMountEmailFix($('email'), $('emailFix'));
prMountMeter($('pw'), $('pwMeter'));

$('regForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const err = $('err'); showError(err, '');
  const email = $('email').value.trim().toLowerCase(), pw = $('pw').value;
  if (!(await codeBox.check())) { $('code').focus(); return showError(err, $('codeBad').textContent); }
  if (role() === 'student' && !$('cls').value) { $('cls').focus(); return showError(err, t('need_class')); }
  const who = picker.pick();
  if (who.missing) { $('namePick').focus(); return showError(err, t('pr_need_name')); }
  const name = who.name;
  if (name.length < 3) { $('name').focus(); return showError(err, t('full_name') + '?'); }
  if (!/^\S+@\S+\.\S+$/.test(email)) { $('email').focus(); return showError(err, t('email') + '?'); }
  $('phone').value = prPhoneFormat($('phone').value);
  if (!prPhoneOk($('phone').value)) { $('phone').focus(); return showError(err, t('pr_phone_bad')); }
  if (pw.length < 8) { $('pw').focus(); return showError(err, t('pw_short')); }
  if (prIsWeak(pw)) { $('pw').focus(); return showError(err, t('pr_weak_pw')); }
  if (pw !== $('pw2').value) { $('pw2').focus(); return showError(err, t('pw_mismatch')); }

  const btn = $('regBtn'); btn.disabled = true; btn.textContent = t('registering');
  const { data, error } = await sb.auth.signUp({
    email, password: pw,
    options: { emailRedirectTo: prUrl('dashboard.html'), data: {
      full_name: name,
      class_name: role() === 'student' ? $('cls').value : null,
      student_id: role() === 'student' ? who.id : null,
      requested_role: role(),
      join_code: $('code').value.trim(),
      phone: $('phone').value.trim() || null
    } }
  });
  btn.disabled = false; btn.textContent = t('reg_btn');

  if (error) {
    const m = (error.message || '').toLowerCase();
    if (m.includes('registered') || m.includes('exists')) return showError(err, t('email_taken'));
    if (m.includes('signups not allowed') || m.includes('disabled')) return showError(err, t('signups_off'));
    if (prErrKind(error) === 'rate') return showError(err, t('pr_too_many'));
    if (prErrKind(error) === 'weak') return showError(err, t('pr_weak_pw'));
    if (m.includes('password')) return showError(err, t('pw_short'));
    return showError(err, niceError(error));
  }
  // Supabase returns no identities for an email that already exists (when confirmation is on)
  if (data.user && Array.isArray(data.user.identities) && data.user.identities.length === 0) return showError(err, t('email_taken'));

  if (data.session) return location.replace('dashboard.html');   // logged in straight away → waiting screen
  // Email confirmation is switched on in Supabase: ask them to check their inbox
  $('regForm').outerHTML = `<div class="done-box"><div class="big">${icon('check', 30)}</div>
    <h2 style="font-size:20px">${esc(t('submitted_h'))}</h2><p class="muted">${esc(t('check_email'))}</p>
    <p class="muted"><b>${esc(email)}</b></p><p class="hint">${esc(t('pr_spam_tip'))}</p>
    <button type="button" class="btn ghost" id="againBtn" data-label="${esc(t('pr_resend'))}"></button></div>`;
  const again = $('againBtn'); prCooldown(again, 60);
  again.addEventListener('click', async () => { await prResendConfirm(email); prCooldown(again, 60); });
});
