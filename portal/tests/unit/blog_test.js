// node portal/tests/unit/blog_test.js — the blog's safe Markdown (blog-core.js)
const B = require('../../blog-core.js');
let fails = 0;
const ok = (c, label) => { console.log((c ? 'PASS  ' : 'FAIL  ') + label); if (!c) fails++; };
const md = B.md;

ok(!/<script/i.test(md('<script>alert(1)</script>')) && md('<script>').includes('&lt;script&gt;'), 'HTML in a post is shown as text, never run');
ok(!/onerror/.test(md('![x](https://files.kegeyliqm.uz/a.png" onerror="alert(1))')) || !/<img[^>]+onerror/.test(md('![x](https://files.kegeyliqm.uz/a.png" onerror="alert(1))')), 'no attribute injection through an image');
ok(!/href="javascript/i.test(md('[click](javascript:alert(1))')), 'javascript: links are not made');
ok(md('## Title') === '<h2>Title</h2>' && md('### Sub') === '<h3>Sub</h3>', 'headings');
ok(md('**bold** and *italic* and `x<y`') === '<p><strong>bold</strong> and <em>italic</em> and <code>x&lt;y</code></p>', 'bold, italic, code');
ok(md('- a\n- b') === '<ul><li>a</li><li>b</li></ul>' && md('1. a\n2. b') === '<ol><li>a</li><li>b</li></ol>', 'lists');
ok(md('> quoted\n> more') === '<blockquote>quoted<br>more</blockquote>', 'quotes');
ok(md('line one\nline two\n\nnext') === '<p>line one<br>line two</p>\n<p>next</p>', 'paragraphs and line breaks');
ok(/<a href="https:\/\/example\.com\/x" target="_blank" rel="noopener nofollow ugc">site<\/a>/.test(md('[site](https://example.com/x)')), 'outside links open in a new tab, nofollow');
ok(/<a href="https:\/\/kegeyliqm\.uz\/blog\/">/.test(md('see https://kegeyliqm.uz/blog/.')) && md('see https://kegeyliqm.uz/blog/.').endsWith('</a>.</p>'), 'bare school links, trailing dot kept outside');
ok(/<figure><img src="https:\/\/files\.kegeyliqm\.uz\/blog\/a\.jpg" alt="Our lab"/.test(md('![Our lab](https://files.kegeyliqm.uz/blog/a.jpg)')), 'pictures from the school storage');
ok(md('![x](https://evil.example/a.jpg)') === '', 'pictures from other sites are dropped');
ok(/youtube-nocookie\.com\/embed\/dQw4w9WgXcQ/.test(md('https://www.youtube.com/watch?v=dQw4w9WgXcQ')) && /embed\/dQw4w9WgXcQ/.test(md('https://youtu.be/dQw4w9WgXcQ')), 'YouTube link on its own line becomes a video');
ok(md('---') === '<hr>', 'a line');
ok(B.plain('## Hi\n**bold** [link](https://x.uz) ![p](https://files.kegeyliqm.uz/a.png)') === 'Hi bold link', 'plain text for summaries');
ok(B.readMin('word '.repeat(900)) === 5 && B.readMin('') === 1, 'reading time');
ok(B.catName('olympiad', 'ru') === 'Олимпиады' && B.catIcon('science') === '🔬' && B.catName('nope', 'en') === 'Life', 'categories in 4 languages');
console.log(fails ? `${fails} FAILED` : 'ALL PASSED');
process.exit(fails ? 1 : 0);
