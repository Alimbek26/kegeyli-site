/* Kitap: Karakalpak Cyrillic → Latin, spelling of 2016 (KTL.latin). Plain JS, no page: tested in portal/tests/unit/kitap_latin_test.js.
   Rules checked against «Qaraqalpaq tiliniń imla sózligi» (Bilim, Nókis, 2017): no ye, wo, wó at the start of a word; ц = c; ч = ch; щ = sh; ъ and ь are dropped, е and о after them get y
   (объектив = obyektiv, батальон = batalyon). Only Karakalpak: Russian or Uzbek text needs other rules. */
(function (g) {
  'use strict';
  const M = { а: 'a', ә: 'á', б: 'b', в: 'v', г: 'g', ғ: 'ǵ', д: 'd', е: 'e', ё: 'yo', ж: 'j', з: 'z', и: 'i', й: 'y', к: 'k', қ: 'q', л: 'l', м: 'm', н: 'n', ң: 'ń', о: 'o', ө: 'ó', п: 'p', р: 'r', с: 's', т: 't', у: 'u', ү: 'ú', ў: 'w', ф: 'f', х: 'x', ҳ: 'h', ц: 'c', ч: 'ch', ш: 'sh', щ: 'sh', ъ: '', ы: 'ı', ь: '', э: 'e', ю: 'yu', я: 'ya', і: 'i' };   // і: old printed Roman numerals (ХІХ)
  const up = s => s === 'ı' ? 'Í' : s === 'i' ? 'I' : s.toUpperCase(), isUp = c => !!c && c !== c.toLowerCase();
  function word(w) {
    let o = '';
    for (let i = 0; i < w.length; i++) {
      const c = w[i], l = c.toLowerCase(), was = (w[i - 1] || '').toLowerCase(); let t = M[l]; if (t === undefined) { o += c; continue; }
      if ((was === 'ь' || was === 'ъ') && /[ео]/.test(l)) t = 'y' + t;
      if (isUp(c)) t = t.length < 2 ? up(t) : isUp(w[i + 1]) || (!w[i + 1] || !/\p{L}/u.test(w[i + 1])) && isUp(w[i - 1]) ? up(t) : up(t[0]) + t.slice(1);
      o += t;
    }
    return o;
  }
  const latin = s => String(s).normalize('NFC').replace(/[\p{L}\u0300-\u036f]+/gu, w => /[\u0400-\u04ff]/.test(w) ? word(w) : w);
  g.KTL = { latin };
})(typeof window === 'undefined' ? globalThis : window);
