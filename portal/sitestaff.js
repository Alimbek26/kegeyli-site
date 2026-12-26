// Teachers and staff of the website (sitestaff.html, sql/211): administrators add, change and take off people here; the website build (_src/stafflive.py) shows them.
// The page reads no table: everything goes through stf_desk('get' | 'save' | 'leave' | 'back' | 'order' | 'heads' | 'log'), which also keeps the portal's own list in step.
// Labels sitestaff-i18n.js (sst_) and siteinfo-i18n.js (sif_); lists to choose from staff-lists.js (STFL, made from the code); styles sitestaff.css (sst-) on top of sitenews.css and siteinfo.css.
// Addresses: #teachers | #staff | #heads | #left | #p-<slug> | #new-teacher | #new-staff. "Is it online": the build writes portal/data/site-staff.json with the versions it used.
const $ = (id) => document.getElementById(id);
const SITE_URL = 'https://kegeyliqm.uz/', LG = ['kaa', 'en', 'uz', 'ru'], SHORT = ['QQ', 'EN', 'UZ', 'RU'], TABS = ['teachers', 'staff', 'heads', 'left'];
let ME = null, S = { people: [], heads: {}, classes: [], n: 0 }, VIEW = 'teachers', E = null, FL = 0, Q = '', SUBJ = '', ONLINE = null, PUSH = '', BUSY = false, HD = null, ORD = null, HERE = '';

const fill = (s, v) => Object.entries(v).reduce((a, [k, x]) => a.split('{' + k + '}').join(x), s);
const ic = (n, s = 17) => icon(n, s), copy = (x) => JSON.parse(JSON.stringify(x)), same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const today = () => new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Tashkent' }).format(new Date());   // school time, whatever the clock of this device says
const LI = () => Math.max(LG.indexOf(LANG), 0);
const btn = (id, label, cls = '', i = '') => `<button type="button" class="btn ${cls}" id="${id}">${i ? ic(i) : ''}<span>${esc(t(label))}</span></button>`;
const mini = (act, label, i, off) => `<button type="button" class="sst-i" data-act="${act}" aria-label="${esc(t(label))}" title="${esc(t(label))}"${off ? ' disabled' : ''}>${ic(i, 17)}</button>`;
const word = (list, v, l = LI()) => Array.isArray(v) ? v[l] || v[0] : v ? STFL[list][v]?.[l] || v : '';   // a key of the list, or a name typed here
const four = () => ['', '', '', ''], person = (slug) => S.people.find(p => p.slug === slug), here = (kind) => S.people.filter(p => p.kind === kind && p.status === 'here');
const nameOf = (p, l = LI()) => l === 3 ? p.data.cy : p.data.la, headsOf = (slug) => Object.keys(S.heads).filter(c => S.heads[c] === slug);
const digits = (s) => { const n = String(s || '').replace(/\D/g, ''); return n.length === 9 ? '998' + n : n; };
const phoneTxt = (s) => { const n = digits(s); return /^998\d{9}$/.test(n) ? `+998 ${n.slice(3, 5)} ${n.slice(5, 8)} ${n.slice(8, 10)} ${n.slice(10)}` : String(s || ''); };
const tgName = (s) => String(s || '').trim().replace(/^(https?:\/\/)?(t\.me\/|telegram\.me\/)?@?/, '').replace(/\/+$/, '');
const plain = (s) => s.toLowerCase().replace(/[áǵıńóú]/g, (c) => 'aginou'['áǵıńóú'.indexOf(c)]).replace(/[’‘'ʻ`]/g, '');
const ERR = { train: 'year', since: 'year', pos: 'four', prev: 'four', prevwork: 'four' };
const oops = (e) => e?.st ? t(TR['sst_x_' + (ERR[e.st] || e.st)] ? 'sst_x_' + (ERR[e.st] || e.st) : TR['sif_x_' + e.st] ? 'sif_x_' + e.st : 'something_wrong')
  : /PGRST202|find the function/.test((e?.code || '') + (e?.message || '')) ? t('sst_x_setup') : niceError(e);
async function desk(action, req) {
  const { data, error } = await sb.rpc('stf_desk', { p_action: action, p_req: req || {} });
  if (error) throw error;
  if (!data.ok) throw Object.assign(new Error(data.error), { st: data.error });
  if (action !== 'log') S = data;
  return data;
}

/* ---------- photos of people: a new one from the store, else the file of the website; no file = the first letters ---------- */
function face(p, big) {
  const d = p.data, dir = p.kind === 'staff' ? 'leaders' : 'teachers', f = big ? 'p' : 's';
  const src = d.photo === 'none' ? '' : d.photo ? d.photo[f] : p.slug ? `/photos/${dir}/${p.slug}-${f}.jpg` : '';
  const ini = esc(d.la.split(' ').slice(0, 2).map(w => w[0] || '').join('') || '?');
  return `<span class="sst-f${big ? ' big' : ''}"><b>${ini}</b>${src ? `<img src="${esc(src)}" alt="" loading="lazy" data-f>` : ''}</span>`;
}
document.addEventListener('error', (e) => { if (e.target.matches?.('img[data-f]')) e.target.remove(); }, true);

/* ---------- start and addresses ---------- */
const dirty = () => (E && changes().length > 0) || (HD && Object.keys(HD).some(c => HD[c] !== (S.heads[c] || ''))) || (ORD && !same(ORD, here('staff').map(p => p.slug)));
(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html?next=' + encodeURIComponent(location.pathname + location.hash));
  if (ME.profile.role !== 'admin' || !requireFeature('sitestaff')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user); FL = LI();
  $('nav').innerHTML = navHtml('sst_title', ME.profile);
  addEventListener('hashchange', async () => {
    const to = location.hash; if (to === HERE) return;
    if (dirty()) {
      history.replaceState(null, '', HERE || '#teachers');
      if (!await sheet(`<h2>${esc(t('sst_lose_h'))}</h2><p>${esc(t('sst_lose_p'))}</p>`, t('sst_lose_b'), { red: true })) return;
      E = HD = ORD = null; history.replaceState(null, '', to);
    }
    route();
  });
  addEventListener('beforeunload', (e) => { if (dirty()) { e.preventDefault(); e.returnValue = ''; } });
  load();
})();
async function load() {
  try { await desk('get'); } catch (e) {
    $('view').innerHTML = `<div class="card">${emptyState(e.st === 'rights' ? 'lock' : 'alert', oops(e))}${e.st === 'rights' ? '' : `<p class="snw-c">${btn('again', 'sif_again', 'ghost')}</p>`}</div>`;
    if ($('again')) $('again').onclick = load; return;
  }
  route(); look();
}
function go(h) { HERE = '#' + h; if (location.hash !== HERE) history.pushState(null, '', HERE); route(); }
function route() {
  const h = location.hash.slice(1), p = h.startsWith('p-') && person(h.slice(2)); HERE = location.hash; E = HD = ORD = null;
  document.body.classList.remove('snw-seeing');
  if (p && p.status === 'here') { E = { slug: p.slug, kind: p.kind, d: shown(p), was: shown(p) }; VIEW = p.kind === 'staff' ? 'staff' : 'teachers'; }
  else if (h === 'new-teacher' || h === 'new-staff') { const kind = h.slice(4); E = { slug: null, kind, d: empty(kind), was: empty(kind), auto: true }; VIEW = kind === 'staff' ? 'staff' : 'teachers'; }
  else VIEW = TABS.includes(h) ? h : 'teachers';
  E ? drawForm() : drawList(); scrollTo(0, 0);
}

/* ---------- lists ---------- */
function drawList() {
  const left = S.people.filter(p => p.status === 'left'), num = { teachers: here('teacher').length, staff: here('staff').length, heads: '', left: left.length };
  if (VIEW === 'left' && !left.length) VIEW = 'teachers';
  if (VIEW === 'heads') HD = HD || Object.fromEntries(S.classes.map(c => [c, S.heads[c] || '']));
  document.body.classList.toggle('snw-open', VIEW === 'heads' || !!ORD);
  $('view').innerHTML = `<header class="snw-top"><div><h1>${esc(t('sst_title'))}</h1><p>${esc(t('sst_sub'))}</p></div>
      ${VIEW === 'teachers' ? `<a class="btn" href="#new-teacher">${ic('plus')}<span>${esc(t('sst_add_t'))}</span></a>` : VIEW === 'staff' && !ORD ? `<a class="btn" href="#new-staff">${ic('plus')}<span>${esc(t('sst_add_s'))}</span></a>` : ''}</header>
    <div class="snw-bar"><nav class="snw-tabs sst-tabs">${TABS.filter(k => k !== 'left' || left.length).map(k => `<a href="#${k}"${k === VIEW ? ' aria-current="page"' : ''}>${esc(t('sst_' + k))}${num[k] ? ` <b>${num[k]}</b>` : ''}</a>`).join('')}</nav>
      <a class="snw-out" href="${SITE_URL}${VIEW === 'staff' ? 'leadership/' : VIEW === 'heads' ? 'classes/' : 'teachers/'}" target="_blank" rel="noopener">${ic('globe', 16)} ${esc(t('sif_page'))}</a></div>
    <div class="sif-state" id="state" role="status"></div><div id="body"></div>`;
  ({ teachers: viewTeachers, staff: viewStaff, heads: viewHeads, left: viewLeft })[VIEW](); state();
  const n = document.querySelector('.sst-tabs'), a = n.querySelector('[aria-current]'); if (a) n.scrollLeft = a.offsetLeft - n.offsetLeft - 24;   // phones: the open tab is in sight
}
function viewTeachers() {
  const subj = [...new Set(here('teacher').map(p => word('subj', p.data.subj)))].sort((a, b) => a.localeCompare(b));
  $('body').innerHTML = `<div class="snw-tools"><input type="search" id="q" placeholder="${esc(t('sst_find'))}" aria-label="${esc(t('sst_find'))}" value="${esc(Q)}">
      <select id="sj" aria-label="${esc(t('sst_subj'))}"><option value="">${esc(t('sst_all'))}</option>${subj.map(s => `<option${s === SUBJ ? ' selected' : ''}>${esc(s)}</option>`).join('')}</select></div><div class="sst-grid" id="grid"></div>`;
  $('q').oninput = () => { Q = $('q').value; cards(); }; $('sj').onchange = () => { SUBJ = $('sj').value; cards(); };
  cards();
}
function cards() {
  const q = plain(Q.trim()), l = here('teacher').filter(p => (!SUBJ || word('subj', p.data.subj) === SUBJ) && (!q || plain([p.data.la, p.data.cy, word('subj', p.data.subj), ...headsOf(p.slug)].join(' ')).includes(q))).sort((a, b) => nameOf(a).localeCompare(nameOf(b)));
  $('grid').innerHTML = l.map(p => `<a class="sst-card" href="#p-${esc(p.slug)}">${face(p)}<span><b>${esc(nameOf(p))}</b><small>${esc(word('subj', p.data.subj))}</small>${marks(p)}</span></a>`).join('') || `<div class="card sst-wide">${emptyState('search', t('sst_none'))}</div>`;
}
const marks = (p) => { const m = headsOf(p.slug).map(c => `<i class="c">${esc(c)}</i>`); if (!isOn(p)) m.push(`<i class="w">${esc(t(PUSH === 'go' ? 'sif_going' : ONLINE.people.some(x => x.slug === p.slug) ? 'sif_old' : 'sst_ago'))}</i>`); return m.length ? `<em>${m.join('')}</em>` : ''; };
function viewStaff() {
  const l = ORD ? ORD.map(person) : here('staff');
  $('body').innerHTML = `<div class="snw-tools">${ORD ? `<p class="snw-hint sst-0">${esc(t('sst_order_h'))}</p>` : btn('bOrd', 'sst_order', 'ghost sm', 'sliders')}</div>
    <ol class="snw-list sst-staff">${l.map((p, i) => { const a = `${face(p)}<span class="snw-row-m"><b>${esc(nameOf(p))}</b><small>${esc(word('role', p.data.role))}${p.data.t ? ` · ${esc(t('sst_also'))}` : ''}</small>${ORD ? '' : marks(p)}</span>`;
      return `<li>${ORD ? `<div class="snw-row">${a}<button type="button" class="sst-i" data-mv="${i},-1" aria-label="${esc(fill(t('sst_upw'), { x: nameOf(p) }))}"${i ? '' : ' disabled'}>${ic('up')}</button><button type="button" class="sst-i" data-mv="${i},1" aria-label="${esc(fill(t('sst_dnw'), { x: nameOf(p) }))}"${i < l.length - 1 ? '' : ' disabled'}>${ic('down')}</button></div>` : `<a class="snw-row" href="#p-${esc(p.slug)}">${a}${ic('chevRight')}</a>`}</li>`; }).join('')}</ol>
    ${ORD ? foot() : ''}`;
  if ($('bOrd')) $('bOrd').onclick = () => { ORD = l.map(p => p.slug); drawList(); };
  $('body').querySelectorAll('[data-mv]').forEach(b => { b.onclick = () => { const [i, d] = b.dataset.mv.split(',').map(Number); ORD.splice(i + d, 0, ORD.splice(i, 1)[0]); viewStaff(); const n = $('body').querySelector(`[data-mv="${i + d},${d}"]:not(:disabled)`) || $('body').querySelector(`[data-mv="${i + d},${-d}"]`); n?.focus(); }; });
  if (ORD) feet(same(ORD, here('staff').map(p => p.slug)) ? 0 : 1, () => { ORD = null; drawList(); }, () => act('order', { slugs: ORD }, () => { ORD = null; drawList(); }));
}
const foot = () => `<footer class="snw-foot"><div><span class="sif-n" id="nCh"></span>${btn('bUndo', 'cancel', 'ghost')}${btn('bSave', 'sif_save', '', 'check')}</div></footer>`;
function feet(n, undo, save) { $('nCh').textContent = n ? fill(t('sif_n'), { n }) : t('sif_same'); $('nCh').classList.toggle('on', !!n); $('bSave').disabled = !n || BUSY; $('bUndo').hidden = !n && !ORD; $('bUndo').onclick = undo; $('bSave').onclick = save; }
const options = (cur) => `<option value="">${esc(t('sst_nohead'))}</option>` + here('teacher').slice().sort((a, b) => nameOf(a).localeCompare(nameOf(b))).map(p => `<option value="${esc(p.slug)}"${p.slug === cur ? ' selected' : ''}>${esc(nameOf(p))}</option>`).join('');
function viewHeads() {
  $('body').innerHTML = `<p class="snw-hint">${esc(t('sst_heads_h'))}</p><ul class="sst-heads">${S.classes.map(c => `<li data-c="${esc(c)}"></li>`).join('')}</ul>${foot()}`;
  const row = (li) => {
    const c = li.dataset.c, p = person(HD[c]), two = p ? S.classes.filter(x => x !== c && HD[x] === p.slug) : [];
    li.className = HD[c] !== (S.heads[c] || '') ? 'on' : ''; li.innerHTML = `<b>${esc(c)}</b>${p ? face(p) : `<span class="sst-f no">${ic('user', 20)}</span>`}<div><select aria-label="${esc(fill(t('sst_head_of'), { c }))}">${options(HD[c])}</select>${two.length ? `<small>${esc(fill(t('sst_two'), { c: two.join(', ') }))}</small>` : ''}</div>`;
    li.querySelector('select').onchange = (e) => { HD[c] = e.target.value; all(); $('body').querySelector(`[data-c="${c}"] select`).focus(); };
  };
  const all = () => { $('body').querySelectorAll('[data-c]').forEach(row); feet(S.classes.filter(c => HD[c] !== (S.heads[c] || '')).length, () => { HD = null; drawList(); }, saveHeads); };
  all();
}
async function saveHeads() {
  const c = S.classes.filter(x => HD[x] !== (S.heads[x] || '')), nm = (s) => person(s) ? nameOf(person(s)) : t('sst_nohead');
  if (await sheet(diff(c.map(x => [x, nm(S.heads[x]), nm(HD[x])])), t('sif_save'))) act('heads', { heads: Object.fromEntries(c.map(x => [x, HD[x]])) }, () => { HD = null; drawList(); });
}
function viewLeft() {
  const l = S.people.filter(p => p.status === 'left').sort((a, b) => String(b.left_on).localeCompare(String(a.left_on)));
  $('body').innerHTML = `<p class="snw-hint">${esc(t('sst_left_h'))}</p><ul class="snw-list sst-staff">${l.map(p => `<li><div class="snw-row">${face(p)}<span class="snw-row-m"><b>${esc(nameOf(p))}</b><small>${esc(p.kind === 'staff' ? word('role', p.data.role) : word('subj', p.data.subj))} · ${esc(fill(t('sst_left_on'), { d: dayOf(p.left_on) }))}</small></span><button type="button" class="btn ghost sm" data-back="${esc(p.slug)}">${esc(t('sst_back'))}</button></div></li>`).join('')}</ul>`;
  $('body').querySelectorAll('[data-back]').forEach(b => { b.onclick = async () => {
    const p = person(b.dataset.back); if (!await sheet(`<h2>${esc(fill(t('sst_back_q'), { x: nameOf(p) }))}</h2><p>${esc(t('sst_back_p'))}</p>`, t('sst_back'))) return;
    act('back', { slug: p.slug, rev: p.rev }, (r) => { go('p-' + p.slug); if (r.account === 'closed') setTimeout(() => toast(t('sst_back_acc')), 3500); }, 'sst_back_ok');
  }; });
}
const dayOf = (d) => { const [y, m, n] = String(d).split('-').map(Number); return `${n} ${MONTHS[LANG][m - 1]} ${y}`; };

/* ---------- one person: what stands in the fields and back ---------- */
function empty(kind) { return shown({ data: kind === 'staff' ? { la: '', cy: '', role: '', email: '', phone: '', tg: '', info: [], t: '', photo: '' } : { la: '', cy: '', subj: '', cat: '', edu: [], spec: '', train: null, since: null, join: '', bd: '', email: '', pos: four(), prev: four(), prevwork: four(), ach: [], photo: '' } }); }
function shown(p) {
  const d = copy(p.data); if ('phone' in d) d.phone = phoneTxt(d.phone);
  if ('join' in d) { const j = d.join.split('-'); d.join = [j[0] || '', j[1] || '', j[2] || ''].map((x, i) => i ? String(+x || '') : x); const b = d.bd ? d.bd.split('-').map(Number) : [], y = b.length === 3 ? b.shift() : ''; d.bd = [String(b[1] || ''), String(b[0] || ''), String(y || '')]; d.edu.forEach(e => { e[0] = String(e[0] || ''); }); d.train = String(d.train || ''); d.since = String(d.since || ''); }
  return d;
}
const bare = (v) => Array.isArray(v) ? v.some(x => x.trim()) : !!v;
function typed(d) {
  d = copy(d); const two = (x) => String(x).padStart(2, '0');
  if ('join' in d) {
    const [y, m, n] = d.join, [bn, bm, by] = d.bd; d.join = y + (m ? '-' + two(m) + (n ? '-' + two(n) : '') : n ? '-??' : '');
    d.bd = bn || bm || by ? (by ? by + '-' : '') + two(bm || 0) + '-' + two(bn || 0) : '';
    d.edu = d.edu.filter(e => e[0] || bare(e[1])); d.ach = d.ach.map(a => ({ t: a.t, l: a.l.filter(x => x[0].trim() || bare(x[1])) })).filter(a => bare(a.t) || a.l.length);
    if (Array.isArray(d.spec) && !bare(d.spec)) d.spec = '';
  } else d.info = d.info.filter(bare);
  return d;
}
// [label, before, now] of every field that differs from what is saved
const NAMES = { teacher: ['la', 'cy', 'photo', 'subj', 'cat', 'pos', 'email', 'edu', 'spec', 'train', 'since', 'join', 'prev', 'prevwork', 'bd', 'ach'], staff: ['la', 'cy', 'photo', 'role', 't', 'info', 'email', 'phone', 'tg'] };
const LABEL = { edu: 'sst_h_edu', bd: 'sst_h_bd', ach: 'sst_h_ach', email: 'sif_email' };
function changes() {
  if (!E) return []; const a = typed(E.was), b = typed(E.d), out = [];
  for (const k of NAMES[E.kind]) {
    const lab = k === 'tg' ? 'Telegram' : t(k === 'la' && E.kind === 'staff' ? 'sst_la_s' : LABEL[k] || 'sst_' + k);
    if (['pos', 'prev', 'prevwork'].includes(k)) LG.forEach((l, i) => { if (a[k][i].trim() !== b[k][i].trim()) out.push([`${lab}, ${t('sif_' + l).toLowerCase()}`, a[k][i], b[k][i], k]); });
    else if (['edu', 'info', 'ach'].includes(k)) {
      const x = lines(k, a), y = lines(k, b), gone = x.filter(v => !y.includes(v)), add = y.filter(v => !x.includes(v));
      if (!same(a[k], b[k])) out.push([lab, gone.join('\n'), add.join('\n') || (gone.length ? '' : t('sst_order')), k]);
    } else if (say(k, a[k]) !== say(k, b[k]) || (!same(a[k], b[k]) && typeof b[k] === 'object')) out.push([lab, say(k, a[k]), say(k, b[k]), k]);
  }
  return out;
}
const all4 = (v) => v.map(x => x.trim()).filter(Boolean).join(' / ');
const lines = (k, d) => k === 'edu' ? d.edu.map(e => `${e[0]}, ${Array.isArray(e[1]) ? all4(e[1]) : word('uni', e[1])}, ${word('deg', e[2])}`) : k === 'info' ? d.info.map(all4) : d.ach.map(a => all4(a.t) + a.l.map(l => ` (${all4(l[1])}: ${l[0]})`).join(''));
function say(k, v) {
  if (k === 'photo') return v === 'none' ? t('sst_ph_del') : v ? t('sst_c_photo') : E.slug ? t('sst_c_was') : '';
  if (['subj', 'role', 'cat', 'spec'].includes(k)) return Array.isArray(v) ? all4(v) : word(k, v);
  if (k === 't') return person(v) ? nameOf(person(v)) : ''; if (k === 'tg') return tgName(v) && '@' + tgName(v); if (k === 'phone') return phoneTxt(v);
  if (k === 'join' && v) { const [y, m, n] = v.split('-').map(x => +x || ''); return [n, m && MONTHS[LANG][m - 1], y].filter(Boolean).join(' ') + (v.endsWith('?') ? ' ?' : ''); }
  if (k === 'bd' && v) { const p = v.split('-').map(Number), y = p.length === 3 ? p.shift() : ''; return `${p[1] || '?'} ${MONTHS[LANG][p[0] - 1] || '?'}${y ? ' ' + y : ''}`; }
  return String(v || '').trim();
}

/* ---------- the form ---------- */
const at = (path) => path.split('.').reduce((o, k) => o[k], E.d), put = (path, v) => { const k = path.split('.'), l = k.pop(); k.reduce((o, x) => o[x], E.d)[l] = v; };
const inp = (path, label, o = {}) => `<div class="${o.cls || ''}"><label for="f_${path}">${esc(o.text || t(label))}</label>${o.pre ? `<span class="sif-pre"><i>${o.pre}</i>` : ''}<input id="f_${path}" data-p="${path}" type="${o.type || 'text'}" autocomplete="off" ${o.attr || ''} value="${esc(at(path))}">${o.pre ? '</span>' : ''}${o.hint ? `<small>${esc(t(o.hint))}</small>` : ''}</div>`;
// a text in 4 languages: the field of the chosen language; the Karakalpak text shows through while it is empty
function txt(path, label, o = {}) {
  const v = at(path), id = `f_${path}.${FL}`, a = `id="${id}" data-p="${path}.${FL}" lang="${LG[FL]}" maxlength="${o.max || 200}" placeholder="${esc(FL ? v[0] : '')}"`;
  return `<div class="sst-4 ${o.cls || ''}"><label for="${id}">${esc(o.text || t(label))} <i>${SHORT[FL]}</i></label>${o.area ? `<textarea ${a} rows="2">${esc(v[FL])}</textarea>` : `<input ${a} autocomplete="off" value="${esc(v[FL])}">`}${o.hint ? `<small>${esc(t(o.hint))}</small>` : ''}</div>`;
}
function pick(path, list, label, o = {}) {
  const v = at(path), own = Array.isArray(v), l = Object.entries(STFL[list]).filter(([k]) => !o.skip?.(k));
  return `<div class="${o.cls || ''}"><label for="f_${path}">${esc(t(label))}</label><select id="f_${path}" data-pick="${path}"><option value="">${esc(t(o.none || 'sst_choose'))}</option>${l.map(([k, n]) => `<option value="${k}"${k === v ? ' selected' : ''}>${esc(n[LI()])}</option>`).join('')}<option value="+"${own ? ' selected' : ''}>${esc(t('sst_other'))}</option></select>${o.hint ? `<small>${esc(t(o.hint))}</small>` : ''}${own ? txt(path, label, { max: 160, cls: 'sst-own' }) : ''}</div>`;
}
const months = (path, label) => `<div><label for="f_${path}">${esc(t(label))}</label><select id="f_${path}" data-p="${path}"><option value=""></option>${MONTHS[LANG].map((m, i) => `<option value="${i + 1}"${String(i + 1) === at(path) ? ' selected' : ''}>${esc(m)}</option>`).join('')}</select></div>`;
const YEAR = 'inputmode="numeric" maxlength="4" pattern="[0-9]*"', DAY = 'inputmode="numeric" maxlength="2" pattern="[0-9]*"';
const box = (i, h, x, hint) => `<section class="snw-box"><h2>${ic(i, 20)} ${esc(t(h))}</h2>${hint ? `<p class="snw-hint">${esc(t(hint))}</p>` : ''}${x}</section>`;
function drawForm() {
  const p = E.slug && person(E.slug), T = E.kind === 'teacher'; document.body.classList.add('snw-open');
  $('view').innerHTML = `<a class="snw-backl" href="#${VIEW}">${ic('arrowLeft', 18)} ${esc(t('sst_list'))}</a>
    <header class="snw-eh"><div class="snw-eh-t"><h1>${esc(p ? nameOf(p) : t(T ? 'sst_new_t' : 'sst_new_s'))}</h1></div><div class="sif-state" id="state" role="status"></div></header>
    <div class="snw-cols"><form class="snw-form" id="form" novalidate><fieldset id="fs"></fieldset></form>
      <aside class="snw-pv"><div class="snw-pv-h"><h2>${esc(t('sif_pv'))}</h2><div class="snw-seg" id="pl"></div></div><div class="snw-pv-b" id="pv"></div></aside></div>
    <footer class="snw-foot"><div><span class="sif-n" id="nCh"></span><button type="button" class="btn ghost snw-only-s" id="bSee">${ic('eye')}<span>${esc(t('sif_pv_open'))}</span></button>${p ? btn('bUndo', 'sif_undo', 'ghost') : ''}${btn('bSave', 'sif_save', '', 'check')}</div></footer>`;
  $('form').onsubmit = (e) => e.preventDefault(); $('form').oninput = onType; $('form').onchange = onPick; $('form').onclick = onAct; $('form').addEventListener('focusout', onLeave);
  $('pl').onclick = (e) => { const b = e.target.closest('[data-l]'); if (b) lang(+b.dataset.l); };
  $('bSee').onclick = () => { const s = document.body.classList.toggle('snw-seeing'); $('bSee').querySelector('span').textContent = t(s ? 'sif_pv_edit' : 'sif_pv_open'); scrollTo(0, 0); };
  if (p) $('bUndo').onclick = () => { E.d = copy(E.was); fields(); }; $('bSave').onclick = save;
  fields(); state();
}
function lang(l) { FL = l; const y = scrollY; fields(); scrollTo(0, y); }
function fields() {
  const d = E.d, T = E.kind === 'teacher', p = E.slug && person(E.slug), hs = p ? headsOf(p.slug) : [];
  const name = box('user', 'sst_h_name', `<div class="sst-name"><div class="sst-ph" id="ph"></div><div>${inp('la', T ? 'sst_la' : 'sst_la_s', { attr: 'maxlength="70" spellcheck="false"' })}${inp('cy', 'sst_cy', { attr: 'maxlength="70" spellcheck="false" lang="ru"', hint: 'sst_cy_h' })}${p ? `<p class="sst-addr">${ic('globe', 15)}<span>${esc(t('sst_addr'))}</span></p>` : ''}</div></div>`);
  const row = (path, i, n, x) => `<li>${x}<div class="sst-x">${n > 1 ? mini(`up:${path}.${i}`, 'sst_up', 'up', !i) + mini(`dn:${path}.${i}`, 'sst_dn', 'down', i === n - 1) : ''}${mini(`rm:${path}.${i}`, 'sst_del', 'trash')}</div></li>`;
  const add = (act, label) => `<button type="button" class="btn ghost sm" data-act="${act}">${ic('plus', 16)}<span>${esc(t(label))}</span></button>`;
  $('fs').innerHTML = `<div class="sst-lang"><div class="snw-langs" role="group" aria-label="${esc(t('sst_lang'))}" id="lg"></div></div><p class="sst-lh">${esc(t('sst_lang_h'))}</p>${name}` + (T ? `
    ${box('book', 'sst_h_job', `<div class="snw-g2 sif-g0">${pick('subj', 'subj', 'sst_subj')}<div><span class="snw-lab">${esc(t('sst_hc'))}</span><p class="sst-hs">${hs.map(c => `<b>${esc(c)}</b>`).join('') || esc(t('sif_c_empty'))} <a class="snw-ln" href="#heads">${esc(t('sif_pv_edit'))}</a></p></div></div>
      <span class="snw-lab sst-mt">${esc(t('sst_cat'))}</span><div class="snw-kinds" role="radiogroup" aria-label="${esc(t('sst_cat'))}">${['high', 'first', 'second', 'spec', ''].map(k => `<label style="--c:var(--teal)"><input type="radio" name="cat" data-p="cat" value="${k}"${d.cat === k ? ' checked' : ''}><span>${esc(k ? word('cat', k) : t('sst_cat_0'))}</span></label>`).join('')}</div>
      <div class="sst-mt">${txt('pos', 'sst_pos', { hint: 'sst_pos_h' })}</div>`)}
    ${box('mail', 'sst_h_ct', inp('email', 'sif_email', { type: 'email', attr: 'maxlength="100"', hint: 'sst_email_h' }) + account(p), 'sst_ct_h')}
    ${box('grad', 'sst_h_edu', `<ol class="sst-rows">${d.edu.map((e, i) => row('edu', i, d.edu.length, `<div class="sst-edu">${inp(`edu.${i}.0`, 'sst_year', { attr: YEAR })}<div><label for="f_edu.${i}.2">${esc(t('sst_deg'))}</label><select id="f_edu.${i}.2" data-p="edu.${i}.2">${['ba', 'ma'].map(k => `<option value="${k}"${e[2] === k ? ' selected' : ''}>${esc(word('deg', k))}</option>`).join('')}</select></div>${pick(`edu.${i}.1`, 'uni', 'sst_uni', { cls: 'w' })}</div>`)).join('')}</ol>${add('add:edu', 'sst_edu_add')}
      <div class="snw-g2">${pick('spec', 'spec', 'sst_spec', { none: 'sst_cat_0' })}${inp('train', 'sst_train', { attr: YEAR })}</div>`)}
    ${box('award', 'sst_h_exp', `<div class="snw-g2 sif-g0">${inp('since', 'sst_since', { attr: YEAR, hint: 'sst_since_h' })}<div><span class="snw-lab">${esc(t('sst_join'))}</span><div class="sst-ymd">${inp('join.0', 'sst_y', { attr: YEAR })}${months('join.1', 'sst_m')}${inp('join.2', 'sst_d', { attr: DAY })}</div><small>${esc(t('sst_join_h'))}</small></div></div>
      <div class="snw-g2">${txt('prev', 'sst_prev')}${txt('prevwork', 'sst_prevwork')}</div>`)}
    ${box('gift', 'sst_h_bd', `<div class="sst-ymd dmy">${inp('bd.0', 'sst_d', { attr: DAY })}${months('bd.1', 'sst_m')}${inp('bd.2', 'sst_y', { attr: YEAR })}</div>`, 'sst_bd_h')}
    ${box('star', 'sst_h_ach', `${d.ach.length ? `<ol class="sst-rows">${d.ach.map((a, i) => row('ach', i, d.ach.length, `${txt(`ach.${i}.t`, '', { text: fill(t('sst_ach_n'), { n: i + 1 }), area: true, max: 300 })}${a.l.map((l, j) => `<div class="sst-lk">${inp(`ach.${i}.l.${j}.0`, 'sst_link', { attr: 'maxlength="300" placeholder="https://"' })}${txt(`ach.${i}.l.${j}.1`, 'sst_link_t', { max: 120 })}${mini(`rm:ach.${i}.l.${j}`, 'sst_del', 'x')}</div>`).join('')}<button type="button" class="snw-ln" data-act="link:${i}">${ic('plus', 14)} ${esc(t('sst_link_add'))}</button>`)).join('')}</ol>` : `<p class="snw-hint">${esc(t('sst_ach_none'))}</p>`}${add('add:ach', 'sst_ach_add')}`)}` : `
    ${box('stamp', 'sst_h_job', `<div class="snw-g2 sif-g0">${pick('role', 'role', 'sst_role', { hint: 'sst_role_h' })}<div><label for="f_t">${esc(t('sst_t'))}</label><select id="f_t" data-p="t"><option value="">${esc(t('sst_t_0'))}</option>${here('teacher').filter(x => x.slug === d.t || !here('staff').some(s => s.data.t === x.slug)).sort((a, b) => nameOf(a).localeCompare(nameOf(b))).map(x => `<option value="${esc(x.slug)}"${x.slug === d.t ? ' selected' : ''}>${esc(nameOf(x))}</option>`).join('')}</select></div></div>
      <span class="snw-lab sst-mt">${esc(t('sst_info'))}</span><ol class="sst-rows sst-info">${d.info.map((x, i) => row('info', i, d.info.length, txt(`info.${i}`, '', { text: `${i + 1}`, max: 300 }))).join('')}</ol>${add('add:info', 'sst_info_add')}`)}
    ${box('phone', 'sst_h_ct', `<div class="snw-g2 sif-g0">${inp('phone', 'sst_phone', { type: 'tel', attr: 'inputmode="tel" maxlength="24"' })}${inp('tg', '', { text: 'Telegram', pre: 't.me/', attr: 'spellcheck="false" maxlength="80"' })}</div><div class="sst-mt">${inp('email', 'sif_email', { type: 'email', attr: 'maxlength="100"', hint: 'sst_email_h' })}</div>${account(p)}`, 'sst_ct_h')}`)
    + (p ? `<div class="sst-end">${btn('bLeave', 'sst_leave', 'danger', 'logout')}</div>` : '');
  if (p) $('bLeave').onclick = () => leave(p);
  drawPhoto(); touched();
}
const account = (p) => { const a = p && (p.acc || (p.data.t && person(p.data.t)?.acc)); return p ? `<p class="sst-acc">${ic(a ? 'key' : 'user', 16)} <span>${esc(t(!a ? 'sst_acc_0' : a === 'blocked' ? 'sst_acc_x' : 'sst_acc_1'))}</span></p>` : ''; };
// languages: filled, half, empty (texts with a Karakalpak version only)
function texts() { const out = [], see = (v) => { if (Array.isArray(v) && v.length === 4 && v.every(x => typeof x === 'string')) out.push(v); else if (v && typeof v === 'object') Object.values(v).forEach(see); }; see(E.d); return out.filter(bare); }
function drawLangs() {
  const x = texts();
  $('lg').innerHTML = LG.map((l, i) => { const n = x.filter(v => v[i].trim()).length; return `<button type="button" data-act="lang:${i}" aria-selected="${i === FL}" aria-pressed="${i === FL}" class="${!x.length ? '' : n === x.length ? 'ok' : n ? 'half' : ''}"><i></i><span class="l">${esc(t('sif_' + l))}</span><span class="s" aria-hidden="true">${SHORT[i]}</span>${i ? '' : '<em>*</em>'}</button>`; }).join('');
  $('pl').innerHTML = LG.map((l, i) => `<button type="button" data-l="${i}" aria-pressed="${i === FL}" aria-label="${esc(t('sif_' + l))}">${SHORT[i]}</button>`).join('');
}
function onType(e) {
  const i = e.target, p = i.dataset.p; if (!p || i.type === 'radio' && !i.checked) return;
  put(p, i.value); i.removeAttribute('aria-invalid');
  if (p === 'cy') E.auto = false;
  if (p === 'la' && (E.auto || !E.d.cy)) { E.auto = true; $('f_cy').value = E.d.cy = cyr(i.value); }
  touched();
}
function onPick(e) {
  const p = e.target.dataset.pick; if (!p) return; const v = e.target.value;
  put(p, v === '+' ? four() : v); fields(); (v === '+' ? $(`f_${p}.${FL}`) : $('f_' + p))?.focus();
}
function onLeave(e) { const p = e.target.dataset?.p; if (p === 'phone') { e.target.value = E.d.phone = phoneTxt(e.target.value); } else if (p === 'tg') { e.target.value = E.d.tg = tgName(e.target.value); } else if (p === 'la' || p === 'cy') { e.target.value = E.d[p] = e.target.value.trim().replace(/\s+/g, ' '); } }
function onAct(e) {
  const b = e.target.closest('[data-act]'); if (!b) return; const [a, x] = b.dataset.act.split(':');
  if (a === 'lang') return lang(+x);
  if (a === 'photo') return $('file').click(); if (a === 'nophoto') { E.d.photo = 'none'; drawPhoto(); return touched(); } if (a === 'oldphoto') { E.d.photo = E.was.photo; drawPhoto(); return touched(); }
  let to = '';
  if (a === 'add') { E.d[x].push(x === 'edu' ? ['', '', 'ba'] : x === 'info' ? four() : { t: four(), l: [] }); const n = E.d[x].length - 1; to = x === 'edu' ? `f_edu.${n}.0` : x === 'info' ? `f_info.${n}.${FL}` : `f_ach.${n}.t.${FL}`; }
  else if (a === 'link') { E.d.ach[x].l.push(['', four()]); to = `f_ach.${x}.l.${E.d.ach[x].l.length - 1}.0`; }
  else { const k = x.split('.'), i = +k.pop(), l = at(k.join('.')); if (a === 'rm') l.splice(i, 1); else l.splice(a === 'up' ? i - 1 : i + 1, 0, l.splice(i, 1)[0]); }
  const y = scrollY; fields(); scrollTo(0, y); if (to) $(to)?.focus();
}
function touched() {
  const n = changes().length;
  $('nCh').textContent = n ? fill(t('sif_n'), { n }) : t('sif_same'); $('nCh').classList.toggle('on', !!n); $('bSave').disabled = !n || BUSY; if ($('bUndo')) $('bUndo').hidden = !n;
  drawLangs(); preview();
}
// Karakalpak Latin -> Cyrillic for names
function cyr(s) {
  const two = { sh: 'ш', ch: 'ч', ya: 'я', yu: 'ю', yo: 'ё', ye: 'е' }, one = { a: 'а', á: 'ә', b: 'б', v: 'в', g: 'г', ǵ: 'ғ', d: 'д', e: 'е', j: 'ж', z: 'з', i: 'и', ı: 'ы', y: 'й', k: 'к', q: 'қ', l: 'л', m: 'м', n: 'н', ń: 'ң', o: 'о', ó: 'ө', p: 'п', r: 'р', s: 'с', t: 'т', u: 'у', ú: 'ү', w: 'ў', f: 'ф', x: 'х', h: 'ҳ', c: 'ц' };
  return s.split(' ').map(w => { let o = '', i = 0; const l = w.replace(/İ/g, 'I').toLowerCase(); while (i < l.length) { const a = two[l.slice(i, i + 2)]; o += a || (one[l[i]] ?? (/[’‘']/.test(l[i]) ? '' : l[i])); i += a ? 2 : 1; } return /^\p{Lu}/u.test(w) ? o.charAt(0).toUpperCase() + o.slice(1) : o; }).join(' ');
}

/* ---------- photo ---------- */
const now = () => ({ slug: E.slug, kind: E.kind, data: E.d });
function drawPhoto(up) {
  const has = E.d.photo !== 'none' && (E.d.photo || E.slug);
  $('ph').innerHTML = `${face(now(), true)}${up ? `<p class="snw-up">${esc(t('sst_ph_up'))}</p>` : `<button type="button" class="btn ghost sm" data-act="photo">${ic('camera', 16)}<span>${esc(t(has ? 'sst_ph_new' : 'sst_ph_add'))}</span></button>
    ${has ? `<button type="button" class="snw-ln" data-act="nophoto">${esc(t('sst_ph_del'))}</button>` : ''}${!same(E.d.photo, E.was.photo) && E.slug ? `<button type="button" class="snw-ln" data-act="oldphoto">${esc(t('sst_ph_back'))}</button>` : ''}`}<input type="file" id="file" accept="image/*" hidden><small>${esc(t('sst_ph_h'))}</small>`;
  $('file').onchange = () => { const f = $('file').files[0]; if (f) crop(f); };
}
async function crop(f) {
  const e = E; let bmp; try { bmp = await createImageBitmap(f, { imageOrientation: 'from-image' }); } catch { return toast(t('sst_ph_bad'), 'err'); }
  // two cuts of one photo: the portrait (3:4) and the face (square). x, y = middle of the cut in the photo, w = its width
  const W = bmp.width, H = bmp.height, big = Math.min(W, H * .75), C = { p: { r: 4 / 3, max: big, w: big, x: W / 2, y: big * 2 / 3 }, s: { r: 1, max: Math.min(W, H), w: Math.min(big * .78, H), x: W / 2, y: big * .56 } };
  const keep = (c) => { c.w = Math.min(c.w, c.max); const h = c.w * c.r; c.x = Math.min(Math.max(c.x, c.w / 2), W - c.w / 2); c.y = Math.min(Math.max(c.y, h / 2), H - h / 2); };
  const paint = (cv, c) => { keep(c); const g = cv.getContext('2d'), h = c.w * c.r; g.fillStyle = '#fff'; g.fillRect(0, 0, cv.width, cv.height); g.imageSmoothingQuality = 'high'; g.drawImage(bmp, c.x - c.w / 2, c.y - h / 2, c.w, h, 0, 0, cv.width, cv.height); };
  const yes = await sheet(`<h2>${esc(t('sst_cr_h'))}</h2><p class="snw-hint">${esc(t('sst_cr_p'))}</p><div class="sst-crop">${[['p', 'big', 480, 640], ['s', 'face', 480, 480]].map(([k, l, w, h]) => `<figure><figcaption>${esc(t('sst_cr_' + l))}</figcaption><canvas id="cv_${k}" width="${w}" height="${h}" tabindex="0" aria-label="${esc(t('sst_cr_' + l))}"></canvas><label>${ic('image', 15)}<input type="range" id="rg_${k}" min="0" max="100" value="${Math.round((1 - (C[k].w / C[k].max - .2) / .8) * 100)}" aria-label="${esc(t('sst_cr_size'))}">${ic('image', 23)}</label></figure>`).join('')}</div><p class="sif-paper" id="crS" hidden>${ic('alert', 18)}<span>${esc(t('sst_cr_small'))}</span></p>`, t('sst_cr_ok'), { cls: 'sst-dlg-c', ready: () => {
    for (const k of ['p', 's']) {
      const c = C[k], cv = $('cv_' + k), draw = () => { paint(cv, c); $('crS').hidden = C.p.w >= 420; }; let from = null;
      cv.onpointerdown = (ev) => { cv.setPointerCapture(ev.pointerId); from = [ev.clientX, ev.clientY, c.x, c.y]; };
      cv.onpointermove = (ev) => { if (!from) return; const z = c.w / cv.clientWidth; c.x = from[2] - (ev.clientX - from[0]) * z; c.y = from[3] - (ev.clientY - from[1]) * z; draw(); };
      cv.onpointerup = cv.onpointercancel = () => { from = null; };
      cv.onkeydown = (ev) => { const m = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[ev.key]; if (m) { ev.preventDefault(); c.x -= m[0] * c.w * .03; c.y -= m[1] * c.w * .03; draw(); } };
      $('rg_' + k).oninput = (ev) => { c.w = c.max * (.2 + .8 * (1 - ev.target.value / 100)); draw(); }; draw();
    }
  } });
  if (!yes || E !== e) return bmp.close?.();
  const cut = (k, w, h, name) => { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; paint(cv, C[k]); return new Promise((ok, no) => cv.toBlob(b => (b ? ok(b) : no(new Error('image'))), 'image/jpeg', .88)).then(b => r2Upload(new File([b], name, { type: 'image/jpeg' }), { visibility: 'public', purpose: 'site', name })).then(r => r.public_url); };
  BUSY = true; drawPhoto(true); $('bSave').disabled = true;
  try { const [p, s] = await Promise.all([cut('p', 960, 1280, 'portrait.jpg'), cut('s', 480, 480, 'face.jpg')]); e.d.photo = { p, s }; } catch (x) { toast(niceError(x), 'err'); }
  BUSY = false; bmp.close?.(); if (E === e) { drawPhoto(); touched(); }
}

/* ---------- how it will look: the same blocks as a teacher's page of the website ---------- */
const PW = { t_since: ['Muǵallimlik etip kiyatır', 'Teaching since', 'O‘qituvchilik qilmoqda', 'Преподаёт с'], teacher: ['{s} muǵallimi', '{s} teacher', '{s} o‘qituvchisi', 'Учитель: {s}'] };
function preview() {
  if (!$('pv')) return; const d = E.d, x = typed(d), L4 = (k) => TR[k][LG[FL]], v4 = (v) => (v[FL] || v[0] || '').trim(), name = (FL === 3 ? d.cy : d.la).trim(), T = E.kind === 'teacher';
  const facts = [], f = (l, v) => { if (v) facts.push([l, v]); }, chip = (i, v, c = '') => v ? `<span class="${c}">${ic(i, 14)} ${esc(v)}</span>` : '';
  let mid = '';
  if (T) {
    const mon = (m) => MONTHS[LG[FL]][m - 1] || '', dmy = (y, m, n) => [n, m && mon(m), y].filter(Boolean).join(' ');
    f(L4('sst_spec'), word('spec', x.spec, FL)); f(PW.t_since[FL], d.since); f(L4('sst_join'), dmy(...d.join)); f(L4('sst_prev'), v4(d.prev)); f(L4('sst_prevwork'), v4(d.prevwork)); f(L4('sst_train'), d.train); f(L4('sst_h_bd'), d.bd[0] && d.bd[1] ? dmy(d.bd[2], d.bd[1], d.bd[0]) : '');
    mid = `${x.edu.length ? `<h4>${esc(L4('sst_h_edu'))}</h4><ul class="e">${x.edu.slice().sort((a, b) => a[0] - b[0]).map(e => `<li><i>${esc(e[0])}</i><span><b>${esc(word('uni', e[1], FL))}</b><small>${esc(word('deg', e[2], FL))}</small></span></li>`).join('')}</ul>` : ''}
      ${facts.length ? `<dl>${facts.map(([a, b]) => `<div><dt>${esc(a)}</dt><dd>${esc(b)}</dd></div>`).join('')}</dl>` : ''}
      ${x.ach.length ? `<h4>${esc(L4('sst_h_ach'))}</h4><ul class="a">${x.ach.map(a => `<li>${ic('award', 16)}<span>${esc(v4(a.t))}${a.l.map(l => ` <u>${esc(v4(l[1]))}</u>`).join('')}</span></li>`).join('')}</ul>` : ''}`;
  } else mid = x.info.length ? `<ul class="a">${x.info.map(v => `<li>${ic('check', 16)}<span>${esc(v4(v))}</span></li>`).join('')}</ul>` : '';
  const ct = [['phone', T ? '' : phoneTxt(d.phone)], ['send', T || !d.tg ? '' : '@' + tgName(d.tg)], ['mail', d.email.trim()]].filter(c => c[1]);
  $('pv').innerHTML = `<div class="sst-pv">${face({ ...now(), data: { ...d, la: name || '?' } }, true)}<h3>${esc(name || '…')}</h3><p class="c">${T ? chip('book', d.subj && word('subj', d.subj, FL) ? fill(PW.teacher[FL], { s: word('subj', d.subj, FL) }) : '') + chip('star', word('cat', d.cat, FL), 'g') + (E.slug ? headsOf(E.slug) : []).map(c => chip('users', fill(L4('sst_head_of'), { c }))).join('') + chip('star', v4(d.pos)) : chip('stamp', word('role', d.role, FL))}</p>
    ${ct.length ? `<ul class="t">${ct.map(([i, v]) => `<li>${ic(i, 15)}<span>${esc(v)}</span></li>`).join('')}</ul>` : ''}${mid}</div>`;
}

/* ---------- is it online ---------- */
async function look() {
  try { const r = await fetch('/portal/data/site-staff.json?t=' + Date.now(), { cache: 'no-store' }); ONLINE = r.ok ? await r.json() : null; } catch { ONLINE = null; }
  state(); if (!E && VIEW === 'teachers' && $('grid')) cards(); else if (!E && VIEW === 'staff' && !ORD && $('body')) viewStaff();
}
const isOn = (p) => !ONLINE?.people || ONLINE.people.some(x => x.slug === p.slug && x.rev === p.rev);
const allOn = () => !!ONLINE && ONLINE.n === S.n;
function state() {
  if (!$('state')) return; const p = E?.slug && person(E.slug), on = p ? isOn(p) : allOn(), k = !ONLINE && !PUSH || E && !p ? '' : on && (ONLINE) ? 'on' : PUSH === 'go' ? 'going' : PUSH === 'night' ? 'night' : ONLINE ? 'old' : '';
  $('state').innerHTML = `${k ? `<span class="sif-st sif-st-${k}">${ic(k === 'on' ? 'check' : k === 'going' ? 'globe' : 'clock', 16)} ${esc(t('sif_' + k))}</span>${k === 'old' ? `<button type="button" class="snw-ln" id="bPush">${esc(t('sif_send'))}</button>` : ''}` : ''}
    ${p ? `<span class="sif-by">${esc(p.by ? fill(t('sif_last'), { d: fmtDateTime(p.at), x: p.by }) : t('sif_first'))}</span><button type="button" class="snw-ln" id="bHist">${esc(t('sif_hist'))}</button>${k === 'on' ? `<a class="snw-out" href="${SITE_URL}${p.kind === 'staff' && !p.data.t ? 'leadership' : 'teachers'}/${esc(p.data.t || p.slug)}/" target="_blank" rel="noopener">${ic('globe', 16)} ${esc(t('sif_page'))}</a>` : ''}` : ''}`;
  if ($('bHist')) $('bHist').onclick = () => histDlg(p); if ($('bPush')) $('bPush').onclick = async (e) => { e.target.disabled = true; await push(); };
}
let WT = null;
async function push() { PUSH = await buildSite() ? 'go' : 'night'; state(); if (PUSH === 'go') watch(0); return PUSH === 'go'; }
// looks every 30 seconds, for 12 minutes at most
function watch(n) {
  clearTimeout(WT); if (n > 24) { PUSH = ''; return state(); }
  WT = setTimeout(async () => { await look(); if (allOn()) { PUSH = ''; state(); return toast(t('sif_online')); } watch(n + 1); }, 30000);
}
// starts the website build; false = could not (no key yet, no network): the nightly build does it
async function buildSite() {
  try {
    const { data: { session } } = await sb.auth.getSession();
    const r = await fetch(SUPABASE_URL + '/functions/v1/storage-monitor', { method: 'POST', headers: { 'Authorization': 'Bearer ' + session.access_token, 'apikey': SUPABASE_KEY, 'Content-Type': 'application/json' }, body: JSON.stringify({ action: 'build_site' }) });
    return r.ok && (await r.json()).ok === true;
  } catch { return false; }
}

/* ---------- save ---------- */
async function act(action, req, then, ok) {
  if (BUSY) return; BUSY = true; if ($('bSave')) $('bSave').disabled = true;
  try { const r = await desk(action, req); BUSY = false; then(r); const go5 = await push(); toast((ok ? (TR[ok] ? t(ok) : ok) + '. ' : '') + t(go5 ? 'sif_ok_5' : 'sif_ok_n').replace(/^[^.]*\. /, ok ? '' : '$&')); }
  catch (e) { console.warn(e); BUSY = false; if ($('bSave')) $('bSave').disabled = false; toast(oops(e), 'err'); if (e.st && E) wrong(e.st); }
}
// the field an error speaks about; a text without its Karakalpak version opens that language
function gap() {
  const bad = (path, v) => Array.isArray(v) && v.length === 4 && v.every(x => typeof x === 'string') ? (bare(v) && !v[0].trim() ? path : '') : v && typeof v === 'object' ? Object.entries(v).map(([k, x]) => bad(path ? path + '.' + k : k, x)).find(Boolean) || '' : '';
  return bad('', E.d);
}
function wrong(w) {
  document.body.classList.remove('snw-seeing'); $('bSee').querySelector('span').textContent = t('sif_pv_open');
  const g = gap(); if (g && FL) lang(0);
  const el = g ? $(`f_${g}.0`) : $('f_' + w) && !$(`f_${w}.${FL}`) ? $('f_' + w) : $(`f_${w}.${FL}`) || $(`f_${w}.0`) || $('form').querySelector(`[id^="f_${w}."]`) || (w === 'photo' ? $('ph').querySelector('button') : w === 'twice' ? $('f_la') : w === 'director' ? $('f_role') : null);
  if (el) { el.setAttribute('aria-invalid', 'true'); el.focus({ preventScroll: true }); el.scrollIntoView({ block: 'center' }); }
}
const diff = (c, h) => `<h2>${esc(t(h || 'sif_c_h'))}</h2><dl class="sif-diff sst-diff">${c.map(([a, b, n]) => `<div><dt>${esc(a)}</dt><dd>${b ? `<del><span class="sif-vh">${esc(t('sif_c_was'))}: </span>${esc(b)}</del>` : ''}<ins><span class="sif-vh">${esc(t('sif_c_now'))}: </span>${esc(n || t('sif_c_empty'))}</ins></dd></div>`).join('')}</dl>`;
async function save() {
  const c = changes(); if (!c.length || BUSY) return;
  if (gap()) { wrong('four'); return toast(t('sst_x_four'), 'err'); }
  const d = typed(E.d), need = E.kind === 'teacher' ? 'subj' : 'role'; if (!d.la.trim()) { wrong('la'); return toast(t('sst_x_la'), 'err'); } if (!d[need] || Array.isArray(d[need]) && !bare(d[need])) { wrong(need); return toast(t('sst_x_' + need), 'err'); }
  if (!await sheet(diff(c, E.slug ? '' : 'sst_c_new'), t('sif_save'))) return;
  const p = E.slug && person(E.slug);
  act('save', { slug: E.slug, kind: E.kind, rev: p ? p.rev : null, data: d }, (r) => { E = null; go('p-' + r.slug); }, p ? '' : fill(t('sst_ok_add'), { x: d.la.trim() }));
}

/* ---------- windows ---------- */
function sheet(html, ok, o = {}) {
  return new Promise((res) => {
    const g = document.createElement('dialog'); g.className = 'snw-dlg sif-dlg ' + (o.cls || ''); let v = false;
    g.innerHTML = `<form novalidate>${html}<div class="snw-end"><button type="button" class="btn ghost" data-x>${esc(ok ? t('cancel') : t('sif_close_b'))}</button>${ok ? `<button type="submit" class="btn${o.red ? ' sst-red' : ''}">${esc(ok)}</button>` : ''}</div></form>`;
    document.body.appendChild(g); g.showModal(); g.addEventListener('close', () => { g.remove(); res(v); });
    g.querySelector('[data-x]').onclick = () => g.close();
    g.querySelector('form').onsubmit = (e) => { e.preventDefault(); v = o.read ? o.read(g) : true; g.close(); };
    o.ready?.(g);
  });
}
async function leave(p) {
  const job = p.kind === 'staff' && p.data.t, hs = p.kind === 'teacher' ? headsOf(p.slug) : [], a = p.acc === 'teacher', x = nameOf(p);
  const v = await sheet(`<h2>${esc(fill(t(job ? 'sst_leave_r' : 'sst_leave_h'), { x }))}</h2><ul class="snw-chk">${(job ? ['r1', '3'] : ['1', '2', '3']).map(k => `<li class="ok">${ic('check')}<span>${esc(t('sst_leave_' + k))}</span></li>`).join('')}</ul>
      ${p.data.role === 'director' ? `<p class="sif-paper">${ic('alert', 18)}<span>${esc(t('sst_dir'))}</span></p>` : ''}
      <div class="sst-lv"><label for="lvOn">${esc(t('sst_on'))}</label><input type="date" id="lvOn" value="${today()}" max="${today()}">
      ${hs.map(c => `<label for="lv_${esc(c)}">${esc(fill(t('sst_who'), { c }))}</label><select id="lv_${esc(c)}" data-hc="${esc(c)}">${options('').replace(new RegExp(`<option value="${p.slug}">[^<]*</option>`), '')}</select>`).join('')}
      ${a ? `<label class="snw-sw"><input type="checkbox" id="lvAcc" checked><span><b>${esc(t('sst_close'))}</b><small>${esc(t('sst_close_h'))}</small></span></label>` : ''}</div>`, t('sst_leave'), { red: true,
    read: (g) => ({ on: g.querySelector('#lvOn').value, heads: Object.fromEntries([...g.querySelectorAll('[data-hc]')].map(s => [s.dataset.hc, s.value])), close: !!g.querySelector('#lvAcc')?.checked }) });
  if (v) act('leave', { slug: p.slug, rev: p.rev, ...v }, () => { E = null; go(VIEW); }, fill(t('sst_left_ok'), { x }));
}
async function histDlg(p) {
  let l; try { l = (await desk('log', { slug: p.slug })).log; } catch (e) { return toast(oops(e), 'err'); }
  const what = (x) => x.act === 'leave' ? fill(t('sst_left_on'), { d: dayOf(x.data.on) }) : x.act === 'back' ? t('sst_back_ok') : [x.data.la, x.data.subj ? word('subj', x.data.subj) : word('role', x.data.role)].filter(Boolean).join(' · ');
  let first = true;
  sheet(`<h2>${esc(t('sif_hist'))}</h2><p class="snw-hint">${esc(t('sif_hist_h'))}</p><ol class="snw-hist">${l.map((x, i) => { const cur = first && x.data.la; if (cur) first = false; return `<li><span><b>${esc(x.by || t('sif_hist_0'))}</b><small>${esc(fmtDateTime(x.at))} · ${esc(what(x))}</small></span>${cur ? `<em class="sif-cur">${esc(t('sif_hist_now'))}</em>` : x.data.la ? `<button type="button" class="btn ghost sm" data-h="${i}">${esc(t('sif_hist_use'))}</button>` : ''}</li>`; }).join('')}</ol>`, '', { ready: (g) => {
    g.querySelectorAll('[data-h]').forEach(b => { b.onclick = () => { E.d = shown({ data: l[+b.dataset.h].data }); g.close(); fields(); toast(t('sif_hist_ok')); }; });
  } });
}
