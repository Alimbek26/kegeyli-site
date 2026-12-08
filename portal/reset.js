// ===== Reset password: the page the email link opens (labels pr_* in i18n.js, helpers in auth-tools.js) =====
// supabase-js reads the token from the link by itself and fires PASSWORD_RECOVERY.
const $ = (id) => document.getElementById(id);
const box = $('prBox');

// Error in the link (expired / already used): #error=access_denied&error_code=otp_expired
const params = new URLSearchParams(location.hash.slice(1) + '&' + location.search.slice(1));
const linkError = params.get('error_code') || params.get('error');
const fromLink = params.get('type') === 'recovery' || params.has('code') || params.has('access_token');

let shown = false;
function badLink() {
  if (shown) return; shown = true;
  box.innerHTML = `<div class="done-box"><div class="big pr-bad">${icon('alert', 28)}</div>
    <h2 style="font-size:20px">${esc(t('pr_link_bad_h'))}</h2><p class="muted">${esc(t('pr_link_bad_p'))}</p>
    <a class="btn" href="forgot.html">${esc(t('pr_new_link'))}</a></div>`;
}
function showForm() {
  if (shown) return; shown = true;
  // the token must not stay in the address bar (screenshots, history)
  if (location.hash || location.search) history.replaceState(null, '', location.pathname);
  box.innerHTML = ''; box.append($('resetForm').content.cloneNode(true));
  applyI18n(box); hydrateIcons(box);
  prMountMeter($('pw'), $('pwMeter'));
  $('pw').focus();
  $('newPwForm').addEventListener('submit', save);
}

async function save(e) {
  e.preventDefault();
  const err = $('err'); showError(err, '');
  const a = $('pw').value, b = $('pw2').value;
  if (a.length < 8) { $('pw').focus(); return showError(err, t('pw_short')); }
  if (prIsWeak(a)) { $('pw').focus(); return showError(err, t('pr_weak_pw')); }
  if (a !== b) { $('pw2').focus(); return showError(err, t('pw_mismatch')); }
  const btn = $('saveBtn'); btn.disabled = true; btn.textContent = t('pr_saving');
  const { error } = await sb.auth.updateUser({ password: a, data: { pw_temp: null } });
  btn.disabled = false; btn.textContent = t('pr_save_btn');
  if (error) {
    const k = prErrKind(error);
    if (k === 'same') return showError(err, t('pr_same_pw'));
    if (k === 'weak') return showError(err, t('pr_weak_pw'));
    if (error.status === 401 || error.status === 403 || /session/i.test(error.message || '')) { shown = false; return badLink(); }
    return showError(err, niceError(error));
  }
  // whoever knew the old password is logged out everywhere else
  await sb.auth.signOut({ scope: 'others' }).catch(() => {});
  box.innerHTML = `<div class="done-box"><div class="big">${icon('check', 30)}</div>
    <h2 style="font-size:20px">${esc(t('pr_done_h'))}</h2><p class="muted">${esc(t('pr_done_p'))}</p>
    <a class="btn" href="dashboard.html">${esc(t('pr_go_portal'))}</a></div>`;
}

if (linkError) badLink();
else {
  sb.auth.onAuthStateChange((event, session) => {
    if (event === 'PASSWORD_RECOVERY' || (session && event === 'SIGNED_IN' && fromLink)) showForm();
  });
  sb.auth.getSession().then(({ data }) => {
    if (data.session?.user?.user_metadata?.pw_temp) {          // logged in with the admin's temporary password
      document.querySelector('.crest h1').textContent = t('pr_temp_h');
      document.querySelector('.crest p').textContent = t('pr_temp_sub');
    }
    if (data.session) return showForm();               // logged in already (link worked, or the user came here on purpose)
    if (!fromLink) return badLink();                    // opened without a link
    setTimeout(() => { if (!shown) badLink(); }, 1500); // link token could not be used
  });
}
