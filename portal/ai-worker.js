// Phone worker of the AI check (portal/ai-worker.html, sql/128-133). Stands apart from the portal login on purpose, like checkin.html:
// the phone is added in bank.html#ai with "Add a computer" (one-time code), then this page makes its own password and sends only its
// sha256 (qb_ai_enrol), exactly like the bridge program on the computers. Saved on the phone: localStorage aw-cfg {name, pw, model}, aw-lang.
// A small model runs inside Safari with WebLLM (WebGPU). It takes ONLY jobs of its own "web:" model through qb_ai_claim_web, and the
// database gives a phone only compulsory-part questions (the light work). The key never comes here: qb_ai_finish compares.
// Same question text and answer format as qb_bridge.py (solve()). The screen is kept on (Wake Lock) while it works; iPhone stops
// pages in the background, so an unfinished job simply goes back to the queue after 20 minutes.
// Commands from the portal: restart = reload this page; install/remove a model are for computers only (answered "not on a phone").
// Labels: TX below (4 languages). Styles: ai-worker.css (prefix aw-). Test: portal/tests/ui/check_ai_worker.py (fake model, fake database).
(() => {
  const SB = window.AW_SB || 'https://giktgjvhfsijthmogjna.supabase.co';
  const KEY = 'sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp';            // the portal's public key (same as the website and the bridge)
  const LIB = window.AW_LIB || 'https://cdn.jsdelivr.net/npm/@mlc-ai/web-llm@0.2.89/+esm';
  const VERSION = 'web-1.0', TICK = window.AW_TICK || 20000, LETTERS = 'ABCDEFGH';
  // job model name → WebLLM model id; size = what is downloaded once and kept by Safari
  const MODELS = {
    'web:qwen2.5-3b': { id: 'Qwen2.5-3B-Instruct-q4f16_1-MLC', gb: 2.5 },
    'web:qwen3-4b': { id: 'Qwen3-4B-q4f16_1-MLC', gb: 3.4 },
    'web:qwen2.5-1.5b': { id: 'Qwen2.5-1.5B-Instruct-q4f16_1-MLC', gb: 1.6 },
  };
  const L = (kaa, en, uz, ru) => ({ kaa, en, uz, ru });
  const TX = {
    title: L('JI tekseriwi · telefon', 'AI check · phone', 'SI tekshiruvi · telefon', 'Проверка ИИ · телефон'),
    sub: L('Bul telefon soraw bankınıń jeńil sorawların tekseredi.', 'This phone checks easy questions of the question bank.', 'Bu telefon savol bankining yengil savollarini tekshiradi.', 'Этот телефон проверяет лёгкие вопросы банка.'),
    loading: L('Júklenip atır…', 'Loading…', 'Yuklanmoqda…', 'Загрузка…'),
    nogpu: L('Bul brauzerde WebGPU joq.', 'This browser has no WebGPU.', 'Bu brauzerda WebGPU yo‘q.', 'В этом браузере нет WebGPU.'),
    nogpu_p: L('iPhone: iOS 26 hám Safari kerek. iOS 18 de: Sazlawlar → Safari → Qosımsha → Feature Flags → WebGPU qosıń, sońınan betti jańalań.', 'iPhone: needs iOS 26 and Safari. On iOS 18: Settings → Safari → Advanced → Feature Flags → turn on WebGPU, then reload this page.', 'iPhone: iOS 26 va Safari kerak. iOS 18 da: Sozlamalar → Safari → Qo‘shimcha → Feature Flags → WebGPU ni yoqing, keyin sahifani yangilang.', 'iPhone: нужен iOS 26 и Safari. На iOS 18: Настройки → Safari → Дополнения → Feature Flags → включите WebGPU и обновите страницу.'),
    setup: L('Telefondı qosıw', 'Add this phone', 'Telefonni qo‘shish', 'Добавить телефон'),
    setup_p: L('Portalda: Soraw bankı → JI tekseriwi → «Kompyuter qosıw» (atı, mısalı, iphone). Kórsetilgen bir mártelik kodtı usı jerge jazıń.', 'In the portal: Question bank → AI check → “Add a computer” (name it, for example, iphone). Type the one-time code it shows here.', 'Portalda: Savol banki → SI tekshiruvi → «Kompyuter qo‘shish» (nomi, masalan, iphone). Ko‘rsatilgan bir martalik kodni shu yerga yozing.', 'В портале: Банк вопросов → Проверка ИИ → «Добавить компьютер» (имя, например, iphone). Введите сюда показанный одноразовый код.'),
    code: L('Bir mártelik kod', 'One-time code', 'Bir martalik kod', 'Одноразовый код'),
    join: L('Qosıw', 'Add', 'Qo‘shish', 'Добавить'),
    badcode: L('Kod durıs emes yamasa waqtı ótken. Portalda jańa kod alıń.', 'The code is wrong or too old. Get a new one in the portal.', 'Kod noto‘g‘ri yoki muddati o‘tgan. Portalda yangi kod oling.', 'Код неверный или устарел. Получите новый в портале.'),
    joined: L('Qosıldı: {n}', 'Added as: {n}', 'Qo‘shildi: {n}', 'Добавлен как: {n}'),
    model: L('Model', 'Model', 'Model', 'Модель'),
    model_p: L('Portalda jumıs usı attaǵı model ushın qosılıwı kerek («Jumıs qosıw» → model: {m}). Model bir ret júklenedi ({gb} GB), sońınan telefonda saqlanadı.', 'In the portal, work must be added for this model name (“Add work” → model: {m}). The model is downloaded once ({gb} GB) and then kept on the phone.', 'Portalda ish shu nomdagi model uchun qo‘shilishi kerak («Ish qo‘shish» → model: {m}). Model bir marta yuklanadi ({gb} GB), keyin telefonda saqlanadi.', 'В портале работа должна быть добавлена для этой модели («Добавить работу» → модель: {m}). Модель скачивается один раз ({gb} ГБ) и хранится на телефоне.'),
    tip: L('Wi-Fi qosıp, telefondı zaryadqa qoyıń. Islep turǵanda ekran óshpeydi, telefon jılıydı — bul ádetiy jaǵday. Kesh hám tún ushın qolay.', 'Use Wi-Fi and keep the phone on the charger. The screen stays on while it works and the phone gets warm; that is normal. Best in the evening or at night.', 'Wi-Fi ni yoqing va telefonni quvvatga qo‘ying. Ishlayotganda ekran o‘chmaydi, telefon isiydi — bu odatiy. Kechqurun yoki tunda qulay.', 'Подключите Wi-Fi и поставьте телефон на зарядку. Во время работы экран не гаснет и телефон греется — это нормально. Лучше вечером или ночью.'),
    start: L('Islewdi baslaw', 'Start working', 'Ishni boshlash', 'Начать работу'),
    stop: L('Toqtatıw', 'Stop', 'To‘xtatish', 'Остановить'),
    forget: L('Bul telefondı umıtıw', 'Forget this phone', 'Bu telefonni unutish', 'Забыть этот телефон'),
    forget_q: L('Bul telefonnıń paroli óshiriledi. Qayta qosıw ushın portalda jańa kod kerek boladı. Dawam etiw kerek pe?', 'This phone’s password will be deleted. To add it again you will need a new code from the portal. Continue?', 'Bu telefonning paroli o‘chiriladi. Qayta qo‘shish uchun portalda yangi kod kerak bo‘ladi. Davom etilsinmi?', 'Пароль этого телефона будет удалён. Чтобы добавить снова, нужен новый код из портала. Продолжить?'),
    st_load: L('Model júklenip atır… {p}', 'Loading the model… {p}', 'Model yuklanmoqda… {p}', 'Загрузка модели… {p}'),
    st_wait: L('Jumıs kútip tur (gezekte usı model ushın soraw joq)', 'Waiting for work (no questions for this model in the queue)', 'Ish kutmoqda (navbatda bu model uchun savol yo‘q)', 'Ждёт работу (в очереди нет вопросов для этой модели)'),
    st_solve: L('Soraw № {q} sheshilip atır…', 'Solving question № {q}…', '№ {q} savol yechilmoqda…', 'Решается вопрос № {q}…'),
    st_paused: L('Portaldan toqtatılǵan', 'Paused from the portal', 'Portaldan to‘xtatilgan', 'Приостановлен из портала'),
    st_hours: L('Jumıs waqtı emes ({h})', 'Outside working hours ({h})', 'Ish vaqti emas ({h})', 'Вне рабочего времени ({h})'),
    st_off: L('Toqtatılǵan', 'Stopped', 'To‘xtatilgan', 'Остановлен'),
    st_net: L('Internet joq, qayta urınıladı…', 'No internet, trying again…', 'Internet yo‘q, qayta urinilmoqda…', 'Нет интернета, повтор…'),
    st_badpw: L('Portal bul telefondı tanımadı (óshirilgen bolıwı múmkin). «Bul telefondı umıtıw» basıp, jańa kod penen qosıń.', 'The portal no longer knows this phone (it may have been switched off). Press “Forget this phone” and add it again with a new code.', 'Portal bu telefonni tanimadi (o‘chirilgan bo‘lishi mumkin). «Bu telefonni unutish» ni bosib, yangi kod bilan qo‘shing.', 'Портал не узнаёт этот телефон (возможно, отключён). Нажмите «Забыть этот телефон» и добавьте снова с новым кодом.'),
    st_err: L('Model qátesi: {e}', 'Model error: {e}', 'Model xatosi: {e}', 'Ошибка модели: {e}'),
    done: L('Tekserildi', 'Checked', 'Tekshirildi', 'Проверено'),
    speed: L('token/s', 'tokens/s', 'token/s', 'токенов/с'),
    keepon: L('Ekrandı óshirmeń hám bul betten shıqpań: iPhone fonda betti toqtatadı.', 'Keep the screen on and stay on this page: iPhone stops pages in the background.', 'Ekranni o‘chirmang va bu sahifadan chiqmang: iPhone fonda sahifani to‘xtatadi.', 'Не выключайте экран и не уходите со страницы: iPhone останавливает страницы в фоне.'),
    log: L('Sońǵı sorawlar', 'Last questions', 'Oxirgi savollar', 'Последние вопросы'),
    noans: L('juwapsız', 'no answer', 'javobsiz', 'без ответа'),
    back: L('JI tekseriwine qaytıw', 'Back to the AI check', 'SI tekshiruviga qaytish', 'Назад к проверке ИИ'),
    crashed: L('Aldınǵı ret model júklengende bet jabılıp qaldı: {m} bul telefon ushın úlken. Kishi model tańlandı: {n}. «Islewdi baslaw» basıń.', 'Last time the page closed while the model was loading: {m} is too big for this phone. A smaller model was chosen: {n}. Press “Start working”.', 'Oldingi safar model yuklanayotganda sahifa yopilib qoldi: {m} bu telefon uchun katta. Kichikroq model tanlandi: {n}. «Ishni boshlash» ni bosing.', 'В прошлый раз страница закрылась при загрузке модели: {m} слишком большая для этого телефона. Выбрана модель меньше: {n}. Нажмите «Начать работу».'),
    crashed_all: L('Eń kishi model de bul telefonda júklenbedi. Telefon jumısshısı bul telefonda islemeydi; tekseriwdi kompyuterler orınlaydı.', 'Even the smallest model did not load on this phone. The phone worker cannot run here; the computers will do the checking.', 'Eng kichik model ham bu telefonda yuklanmadi. Telefon ishchisi bu telefonda ishlamaydi; tekshiruvni kompyuterlar bajaradi.', 'Даже самая маленькая модель не загрузилась на этом телефоне. Телефон-исполнитель здесь не работает; проверку сделают компьютеры.'),
    toobig: L('bul telefon ushın úlken', 'too big for this phone', 'bu telefon uchun katta', 'слишком большая для этого телефона'),
    nophone: L('telefonda joq', 'not on a phone', 'telefonda yo‘q', 'не на телефоне'),
  };
  const $ = (id) => document.getElementById(id);
  const store = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch {} return null; };
  let lang = store('aw-lang') || store('portal-lang') || 'kaa'; if (!TX.title[lang]) lang = 'kaa';
  const t = (k, p) => { let s = (TX[k] || {})[lang] || (TX[k] || {}).en || k; for (const [a, b] of Object.entries(p || {})) s = s.split('{' + a + '}').join(b); return s; };
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const cfg = () => { try { return JSON.parse(store('aw-cfg') || 'null'); } catch { return null; } };
  const save = (c) => store('aw-cfg', c ? JSON.stringify(c) : null);
  // Crash while loading: iPhone closes a page that takes too much memory (white screen) and no code runs then. So a mark is
  // written before the load (aw-loading = model name) and taken away when the load ends or the page is left normally (pagehide).
  // A mark found at the next start = that model crashed: it goes on the list aw-toobig and the smallest model is chosen.
  const tooBig = () => { try { return JSON.parse(store('aw-toobig') || '[]'); } catch { return []; } };
  let crashNote = '';
  (() => {
    const was = store('aw-loading'); if (!was) return;
    store('aw-loading', null);
    const big = [...new Set([...tooBig(), was])]; store('aw-toobig', JSON.stringify(big));
    const left = Object.keys(MODELS).filter((k) => !big.includes(k) && MODELS[k].gb < ((MODELS[was] || {}).gb || 99)).sort((a, b) => MODELS[a].gb - MODELS[b].gb);
    const c = cfg();
    if (!left.length) { crashNote = 'crashed_all'; return; }
    if (c) save({ ...c, model: left[0] });
    crashNote = ['crashed', { m: was, n: left[0] }];
  })();
  window.addEventListener('pagehide', () => store('aw-loading', null));

  async function rpc(name, body) {
    const r = await fetch(SB + '/rest/v1/rpc/' + name, { method: 'POST', headers: { apikey: KEY, 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    const txt = await r.text();
    if (!r.ok) { const e = new Error((() => { try { return JSON.parse(txt).message; } catch { return txt; } })() || ('HTTP ' + r.status)); e.status = r.status; throw e; }
    return txt ? JSON.parse(txt) : null;
  }
  const hex = (buf) => [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('');
  const sha256 = async (s) => hex(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)));

  const S = { state: 'idle', run: false, engine: null, engineId: '', paused: false, settings: {}, lastHello: 0, done: 0, tokS: null, status: '', lock: null, log: [], badpw: false };
  const hasGpu = () => !!navigator.gpu;
  function inHours() {
    const m = /^(\d\d)-(\d\d)$/.exec(S.settings.hours || ''); if (!m) return true;
    const a = +m[1], b = +m[2], now = new Date().getHours();
    return a < b ? (a <= now && now < b) : (now >= a || now < b);
  }

  // ---------- drawing ----------
  function draw() {
    document.documentElement.lang = lang; $('awLang').value = lang;
    document.querySelectorAll('[data-t]').forEach((el) => { el.textContent = t(el.dataset.t); });
    const c = cfg(), box = $('awBox');
    if (!hasGpu()) { box.innerHTML = `<h2>${esc(t('nogpu'))}</h2><p>${esc(t('nogpu_p'))}</p>`; return; }
    if (!c) {
      box.innerHTML = `<h2>${esc(t('setup'))}</h2><p class="aw-muted">${esc(t('setup_p'))}</p>
        <form id="awJoin" class="aw-join"><label>${esc(t('code'))}<input name="code" autocomplete="one-time-code" autocapitalize="characters" spellcheck="false" maxlength="20" required></label>
        <button class="aw-btn" type="submit">${esc(t('join'))}</button></form><p class="aw-err" id="awErr" role="alert"></p>`;
      $('awJoin').onsubmit = join; return;
    }
    const m = MODELS[c.model] ? c.model : 'web:qwen2.5-1.5b';
    box.innerHTML = `<p class="aw-name"><b>${esc(c.name)}</b><span class="aw-dot${S.run ? ' on' : ''}"></span><span id="awSt" class="aw-muted">${esc(S.status || t('st_off'))}</span></p>
      <div class="aw-nums"><span><b id="awDone">${S.done}</b><small>${esc(t('done'))}</small></span><span><b id="awSpeed">${S.tokS ?? '—'}</b><small>${esc(t('speed'))}</small></span></div>
      <label class="aw-model">${esc(t('model'))}<select id="awModel"${S.run ? ' disabled' : ''}>${Object.entries(MODELS).map(([k, v]) => `<option value="${k}"${k === m ? ' selected' : ''}>${k} · ${v.gb} GB${tooBig().includes(k) ? ' · ' + esc(t('toobig')) : ''}</option>`).join('')}</select></label>
      <p class="aw-muted aw-small">${esc(t('model_p', { m, gb: MODELS[m].gb }))}</p>
      ${crashNote ? `<p class="aw-warn" id="awCrash" role="alert">${esc(Array.isArray(crashNote) ? t(crashNote[0], crashNote[1]) : t(crashNote))}</p>` : ''}
      <p class="aw-tip">${esc(S.run ? t('keepon') : t('tip'))}</p>
      <div class="aw-acts">${S.run ? `<button class="aw-btn ghost" id="awStop" type="button">${esc(t('stop'))}</button>` : `<button class="aw-btn" id="awStart" type="button">${esc(t('start'))}</button>`}
        ${S.run ? '' : `<button class="aw-link" id="awForget" type="button">${esc(t('forget'))}</button>`}</div>`;
    const sel = $('awModel'); if (sel) sel.onchange = () => { save({ ...cfg(), model: sel.value }); draw(); S.lastHello = 0; report(S.state); };
    if ($('awStart')) $('awStart').onclick = start;
    if ($('awStop')) $('awStop').onclick = () => stop(t('st_off'));
    if ($('awForget')) $('awForget').onclick = () => { if (confirm(t('forget_q'))) { save(null); draw(); } };
    drawLog();
  }
  function status(s) { S.status = s; const el = $('awSt'); if (el) el.textContent = s; }
  function drawLog() {
    $('awLogBox').hidden = !S.log.length;
    $('awLog').innerHTML = S.log.map((x) => `<li><b>№ ${x.q}</b> <span>${x.a == null ? esc(t('noans')) : LETTERS[x.a]}</span> <small>${x.s} s</small></li>`).join('');
    if ($('awDone')) $('awDone').textContent = S.done;
    if ($('awSpeed')) $('awSpeed').textContent = S.tokS ?? '—';
  }

  async function join(e) {
    e.preventDefault();
    const code = e.target.code.value.trim().toUpperCase(), btn = e.target.querySelector('button');
    btn.disabled = true; $('awErr').textContent = '';
    try {
      const pw = hex(crypto.getRandomValues(new Uint8Array(32)));
      const name = await rpc('qb_ai_enrol', { p_code: code, p_hash: await sha256(pw) });
      save({ name, pw, model: 'web:qwen2.5-1.5b' }); draw(); status(t('joined', { n: name })); S.lastHello = 0; report('idle');
    } catch (err) { $('awErr').textContent = /code not valid/.test(err.message) ? t('badcode') : err.message; btn.disabled = false; }
  }

  // ---------- working ----------
  async function wake() { try { if (S.run && navigator.wakeLock && document.visibilityState === 'visible') S.lock = await navigator.wakeLock.request('screen'); } catch {} }
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible' && S.run) { wake(); S.lastHello = 0; } });

  async function start() {
    const c = cfg(); if (!c) return;
    const no = S.no = (S.no || 0) + 1; S.run = true; S.badpw = false; crashNote = ''; draw(); wake();
    const m = MODELS[c.model] || MODELS['web:qwen2.5-1.5b'];
    try {
      if (!S.engine || S.engineId !== m.id) {
        status(t('st_load', { p: '' })); report('loading');
        const webllm = await import(LIB);
        store('aw-loading', c.model);
        try { S.engine = await webllm.CreateMLCEngine(m.id, { initProgressCallback: (p) => status(t('st_load', { p: Math.round((p.progress || 0) * 100) + '%' })) }); }
        finally { store('aw-loading', null); }
        S.engineId = m.id;
        if (tooBig().includes(c.model)) store('aw-toobig', JSON.stringify(tooBig().filter((k) => k !== c.model)));   // it loaded after all
      }
    } catch (err) { stop(t('st_err', { e: String(err.message || err).slice(0, 160) })); report('stopped'); return; }
    loop(no);
  }
  function stop(msg) { if (S.state !== 'stopped' && !S.badpw) report('stopped'); S.run = false; try { S.lock && S.lock.release(); } catch {} S.lock = null; S.status = msg; draw(); }
  const sleep = (ms) => new Promise((ok) => setTimeout(ok, ms));

  async function hello() {
    const c = cfg();
    const r = await rpc('qb_ai_hello', { p_token: c.pw, p_info: { kind: 'web', version: VERSION, os: (navigator.platform || '') + ' · ' + (navigator.userAgent.match(/OS [\d_]+|Version\/[\d.]+/g) || []).join(' '),
      ram_gb: navigator.deviceMemory || null, models: [{ name: c.model, gb: (MODELS[c.model] || {}).gb || null }], hours: S.settings.hours || '', in_hours: inHours(),
      state: S.state, toobig: tooBig() } });
    S.paused = !!r.paused; S.settings = r.settings || {}; S.lastHello = Date.now();
    for (const k of r.commands || []) {
      if (k.cmd === 'restart') { await rpc('qb_ai_cmd_done', { p_token: c.pw, p_id: k.id, p_ok: true, p_result: 'page reloaded' }); setTimeout(() => location.reload(), 300); S.run = false; return; }
      await rpc('qb_ai_cmd_done', { p_token: c.pw, p_id: k.id, p_ok: false, p_result: t('nophone') });
    }
  }

  // the phone's state in the portal (idle | loading | waiting | solving | paused | hours | stopped | crashed): sent at once when it
  // changes, so the portal knows the phone and its model as soon as the page is open, even if the model load then crashes
  function report(state) {
    if (!cfg()) return;
    const changed = state !== S.state; S.state = state;
    if (!changed && Date.now() - S.lastHello < TICK) return;
    hello().catch((e) => { if (/bad token/.test(e.message) && !S.run) status(t('st_badpw')); });
  }

  // >>> pickAnswer (tested in portal/tests/unit/ai_pick_test.js)
  // The chosen option (0 = A) or -1. First the asked-for line "ANSWER: B" (the last one counts). Small models often forget that line and
  // end with "the correct answer is B) 7" instead, so then (only when there is no "ANSWER:" line at all) the end of the reply is read for "answer/option/choice … B)"; the ")" is needed,
  // so "the answer is a number" or "none of the above" never count. A letter beyond the options counts as no answer.
  function pickAnswer(text, n) {
    const L = 'ABCDEFGH', up = String(text || '').toUpperCase();
    let m = [...up.matchAll(/ANSWER:\s*\**\s*\(?([A-H])(?![A-Z])/g)];
    if (!m.length && !/ANSWER:/.test(up)) m = [...up.slice(-400).matchAll(/\b(?:ANSWER|OPTION|CHOICE)\b[^A-Z\n]{0,12}(?:IS\b[^A-Z\n]{0,6})?(?:OPTION\s*)?\**\(?([A-H])\)/g)];
    const k = m.length ? L.indexOf(m[m.length - 1][1]) : -1;
    return k >= 0 && k < (n || L.length) ? k : -1;
  }
  // <<< pickAnswer

  async function solve(job) {
    const opts = (job.options || []).map((o, i) => `${LETTERS[i]}) ${o}`).join('\n');
    const prompt = `${job.prompt}\n\n${opts}\n\nSolve carefully. Exactly one option is correct. End your reply with a final line in the form: ANSWER: <letter>`;
    const t0 = performance.now();
    const res = await S.engine.chat.completions.create({ messages: [{ role: 'user', content: prompt }], temperature: 0.2, max_tokens: Math.min(job.max_tokens || 3000, 3000) });
    const text = (res.choices && res.choices[0] && res.choices[0].message && res.choices[0].message.content) || '';
    const k = pickAnswer(text, (job.options || []).length);
    const secs = Math.round((performance.now() - t0) / 100) / 10, tokens = (res.usage && res.usage.completion_tokens) || 0;
    return { p_job_id: job.job_id, p_answer: k >= 0 && k < (job.options || []).length ? k : null, p_reply: text, p_seconds: secs, p_tokens: tokens };
  }

  async function loop(no) {                          // no = this start: an older loop still on its question ends by itself after Stop + Start
    const c = cfg(), on = () => S.run && S.no === no;
    while (on()) {
      try {
        if (Date.now() - S.lastHello > TICK) await hello();
        if (!on()) break;
        if (S.paused) { report('paused'); status(t('st_paused')); await sleep(TICK); continue; }
        if (!inHours()) { report('hours'); status(t('st_hours', { h: S.settings.hours })); await sleep(TICK); continue; }
        const jobs = await rpc('qb_ai_claim_web', { p_token: c.pw, p_model: c.model, p_n: 1 });
        if (!jobs || !jobs.length) { report('waiting'); status(t('st_wait')); await sleep(TICK); continue; }
        for (const job of jobs) {
          if (!on()) break;
          report('solving'); status(t('st_solve', { q: job.question_id }));
          let out;
          try { out = await solve(job); }
          catch (err) { out = { p_job_id: job.job_id, p_answer: null, p_reply: '', p_seconds: 0, p_tokens: 0, p_error: String(err.message || err).slice(0, 500) }; }
          for (let i = 0; i < 5; i++) { try { await rpc('qb_ai_finish', { p_token: c.pw, p_error: null, ...out }); break; } catch (e) { if (e.status && e.status < 500) break; await sleep(5000); } }
          if (!out.p_error) {
            S.done++; if (out.p_seconds > 0 && out.p_tokens) S.tokS = Math.round(10 * out.p_tokens / out.p_seconds) / 10;
            S.log.unshift({ q: job.question_id, a: out.p_answer, s: out.p_seconds }); S.log = S.log.slice(0, 8); drawLog();
          }
        }
      } catch (err) {
        if (/bad token/.test(err.message)) { S.badpw = true; stop(t('st_badpw')); return; }
        status(t('st_net')); await sleep(10000);
      }
    }
  }

  $('awLang').onchange = (e) => { lang = e.target.value; store('aw-lang', lang); draw(); };
  window.AWX = { state: () => ({ run: S.run, done: S.done, status: S.status, paused: S.paused, log: S.log }), stop: () => stop(t('st_off')) };
  draw();
  if (cfg() && hasGpu()) { S.state = ''; report(crashNote ? 'crashed' : 'idle'); }
})();
