// Graduates of the page siteresults.html (RGR): a class of a year with its people, the places where they study, and the list of universities and colleges (document insts).
// A new class comes from the Students page (graduated students); here only what the website shows is added: Cyrillic name, place of study, photo, words.
const RGR = (() => {
  let Q = '';
  const FL = ['la', 'cy', 'sec', 'inst', 'f', 'photo', 'now', 'text', 'advice', 'hide'], FN = { la: 'srs_name', cy: 'srs_g_cy', sec: 'srs_class', inst: 'srs_g_inst', f: 'srs_g_field', photo: 'srs_g_photo', now: 'srs_g_now', text: 'srs_g_text', advice: 'srs_g_adv', hide: 'srs_p_off' };
  const insts = () => D.insts || {}, instName = (k) => insts()[k]?.[LI()] || k || '', key = (p) => p.i || p.slug || p.cy, yOf = (k) => k.slice(2);
  const secs = (d) => [...new Set([...Object.keys(d.secs), ...d.people.map(p => p.sec).filter(Boolean)])].sort();
  const secN = (s) => s ? s.replace(/^11/, '11-') : t('srs_g_nosec');
  // Latin letters (Karakalpak or Uzbek) → Cyrillic, a first try that a person looks at
  function cyr(s) {
    const two = { sh: 'ш', ch: 'ч', ya: 'я', yu: 'ю', yo: 'ё', ye: 'е', 'o‘': 'ў', 'g‘': 'ғ' }, one = { a: 'а', á: 'ә', b: 'б', v: 'в', g: 'г', ǵ: 'ғ', d: 'д', e: 'е', j: 'ж', z: 'з', i: 'и', ı: 'ы', y: 'й', k: 'к', q: 'қ', l: 'л', m: 'м', n: 'н', ń: 'ң', o: 'о', ó: 'ө', p: 'п', r: 'р', s: 'с', t: 'т', u: 'у', ú: 'ү', w: 'ў', f: 'ф', x: 'х', h: 'ҳ', c: 'ц' };
    return s.split(' ').map(w => { let o = '', i = 0; const l = w.replace(/[’'ʻʼ`]/g, '‘').replace(/İ/g, 'I').toLowerCase(); while (i < l.length) { const a = two[l.slice(i, i + 2)]; o += a || (one[l[i]] ?? (l[i] === '‘' ? '' : l[i])); i += a ? 2 : 1; } return /^\p{Lu}/u.test(w) ? o.charAt(0).toUpperCase() + o.slice(1) : o; }).join(' ');
  }
  const val = (f, v) => v == null || v === '' ? '' : f === 'inst' ? instName(v) : f === 'f' ? RLS.field[v]?.[LI()] || v : f === 'sec' ? secN(v) : f === 'photo' ? t('srs_yes') : f === 'hide' ? t('srs_yes') : Array.isArray(v) ? four(v) : v;
  function diff(a, b) {
    const out = [], A = Object.fromEntries(a.people.map(p => [key(p), p])), B = new Set(b.people.map(key));
    b.people.forEach(p => { const o = A[key(p)]; if (!o) return out.push([p.la, '', instName(p.inst) || t('srs_g_new')]); FL.forEach(f => { if (!same(o[f], p[f])) out.push([p.la + ', ' + t(FN[f]), val(f, o[f]), val(f, p[f])]); }); });
    a.people.forEach(p => { if (!B.has(key(p))) out.push([p.la, instName(p.inst) || t('srs_name'), '']); });
    new Set([...Object.keys(a.secs), ...Object.keys(b.secs)]).forEach(s => { const x = a.secs[s] || {}, y = b.secs[s] || {}; if (x.head !== y.head) out.push([`${secN(s)}, ${t('srs_g_head')}`, headLa(x.head), headLa(y.head)]); if (!same(x.about, y.about)) out.push([`${secN(s)}, ${t('srs_g_about')}`, four(x.about), four(y.about)]); if (!same(x.photos, y.photos)) out.push([`${secN(s)}, ${t('srs_g_photos')}`, String(x.photos?.length || 0), String(y.photos?.length || 0)]); });
    return out;
  }
  function bad(d) { const x = Object.keys(d.secs).length && d.people.find(p => !p.sec); return x ? tf('srs_x_nosec', { x: x.la }) : d.people.length ? '' : t('srs_x_people'); }
  const teacher = (cy) => cy && S.people.find(p => p.cy === cy || p.cy.startsWith(cy + ' ')), headLa = (cy) => teacher(cy)?.la || cy || '';
  // a class year has every section that its people have, and no empty one
  function tidy(d) { const l = [...new Set(d.people.map(p => p.sec).filter(Boolean))].sort(); if (Object.keys(d.secs).length || d.people.every(p => p.sec)) d.secs = Object.fromEntries(l.map(s => [s, d.secs[s] || {}])); }

  function draw(box) {
    const have = Object.keys(D).filter(isYear).sort().reverse(), wait = [...new Set(S.grads.map(g => g.y))].filter(y => y && !D['g-' + y]).sort().reverse(), k = DOC, d = D[k];
    const chips = `<div class="srs-row"><div class="snw-seg">${have.map(x => `<button type="button" data-y="${x}" aria-pressed="${x === k}">${yOf(x)}${isLive(x) ? '' : ' ' + ic('lock', 13)}</button>`).join('')}</div>${btn('gIn', 'srs_insts', 'ghost sm', 'grad')}</div>
      ${wait.map(y => `<section class="srs-lead"><p>${ic('grad', 22)}<span><b>${esc(tf('srs_g_wait', { y }))}</b> ${esc(tf('srs_g_wait_p', { n: S.grads.filter(g => g.y === y).length }))}</span></p><button type="button" class="btn" data-make="${y}">${esc(t('srs_g_make'))}</button></section>`).join('')}`;
    const tail = () => { box.querySelectorAll('[data-y]').forEach(b => { b.onclick = () => go(b.dataset.y); }); box.querySelectorAll('[data-make]').forEach(b => { b.onclick = () => make(b.dataset.make); }); $('gIn').onclick = instList; };
    if (!d) { box.innerHTML = chips + `<div class="card">${emptyState('grad', t('srs_none'))}</div>`; return tail(); }
    const live = isLive(k), used = new Set(Object.keys(D).filter(isYear).flatMap(x => D[x].people.map(p => p.i))), miss = S.grads.filter(g => g.y === yOf(k) && !used.has(g.id)), n = d.people.length, inN = d.people.filter(p => p.inst).length;
    box.innerHTML = `${chips}<div class="srs-h"><h2>${esc(tf('srs_g_h', { y: yOf(k) }))} <small>${esc(tf('srs_g_n', { n, k: inN }))}</small></h2><div class="srs-row">${btn('gAdd', 'srs_g_add', 'ghost sm', 'plus')}${live ? btn('gHide', 'srs_hide', 'ghost sm', 'lock') : btn('gDrop', 'srs_drop', 'ghost sm', 'trash') + btn('gPub', 'srs_pub', 'sm', 'globe')}</div></div>
      <div class="sif-state" id="state" role="status"></div>
      ${miss.length ? `<section class="srs-lead warn"><p>${ic('alert', 22)}<span><b>${esc(tf('srs_g_miss', { n: miss.length }))}</b> ${esc(miss.slice(0, 6).map(g => g.n).join(', '))}${miss.length > 6 ? ' …' : ''}</span></p><button type="button" class="btn ghost" id="gMiss">${esc(t('srs_g_miss_b'))}</button></section>` : ''}
      <div class="snw-tools"><input type="search" id="gQ" value="${esc(Q)}" placeholder="${esc(t('srs_find'))}" aria-label="${esc(t('srs_find'))}"></div><div id="gL"></div>`;
    tail();
    $('gAdd').onclick = () => person(d, null); if ($('gHide')) $('gHide').onclick = () => setLive(k, false); if ($('gPub')) $('gPub').onclick = () => setLive(k, true); if ($('gDrop')) $('gDrop').onclick = () => dropDoc(k);
    if ($('gMiss')) $('gMiss').onclick = () => { miss.forEach(g => d.people.push(fromPortal(g))); tidy(d); again(); };
    const list = () => {
      const q = norm(Q), all = secs(d), g = [...all, ...(d.people.some(p => !p.sec) ? [''] : [])];
      $('gL').innerHTML = g.map(s => { const l = d.people.map((p, i) => [p, i]).filter(([p]) => (p.sec || '') === s && (!q || norm(p.la).includes(q) || norm(instName(p.inst)).includes(q))).sort((a, b) => a[0].la < b[0].la ? -1 : 1), x = d.secs[s]; if (!l.length) return '';
        return `<section class="srs-cls"><h2>${esc(secN(s))} <small>${esc(tf('srs_n_pup', { n: l.length }))}</small></h2>${s ? `<p class="srs-sec"><span>${x?.head ? `${esc(t('srs_g_head'))}: <b>${esc(headLa(x.head))}</b>` : esc(t('srs_g_nohead'))}${x?.photos?.length ? ` · ${esc(tf('srs_g_ph_n', { n: x.photos.length }))}` : ''}</span><button type="button" class="snw-ln" data-s="${s}">${esc(t('srs_g_sec_b'))}</button></p>` : ''}
          <div class="srs-grid">${l.map(([p, i]) => `<button type="button" class="srs-card${p.hide ? ' off' : ''}" data-p="${i}">${face(p.la, p.photo)}<span><b>${esc(p.la)}</b><small>${esc(instName(p.inst) || t('srs_g_noinst'))}</small>${p.hide ? `<em class="h">${ic('lock', 13)} ${esc(t('srs_p_off'))}</em>` : p.text || p.now ? `<em>${ic('chat', 13)} ${esc(t('srs_g_words'))}</em>` : ''}</span></button>`).join('')}</div></section>`; }).join('') || `<div class="card">${emptyState('search', t('srs_none'))}</div>`;
      $('gL').querySelectorAll('[data-p]').forEach(b => { b.onclick = () => person(d, +b.dataset.p); }); $('gL').querySelectorAll('[data-s]').forEach(b => { b.onclick = () => section(d, b.dataset.s); });
    };
    $('gQ').oninput = (e) => { Q = e.target.value; list(); }; list();
  }
  const again = () => { const y = scrollY; window.draw(); scrollTo(0, y); };
  const fromPortal = (g) => { const s = (g.c || '').replace(/[\s-]/g, '').toUpperCase(), la = g.n.trim().replace(/\s+/g, ' '); return { i: g.id, la, cy: /[Ѐ-ӿ]/.test(la) ? la : cyr(la), ...(/^11[A-Z]$/.test(s) ? { sec: s } : {}), ...(g.hidden ? { hide: true } : {}) }; };
  async function make(y) {
    const d = { people: S.grads.filter(g => g.y === y).map(fromPortal), secs: {} }; tidy(d);
    if (!await sheet(`<h2>${esc(tf('srs_g_h', { y }))}</h2><p>${esc(tf('srs_g_make_p', { n: d.people.length }))}</p>`, t('srs_g_make'))) return;
    if (await saveDoc('g-' + y, false, d)) go('g-' + y);
  }

  /* ---------- one person ---------- */
  async function person(d, i) {
    const p = i == null ? { la: '', cy: '' } : d.people[i]; let photo = p.photo, auto = !p.cy;
    const free = i == null ? S.grads.filter(g => !Object.keys(D).filter(isYear).some(k => D[k].people.some(q => q.i === g.id))) : [];
    const il = () => [['', t('srs_g_noinst')], ...Object.keys(insts()).map(k => [k, instName(k)]).sort((a, b) => a[1].localeCompare(b[1])), ['+', '+ ' + t('srs_i_new')]], sl = [...new Set([...secs(d), '11A', '11B', '11C'])].sort();
    const x = await sheet(`<div class="srs-one"><div class="srs-ph" id="ph"></div><div><h2>${esc(p.la || t('srs_g_add'))}</h2>
        <label>${esc(t('srs_g_la'))}<input name="la" maxlength="90" value="${esc(p.la)}" list="gFree" autocomplete="off"></label><datalist id="gFree">${free.map(g => `<option value="${esc(g.n)}">`).join('')}</datalist>
        <label>${esc(t('srs_g_cy'))}<input name="cy" maxlength="90" value="${esc(p.cy)}" lang="ru" autocomplete="off"></label><small>${esc(t('srs_g_cy_h'))}</small>
        <label>${esc(t('srs_class'))}<select name="sec">${opts([['', '–'], ...sl.map(s => [s, secN(s)])], p.sec)}</select></label></div></div>
      <div class="srs-two"><label>${esc(t('srs_g_inst'))}<select name="inst">${opts(il(), p.inst)}</select></label><label id="gF"${p.inst ? '' : ' hidden'}>${esc(t('srs_g_field'))}<select name="f">${opts([['', t('srs_choose')], ...Object.entries(RLS.field).map(([k, v]) => [k, v[LI()]])], p.f)}</select></label></div>
      ${['now', 'text', 'advice'].map((f, n) => `<details class="srs-more"${p[f] ? ' open' : ''}><summary>${esc(t(FN[f]))}</summary><p class="snw-hint">${esc(t(FN[f] + '_h'))}</p>${fourHtml(f, p[f], [200, 1500, 700][n], true)}</details>`).join('')}
      <label class="snw-sw"><input type="checkbox" name="hide"${p.hide ? ' checked' : ''}><span><b>${esc(t('srs_p_hide'))}</b><small>${esc(t('srs_g_hide_p'))}</small></span></label>`, t('srs_done'), { cls: 'srs-wide', left: i == null ? '' : `<button type="button" class="snw-ln srs-del" id="gDel">${esc(t('srs_g_del'))}</button>`, ready: (g) => {
        const E = (n) => g.querySelector(`[name="${n}"]`), ph = (up) => {
          $('ph').innerHTML = `${face(E('la').value || '?', photo, true)}${up ? `<p class="snw-up">${esc(t('sst_ph_up'))}</p>` : `<button type="button" class="btn ghost sm" id="phN">${ic('camera', 16)}<span>${esc(t(photo ? 'sst_ph_new' : 'sst_ph_add'))}</span></button>${photo ? `<button type="button" class="snw-ln" id="phX">${esc(t('sst_ph_del'))}</button>` : ''}`}`; g.querySelector('[type=submit]').disabled = !!up;
          if ($('phN')) $('phN').onclick = async () => { const o = await portrait(['p'], ph); if (o) photo = o.p; if ($('ph')) ph(); }; if ($('phX')) $('phX').onclick = () => { photo = null; ph(); };
        }; ph();
        E('la').addEventListener('input', () => { if (auto) E('cy').value = cyr(E('la').value); }); E('cy').addEventListener('input', () => { auto = !E('cy').value; });
        E('inst').addEventListener('change', async () => { if (E('inst').value === '+') { const k = await inst(null); E('inst').innerHTML = opts(il(), k || p.inst); } $('gF').hidden = !E('inst').value; });
        if ($('gDel')) $('gDel').onclick = () => g.done('del');
      }, read: (g) => {
        const v = (n) => g.querySelector(`[name="${n}"]`).value.trim().replace(/\s+/g, ' '), la = v('la'), cy = v('cy');
        if (!/^\S+ \S/.test(la) || /[Ѐ-ӿ]/.test(la)) return wrong(g, 'la', 'srs_x_la'); if (!/[Ѐ-ӿ]/.test(cy) || /[A-Za-z]/.test(cy)) return wrong(g, 'cy', 'srs_x_cy');
        if (d.people.some((q, j) => j !== i && q.cy === cy)) return wrong(g, 'cy', 'srs_x_double'); if (v('inst') && !v('f')) return wrong(g, 'f', 'srs_x_field'); if (Object.keys(d.secs).length && !v('sec')) return wrong(g, 'sec', 'srs_x_class');
        const o = { ...p, la, cy, sec: v('sec'), inst: v('inst'), f: v('inst') ? v('f') : '', photo, now: fours(g, 'now'), text: fours(g, 'text'), advice: fours(g, 'advice'), hide: g.querySelector('[name=hide]').checked };
        for (const n of ['now', 'text', 'advice']) if (o[n] && !o[n][0]) return wrong(g, n + '.0', 'srs_x_kaa');
        if (i == null) { const m = free.find(q => q.n === la); if (m) o.i = m.id; }
        Object.keys(o).forEach(n => { if (o[n] == null || o[n] === '' || o[n] === false) delete o[n]; }); return o;
      } });
    if (!x) return; if (x === 'del') d.people.splice(i, 1); else if (i == null) d.people.push(x); else d.people[i] = x; tidy(d); again();
  }

  /* ---------- one section: class teacher, words, photos ---------- */
  async function section(d, s) {
    const o = d.secs[s] || {}; let photos = [...(o.photos || [])];
    const x = await sheet(`<h2>${esc(secN(s))}</h2><label>${esc(t('srs_g_head'))}<input name="head" maxlength="90" list="gT" autocomplete="off" value="${esc(headLa(o.head))}"></label><datalist id="gT">${S.people.map(p => `<option value="${esc(p.la)}">`).join('')}</datalist><small>${esc(t('srs_g_head_h'))}</small>
      <h3>${esc(t('srs_g_about'))}</h3>${fourHtml('about', o.about, 700, true)}<h3>${esc(t('srs_g_photos'))}</h3><div class="srs-pics" id="pics"></div>`, t('srs_done'), { cls: 'srs-wide', ready: (g) => {
        const show = (up) => { $('pics').innerHTML = photos.map((p, i) => `<figure><img src="${esc(src(p))}" alt=""><button type="button" data-x-p="${i}" aria-label="${esc(t('sst_ph_del'))}">${ic('trash', 16)}</button></figure>`).join('') + (up ? `<p class="snw-up">${esc(t('sst_ph_up'))}</p>` : photos.length < 8 ? `<button type="button" class="btn ghost sm" id="picA">${ic('camera', 16)}<span>${esc(t('srs_g_ph_add'))}</span></button>` : ''); g.querySelector('[type=submit]').disabled = !!up;
          g.querySelectorAll('[data-x-p]').forEach(b => { b.onclick = () => { photos.splice(+b.dataset.xP, 1); show(); }; }); if ($('picA')) $('picA').onclick = async () => { const u = await groupPhoto(() => show(true)); if (u) photos.push(u); if ($('pics')) show(); }; }; show();
      }, read: (g) => { const h = g.querySelector('[name=head]').value.trim().replace(/\s+/g, ' '), about = fours(g, 'about'); if (about && !about[0]) return wrong(g, 'about.0', 'srs_x_kaa');
        const m = S.people.find(p => p.la === h), r = { head: h && h === headLa(o.head) ? o.head : m ? m.cy : h && !/[Ѐ-ӿ]/.test(h) ? cyr(h) : h, about, photos: photos.length ? photos : null }; Object.keys(r).forEach(n => { if (!r[n]) delete r[n]; }); return r; } });
    if (x) { d.secs[s] = x; again(); }
  }

  /* ---------- universities and colleges ---------- */
  async function keepInst(data, on) { try { await desk('save', { doc: 'insts', rev: S.docs.insts?.rev || 0, data }); fresh('insts'); again(); if (on) toast(t((await push(DOC)) ? 'sif_ok_5' : 'sif_ok_n')); return true; } catch (e) { toast(oops(e), 'err'); return false; } }
  async function inst(k) {
    const v = insts()[k] || ['', '', '', '', 'nukus', 'uni', ''], n = k ? Object.keys(D).filter(isYear).reduce((a, y) => a + D[y].people.filter(p => p.inst === k).length, 0) : 0;
    const x = await sheet(`<h2>${esc(k ? instName(k) : t('srs_i_new'))}</h2>${k ? `<p class="snw-hint">${esc(tf('srs_i_used', { n }))}</p>` : ''}<h3>${esc(t('srs_i_name'))}</h3>${fourHtml('n', v, 160)}<div class="srs-two"><label>${esc(t('srs_i_short'))}<input name="s" maxlength="14" value="${esc(v[6])}"></label><label>${esc(t('srs_i_city'))}<select name="c">${opts(Object.entries(RLS.city).map(([a, b]) => [a, b[LI()]]).sort((a, b) => a[1].localeCompare(b[1])), v[4])}</select></label><label>${esc(t('srs_i_kind'))}<select name="t">${opts([['uni', t('srs_i_uni')], ['college', t('srs_i_col')]], v[5])}</select></label></div>`, t('sif_save'), { cls: 'srs-wide', left: k && !n ? `<button type="button" class="snw-ln srs-del" id="iDel">${esc(t('srs_i_del'))}</button>` : '', ready: (g) => { if ($('iDel')) $('iDel').onclick = () => g.done('del'); }, read: (g) => {
        const f = fours(g, 'n'), s = g.querySelector('[name=s]').value.trim(); if (!f || !f[0]) return wrong(g, 'n.0', 'srs_x_kaa'); if (!s) return wrong(g, 's', 'srs_x_short'); return [...f, g.querySelector('[name=c]').value, g.querySelector('[name=t]').value, s]; } });
    if (!x) return ''; const all = copy(insts()); let id = k;
    if (x === 'del') delete all[k]; else { if (!id) { const b = ('i_' + (RXL.key(x[1] || x[0]).replace(/[^a-z0-9]+/g, '_') || 'new')).slice(0, 34); id = b; for (let m = 2; all[id]; m++) id = b + '_' + m; } all[id] = x; }
    return await keepInst(all, !!k && n > 0) ? id : '';
  }
  function instList() {
    const cnt = {}; Object.keys(D).filter(isYear).forEach(y => D[y].people.forEach(p => { if (p.inst) cnt[p.inst] = (cnt[p.inst] || 0) + 1; }));
    sheet(`<h2>${esc(t('srs_insts'))}</h2><p class="snw-hint">${esc(t('srs_i_p'))}</p><button type="button" class="btn sm" id="iNew">${ic('plus', 16)}<span>${esc(t('srs_i_new'))}</span></button><ul class="srs-ins">${Object.keys(insts()).sort((a, b) => (cnt[b] || 0) - (cnt[a] || 0) || instName(a).localeCompare(instName(b))).map(k => `<li><button type="button" data-i="${k}"><span><b>${esc(instName(k))}</b><small>${esc(RLS.city[insts()[k][4]]?.[LI()] || '')} · ${esc(insts()[k][6])}</small></span><i>${cnt[k] || 0}</i></button></li>`).join('')}</ul>`, '', { cls: 'srs-mid', ready: (g) => {
      const open = async (k) => { g.close(); await inst(k); instList(); }; $('iNew').onclick = () => open(null); g.querySelectorAll('[data-i]').forEach(b => { b.onclick = () => open(b.dataset.i); }); } });
  }
  return { draw, diff, bad, cyr };
})();
if (typeof module !== 'undefined') module.exports = RGR;
