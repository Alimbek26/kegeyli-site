// Two-factor login page (mfa.html, sql/153). Labels mfa-i18n.js (mf_), styles in control.css (mf-).
// Uses Supabase Auth MFA (TOTP): a verified factor → ask for the code (challengeAndVerify); none → enrol: QR code + key, then the first code.
// ?setup=1 (from the control panel's Security tab) with a factor already: enrol a NEW phone; when its first code is right the older ones go.
// ?next=<page>.html… = where to go afterwards (only a plain portal page name is accepted).
// Telegram code (sql/154): an admin who connected Telegram can get the code from the portal bot instead (cp_tg_send → the notify
// function sends it at once → cp_tg_verify). ?tg=1 opens that way first (Security tab "Try the Telegram code").
const $ = (id) => document.getElementById(id);
const P = new URLSearchParams(location.search);
const NEXT = /^[a-z0-9-]+\.html([?#][\w\-=&%.#]*)?$/i.test(P.get('next') || '') ? P.get('next') : 'dashboard.html';
let OLD = [], TG = { linked: false, done: false };   // OLD = verified factors to remove after a new phone is confirmed; TG = cp_tg_state()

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
    try { const r = await sb.rpc('cp_tg_state'); if (!r.error && r.data) TG = r.data; } catch { /* sql/154 not run: phone app only */ }
    if (TG.linked && (P.get('tg') || (!ok.length && !P.get('setup')))) return telegram(ok[0]);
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
  $('mfView').innerHTML = `<div class="mf-ic">${icon('lock', 30)}</div>${codeBox()}${TG.linked ? `<button type="button" class="btn ghost mf-alt" id="mfToTg">${esc(t('mf_or_tg'))}</button>` : ''}`;
  wire(f.id);
  if ($('mfToTg')) $('mfToTg').onclick = () => telegram(f);
}

/* ---------- the code by Telegram (sql/154) ---------- */
// f = a phone-app factor the person also has (offered as the other way), or nothing
function telegram(f) {
  $('mfH').textContent = t('mf_title'); $('mfP').textContent = t('mf_tg_ask');
  $('mfView').innerHTML = `<div class="mf-ic">${icon('send', 30)}</div>
    <button class="btn" type="button" id="mfTgSend" style="width:100%;padding:13px;font-size:16px">${esc(t('mf_tg_btn'))}</button>
    <div class="err" id="mfTgErr" hidden></div>
    <button type="button" class="btn ghost mf-alt" id="mfToApp">${esc(t('mf_or_app'))}</button>`;
  $('mfToApp').onclick = () => f ? verify(f) : enrol();
  $('mfTgSend').onclick = () => tgSend(f);
}
async function tgSend(f) {
  const b = $('mfTgSend'), err = $('mfTgErr') || $('mfErr');
  if (b) b.disabled = true;
  const { error } = await sb.rpc('cp_tg_send');
  if (error) {
    if (b) b.disabled = false;
    showError(err, /wait/.test(error.message) ? t('mf_tg_wait') : t('mf_tg_fail'));
    return;
  }
  // send it now (the timer only runs every 10 minutes and not at night)
  try {
    const { data } = await sb.auth.getSession();
    await fetch(SUPABASE_URL + '/functions/v1/notify', { method: 'POST', headers: { Authorization: 'Bearer ' + (data.session?.access_token || ''), apikey: SUPABASE_KEY, 'Content-Type': 'application/json' }, body: JSON.stringify({ action: 'flush' }) });
  } catch { /* the timer sends it later */ }
  $('mfH').textContent = t('mf_tg_h'); $('mfP').textContent = t('mf_tg_p');
  $('mfView').innerHTML = `<div class="mf-ic">${icon('send', 30)}</div>${codeBox()}
    <button type="button" class="btn ghost mf-alt" id="mfTgAgain">${esc(t('mf_tg_again'))}</button>
    <button type="button" class="btn ghost mf-alt" id="mfToApp">${esc(t('mf_or_app'))}</button>`;
  $('mfTgAgain').onclick = () => tgSend(f);
  $('mfToApp').onclick = () => f ? verify(f) : enrol();
  wireTg();
}
function wireTg() {
  const box = $('mfCode'), go = $('mfGo'), err = $('mfErr');
  box.oninput = () => { box.value = box.value.replace(/\D/g, '').slice(0, 6); err.hidden = true; if (box.value.length === 6) $('mfForm').requestSubmit(); };
  $('mfForm').onsubmit = async (e) => {
    e.preventDefault();
    if (box.value.length !== 6) { box.focus(); return; }
    go.disabled = true; go.textContent = t('mf_wait');
    const { data, error } = await sb.rpc('cp_tg_verify', { p_code: box.value });
    if (error || data !== true) { showError(err, t('mf_bad')); box.value = ''; box.focus(); go.disabled = false; go.textContent = t('mf_go'); return; }
    try { sessionStorage.removeItem('kq-mfa-n'); } catch { /* private mode */ }
    location.replace(NEXT);
  };
  box.focus();
}

async function enrol() {
  $('mfH').textContent = OLD.length ? t('mf_new_phone') : t('mf_setup_h');
  $('mfP').textContent = OLD.length ? t('mf_have') : t('mf_setup_p');
  const { data, error } = await sb.auth.mfa.enroll({ factorType: 'totp', friendlyName: 'Kegeyli portal ' + new Date().toISOString().slice(0, 16) });
  if (error) return fail(niceError(error));
  const qr = String(data.totp?.qr_code || ''), key = String(data.totp?.secret || '');
  $('mfView').innerHTML = `${TG.linked ? '' : `<p class="muted small mf-hint">${esc(t('mf_no_tg'))} <a href="profile.html#notify">profile.html</a></p>`}<ol class="mf-steps">
      <li>${esc(t('mf_s1'))}</li>
      <li>${esc(t('mf_s2'))}<div class="mf-qr">${/^data:image\/svg\+xml/.test(qr) ? `<img src="${esc(qr)}" alt="QR" width="200" height="200">` : ''}</div>
        <small class="muted">${esc(t('mf_s2b'))}</small><div class="mf-key"><code id="mfKey">${esc(key.replace(/(.{4})/g, '$1 ').trim())}</code>
        <button type="button" class="btn ghost cpn-sm" id="mfCopy">${esc(t('mf_copy'))}</button></div></li>
      <li>${esc(t('mf_s3'))}${codeBox()}</li></ol>${TG.linked && !OLD.length ? `<button type="button" class="btn ghost mf-alt" id="mfToTg">${esc(t('mf_or_tg'))}</button>` : ''}`;
  if ($('mfToTg')) $('mfToTg').onclick = () => { sb.auth.mfa.unenroll({ factorId: data.id }).catch(() => {}); telegram(null); };
  $('mfCopy').onclick = async () => { try { await navigator.clipboard.writeText(key); toast(t('mf_copied')); } catch { /* select by hand */ } };
  wire(data.id, async () => {
    for (const f of OLD) { try { await sb.auth.mfa.unenroll({ factorId: f.id }); } catch { /* the new phone works anyway */ } }
    toast(t('mf_done'));
  });
}
