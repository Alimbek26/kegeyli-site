// Proves portal/records.js normName() gives exactly the same key as SQL public.norm_name()
// for every name on the website. Usage: node tests/norm_check.js <file with "name<TAB>sqlkey" lines>
const fs = require('fs');
const vm = require('vm');
const ctx = { esc: (s) => s, t: (s) => s };
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(__dirname + '/../records.js', 'utf8') + '\nthis.normName = normName;', ctx);
let bad = 0, n = 0;
for (const line of fs.readFileSync(process.argv[2], 'utf8').split('\n')) {
  if (!line) continue;
  const [name, key] = line.split('\t'); n++;
  const js = ctx.normName(name);
  if (js !== (key || '')) { bad++; if (bad < 10) console.log('DIFF', JSON.stringify(name), 'sql=', key, 'js=', js); }
}
console.log(bad ? `FAIL  search keys differ for ${bad} of ${n} names` : `PASS  page and database build the same search key for all ${n} names`);
process.exit(bad ? 1 : 0);
