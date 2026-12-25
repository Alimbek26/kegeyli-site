// Shelf check for the magazine (library.html#jildirim, sql/185): scan the QR stickers one after another (or tick by hand), then see what is
// missing. Loaded AFTER library-mag.js (uses LMG.kit) and BEFORE library.js. Labels lm_c_* (library-mag-i18n.js), styles lmc- (library-mag.css).
// A check that was not finished stays on this device (localStorage lm-check, copy ids only) and can be continued on the same day.
const LMK = (() => {
  const K = 'lm-check', SEE = ['shelf', 'archive'];
  let LIST = null;   // saved checks; null = sql/185 not run → no button
  const kit = () => LMG.kit;
  async function load() { const { data, error } = await sb.rpc('lib_mag_checks'); LIST = error ? null : data || []; }
  const draft = () => { try { const x = JSON.parse(localStorage.getItem(K) || 'null'); return x && x.day === localDay() && x.me === ME.user.id && x.seen.length ? x : null; } catch { return null; } };
  const keep = (S) => { try { S ? localStorage.setItem(K, JSON.stringify({ day: localDay(), me: ME.user.id, issues: S.issues, seen: [...S.seen] })) : localStorage.removeItem(K); } catch { /* private window */ } };
  const parse = (txt) => { const m = /#j(\d{1,3})-(\d{1,4})$/.exec(String(txt || '').trim()); return m ? [+m[1], +m[2]] : null; };

  /* ---------- card on the shelf page ---------- */
  function card() {
    if (!LIST) return '';
    const D = kit().D, have = D.copies.some(c => SEE.includes(c.st)), last = LIST[0], d = draft();
    if (!have && !last) return '';
    const age = last ? daysBetween(last.at.slice(0, 10), localDay()) : null, due = have && (age === null || age >= 30);
    const row = (c) => { const miss = c.missing.length, codes = (a) => a.map(x => `<span class="lm-tag lm-${x.lost ? 'lost' : 'loan'}">${kit().code(x.no, x.copy)}</span>${x.who ? ` <small class="muted">${esc(nameCase(x.who))}</small>` : ''}`).join(' ');
      return `<details class="lmc-row"><summary><span class="lmc-dot ${miss ? 'bad' : 'ok'}">${icon(miss ? 'alert' : 'check', 14)}</span><b>${esc(fmtDate(c.at))}</b><span>${esc(t('lm_c_of', { a: c.found, b: c.expected }))}</span><span class="${miss ? 'lb-red' : 'muted'}">${esc(miss ? t('lm_c_miss_n', { n: miss }) : t('lm_c_all'))}</span></summary>
        <div>${miss ? `<p>${codes(c.missing)}</p>` : ''}${c.back.length ? `<p>${esc(t('lm_c_back_l'))}: ${c.back.map(x => kit().code(x.no, x.copy)).join(', ')}</p>` : ''}${c.note ? `<p>${esc(c.note)}</p>` : ''}<p class="muted small">${c.issues.map(n => '№' + n).join(', ')}${c.by ? ' · ' + esc(c.by) : ''}</p></div></details>`; };
    return `<div class="card lb-card lm-gap"><div class="card-h"><h2>${icon('check', 18)} ${esc(t('lm_c_title'))}</h2>${have ? `<button type="button" class="btn sm${due || d ? '' : ' ghost'}" id="mCheck">${icon('camera', 15)} ${esc(t(d ? 'lm_c_go_on' : 'lm_c_start'))}</button>` : ''}</div>
      <p class="muted small">${esc(d ? t('lm_c_draft', { n: d.seen.length }) : !last ? t('lm_c_first') : due ? t('lm_c_due', { n: age }) : t('lm_c_ok', { d: fmtDate(last.at) }))}</p>
      ${LIST.slice(0, 6).map(row).join('')}</div>`;
  }
  function wire() { if ($('mCheck')) $('mCheck').onclick = () => open(); }

  /* ---------- the check itself ---------- */
  function open() {
    const D = kit().D, old = draft();
    const S = { issues: old ? old.issues : D.issues.filter(i => kit().of(i.no).some(c => SEE.includes(c.st))).map(i => i.no), seen: new Set(old ? old.seen.filter(id => D.copies.some(c => c.id === id)) : []) };
    let stream = null, alive = true, lastTxt = '', lastAt = 0, audio = null;
    const d = dlg('<div class="lmc" id="lmc"></div>', 'lmc-dlg');
    const box = d.querySelector('#lmc');
    const stop = () => { stream?.getTracks().forEach(x => x.stop()); stream = null; };
    d.addEventListener('close', () => { alive = false; stop(); route(); });
    d.addEventListener('cancel', () => keep(S.seen.size ? S : null));
    const inPlan = (c) => S.issues.includes(c.no);
    const plan = () => D.copies.filter(c => inPlan(c) && SEE.includes(c.st));
    const seen = () => plan().filter(c => S.seen.has(c.id));
    const odd = () => D.copies.filter(c => inPlan(c) && S.seen.has(c.id) && !SEE.includes(c.st));
    const head = (h) => `<header class="lmc-h"><h2>${esc(h)}</h2><button type="button" class="iconbtn" id="cX" aria-label="${esc(t('lb_close'))}">${icon('x', 18)}</button></header>`;
    const wireX = () => { $('cX').onclick = () => { keep(S.seen.size ? S : null); d.close(); }; };

    /* step 1: which issues */
    function stepPick() {
      const can = D.issues.filter(i => kit().of(i.no).some(c => SEE.includes(c.st)));
      box.innerHTML = `${head(t('lm_c_title'))}<div class="lmc-b"><p>${esc(t('lm_c_how'))}</p><label>${esc(t('lm_c_which'))}</label>
        <div class="lmc-iss">${can.map(i => `<label><input type="checkbox" value="${i.no}"${S.issues.includes(i.no) ? ' checked' : ''}><span><b>№${i.no}</b><small>${esc(t('lm_copies_n', { n: kit().of(i.no).filter(c => SEE.includes(c.st)).length }))}</small></span></label>`).join('')}</div>
        <p class="ask-err" id="cErr" hidden></p></div><footer class="lmc-f"><button type="button" class="btn" id="cGo">${icon('camera', 16)} ${esc(t('lm_c_start'))}</button></footer>`;
      wireX();
      $('cGo').onclick = () => { S.issues = [...box.querySelectorAll('.lmc-iss input:checked')].map(x => +x.value);
        if (!S.issues.length) { $('cErr').textContent = t('lm_c_e_issue'); $('cErr').hidden = false; return; }
        try { audio = new (window.AudioContext || window.webkitAudioContext)(); } catch { /* no sound */ }
        stepScan(); };
    }

    /* step 2: scan or tick */
    function stepScan() {
      box.innerHTML = `${head(t('lm_c_title'))}<div class="lmc-b lmc-scan"><div class="lmc-cam" id="cCam"><video id="cV" playsinline muted></video><i></i><p id="cMsg" role="status">${esc(t('lm_c_cam_wait'))}</p></div>
        <div class="lmc-prog"><b id="cN"></b><span class="lmc-bar"><i id="cBar"></i></span></div><p class="muted small">${esc(t('lm_c_tap'))}</p><div id="cOdd"></div><div id="cList"></div></div>
        <footer class="lmc-f"><button type="button" class="btn" id="cEnd">${esc(t('lm_c_finish'))}</button></footer>`;
      wireX();
      $('cEnd').onclick = async () => { const left = plan().length - seen().length;
        if (!S.seen.size && !(await ask(t('lm_c_none_q'), { danger: false }))) return; stop(); stepEnd(left); };
      draw(); camera();
    }
    function draw() {
      if (!$('cList')) return;
      const p = plan(), n = seen().length;
      $('cN').textContent = t('lm_c_of', { a: n, b: p.length }); $('cBar').style.width = (p.length ? n / p.length * 100 : 0) + '%';
      $('cOdd').innerHTML = odd().length ? `<p class="lmc-odd">${icon('alert', 15)} <span>${esc(t('lm_c_odd'))}: ${odd().map(c => `<b>${kit().cc(c)}</b> (${esc(t('lm_s_' + c.st))}${c.who ? ', ' + esc(nameCase(c.who)) : ''})`).join(', ')}</span></p>` : '';
      $('cList').innerHTML = S.issues.slice().sort((a, b) => b - a).map(no => { const l = p.filter(c => c.no === no); return l.length ? `<h3>№${no}</h3><div class="lmc-tiles">${l.map(c => `<button type="button" data-id="${c.id}" aria-pressed="${S.seen.has(c.id)}" aria-label="${kit().cc(c)}">${String(c.copy).padStart(2, '0')}${icon(S.seen.has(c.id) ? 'check' : c.st === 'archive' ? 'lock' : 'book', 13)}</button>`).join('')}</div>` : ''; }).join('');
      $('cList').querySelectorAll('[data-id]').forEach(b => { b.onclick = () => { const id = +b.dataset.id; if (S.seen.has(id)) S.seen.delete(id); else S.seen.add(id); keep(S); draw(); $('cList').querySelector(`[data-id="${id}"]`)?.focus(); }; });
      $('cEnd').textContent = t(p.length && n === p.length ? 'lm_c_finish_all' : 'lm_c_finish');
    }
    function say(txt, cls) { const m = $('cMsg'); if (!m) return; m.textContent = txt; $('cCam').className = 'lmc-cam ' + cls; }
    function beep(ok) {
      try { navigator.vibrate?.(ok ? 60 : [60, 60, 60]); } catch { /* not on this device */ }
      if (!audio) return;
      try { const o = audio.createOscillator(), g = audio.createGain(); o.frequency.value = ok ? 880 : 300; g.gain.setValueAtTime(.12, audio.currentTime); g.gain.exponentialRampToValueAtTime(.001, audio.currentTime + .16); o.connect(g).connect(audio.destination); o.start(); o.stop(audio.currentTime + .17); } catch { /* no sound */ }
    }
    function hit(txt) {
      const now = Date.now();
      if (txt === lastTxt && now - lastAt < 2500) { lastAt = now; return; }   // the same sticker is still in front of the camera
      lastTxt = txt; lastAt = now;
      const x = parse(txt);
      if (!x) { say(t('lm_c_not_ours'), 'bad'); return beep(false); }
      const code = kit().code(...x), c = D.copies.find(v => v.no === x[0] && v.copy === x[1]);
      if (!c) { say(t('lm_e_nocopy', { x: code }), 'bad'); return beep(false); }
      if (!inPlan(c)) { say(t('lm_c_other', { x: code }), 'warn'); return beep(false); }
      if (S.seen.has(c.id)) { say(t('lm_c_again', { x: code }), 'ok'); return; }
      S.seen.add(c.id); keep(S);
      const fine = SEE.includes(c.st);
      say(fine ? t('lm_c_got', { x: code }) : t('lm_c_was_out', { x: code, s: t('lm_s_' + c.st) }), fine ? 'ok' : 'warn'); beep(fine); draw();
    }
    const script = () => new Promise((ok, no) => { if (window.jsQR) return ok(); const s = document.createElement('script'); s.src = 'https://cdn.jsdelivr.net/npm/jsqr@1.4.0/dist/jsQR.js'; s.onload = ok; s.onerror = no; document.head.appendChild(s); });
    async function reader() {   // Android Chrome reads QR codes itself; iPhones and computers use jsQR
      if ('BarcodeDetector' in window) { try { if ((await BarcodeDetector.getSupportedFormats()).includes('qr_code')) { const b = new BarcodeDetector({ formats: ['qr_code'] }); return async (v) => (await b.detect(v))[0]?.rawValue; } } catch { /* fall through */ } }
      await script();
      const cv = document.createElement('canvas'), g = cv.getContext('2d', { willReadFrequently: true });
      return async (v) => { const k = Math.min(1, 720 / Math.max(v.videoWidth, v.videoHeight)); cv.width = Math.round(v.videoWidth * k); cv.height = Math.round(v.videoHeight * k);
        g.drawImage(v, 0, 0, cv.width, cv.height); const m = g.getImageData(0, 0, cv.width, cv.height); return jsQR(m.data, m.width, m.height, { inversionAttempts: 'dontInvert' })?.data; };
    }
    async function camera() {
      const v = $('cV');
      try {
        const got = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment', width: { ideal: 1280 } } });
        if (!alive || !v.isConnected) return got.getTracks().forEach(x => x.stop());
        stream = got; v.srcObject = got; await v.play();
        const read = await reader(); if (!v.isConnected) return;
        say(t('lm_c_aim'), '');
        while (alive && v.isConnected && stream) { if (v.videoWidth) { const r = await read(v).catch(() => null); if (r && v.isConnected) hit(r); } await new Promise(r => setTimeout(r, 130)); }
      } catch { if (alive && $('cCam')) { stop(); $('cCam').className = 'lmc-cam off'; $('cMsg').textContent = t('lm_c_no_cam'); } }
    }

    /* step 3: what is missing */
    async function stepEnd() {
      const miss = plan().filter(c => !S.seen.has(c.id)), back = odd(), n = seen().length, p = plan().length;
      box.innerHTML = `${head(t('lm_c_res'))}<div class="lmc-b">${skel(4)}</div>`; wireX();
      let last = {};
      if (miss.length) { const r = await sb.rpc('lib_mag_last', { p_ids: miss.map(c => c.id) }); last = r.data || {}; }
      if (!box.isConnected) return;
      box.innerHTML = `${head(t('lm_c_res'))}<div class="lmc-b"><div class="lmc-sum ${miss.length ? 'bad' : 'ok'}">${icon(miss.length ? 'alert' : 'check', 26)}<div><b>${esc(t('lm_c_of', { a: n, b: p }))}</b><span>${esc(miss.length ? t('lm_c_miss_n', { n: miss.length }) : t('lm_c_all'))}</span></div></div>
        ${miss.length ? `<h3>${esc(t('lm_c_miss_t'))}</h3><p class="muted small">${esc(t('lm_c_miss_p'))}</p>${miss.map(c => { const l = last[c.id]; return `<label class="lmc-line"><span class="lm-tag lm-${c.st}">${kit().cc(c)}</span><span>${l ? `${esc(nameCase(l.who))}${l.cls && l.cls !== l.who ? ` · ${esc(l.cls)}` : ''}<small>${esc(t('lm_c_last', { d: fmtDate(l.on) }))}</small>` : `<small>${esc(t('lm_c_nolast'))}</small>`}</span><span class="lmc-ck"><input type="checkbox" data-lost="${c.id}"> ${esc(t('lm_s_lost'))}</span></label>`; }).join('')}` : ''}
        ${back.length ? `<h3>${esc(t('lm_c_back_t'))}</h3><p class="muted small">${esc(t('lm_c_back_p'))}</p>${back.map(c => `<label class="lmc-line"><span class="lm-tag lm-${c.st}">${kit().cc(c)}</span><span>${esc(t('lm_s_' + c.st))}${c.who ? `<small>${esc(nameCase(c.who))}</small>` : ''}</span><span class="lmc-ck"><input type="checkbox" data-back="${c.id}"${c.st === 'gift' ? '' : ' checked'}> ${esc(t('lm_c_toshelf'))}</span></label>`).join('')}` : ''}
        <label>${esc(t('lb_f_note'))}</label><input id="cNote" maxlength="300"></div>
        <footer class="lmc-f"><button type="button" class="btn ghost" id="cBack">${icon('arrowLeft', 15)} ${esc(t('lm_c_more'))}</button><button type="button" class="btn" id="cSave">${esc(t('lm_c_save'))}</button></footer>`;
      wireX();
      $('cBack').onclick = () => stepScan();
      $('cSave').onclick = async (e) => {
        const ids = (k) => [...box.querySelectorAll(`[data-${k}]:checked`)].map(x => +x.dataset[k]);
        if (ids('lost').length && !(await ask(t('lm_lost_q', { x: ids('lost').map(id => kit().cc(D.copies.find(c => c.id === id))).join(', ') }), { danger: true }))) return;
        const b = $('cSave'); b.disabled = true;
        try {
          await rpc('lib_mag_check_save', { p_issues: S.issues, p_found: [...S.seen], p_lost: ids('lost'), p_back: ids('back'), p_note: $('cNote').value.trim() || null });
          keep(null); S.seen.clear(); toast(t('lm_c_saved')); await LMG.load(); d.close();
        } catch (x) {
          b.disabled = false;
          if (/changed during/.test(x?.message || '')) { toast(t('lm_c_e_changed'), 'err'); await LMG.load(); d.close(); d.remove(); open(); } else toast(kit().err(x), 'err');
        }
      };
    }
    if (old) { try { audio = new (window.AudioContext || window.webkitAudioContext)(); } catch { /* no sound */ } stepScan(); } else stepPick();
  }
  return { load, card, wire, parse };
})();
