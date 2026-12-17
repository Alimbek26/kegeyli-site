// Sheet reader of the DTM paper tests: finds the QR code, then the six black squares, then measures every bubble. No page code here:
// it runs in bank-scan-worker.js (test: tests/ui/check_bank_scan.py). Positions come from BP.L (bank-paper.js), never from a copy.
// BR.readSheet(rgba, width, height, jsQR) → { error: 'qr' | 'tilt' | 'marks' } or { code, booklet, small, rows: [{ n, st, a, px, strip }] }
// st: ok (one clear answer) | blank | double (two filled) | check (a tick, a dot, a weak or corrected mark). Only "ok" gets a letter by itself.
const BR=(()=>{
const L=BP.L;
function bubbles(){const o=[];for(let c=0;c<3;c++)for(let r=0;r<30;r++){const y=L.top+r*L.row+Math.floor(r/10)*L.gap;
 o.push({n:c*30+r+1,y,x:[0,1,2,3].map(k=>L.cols[c]+L.bx+k*L.dx)})}return o}
function solveH(p,q){ // page mm -> photo px, least squares, 4+ points
 const A=Array.from({length:8},()=>new Float64Array(9));
 const add=(r,v)=>{for(let i=0;i<8;i++)for(let j=0;j<8;j++)A[i][j]+=r[i]*r[j],j==0&&(A[i][8]+=r[i]*v)};
 const S=100;p.forEach(([x,y],i)=>{x/=S;y/=S;const[u,v]=q[i];add([x,y,1,0,0,0,-u*x,-u*y],u);add([0,0,0,x,y,1,-v*x,-v*y],v)});
 for(let i=0;i<8;i++){let m=i;for(let k=i+1;k<8;k++)if(Math.abs(A[k][i])>Math.abs(A[m][i]))m=k;[A[i],A[m]]=[A[m],A[i]];
  if(Math.abs(A[i][i])<1e-12)return null;for(let k=0;k<8;k++)if(k!=i){const f=A[k][i]/A[i][i];for(let j=i;j<9;j++)A[k][j]-=f*A[i][j]}}
 const h=A.map((r,i)=>r[8]/r[i]);
 return(x,y)=>{x/=S;y/=S;const w=h[6]*x+h[7]*y+1;return[(h[0]*x+h[1]*y+h[2])/w,(h[3]*x+h[4]*y+h[5])/w]}}
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
function shrink(d,w,h,f){ // box-average by whole factor f
 const W=w/f|0,H=h/f|0,o=new Uint8ClampedArray(W*H*4);for(let y=0;y<H;y++)for(let x=0;x<W;x++){let r=0,g=0,b=0;
  for(let j=0;j<f;j++)for(let i=0;i<f;i++){const k=((y*f+j)*w+x*f+i)*4;r+=d[k];g+=d[k+1];b+=d[k+2]}const k=(y*W+x)*4,n=f*f;o[k]=r/n;o[k+1]=g/n;o[k+2]=b/n;o[k+3]=255}return{d:o,w:W,h:H}}
function findQR(d,w,h,jsQR){const m=Math.max(w,h),fs=[...new Set([Math.max(1,Math.round(m/1500)),Math.max(1,Math.round(m/1000)),1,Math.max(1,Math.round(m/700))])];
 for(const f of fs){const s=f==1?{d,w,h}:shrink(d,w,h,f);const r=jsQR(s.d,s.w,s.h,{inversionAttempts:'dontInvert'});
  if(r&&/^KQM1-/.test(r.data)){const l=r.location,c=p=>[p.x*f,p.y*f];return{data:r.data,c:[c(l.topLeftCorner),c(l.topRightCorner),c(l.bottomRightCorner),c(l.bottomLeftCorner)]}}}return null}
function findMark(g,w,h,c,s,rad){ // black square of side s px near c
 const x0=Math.max(0,c[0]-rad|0),y0=Math.max(0,c[1]-rad|0),x1=Math.min(w,c[0]+rad|0),y1=Math.min(h,c[1]+rad|0),W=x1-x0,H=y1-y0;
 if(W<s||H<s)return null;let best=null;const hist=new Uint32Array(256);for(let y=y0;y<y1;y++)for(let x=x0;x<x1;x++)hist[g[y*w+x]]++;
 const pct=q=>{let a=0;for(let i=0;i<256;i++){a+=hist[i];if(a>=q*W*H)return i}return 255},lo=pct(.02),hi=pct(.7);
 for(const t of[.5,.38,.62]){const th=lo+(hi-lo)*t,lab=new Uint8Array(W*H),st=[];
  for(let i=0;i<W*H;i++){if(lab[i]||g[(y0+(i/W|0))*w+x0+i%W]>th)continue;let n=0,sx=0,sy=0,a=1e9,b=-1,e=1e9,f=-1;st.push(i);lab[i]=1;
   while(st.length){const k=st.pop(),x=k%W,y=k/W|0;n++;sx+=x;sy+=y;if(x<a)a=x;if(x>b)b=x;if(y<e)e=y;if(y>f)f=y;
    for(const[q,ok]of[[k-1,x>0],[k+1,x<W-1],[k-W,y>0],[k+W,y<H-1]])if(ok&&!lab[q]&&g[(y0+(q/W|0))*w+x0+q%W]<=th){lab[q]=1;st.push(q)}}
   const bw=b-a+1,bh=f-e+1,ar=bw/bh;if(n<.5*s*s||n>1.7*s*s||ar<.6||ar>1.67||n/(bw*bh)<.6||a==0||e==0||b==W-1||f==H-1)continue;
   const p=[x0+sx/n+.5,y0+sy/n+.5],sc=dist(p,c)/rad+Math.abs(Math.sqrt(n)/s-1)*2;if(!best||sc<best.sc)best={p,sc}}
  if(best)return best.p}return null}
function squares(g,w,h,s){ // every solid dark square about s px wide, using local contrast
 const f=Math.max(1,Math.floor(s/20)),W=w/f|0,H=h/f|0,S=s/f,m=new Uint8Array(W*H);for(let y=0;y<H;y++)for(let x=0;x<W;x++){let t=0;for(let j=0;j<f;j++)for(let i=0;i<f;i++)t+=g[(y*f+j)*w+x*f+i];m[y*W+x]=t/f/f}
 const I=new Float64Array((W+1)*(H+1));for(let y=0;y<H;y++){let a=0;for(let x=0;x<W;x++){a+=m[y*W+x];I[(y+1)*(W+1)+x+1]=I[y*(W+1)+x+1]+a}}
 const R=Math.round(S*1.6),B=new Uint8Array(W*H);for(let y=0;y<H;y++)for(let x=0;x<W;x++){const a=Math.max(0,x-R),b=Math.min(W,x+R+1),c=Math.max(0,y-R),e=Math.min(H,y+R+1),q=(I[e*(W+1)+b]-I[c*(W+1)+b]-I[e*(W+1)+a]+I[c*(W+1)+a])/((b-a)*(e-c));B[y*W+x]=m[y*W+x]<q*.62}
 const out=[],st=[];for(let i=0;i<W*H;i++){if(!B[i])continue;let n=0,sx=0,sy=0,a=1e9,b=-1,e=1e9,k2=-1;st.push(i);B[i]=0;
  while(st.length){const k=st.pop(),x=k%W,y=k/W|0;n++;sx+=x;sy+=y;a=Math.min(a,x);b=Math.max(b,x);e=Math.min(e,y);k2=Math.max(k2,y);
   if(x>0&&B[k-1]){B[k-1]=0;st.push(k-1)}if(x<W-1&&B[k+1]){B[k+1]=0;st.push(k+1)}if(y>0&&B[k-W]){B[k-W]=0;st.push(k-W)}if(y<H-1&&B[k+W]){B[k+W]=0;st.push(k+W)}}
  const bw=b-a+1,bh=k2-e+1;if(n>.5*S*S&&n<2.2*S*S&&bw/bh>.5&&bw/bh<2&&n/(bw*bh)>.6)out.push([(sx/n+.5)*f,(sy/n+.5)*f])}
 return out}
function pickMarks(cand,H,qc,P){ // best set of four corners, checked against the two middle squares and the QR code
 const near=i=>{const c=H(...L.marks[i]);return cand.map(p=>[dist(p,c),p]).sort((a,b)=>a[0]-b[0]).slice(0,12).map(a=>a[1])},N=[0,1,4,5].map(near);let best=null;
 const unit=dist(H(0,0),H(10,0))/10;
 for(const a of N[0])for(const b of N[1])for(const c of N[2])for(const d of N[3]){if(new Set([a,b,c,d]).size<4)continue;const G=solveH([0,1,4,5].map(i=>L.marks[i]),[a,b,c,d]);if(!G)continue;
  let e=0;const f={0:a,1:b,4:c,5:d};P.forEach((p,i)=>e+=dist(G(...p),qc[i])/unit);if(e>40)continue;
  for(const i of[2,3]){const t=G(...L.marks[i]);let m=null,z=1e9;for(const p of cand){const q=dist(p,t);if(q<z){z=q;m=p}}z/=unit;if(z<7){f[i]=m;e+=z}else e+=40}
  if(!best||e<best.e)best={e,f}}
 return best&&best.e<45?best.f:{}}
function readSheet(d,w,h,jsQR){
 const qr=findQR(d,w,h,jsQR);if(!qr)return{error:'qr'};
 const red=new Uint8Array(w*h);for(let i=0;i<w*h;i++)red[i]=d[i*4];
 const Q=L.qr,P=[[Q.x,Q.y],[Q.x+Q.s,Q.y],[Q.x+Q.s,Q.y+Q.s],[Q.x,Q.y+Q.s]],pg=[...P],px=[...qr.c];let H=solveH(pg,px);
 if(!H)return{error:'tilt'};
 const unit=dist(H(Q.x,Q.y),H(Q.x+Q.s,Q.y))/Q.s,found=pickMarks(squares(red,w,h,unit*L.MS),H,qr.c,P);
 for(const i in found){const s=unit*L.MS,m=findMark(red,w,h,found[i],s,s*1.1);if(m&&dist(m,found[i])<s*.3)found[i]=m}
 H=Object.keys(found).length==6?solveH(L.marks,[0,1,2,3,4,5].map(i=>found[i])):H;
 const miss=[0,1,2,3,4,5].filter(i=>!found[i]);
 if(miss.length)return{error:'marks',code:+qr.data.split('-')[1]};
 const half=k=>solveH(k.map(i=>L.marks[i]),k.map(i=>found[i])),HT=half([0,1,2,3]),HB=half([2,3,4,5]);
 const HH=(x,y)=>y<148.5?HT(x,y):HB(x,y);
 const pxmm=dist(H(60,150),H(160,150))/100;
 const at=(x,y)=>{x-=.5;y-=.5;const i=x|0,j=y|0;if(i<0||j<0||i>=w-1||j>=h-1)return 255;const a=x-i,b=y-j,k=j*w+i;return(red[k]*(1-a)+red[k+1]*a)*(1-b)+(red[k+w]*(1-a)+red[k+w+1]*a)*b};
 const disc=[];for(let a=-9;a<=9;a++)for(let b=-9;b<=9;b++)if(a*a+b*b<=81)disc.push([a/9*L.R*.8,b/9*L.R*.8]);
 const ring=[];for(let k=0;k<32;k++)ring.push([Math.cos(k*Math.PI/16)*L.R,Math.sin(k*Math.PI/16)*L.R]);
 const rows=bubbles();
 // small per-block shift: line the model up with the printed circles
 const shifts=[];for(let c=0;c<3;c++)for(let t=0;t<3;t++){const rs=rows.slice(c*30+t*10,c*30+t*10+10);let b=[-1e9,0,0];
  for(let sx=-1;sx<=1.001;sx+=.2)for(let sy=-1;sy<=1.001;sy+=.2){let v=0;for(const r of rs)for(const x of r.x)for(let k=0;k<32;k+=2){const a=ring[k];v-=at(...HH(x+sx+a[0],r.y+sy+a[1]))}
   v-=(sx*sx+sy*sy)*60;if(v>b[0])b=[v,sx,sy]}shifts.push(b)}
 rows.forEach((r,i)=>{const s=shifts[(i/30|0)*3+(i%30/10|0)],wh=[];
  for(let k=0;k<5;k++)for(const dy of[-1,0,1])wh.push(at(...HH(r.x[0]+(k-.5)*L.dx+s[1],r.y+dy+s[2])));
  r.px=r.x.map(x=>HH(x+s[1],r.y+s[2]));
  r.raw=r.x.map((x,k)=>{const g=j=>wh.slice(j*3,j*3+3).sort((a,b)=>a-b)[1],wl=g(k),wr=g(k+1);let m=0;for(const p of disc)m+=Math.min(1,Math.max(0,1-at(...HH(x+s[1]+p[0],r.y+s[2]+p[1]))/(wl+(wr-wl)*(p[0]/L.dx+.5))));return m/disc.length})});
 // the printed letter itself is dark: subtract what an empty bubble measures on this sheet
 const base=[0,1,2,3].map(k=>{const v=rows.map(r=>r.raw[k]).sort((a,b)=>a-b);return v[22]}),
  tops=rows.map(r=>Math.max(...r.raw.map((v,k)=>v-base[k]))).sort((a,b)=>b-a),
  full=tops.filter(v=>v>=tops[0]*.6), // how dark this pen fills a bubble; a short test has few marks, so take the middle one of the dark ones
  ink=Math.min(.75,Math.max(.4,tops[8]>=tops[0]*.6?tops[8]:full[full.length>>1]));
 const em=rows.flatMap(r=>r.raw.map((v,k)=>(v-base[k])/ink).sort((a,b)=>a-b).slice(0,3)).sort((a,b)=>a-b),lim=Math.min(.16,Math.max(.07,em[em.length*.96|0]*1.6));
 rows.forEach(r=>{r.v=r.raw.map((v,k)=>(v-base[k])/ink);const o=[0,1,2,3].sort((a,b)=>r.v[b]-r.v[a]),a=r.v[o[0]],b=r.v[o[1]];
  if(a<lim)r.st='blank',r.a='';else if(a>=.5&&b<.2)r.st='ok',r.a='ABCD'[o[0]];
  else if(b>=.5)r.st='double',r.a='';else r.st='check',r.a=''});
 // the strip of a question that a person must look at: 3 corners in the photo (top left, top right, bottom left)
 rows.forEach(r=>{if(r.st=='check'||r.st=='double')r.strip=[HH(r.x[0]-5,r.y-3.4),HH(r.x[3]+5,r.y-3.4),HH(r.x[0]-5,r.y+3.4)]});
 const m=qr.data.split('-');
 return{code:+m[1],booklet:+m[2],small:pxmm<5,pxmm,rows:rows.map(r=>({n:r.n,st:r.st,a:r.a,px:r.px,v:r.v,strip:r.strip}))}}
return{readSheet};
})();
if(typeof module!='undefined')module.exports=BR;
