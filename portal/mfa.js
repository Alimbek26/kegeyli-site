// Two-factor login page (mfa.html, sql/153). Labels mfa-i18n.js (mf_), styles in control.css (mf-).
// Uses Supabase Auth MFA (TOTP): a verified factor → ask for the code (challengeAndVerify); none → enrol: QR code + key, then the first code.
// ?setup=1 (from the control panel's Security tab) with a factor already: enrol a NEW phone; when its first code is right the older ones go.
// ?next=<page>.html… = where to go afterwards (only a plain portal page name is accepted).
const $ = (id) => document.getElementById(id);
const P = new URLSearchParams(location.search);
const NEXT = /^[a-z0-9-]+\.html([?#][\w\-=&%.#]*)?$/i.test(P.get('next') || '') ? P.get('next') : 'dashboard.html';
let OLD = [];   // verified factors to remove after a new phone is confirmed

(async () => {
  applyI18n();   // i18n.js filled the page before mfa-i18n.js was read
  $('mfLost').textContent = t('mf_lost');
  $('mfOut').onclick = logout;
  const { data: { session } } = await sb.auth.getSession();
  if (!session) return location.replace('index.html');
  if (!sb.auth.mfa) return fail(t('mf_e_lib'));
  try {
    const { data, error } = await sb.auth.mfa.listFactors();
    if (error) throw error;
    const all = data?.all || data?.totp || [], ok = all.filter(f => f.factor_type === 'totp' && f.status === 'verified');
    const lvl = (await sb.auth.mfa.getAuthenticatorAssuranceLevel()).data?.currentLevel;
    if (ok.length && !(P.get('setup') && lvl === 'aal2')) return verify(ok[0]);
    if (ok.length && lvl === 'aal2' && P.get('setup')) OLD = ok;
    // a set-up that was never finished leaves an unverified factor behind: clear it first
    for (const f of all.filter(f => f.status !== 'verified')) { try { await sb.auth.mfa.unenroll({ factorId: f.id }); } catch { /* not ours to keep */ } }
    return enrol();
  } catch (e) { fail(niceError(e)); }
})();

function fail(msg) { $('mfView').innerHTML = `<div class="err">${esc(msg)}</div>`; }
function codeBox() {
  return `<form class="mf-form" id="mfForm" novalidate><label for="mfCode" class="cpn-sr">${esc(t('mf_code'))}</label>
    <input id="mfCode" class="mf-code" inputmode="numeric" autocomplete="one-time-code" pattern="[0-9]{6}" maxlength="6" placeholder="••••••" aria-label="${esc(t('mf_code'))}" required>
    <div class="err" id="mfErr" hidden></div>
    <button class="btn" type="submit" id="mfGo" style="padding:13px;font-size:16px">${esc(t('mf_go'))}</button></form>`;
}
function wire(factorId, after) {
  const box = $('mfCode'), go = $('mfGo'), err = $('mfErr');
  box.oninput = () => { box.value = box.value.replace(/\D/g, '').slice(0, 6); err.hidden = true; if (box.value.length === 6) $('mfForm').requestSubmit(); };
  $('mfForm').onsubmit = async (e) => {
    e.preventDefault();
    if (box.value.length !== 6) { box.focus(); return; }
    go.disabled = true; go.textContent = t('mf_wait');
    const { error } = await sb.auth.mfa.challengeAndVerify({ factorId, code: box.value });
    if (error) { showError(err, t('mf_bad')); box.value = ''; box.focus(); go.disabled = false; go.textContent = t('mf_go'); return; }
    try { sessionStorage.removeItem('kq-mfa-n'); } catch { /* private mode */ }
    if (after) await after();
    location.replace(NEXT);
  };
  box.focus();
}

function verify(f) {
  $('mfH').textContent = t('mf_verify_h'); $('mfP').textContent = t('mf_verify_p');
  $('mfView').innerHTML = `<div class="mf-ic">${icon('lock', 30)}</div>${codeBox()}`;
  wire(f.id);
}

async function enrol() {
  $('mfH').textContent = OLD.length ? t('mf_new_phone') : t('mf_setup_h');
  $('mfP').textContent = OLD.length ? t('mf_have') : t('mf_setup_p');
  const { data, error } = await sb.auth.mfa.enroll({ factorType: 'totp', friendlyName: 'Kegeyli portal ' + new Date().toISOString().slice(0, 16) });
  if (error) return fail(niceError(error));
  const qr = String(data.totp?.qr_code || ''), key = String(data.totp?.secret || '');
  $('mfView').innerHTML = `<ol class="mf-steps">
      <li>${esc(t('mf_s1'))}</li>
      <li>${esc(t('mf_s2'))}<div class="mf-qr">${/^data:image\/svg\+xml/.test(qr) ? `<img src="${esc(qr)}" alt="QR" width="200" height="200">` : ''}</div>
        <small class="muted">${esc(t('mf_s2b'))}</small><div class="mf-key"><code id="mfKey">${esc(key.replace(/(.{4})/g, '$1 ').trim())}</code>
        <button type="button" class="btn ghost cpn-sm" id="mfCopy">${esc(t('mf_copy'))}</button></div></li>
      <li>${esc(t('mf_s3'))}${codeBox()}</li></ol>`;
  $('mfCopy').onclick = async () => { try { await navigator.clipboard.writeText(key); toast(t('mf_copied')); } catch { /* select by hand */ } };
  wire(data.id, async () => {
    for (const f of OLD) { try { await sb.auth.mfa.unenroll({ factorId: f.id }); } catch { /* the new phone works anyway */ } }
    toast(t('mf_done'));
  });
}
