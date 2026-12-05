// ?next=/teachers/... sends the user back to the site page they came from (same site only)
function safeNext() {
  const n = new URLSearchParams(location.search).get('next') || '';
  return /^\/(?!\/)[\w\-\/.%#?=&]*$/.test(n) ? n : '';
}

// Send the user to the right page for their role
async function goToHome() {
  const me = await getMe();
  if (!me) return false;
  location.replace(safeNext() || 'dashboard.html');
  return true;
}

// Already logged in? Skip the form.
goToHome();

document.getElementById('pwToggle').addEventListener('click', () => {
  const pw = document.getElementById('password');
  pw.type = pw.type === 'password' ? 'text' : 'password';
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
    showError(err, t('wrong_login'));
    btn.disabled = false;
    btn.textContent = t('login_btn');
    return;
  }
  await goToHome();
});

// Only advertise what is switched on
document.querySelectorAll('.features > span').forEach(el => {
  const k = el.querySelector('[data-i18n]')?.dataset.i18n;
  if ((k === 'hero_b2' && !FEATURES.quizzes) || (k === 'hero_b3' && !FEATURES.applications)) el.hidden = true;
});
