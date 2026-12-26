// Karakalpak Cyrillic → Latin (files/kitap/latin.js). Run: node portal/tests/unit/kitap_latin_test.js
// Every pair was checked against the school spelling dictionary «Qaraqalpaq tiliniń imla sózligi» (2017) or its rules (§ 83, 84, 833-835).
require('../../../files/kitap/latin.js'); const { latin } = globalThis.KTL, assert = require('assert');
const P = `ел=el өз=óz оқыўшы=oqıwshı ағаш=aǵash жаңа=jańa үлкен=úlken ҳәм=hám хабар=xabar қыйын=qıyın ийис=iyis ямаса=yamasa июль=iyul бюджет=byudjet самолёт=samolyot район=rayon цемент=cement конституция=konstituciya цирк=cirk
почта=pochta чемпион=chempion щётка=shyotka борщ=borsh ящик=yashik помещик=pomeshik съезд=syezd объектив=obyektiv пьеса=pyesa батальон=batalyon почтальон=pochtalyon ателье=atelye дәрья=dárya дүнья=dúnya фольклор=folklor нефть=neft
поэзия=poeziya проект=proekt поезд=poezd экономика=ekonomika Сейдуллаева=Seydullaeva Еркин=Erkin Щербаков=Sherbakov Шымбай=Shımbay Ысқақ=Ísqaq Исмайыл=Ismayıl Юсупов=Yusupov
ШЫМБАЙ=SHÍMBAY АҚШ=AQSH БМШ=BMSH ЖАҢА=JAŃA ІХ=IX ХІХ=XIX`.split(/\s+/).map(x => x.split('='));
for (const [c, l] of P) assert.strictEqual(latin(c), l, c);
assert.strictEqual(latin('Ш. Сейтов, 1984-жыл: «Халқабад» (Windows, 5 км).'), 'Sh. Seytov, 1984-jıl: «Xalqabad» (Windows, 5 km).');
assert.strictEqual(latin('Qaraqalpaq ádebiyatı'), 'Qaraqalpaq ádebiyatı'); assert.strictEqual(latin('и\u0306ыл'), 'yıl'); assert.strictEqual(latin(''), '');
console.log('PASS', P.length + 4, 'checks');
