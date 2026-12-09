/* Certificate desk: requests from the website counsellor course (kegeyliqm.uz/course/test/).
   Lists new requests (course_cert_requests_list, portal/sql/67-course-certs.sql) above the desk for its admins.
   "Make certificate" fills the form with the "course" template; saving it marks the request as issued with the
   new certificate number. "Reject" closes a request. Styles: cqd- (desk.css). Loaded after desk.js. */
(function () {
  var box = document.getElementById("cq-req"); if (!box) return;
  var I = {kaa: 0, en: 1, uz: 2, ru: 3};
  var W = {
    h: ["📘 Kurs sertifikatına arzalar", "📘 Course certificate requests", "📘 Kurs sertifikatiga arizalar", "📘 Запросы на сертификат курса"],
    p: ["Veb-saytta 1-modul testin tapsırǵanlar. Arzanı tekserip, sertifikat jasań — saqlaǵannan keyin arza «berildi» bolıp belgilenedi. Sertifikattı adamǵa ózi jazǵan baylanıs arqalı jiberiń.",
        "People who passed the Module 1 test on the website. Check the request and make the certificate — saving it marks the request as issued. Send the certificate to the contact they gave.",
        "Veb-saytda 1-modul testini topshirganlar. Arizani tekshirib, sertifikat yarating — saqlagandan keyin ariza «berildi» deb belgilanadi. Sertifikatni ko‘rsatilgan aloqa orqali yuboring.",
        "Сдавшие тест модуля 1 на сайте. Проверьте запрос и создайте сертификат — после сохранения запрос отметится как выданный. Отправьте сертификат по указанному контакту."],
    make: ["Sertifikat jasaw", "Make certificate", "Sertifikat yaratish", "Создать сертификат"],
    rej: ["Biykarlaw", "Reject", "Rad etish", "Отклонить"],
    rej_q: ["Bul arzanı biykarlaysız ba? Sebebin jazıń (májbúriy emes):", "Reject this request? Reason (optional):", "Bu arizani rad etasizmi? Sababini yozing (majburiy emas):", "Отклонить запрос? Причина (необязательно):"],
    done: ["Arza «berildi» dep belgilendi: {id}", "Request marked as issued: {id}", "Ariza «berildi» deb belgilandi: {id}", "Запрос отмечен как выданный: {id}"],
    rejd: ["Arza biykarlandı", "Request rejected", "Ariza rad etildi", "Запрос отклонён"],
    filled: ["Forma toltırıldı — tekserip, «Saqlaw» basıń.", "Form filled in — check it and press Save.", "Forma to‘ldirildi — tekshirib, «Saqlash» ni bosing.", "Форма заполнена — проверьте и нажмите «Сохранить»."],
    score: ["Test", "Test", "Test", "Тест"],
    lang: ["Til", "Language", "Til", "Язык"],
    show: ["Kórsetiw", "Show", "Ko‘rsatish", "Показать"],
    hide: ["Jasırıw", "Hide", "Yashirish", "Скрыть"],
    none: ["Házirshe sertifikat arzası joq (sertifikat pútkil kurs juwmaqlanǵannan keyin soraladı).", "No certificate requests yet (people can ask only after the whole course is finished).", "Hozircha sertifikat so‘rovi yo‘q (sertifikat butun kurs tugagandan keyin so‘raladi).", "Запросов пока нет (сертификат можно запросить только после всего курса)."],
    rec: ["Saqlanǵan modul nátiyjeleri: {n}", "Saved module results: {n}", "Saqlangan modul natijalari: {n}", "Сохранённые результаты модулей: {n}"],
    mods: ["Modullar", "Modules", "Modullar", "Модули"]
  };
  var ROLE = {counsellor: ["Másláhátshi", "Counsellor", "Maslahatchi", "Консультант"], teacher: ["Muǵallim", "Teacher", "O‘qituvchi", "Учитель"],
    leader: ["Mektep basshısı", "School leader", "Maktab rahbari", "Руководитель"], student: ["Oqıwshı", "Student", "O‘quvchi", "Ученик"],
    parent: ["Ata-ana", "Parent", "Ota-ona", "Родитель"], other: ["Basqa", "Other", "Boshqa", "Другое"]};
  // the course name that goes into the "course" template's reason ("… the ___ course")
  var COURSE = ["Xalıqaralıq bilim ekosisteması hám kolledj másláhátshiligi (1-modul)", "International Education Ecosystem & College Counselling (Module 1)",
    "Xalqaro ta’lim ekotizimi va kollej maslahatchiligi (1-modul)", "Международная образовательная экосистема и школьное консультирование (модуль 1)"];
  var H = function () { return window.DESK_HOOK || {}; };
  var li = function () { return I[(H().ui && H().ui()) || "kaa"] || 0; };
  var w = function (k, v) { var s = W[k][li()]; Object.keys(v || {}).forEach(function (x) { s = s.split("{" + x + "}").join(v[x]); }); return s; };
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]; }); };
  var ROWS = [], REC = [], open = true;
  function toast(m, k) { if (H().toast) H().toast(m, k); }
  function draw() {
    if (!ROWS.length && !REC.length) { box.hidden = true; return; }
    box.hidden = false;
    var mods = function (m) { return m ? Object.keys(m).sort().map(function (k) { return k.toUpperCase() + " " + m[k]; }).join(", ") : ""; };
    var rec = REC.length ? '<details class="cqd-rec"><summary>' + esc(w("rec", {n: REC.length})) + "</summary><table class=\"bt\">" + REC.map(function (r) {
        return "<tr><td>" + esc(String(r.module || "").toUpperCase()) + "</td><td><b>" + esc(r.name) + "</b></td><td>" + r.score + "/" + r.total + "</td><td>" + esc([r.org, r.city].filter(Boolean).join(", ")) + "</td><td>" + esc(r.contact) + "</td><td>" + esc(String(r.at || "").slice(0, 10)) + "</td></tr>";
      }).join("") + "</table></details>" : "";
    box.innerHTML = '<div class="cqd-h"><b>' + esc(w("h")) + ' <span class="cqd-n">' + ROWS.length + '</span></b><button type="button" class="btn alt sm" id="cqd-tg">' + esc(w(open ? "hide" : "show")) + "</button></div>" +
      (open ? '<p class="cqd-p">' + esc(w(ROWS.length ? "p" : "none")) + "</p>" + ROWS.map(function (r, n) {
        var d = String(r.at || "").slice(0, 10), role = (ROLE[r.role] || ROLE.other)[li()];
        return '<div class="cqd-r"><div><b>' + esc(r.name) + "</b><small>" + esc([role, r.org, r.city].filter(Boolean).join(" · ")) + "</small>" +
          "<small>" + esc(r.contact) + " · " + esc(w("mods")) + ": " + esc(mods(r.modules)) + " · " + esc(w("lang")) + " " + esc(r.lang) + " · " + esc(d) + "</small></div>" +
          '<div class="cqd-a"><button type="button" class="btn sm" data-make="' + n + '">' + esc(w("make")) + '</button><button type="button" class="btn alt sm" data-rej="' + n + '">' + esc(w("rej")) + "</button></div></div>";
      }).join("") + rec : "");
    box.querySelector("#cqd-tg").onclick = function () { open = !open; draw(); };
    box.querySelectorAll("[data-make]").forEach(function (b) { b.onclick = function () {
      var r = ROWS[+b.dataset.make];
      if (!H().fill) return;
      H().fill({id: r.id, name: r.name, lang: r.lang, course: COURSE[I[r.lang] || 0], notes: "Kurs arzası #" + r.id + " · " + r.contact});
      toast(w("filled"), "ok");
    }; });
    box.querySelectorAll("[data-rej]").forEach(function (b) { b.onclick = function () {
      var r = ROWS[+b.dataset.rej], note = window.prompt(w("rej_q"), "");
      if (note === null) return;
      sb.rpc("course_cert_request_set", {p_id: r.id, p_status: "rejected", p_cert_id: null, p_note: note}).then(function (x) {
        if (x.error) throw x.error; toast(w("rejd"), "ok"); load();
      }).catch(function (e) { toast(e.message, "bad"); });
    }; });
  }
  function load() {
    return Promise.all([sb.rpc("course_cert_requests_list", {p_status: "new"}), sb.rpc("course_cert_requests_list", {p_status: "recorded"})]).then(function (x) {
      if (x[0].error) throw x[0].error; ROWS = x[0].data || []; REC = (x[1] && x[1].data) || []; draw();
    }).catch(function () { ROWS = []; REC = []; draw(); });   // not a desk admin, or 67 not run yet: show nothing
  }
  window.DESK_HOOK = Object.assign(window.DESK_HOOK || {}, {
    issued: function (reqId, certId) {
      sb.rpc("course_cert_request_set", {p_id: reqId, p_status: "issued", p_cert_id: certId, p_note: null}).then(function (x) {
        if (x.error) throw x.error; toast(w("done", {id: certId}), "ok"); load();
      }).catch(function (e) { toast(e.message, "bad"); });
    }
  });
  (window.DESK_READY || Promise.resolve(null)).then(function (me) {
    if (!me || typeof sb == "undefined") return;
    // wait for the desk to set itself up (it defines DESK_HOOK.fill), then load
    setTimeout(function () { load(); if (/#course/.test(location.hash)) box.scrollIntoView(); }, 600);
    document.getElementById("ui-lang").addEventListener("change", function () { setTimeout(draw, 50); });
  });
})();
