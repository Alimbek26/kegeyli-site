# The look of the achievements pages (achievements/ and its sub-pages): a results register, not a dashboard. Prefix hb-.
# Rules of the look (owner's wish, 26 Dec 2026: "not AI like"): names and results stand in lines divided by thin rules;
# no tiles, no icon squares, no pills, no coloured card edges, no rings, no gradients. Two colours only, and they mean something:
# red = the highest results (A+, A, C1, 9.0), teal = the other levels and links. Numbers that belong together go into one sentence.
# A new block uses the pieces below before it gets a style of its own.
import html

LV = {"A+": 0, "A": 1, "B+": 2, "B": 3, "C+": 4, "C": 5, "C1": 0, "B2": 2, "B1": 4}   # level → step of the colour ladder --l0 … --l5

CSS = """<style>
.hb-page{--l0:light-dark(#a3202c,#e0606a);--l1:light-dark(#c9605f,#b9525a);--l2:light-dark(#0b5f78,#4fb3cf);--l3:light-dark(#4d8ba0,#3b8199);--l4:light-dark(#8fb6c3,#2f6072);--l5:light-dark(#c2d5dc,#2a4753);--rule:light-dark(#0e1b24,#8fa5ad)}
.hb-num,.hb-v,.hb-big,.hb-tot dd,.hb-bars b,.hb-lad b{font-variant-numeric:tabular-nums}.hb-nav+script+h2{margin-top:0!important}
.hb-page p{max-width:66ch}.hb-page h2{font-size:clamp(23px,2.5vw,30px);margin:56px 0 14px}.hb-page h2:first-child{margin-top:0}.hb-page .hb-sm{color:var(--soft);font-size:14.5px;line-height:1.5}
.hb-nav{display:flex;flex-wrap:wrap;gap:0 26px;margin:0 0 36px;border-bottom:1px solid var(--line)}
.hb-nav a{flex:none;padding:11px 0 10px;margin-bottom:-1px;border-bottom:3px solid transparent;color:var(--soft);font-weight:600;font-size:15px;text-decoration:none;white-space:nowrap}
.hb-nav a:hover{color:var(--ink);border-color:var(--line)}.hb-nav a[aria-current]{color:var(--ink);border-color:var(--l0)}
.hb-say{font-size:clamp(18px,1.7vw,21px);line-height:1.55;margin:0 0 30px}.hb-say b{font-weight:700}
.hb-go{font-weight:600;text-underline-offset:3px}.hb-go:hover{text-decoration-thickness:2px}
.hb-page ol.hb-l,.hb-page ul.hb-l{list-style:none;margin:0;padding:0;border-top:2px solid var(--rule)}.hb-l>li{border-bottom:1px solid var(--line)}
.hb-l h3,.hb-nm{margin:0;font:700 17px/1.3 Inter,sans-serif;letter-spacing:-.005em}.hb-l h3 a,.hb-nm a{color:inherit;text-decoration:none}.hb-l h3 a:hover,.hb-nm a:hover{text-decoration:underline;text-underline-offset:3px}
.hb-l p{margin:2px 0 0}.hb-hd{display:grid;color:var(--soft);font-size:13px;line-height:1.35;padding:0 0 8px;align-items:end}
.hb-num{font:800 26px/1.1 "Inter Tight",Inter,sans-serif;letter-spacing:-.015em}
.hb-lv{font:800 21px/1.2 "Inter Tight",Inter,sans-serif;color:var(--ink)}.hb-lv.t{color:var(--l0)}
.hb-page .hb-top{color:var(--l0)}
.hb-page .card.csr{background:none;border:0;border-radius:0;padding:0;margin:44px 0 0;box-shadow:none}.hb-page .csr h2{margin:0 0 4px}
.hb-page .csr input,.hb-tools input,.hb-tools select{min-height:46px;padding:0 12px;border:1px solid light-dark(#8b9aa1,#4d656f);border-radius:4px;background:var(--card);color:var(--ink);font:inherit;width:100%}
.hb-page .csr ul{gap:0;border-top:1px solid var(--line)}.hb-page .csr ul:empty{border:0}.hb-page .csr li{border-bottom:1px solid var(--line)}.hb-page .csr li a{border:0;border-radius:0;padding:10px 0}.hb-page .csr li a:hover b{text-decoration:underline;text-underline-offset:3px}
.hb-page .csr-l{background:none;color:var(--ink);place-items:center start;font:800 20px/1 "Inter Tight",Inter,sans-serif;height:auto}
.hb-page .cdl-note{border:0;padding:0;border-radius:0;background:none;font-size:14.5px;color:var(--soft);max-width:66ch}.hb-page .cdl-note.ok{color:light-dark(#1c6b3c,#7dd3a8)}
.hb-page .cdl{margin:0}.hb-page .cdl .scert-dl,.hb-page .csr .cdl .scert-dl{width:auto;min-width:0;min-height:40px;padding:0 12px;border:1px solid currentColor;border-radius:4px;background:none;color:var(--teal);font-weight:600}.hb-page .cdl .scert-dl:hover{background:var(--tealbg);transform:none}
.hb-board li{display:grid;grid-template-columns:clamp(190px,24vw,290px) minmax(0,1fr) auto;gap:4px 28px;align-items:center;padding:20px 0}
.hb-big{font:800 clamp(46px,6.2vw,78px)/.95 "Inter Tight",Inter,sans-serif;letter-spacing:-.035em;color:var(--l0)}.hb-big.w{font-size:clamp(30px,3.5vw,44px);letter-spacing:-.025em}
.hb-board .hb-k{font-size:14.5px;color:var(--soft)}.hb-board h3{font:700 clamp(19px,2vw,24px)/1.25 "Inter Tight",Inter,sans-serif;margin:1px 0 2px}
.hb-two{display:grid;grid-template-columns:minmax(0,1.7fr) minmax(0,1fr);gap:40px clamp(32px,6vw,88px);margin-top:56px;align-items:start}.hb-two.eq{grid-template-columns:repeat(2,minmax(0,1fr))}.hb-two h2{margin-top:0}.hb-page .hb-two .csr{margin:0}
.nc2{margin-top:36px!important;grid-template-columns:minmax(0,1fr) minmax(0,1.7fr)}.hb-tot{margin:0;border-top:2px solid var(--rule)}.hb-tot div{display:flex;gap:14px;align-items:baseline;padding:11px 0;border-bottom:1px solid var(--line)}.hb-tot dt{order:2;line-height:1.35;font-size:15.5px}.hb-tot dd{margin:0;min-width:2.6em;font:800 24px/1.1 "Inter Tight",Inter,sans-serif}
.hb-yr{display:grid;grid-template-columns:clamp(110px,14vw,170px) minmax(0,1fr);gap:0 28px;margin:0 0 34px}.hb-yr>h3{font:800 20px/1.3 "Inter Tight",Inter,sans-serif;margin:0;padding-top:16px;border-top:2px solid var(--rule)}
.hb-ol>li{display:grid;grid-template-columns:150px minmax(0,1fr) 200px;gap:4px 24px;padding:16px 0}.hb-aw{font-weight:700;line-height:1.35}.hb-ol .hb-st{font-size:14.5px;line-height:1.45;color:var(--soft)}
.hb-dip{display:flex;flex-wrap:wrap;gap:10px;margin-top:12px}.hb-dip a{display:block;max-width:100%;line-height:0}.hb-dip img{height:190px;width:auto;max-width:100%;object-fit:contain;object-position:left;border:1px solid var(--line)}.hb-dip+p a{text-decoration:none}.hb-pic{display:block;max-width:340px;margin-top:12px;text-decoration:none}.hb-pic img{display:block;width:100%;height:auto;aspect-ratio:2/1;object-fit:cover;margin-bottom:6px}
.hb-sat .hb-hd,.hb-sat .hb-r{display:grid;grid-template-columns:96px minmax(0,1.25fr) minmax(0,1.5fr) 112px 112px;gap:4px 24px;align-items:center}.hb-r{padding:14px 0}
.hb-pc{display:block;color:var(--soft);font-size:13px;line-height:1.35}.hb-v{font-weight:700;font-size:18px}
.hb-ax{position:relative;height:26px}.hb-ax:before{content:"";position:absolute;left:0;right:0;top:12px;border-top:1px solid light-dark(#b6c3c9,#3a515b)}.hb-ax i{position:absolute;top:5px;height:15px;border-left:1px solid light-dark(#6d7d85,#8fa5ad)}
.hb-ax b{position:absolute;top:6px;width:13px;height:13px;margin-left:-6.5px;border-radius:50%;background:var(--l2)}.hb-ax b.t{background:var(--l0)}
.hb-hd .hb-axh{position:relative;height:34px}.hb-axh span{position:absolute;bottom:0;transform:translateX(-50%);white-space:nowrap}.hb-axh span:first-child{transform:none}.hb-axh span:last-child{transform:translateX(-100%)}
.hb-sat details{border:0;padding:0 0 6px;margin-top:-10px;margin-left:120px}.hb-sat summary,.hb-n summary{min-height:36px;color:var(--teal);font-size:14.5px;font-weight:600}.hb-sat .cdl{margin:0 0 14px 120px}
.hb-dom{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 48px}.hb-dom h4{margin:8px 0 4px;font-size:15px}.hb-dom ul{list-style:none;margin:0 0 12px;padding:0}.hb-dom li{display:flex;justify-content:space-between;gap:16px;padding:6px 0;border-bottom:1px solid var(--line);font-size:14.5px}.hb-dom li b{white-space:nowrap}
.hb-iel .hb-hd,.hb-iel .hb-r{display:grid;grid-template-columns:72px minmax(0,1fr) repeat(4,92px) 60px;gap:4px 16px;align-items:center}.hb-iel .hb-r>span:nth-child(n+3),.hb-iel .hb-hd>span:nth-child(n+3){text-align:right}.hb-iel .cdl{margin:0 0 14px 88px}.hb-iel .hb-avg{border-bottom:2px solid var(--rule)}
.hb-t3 li{display:flex;gap:16px;align-items:baseline;padding:11px 0}.hb-t3 .hb-num{min-width:2.6em}
.hb-bars{list-style:none;margin:0;padding:0;border-top:2px solid var(--rule)}.hb-bars li{display:grid;grid-template-columns:clamp(120px,19vw,230px) 44px minmax(0,1fr);gap:2px 16px;align-items:center;padding:11px 0;border-bottom:1px solid var(--line)}.hb-bars li>b{text-align:right;font:800 20px/1.2 "Inter Tight",Inter,sans-serif}.hb-bars li>span:first-child{font-weight:600;line-height:1.35}
.hb-bar{display:flex;height:16px;gap:1px}.hb-bar i{background:var(--l2)}.hb-bars small{position:static;width:auto;margin:0;text-align:left;grid-column:3;color:var(--soft);font-size:13px}
.hb-key{display:flex;flex-wrap:wrap;gap:4px 18px;margin:0 0 14px;font-size:14px;color:var(--soft)}.hb-key i{display:inline-block;width:12px;height:12px;margin-right:6px;vertical-align:-1px}
.hb-lad{border-top:2px solid var(--rule)}.hb-lad button{display:grid;grid-template-columns:44px 44px minmax(0,1fr) 36px;gap:12px;align-items:center;width:100%;min-height:44px;padding:0;border:0;border-radius:0;border-bottom:1px solid var(--line);background:none;color:inherit;font:inherit;text-align:left;cursor:pointer}
.hb-lad button:hover .hb-lv,.hb-lad .on .hb-lv{text-decoration:underline;text-underline-offset:4px;text-decoration-thickness:2px}.hb-lad .dim{opacity:.45}.hb-lad small{color:var(--soft);font-size:13px}.hb-lad button>b{text-align:right}.hb-lad h3{font:600 14.5px/1.4 Inter,sans-serif;margin:18px 0 6px;letter-spacing:0}
.hb-plot{position:relative;border-bottom:2px solid var(--rule)}.hb-plot>i{position:absolute;top:0;bottom:0;border-left:1px solid var(--line);font:700 13px/1 Inter,sans-serif;padding-left:5px;color:var(--soft)}
.hb-dot{position:absolute;min-width:0;min-height:0;box-shadow:none;width:11px;height:11px;margin-left:-5.5px;padding:0;border:0;border-radius:50%;cursor:pointer;background:var(--l2)}.hb-dot.dim{opacity:.13}.hb-dot span{display:none}.hb-dot:hover,.hb-dot:focus-visible{z-index:3;outline:2px solid var(--ink);outline-offset:1px}
.hb-dot:hover span,.hb-dot:focus-visible span{display:block;position:absolute;bottom:17px;left:50%;transform:translateX(-50%);padding:5px 9px;background:var(--ink);color:var(--bg);font:600 13px/1.3 Inter,sans-serif;white-space:nowrap}.hb-dot.r span{left:auto!important;right:-4px;transform:none!important}.hb-dot.l span{left:-4px!important;transform:none!important}
.hb-tk{position:relative;height:22px;font-size:13px;color:var(--soft)}.hb-tk span{position:absolute;top:5px;transform:translateX(-50%)}.hb-tk span:first-child{transform:none}.hb-tk span:last-child{transform:translateX(-100%)}
.hb-tools{display:grid;grid-template-columns:minmax(0,1.4fr) repeat(3,minmax(0,1fr));gap:12px;margin:18px 0 10px;align-items:end}.hb-tools label{display:grid;gap:4px;font-size:13.5px;font-weight:600;color:var(--soft)}
.hb-n>li{display:grid;grid-template-columns:52px minmax(0,1.15fr) minmax(0,1.35fr) 72px 232px;gap:2px 20px;padding:13px 0;align-items:start}.hb-n>li[hidden]{display:none}.hb-n .hb-num{text-align:right;font-size:21px}.hb-n .cdl{grid-column:3/-1;justify-content:flex-end;margin-top:6px}.hb-n details{border:0;padding:0}.hb-n details ul{margin:0 0 8px;padding:0;list-style:none;font-size:14px}.hb-n details li{display:flex;justify-content:space-between;gap:12px;border-top:1px solid var(--line);padding:4px 0}
.hb-n>li.flash{animation:hbf 2.4s}@keyframes hbf{0%,55%{background:light-dark(#fbeecb,#3a3216)}}.hb-x{color:var(--l0);font-weight:600}.hb-link{padding:0;border:0;background:none;color:var(--teal);font:600 1em/1.5 inherit;text-decoration:underline;text-underline-offset:3px;cursor:pointer}
.hb-of>li,.hb-of-h{display:grid;grid-template-columns:104px minmax(0,1.1fr) minmax(0,1.25fr) minmax(0,.8fr);gap:4px 28px}.hb-of>li{padding:18px 0}.hb-of h3{font:700 20px/1.25 "Inter Tight",Inter,sans-serif}.hb-of p{font-size:15px;line-height:1.5}
.hb-pr{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:20px clamp(24px,4vw,56px);padding:30px 0;border-top:1px solid var(--line)}.hb-pr:first-of-type{border-top:2px solid var(--rule)}.hb-pr img{display:block;width:100%;height:auto;max-height:440px;object-fit:contain;object-position:left top}.hb-pr h2{margin:0 0 6px}
.hb-end{margin-top:52px;padding-top:20px;border-top:2px solid var(--rule)}.hb-end h2{margin:0 0 8px}.hb-end ol{margin:0 0 16px;padding-left:1.3em;max-width:66ch}.hb-end li{margin:0 0 6px}
@media(max-width:900px){.hb-two,.hb-two.eq,.hb-two.nc2{grid-template-columns:minmax(0,1fr)}.hb-n>li{grid-template-columns:46px minmax(0,1fr) auto;gap:2px 12px}.hb-n .hb-c3{grid-column:2/-1;grid-row:2}.hb-n .hb-num{grid-column:3;grid-row:1}.hb-n .hb-c5{grid-column:2/-1}.hb-n .cdl{grid-column:2/-1;justify-content:flex-start}
.hb-tools{grid-template-columns:repeat(2,minmax(0,1fr))}.hb-tools label:first-child{grid-column:1/-1}
.hb-sat .hb-hd{display:none}.hb-sat .hb-r{align-items:start;grid-template-columns:80px minmax(0,1fr) minmax(0,1fr);gap:6px 16px}.hb-sat .hb-w{grid-column:2/-1}.hb-sat .hb-ax{grid-column:2/-1}.hb-sat .hb-r>.hb-s1{grid-column:2}.hb-sat details,.hb-sat .cdl{margin-left:96px}
.hb-iel .hb-hd{display:none}.hb-iel .hb-r{grid-template-columns:56px repeat(4,minmax(0,1fr));gap:8px 10px}.hb-iel .hb-w{grid-column:2/5}.hb-iel .hb-r>.hb-cf{grid-column:5;grid-row:1}.hb-iel .hb-r>span.hb-s{grid-row:2;text-align:left}.hb-iel .hb-r>.hb-s:nth-child(3){grid-column:2}.hb-iel .hb-r>.hb-s:nth-child(4){grid-column:3}.hb-iel .hb-r>.hb-s:nth-child(5){grid-column:4}.hb-iel .hb-r>.hb-s:nth-child(6){grid-column:5}.hb-iel .cdl{margin-left:66px}
.hb-ol>li{grid-template-columns:minmax(0,1fr)}.hb-of-h{display:none}.hb-of>li{grid-template-columns:84px minmax(0,1fr)}.hb-of>li>*{grid-column:2}.hb-of>li>.hb-q{grid-column:1;grid-row:1/span 3}}

.hb-ph{font-size:12.5px;line-height:1.3;color:var(--soft);display:block;overflow-wrap:anywhere}@media(min-width:901px){.hb-ph{display:none}}
@media(max-width:620px){.hb-iel .hb-r{grid-template-columns:minmax(76px,1.2fr) repeat(3,minmax(0,1fr))}.hb-iel .hb-w{grid-column:2/-1;grid-row:1;padding-right:30px}.hb-iel .hb-r>.hb-cf{grid-column:4;text-align:right}.hb-iel .hb-r>.hb-s:nth-child(3){grid-column:1}.hb-iel .hb-r>.hb-s:nth-child(4){grid-column:2}.hb-iel .hb-r>.hb-s:nth-child(5){grid-column:3}.hb-iel .hb-r>.hb-s:nth-child(6){grid-column:4}.hb-iel .hb-ph{font-size:12px;overflow-wrap:normal}.hb-iel .cdl{margin-left:0}
.hb-nav{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;gap:0 22px;margin:0 calc(-1*max(5vw,16px)) 28px;padding:0 max(5vw,16px)}.hb-nav::-webkit-scrollbar{display:none}.hb-nav a{margin-bottom:0}
.hb-board li{grid-template-columns:minmax(0,1fr);padding:18px 0;gap:6px}.hb-yr{grid-template-columns:minmax(0,1fr)}.hb-yr>h3{padding:12px 0 8px}.hb-dom,.hb-pr{grid-template-columns:minmax(0,1fr)}
.hb-sat details,.hb-sat .cdl{margin-left:0}.hb-bars li{grid-template-columns:minmax(0,1fr) auto}.hb-bars .hb-bar,.hb-bars small{grid-column:1/-1}.hb-dot{width:7px;height:7px;margin-left:-3.5px}}
@media print{.hb-nav,.hb-tools,.cdl-note{display:none}}
</style>"""


def nav(items, label):
    """items: (address, name, is this the page). The open page is scrolled into view on phones."""
    a = "".join(f'<a href="{h}"' + (' aria-current="page"' if on else "") + f'>{n}</a>' for h, n, on in items)
    return (f'<nav class="hb-nav" aria-label="{html.escape(label)}">{a}</nav>'
            "<script>(function(){var a=document.querySelector('.hb-nav [aria-current]');if(a){var n=a.parentNode;n.scrollLeft=a.offsetLeft-n.offsetLeft-16}})();</script>")


def wrap(inner):
    return f'<div class="hb-page">{CSS}{inner}</div>'


def say(parts):
    """Numbers as one sentence: [(number, words)]."""
    return '<p class="hb-say">' + ", ".join(f"<b>{v}</b>&nbsp;{w}" for v, w in parts) + ".</p>"


def level(l):
    return f'<span class="hb-lv{" t" if LV.get(l) in (0, 1) else ""}">{l}</span>'


def col(l):
    return f"background:var(--l{LV[l]})"


def name(row, text, href):
    """The student's name, with a link to their page when we know it (row = certlive.Row)."""
    import certsearch as CSR
    p = CSR.pages().get((row.grp, row.name)) if row else None
    return f'<a href="{href(p)}">{html.escape(text)}</a>' if p else html.escape(text)
