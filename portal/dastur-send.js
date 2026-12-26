// The programme student sends a certificate or diploma to the counsellor (sql/201). Loaded BEFORE dastur.js, uses its helpers and SENT (own lines, newest first; null = sql/201 not run: nothing is shown).
// How to make a clear PDF or photo is written above the file button; the page also looks at a photo and warns when it is small, dark or blurry. It only warns: the counsellor decides.
const DKS = (() => {
  const KINDS = ['exam', 'award', 'transcript', 'other'], ST = { waiting: 'late', ok: 'came', no: 'absent' }, MAX = 20 * 1048576;
  const MIME = { pdf: 'application/pdf', jpg: 'image/jpeg', jpeg: 'image/jpeg', png: 'image/png', webp: 'image/webp', heic: 'image/heic', heif: 'image/heic' }, M = {};
  const extOf = (f) => f.name.split('.').pop().toLowerCase();
  // photo → what is wrong with it: small | dark | blur (plain numbers from a 700 px grey copy)
  M.judge = (g, w, h, W, H) => {
    const out = []; if (Math.min(W, H) < 900) out.push('small');
    let sum = 0; for (const v of g) sum += v; if (sum / g.length < 70) out.push('dark');
    let a = 0, b = 0, n = 0; for (let y = 1; y < h - 1; y++) for (let x = 1; x < w - 1; x++) { const i = y * w + x, l = 4 * g[i] - g[i - 1] - g[i + 1] - g[i - w] - g[i + w]; a += l; b += l * l; n++; }
    if (b / n - (a / n) ** 2 < 45) out.push('blur'); return out;
  };
  async function look(url) {
    const img = new Image(); img.src = url; await img.decode(); const W = img.naturalWidth, H = img.naturalHeight, k = Math.min(1, 700 / Math.max(W, H)), w = Math.round(W * k), h = Math.round(H * k), c = document.createElement('canvas'); c.width = w; c.height = h;
    const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, w, h); x.drawImage(img, 0, 0, w, h); const d = x.getImageData(0, 0, w, h).data, g = new Float32Array(w * h); for (let i = 0; i < g.length; i++) g[i] = .3 * d[i * 4] + .59 * d[i * 4 + 1] + .11 * d[i * 4 + 2];
    return M.judge(g, w, h, W, H);
  }
  const row = (x) => `<li><div><b>${esc(x.title)}</b><small>${[t('dk_sd_k_' + x.kind), x.on_date ? fmtDate(x.on_date) : ''].filter(Boolean).map(esc).join(' · ')}</small>${x.state === 'no' && x.reply ? `<p class="dk-sd-no">${esc(x.reply)}</p>` : ''}</div><em class="${ST[x.state]}">${esc(t('dk_sd_s_' + x.state))}</em>${x.file_id ? `<button type="button" class="iconbtn sm" data-sdo="${x.id}" title="${esc(t('dk_sd_open'))}" aria-label="${esc(t('dk_sd_open'))}: ${esc(x.title)}">${icon('eye', 16)}</button>` : ''}${x.state !== 'ok' && !AS ? `<button type="button" class="iconbtn sm" data-sdx="${x.id}" title="${esc(t('dk_sd_back'))}" aria-label="${esc(t('dk_sd_back'))}: ${esc(x.title)}">${icon('trash', 16)}</button>` : ''}</li>`;
  M.card = () => (SENT === null ? '' : `<section class="card dk-sd"><div class="dk-h"><h2>${icon('upload', 19)} ${esc(t('dk_sd_t'))}</h2><button type="button" class="btn sm" id="sdNew"${AS ? ' disabled' : ''}>${icon('plus', 15)} ${esc(t('dk_sd_b'))}</button></div>${SENT.length ? `<ul class="dk-sd-l">${SENT.slice(0, 40).map(row).join('')}</ul>` : `<p class="muted">${esc(t('dk_sd_p'))}</p>`}</section>`);
  M.wire = () => {
    if ($('sdNew')) $('sdNew').onclick = open; const one = (b, k) => SENT.find(x => x.id === +b.dataset[k]);
    document.querySelectorAll('[data-sdo]').forEach(b => { b.onclick = async () => { const w = window.open('', '_blank'); try { const j = await filesApi({ action: 'sign-download', id: one(b, 'sdo').file_id }); if (w) w.location.href = j.url; else location.href = j.url; } catch (e) { w?.close(); toast(errText(e), 'err'); } }; });
    document.querySelectorAll('[data-sdx]').forEach(b => { b.onclick = async () => { const x = one(b, 'sdx'); if (x.state === 'waiting' && !confirm(t('dk_sd_backq', { n: x.title }))) return; b.disabled = true; try { const f = await rpc('md_sent_drop', { p_id: x.id }); if (f) filesApi({ action: 'delete', id: f }).catch(() => {}); SENT = SENT.filter(y => y !== x); draw(); } catch (e) { toast(errText(e), 'err'); b.disabled = false; } }; });
  };
  function open() {
    const d = document.createElement('dialog'); d.className = 'dk-dlg'; let file = null, url = null, busy = false;
    d.innerHTML = `<form novalidate><div class="dk-h"><h2>${icon('upload', 19)} ${esc(t('dk_sd_b'))}</h2><button type="button" class="iconbtn" data-x aria-label="${esc(t('cancel'))}">${icon('x', 18)}</button></div>
      <fieldset class="dk-sd-k"><legend>${esc(t('dk_sd_kind'))}</legend>${KINDS.map((k, i) => `<label><input type="radio" name="kind" value="${k}"${i ? '' : ' checked'}><span>${esc(t('dk_sd_k_' + k))}</span></label>`).join('')}</fieldset>
      <label class="dk-f">${esc(t('dk_sd_name'))}<input name="title" maxlength="120" autocomplete="off" placeholder="${esc(t('dk_sd_ex_exam'))}"></label><label class="dk-f">${esc(t('dk_sd_date'))}<input name="date" type="date" min="2010-01-01" max="${today()}"></label>
      <section class="dk-sd-how"><h3>${esc(t('dk_sd_how'))}</h3><ol>${[1, 2, 3, 4].map(i => `<li>${esc(t('dk_sd_h' + i))}</li>`).join('')}</ol><details><summary>${esc(t('dk_sd_scan'))}</summary><p><b>iPhone:</b> ${esc(t('dk_sd_ios'))}</p><p><b>Android:</b> ${esc(t('dk_sd_and'))}</p></details></section>
      <label class="btn ghost dk-sd-f">${icon('file', 16)} <span data-fn>${esc(t('dk_sd_pick'))}</span><input type="file" accept="application/pdf,image/*" data-f></label><div data-pv></div><p class="dk-err" role="alert" hidden></p><button class="btn" data-go>${icon('send', 16)} <span>${esc(t('dk_sd_go'))}</span></button></form>`;
    document.body.appendChild(d); d.showModal(); const q = (s) => d.querySelector(s), F = q('form').elements, err = (m) => { q('.dk-err').textContent = m || ''; q('.dk-err').hidden = !m; if (m) q('.dk-err').scrollIntoView({ block: 'nearest' }); };
    const close = () => { if (busy) return; if (url) URL.revokeObjectURL(url); d.close(); d.remove(); }; q('[data-x]').onclick = close; d.addEventListener('cancel', (e) => { e.preventDefault(); close(); });
    d.querySelectorAll('[name=kind]').forEach(r => { r.onchange = () => { F.title.placeholder = t('dk_sd_ex_' + r.value); }; });
    q('[data-f]').onchange = async (e) => {
      const f = e.target.files[0]; e.target.value = ''; if (!f) return; err(); const x = extOf(f); file = null; if (url) { URL.revokeObjectURL(url); url = null; } q('[data-pv]').innerHTML = ''; q('[data-fn]').textContent = t('dk_sd_pick');
      if (!MIME[x]) return err(t('dk_sd_e_type')); if (!f.size || f.size > MAX) return err(t('dk_sd_e_big'));
      file = f; q('[data-fn]').textContent = f.name; if (x === 'pdf') { q('[data-pv]').innerHTML = `<p class="dk-good">${icon('check', 16)} PDF · ${(f.size / 1048576).toFixed(1)} MB</p>`; return; }
      url = URL.createObjectURL(f); const mine = url;
      try { const w = await look(mine); if (mine !== url) return; q('[data-pv]').innerHTML = `<img class="dk-sd-pv" src="${mine}" alt="">${w.length ? `<div class="dk-sd-w"><b>${esc(t('dk_sd_w'))}</b><ul>${w.map(k => `<li>${esc(t('dk_sd_w_' + k))}</li>`).join('')}</ul></div>` : `<p class="dk-good">${icon('check', 16)} ${esc(t('dk_sd_fine'))}</p>`}`; } catch { /* HEIC in a browser that cannot draw it: sent without a preview */ }
    };
    q('form').onsubmit = async (e) => {
      e.preventDefault(); if (busy) return; err(); const title = F.title.value.trim(), date = F.date.value || null;
      if (title.length < 2) { F.title.focus(); return err(t('dk_sd_e_name')); } if (F.date.validity.badInput || (date && (date > today() || date < '2010-01-01'))) return err(t('dk_sd_e_date')); if (!file) return err(t('dk_sd_e_file'));
      busy = true; q('[data-go]').disabled = true; const lab = q('[data-go] span'); lab.textContent = t('dk_sd_busy'); let up = null;
      try {
        const x = extOf(file); let f = new File([file], file.name, { type: MIME[x] });
        if (x === 'pdf' && f.size > 1048576) { const b = new Uint8Array(await f.arrayBuffer()), o = await compressPdf(b, .92); if (o.length < b.length) f = new File([o], file.name, { type: MIME.pdf }); } else if (x !== 'pdf' && f.size > 1.5 * 1048576) f = await compressImage(f, 2600, .9);
        up = await r2Upload(f, { purpose: 'md-sent', name: f.name, onPct: (p) => { lab.textContent = `${t('dk_sd_busy')} ${Math.round(p * 100)}%`; } });
        await rpc('md_send', { p_file: up.id, p_kind: F.kind.value, p_title: title, p_date: date }); up = null;
        SENT = await rpc('md_sent_mine', {}); busy = false; close(); draw(); toast(t('dk_sd_ok'));
      } catch (x) { if (up) filesApi({ action: 'delete', id: up.id }).catch(() => {}); busy = false; q('[data-go]').disabled = false; lab.textContent = t('dk_sd_go'); err(/too many/.test(x?.message || '') ? t('dk_sd_e_many') : errText(x)); }
    };
  }
  return M;
})();
