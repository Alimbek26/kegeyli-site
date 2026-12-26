"""One page to try the recommendation letter helper with an invented student, without the portal or its database.
Uses the REAL files (letters-help.js/.css/-i18n.js, style.css, and the prompts between the markers in functions/letter-helper/index.ts).
The database rules are copied in small in FAKE below (the real ones: sql/209). Letters are written by the viewer's own Claude
(artifact capability "sample"). Usage: python3 portal/tests/tools/letter_helper_preview.py out.html"""
import json, os, re, subprocess, sys
P = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
rd = lambda f: open(os.path.join(P, f), encoding='utf-8').read()
cfg = rd('config.js')
def fn(name):
    a = cfg.index(f'function {name}('); return cfg[a:cfg.index('\n}\n', a) + 3]
def const(name):
    a = cfg.index(f'const {name} = {{'); return cfg[a:cfg.index('\n};\n', a) + 4]
ts = rd('functions/letter-helper/index.ts')
block = ts[ts.index('// >>> letter helper'):ts.index('// <<< letter helper')]
lang_name = re.search(r'^export const LANG_NAME.*$', ts, re.M).group(0)
js = subprocess.run(['node', '--no-warnings', '-e', "const m=require('module');let s='';process.stdin.on('data',d=>s+=d).on('end',()=>process.stdout.write(m.stripTypeScriptTypes(s)))"],
                    input=lang_name + '\n' + block, capture_output=True, text=True, check=True).stdout.replace('export const', 'const').replace('export function', 'function')
used = sorted(set(re.findall(r"'((?:lt|lh)_[a-z0-9_]+)'", rd('letters-help.js'))) | {'cancel', 'yes', 'something_wrong'})
tr = json.loads(subprocess.run(['node', '-e', """
globalThis.localStorage={getItem:()=>null,setItem(){}};globalThis.document={querySelectorAll:()=>[],querySelector:()=>null,documentElement:{}};
const fs=require('fs');const TRX=new Function(process.argv.slice(1,-1).map(f=>fs.readFileSync(f,'utf8')).join('\\n')+';return TR')();
const keep=new Set(JSON.parse(process.argv.at(-1)));console.log(JSON.stringify(Object.fromEntries(Object.entries(TRX).filter(([k])=>keep.has(k)||k.startsWith('lh_')))))"""]
    + [os.path.join(P, f) for f in ('i18n.js', 'letters-i18n.js', 'letters-help-i18n.js')] + [json.dumps(used)], capture_output=True, text=True, check=True).stdout)
html = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'letter_helper_preview.html'), encoding='utf-8').read()
parts = {'CSS': '\n'.join(rd(f) for f in ('style.css', 'letters.css', 'letters-help.css')), 'TR': json.dumps(tr, ensure_ascii=False).replace('<', '\\u003c'),
         'CORE': '\n'.join([const('MONTHS')] + [fn(f) for f in ('esc', 'fmtDate')] + [const('ICONS')] + [fn(f) for f in ('icon', 'toast', 'ask', 'niceError')]), 'PROMPT': js, 'LHP': rd('letters-help.js')}
for k, v in parts.items(): html = html.replace(f'/*{k}*/', v)
open(sys.argv[1], 'w', encoding='utf-8').write(html)
