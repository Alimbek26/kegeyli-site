// The welcome card greets by the given name, whichever way round the name is written. Invented names only.
// Usage: node portal/tests/unit/greet_test.js
const fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, '../../dashboard.js'), 'utf8');
const m = src.match(/\/\/ >>> greetName[\s\S]*?\/\/ <<< greetName/);
if (!m) { console.log('FAIL greetName block not found in dashboard.js'); process.exit(1); }
const greetName = new Function(m[0] + '\nreturn greetName;')();
let fails = 0;
const eq = (input, want) => { const got = greetName(input); const ok = got === want; if (!ok) fails++; console.log((ok ? 'PASS ' : 'FAIL ') + JSON.stringify(input) + ' -> ' + JSON.stringify(got) + (ok ? '' : ' (wanted ' + JSON.stringify(want) + ')')); };
eq('Aybek Tolibaev', 'Aybek');                      // given name first
eq('Tolibaev Aybek', 'Aybek');                      // surname first
eq('Gulnara Seytova', 'Gulnara');
eq('Seytova Gulnara Bahadirovna', 'Gulnara');       // with a father's name
eq('Tolibaev Aybek Bahadir uli', 'Aybek');          // father's name in two words
eq('Seytova Gulnara Bahadir qızı', 'Gulnara');
eq('Айбек Толыбаев', 'Айбек');                      // Cyrillic
eq('Aybek Polat', 'Aybek Polat');                   // cannot tell: full name
eq('Tolibaev Seytov', 'Tolibaev Seytov');           // nothing left: full name
eq('Aybek', 'Aybek');
eq('  Aybek   Tolibaev ', 'Aybek');
eq('', ''); eq(null, '');
console.log(fails ? fails + ' FAILED' : 'ALL PASSED'); process.exit(fails ? 1 : 0);
