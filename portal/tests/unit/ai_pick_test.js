// How the phone worker reads the chosen option from a model's reply (pickAnswer in ai-worker.js). Invented replies only.
// Usage: node portal/tests/unit/ai_pick_test.js
const fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, '../../ai-worker.js'), 'utf8');
const m = src.match(/\/\/ >>> pickAnswer[\s\S]*?\/\/ <<< pickAnswer/);
if (!m) { console.log('FAIL pickAnswer block not found in ai-worker.js'); process.exit(1); }
const pickAnswer = new Function(m[0] + '\nreturn pickAnswer;')();
let fails = 0;
const eq = (text, n, want, why) => { const got = pickAnswer(text, n); const ok = got === want; if (!ok) fails++; console.log((ok ? 'PASS ' : 'FAIL ') + why + ' -> ' + got + (ok ? '' : ' (wanted ' + want + ')')); };
eq('2 + 5 = 7\n\nANSWER: B', 4, 1, 'the asked-for line');
eq('ANSWER: **C**', 4, 2, 'bold letter');
eq('First I thought ANSWER: A, but no.\nANSWER: D', 4, 3, 'last ANSWER line counts');
eq('Add this to 2: 2 + 5 = 7\n\nSo, the correct answer is B) 7.', 4, 1, 'no ANSWER line, "the answer is B) 7"');
eq('Therefore the answer is **C) 1548**', 4, 2, 'bold option in the sentence');
eq('The right choice is (A) 30°.', 4, 0, 'choice in brackets');
eq('So we pick option D).', 4, 3, '"option D)"');
eq('None of these match.\n\nANSWER: None of the above', 4, -1, 'none of the above');
eq('The correct answer is not listed among the options provided.', 4, -1, 'not listed');
eq('The answer is a number between 3 and 5.', 4, -1, 'the word "a" is not option A');
eq('ANSWER: BOTH', 4, -1, 'a word starting with B is not option B');
eq('ANSWER: E', 4, -1, 'letter beyond the options');
eq('Option A) 3316 is not divisible by 3. Option B) 4221 is odd.\n\nANSWER: C', 4, 2, 'ANSWER line wins over options discussed earlier');
eq('If we had to choose, it would be B) 3.\n\nANSWER: None of the above', 4, -1, 'an ANSWER line saying none is final');
eq('', 4, -1, 'empty reply');
console.log(fails ? fails + ' FAILED' : 'all passed');
process.exit(fails ? 1 : 0);
