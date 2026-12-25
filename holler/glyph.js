/* Glyphs left in The Holler. The packing, grid and painting are copied from ../glyph-maker/index.html,
   so a saved picture is an ordinary glyph that the Glyph Maker can read. Rules match commons/ledger.py.
   Words come from visitors and are only ever placed as plain text. */
const Glyph=(()=>{"use strict";
/* ---------- bzip2, both directions ---------- */
const CRCT=new Uint32Array(256);for(let i=0;i<256;i++){let c=i<<24;for(let k=0;k<8;k++)c=c&0x80000000?(c<<1)^0x04c11db7:c<<1;CRCT[i]=c>>>0}
function bwt(s,n){ // sort all rotations by prefix doubling with counting sorts
  const m=Math.max(256,n)+1;let sa=new Int32Array(n),rk=new Int32Array(n),t=new Int32Array(n),nr=new Int32Array(n);const cnt=new Int32Array(m+1);
  for(let i=0;i<n;i++)cnt[s[i]+1]++;for(let i=0;i<256;i++)cnt[i+1]+=cnt[i];
  for(let i=0;i<n;i++)sa[cnt[s[i]]++]=i;
  let cl=0;rk[sa[0]]=0;for(let i=1;i<n;i++){if(s[sa[i]]!==s[sa[i-1]])cl++;rk[sa[i]]=cl}
  for(let h=1;cl<n-1&&h<n;h*=2){
    for(let i=0;i<n;i++){let j=sa[i]-h;t[i]=j<0?j+n:j}
    cnt.fill(0,0,cl+2);for(let i=0;i<n;i++)cnt[rk[i]+1]++;for(let i=0;i<=cl;i++)cnt[i+1]+=cnt[i];
    for(let i=0;i<n;i++){const j=t[i];sa[cnt[rk[j]]++]=j}
    let c=0;nr[sa[0]]=0;
    for(let i=1;i<n;i++){const a=sa[i],b=sa[i-1];let x=a+h,y=b+h;if(x>=n)x-=n;if(y>=n)y-=n;if(rk[a]!==rk[b]||rk[x]!==rk[y])c++;nr[a]=c}
    cl=c;[rk,nr]=[nr,rk]}
  const o=new Uint8Array(n);let p=0;for(let i=0;i<n;i++){const j=sa[i];if(j===0)p=i;o[i]=s[j?j-1:n-1]}return[o,p]}
function codeLens(f,max){ // Huffman lengths, flattened until none exceeds max
  const n=f.length;f=Array.from(f,x=>Math.max(1,x));
  for(;;){let q=f.map((w,i)=>({w,i})).sort((a,b)=>a.w-b.w||a.i-b.i),u=[],a=0,b=0;
    const pop=()=>b>=u.length||(a<q.length&&q[a].w<=u[b].w)?q[a++]:u[b++];
    for(let k=1;k<n;k++){const x=pop(),y=pop();u.push({w:x.w+y.w,l:x,r:y})}
    const L=new Uint8Array(n),st=[[u[u.length-1],0]];let mx=0;
    while(st.length){const[x,d]=st.pop();if(x.l)st.push([x.l,d+1],[x.r,d+1]);else{L[x.i]=d;mx=Math.max(mx,d)}}
    if(mx<=max)return L;f=f.map(w=>1+(w>>1))}}
function bzCompress(d){
  let out=new Uint8Array(Math.max(1024,d.length+(d.length>>3)+4096)),op=0,acc=0,nb=0;
  const put=(n,v)=>{for(let i=n-1;i>=0;i--){acc=acc<<1|(v>>>i&1);if(++nb===8){if(op===out.length){const z=new Uint8Array(out.length*2);z.set(out);out=z}out[op++]=acc;acc=0;nb=0}}};
  put(24,0x425a68);put(8,0x39);let comb=0,pos=0;const LIM=900000-20,blk=new Uint8Array(900000);
  while(pos<d.length){let n=0,crc=0xffffffff;
    while(pos<d.length&&n<LIM-5){const c=d[pos];let r=1;while(r<255&&pos+r<d.length&&d[pos+r]===c)r++;
      for(let k=0;k<r;k++)crc=(crc<<8)^CRCT[(crc>>>24)^c];pos+=r;
      for(let k=0;k<Math.min(4,r);k++)blk[n++]=c;if(r>=4)blk[n++]=r-4}
    crc=~crc>>>0;comb=((comb<<1|comb>>>31)^crc)>>>0;
    const[o,p]=bwt(blk,n),used=new Uint8Array(256);for(let i=0;i<n;i++)used[blk[i]]=1;
    const al=[];for(let i=0;i<256;i++)if(used[i])al.push(i);const eob=al.length+1,A=al.length+2,S=new Uint16Array(n+1);let sn=0,run=0;
    const fl=()=>{while(run>0){S[sn++]=run&1?0:1;run=(run-(run&1?1:2))/2}};
    for(let i=0;i<n;i++){const c=o[i];let j=0;while(al[j]!==c)j++;if(j===0)run++;else{fl();for(let k=j;k>0;k--)al[k]=al[k-1];al[0]=c;S[sn++]=j+1}}
    fl();S[sn++]=eob;
    const nt=sn<200?2:sn<600?3:sn<1200?4:sn<2400?5:6,ns=Math.ceil(sn/50),sel=new Uint8Array(ns),fr=new Uint32Array(A);for(let i=0;i<sn;i++)fr[S[i]]++;
    let T=[],lo=0,left=sn;for(let t=0;t<nt;t++){let hi=lo,a=0;const want=left/(nt-t);while(hi<A&&(a<want||hi===lo)){a+=fr[hi++]}if(t===nt-1)hi=A;const L=new Uint8Array(A).fill(15);L.fill(0,lo,hi);T.push(L);left-=a;lo=Math.min(hi,A-1)}
    for(let it=0;it<5;it++){const F=T.map(()=>new Uint32Array(A));
      for(let g=0;g<ns;g++){const a=g*50,b=Math.min(sn,a+50);let best=0,bc=1e9;for(let t=0;t<nt;t++){let c=0;const L=T[t];for(let i=a;i<b;i++)c+=L[S[i]];if(c<bc){bc=c;best=t}}sel[g]=best;for(let i=a;i<b;i++)F[best][S[i]]++}
      T=F.map(f=>codeLens(f,17))}
    for(let g=0;g<ns;g++){const a=g*50,b=Math.min(sn,a+50);let bc=1e9;for(let t=0;t<nt;t++){let c=0;for(let i=a;i<b;i++)c+=T[t][S[i]];if(c<bc){bc=c;sel[g]=t}}}
    put(24,0x314159);put(24,0x265359);put(32,crc);put(1,0);put(24,p);
    for(let i=0;i<16;i++)put(1,used.subarray(i*16,i*16+16).includes(1)?1:0);
    for(let i=0;i<16;i++)if(used.subarray(i*16,i*16+16).includes(1))for(let j=0;j<16;j++)put(1,used[i*16+j]);
    put(3,nt);put(15,ns);const mv=[0,1,2,3,4,5];for(let g=0;g<ns;g++){const j=mv.indexOf(sel[g]);for(let k=0;k<j;k++)put(1,1);put(1,0);mv.splice(j,1);mv.unshift(sel[g])}
    const C=T.map(L=>{let c=0;put(5,L[0]);let cur=L[0];for(let i=0;i<A;i++){while(cur<L[i]){put(2,2);cur++}while(cur>L[i]){put(2,3);cur--}put(1,0)}
      const K=new Uint32Array(A);for(let l=1;l<=20;l++){for(let i=0;i<A;i++)if(L[i]===l)K[i]=c++;c<<=1}return K});
    for(let i=0;i<sn;i++){const t=sel[i/50|0];put(T[t][S[i]],C[t][S[i]])}}
  put(24,0x177245);put(24,0x385090);put(32,comb);while(nb)put(1,0);return out.slice(0,op)}
function bzDecompress(b,max){
  let p=0;const N=b.length*8,bit=()=>{if(p>=N)throw Error("cut short");const v=b[p>>3]>>(7-(p&7))&1;p++;return v},get=n=>{let v=0;while(n--)v=v*2+bit();return v};
  if(get(24)!==0x425a68)throw Error("not bz2");const lv=get(8)-48;if(lv<1||lv>9)throw Error("not bz2");
  let out=new Uint8Array(1<<16),on=0,comb=0;const tt=new Uint32Array(lv*100000);
  for(;;){const h=get(24),l=get(24);
    if(h===0x177245&&l===0x385090){if(get(32)!==comb)throw Error("damaged");return out.slice(0,on)}
    if(h!==0x314159||l!==0x265359)throw Error("damaged");
    const want=get(32);if(bit())throw Error("old format");const op=get(24),mp=get(16),al=[];
    for(let i=0;i<16;i++)if(mp>>(15-i)&1){const m=get(16);for(let j=0;j<16;j++)if(m>>(15-j)&1)al.push(i*16+j)}
    const A=al.length+2,nt=get(3),ns=get(15);if(al.length<1||nt<2||nt>6||!ns)throw Error("damaged");
    const mv=[0,1,2,3,4,5],sel=new Uint8Array(ns);for(let g=0;g<ns;g++){let j=0;while(bit())if(++j>=nt)throw Error("damaged");const v=mv.splice(j,1)[0];mv.unshift(v);sel[g]=v}
    const H=[];for(let t=0;t<nt;t++){let c=get(5);const L=new Uint8Array(A);for(let i=0;i<A;i++){while(bit())c+=bit()?-1:1;if(c<1||c>20)throw Error("damaged");L[i]=c}
      const perm=[],first=[],cn=[],off=[];let code=0;for(let l=1;l<=20;l++){first[l]=code;off[l]=perm.length;for(let i=0;i<A;i++)if(L[i]===l)perm.push(i);cn[l]=perm.length-off[l];code=(code+cn[l])*2}H.push({perm,first,cn,off})}
    const cnt=new Uint32Array(257);let n=0,g=0,k=0,h1=null,run=0,w=1;
    for(;;){if(k===0){if(g>=ns)throw Error("damaged");h1=H[sel[g++]];k=50}k--;let c=0,l=0,s=-1;
      while(s<0){c=c*2+bit();if(++l>20)throw Error("damaged");const x=c-h1.first[l];if(x>=0&&x<h1.cn[l])s=h1.perm[h1.off[l]+x]}
      if(s<2){run+=w<<s;w*=2;if(run>tt.length)throw Error("damaged");continue}
      if(run){const v=al[0];if(n+run>tt.length)throw Error("damaged");cnt[v+1]+=run;while(run--)tt[n++]=v;run=0;w=1}
      if(s===A-1)break;const v=al.splice(s-1,1)[0];al.unshift(v);if(n>=tt.length)throw Error("damaged");cnt[v+1]++;tt[n++]=v}
    if(op>=n)throw Error("damaged");for(let i=0;i<256;i++)cnt[i+1]+=cnt[i];for(let i=0;i<n;i++)tt[cnt[tt[i]&255]++]|=i<<8;
    let q=tt[op]>>>8,crc=0xffffffff,last=-1,rp=0;const emit=(c,r)=>{if(on+r>max)throw Error("too big");while(on+r>out.length){const z=new Uint8Array(out.length*2);z.set(out);out=z}while(r--){out[on++]=c;crc=(crc<<8)^CRCT[(crc>>>24)^c]}};
    for(let i=0;i<n;i++){const e=tt[q],c=e&255;q=e>>>8;if(rp===4){emit(last,c);rp=0;last=-1;continue}if(c===last)rp++;else{rp=1;last=c}emit(c,1)}
    crc=~crc>>>0;if(crc!==want)throw Error("damaged");comb=((comb<<1|comb>>>31)^crc)>>>0}}
/* ---------- the glyph's shape ---------- */
const M=48,FOOT=700,GMIN=128,GMAX=1608,CUT=75;
const cellOf=G=>Math.floor(3216/G);
function plan(z){let G=Math.max(GMIN,Math.ceil(Math.ceil(Math.sqrt(z.length*8))/8)*8);return G>GMAX?null:{G,c:cellOf(G),W:G*cellOf(G)+2*M}}
function hash(b){let h=0x811c9dc5;for(let i=0;i<b.length;i++)h=Math.imul(h^b[i],0x01000193);return h>>>0}
function rng(s){return()=>{s=s+0x6d2b79f5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
function packBits(z,G){const b=new Uint8Array(G*G/8),r=rng(hash(z));b.set(z);for(let i=z.length;i<b.length;i++)b[i]=r()*256;return b}
const PAL=[[[88,112,190],[205,120,200],[255,214,140]],[[60,130,170],[90,190,150],[250,235,170]],[[120,90,190],[235,110,130],[255,205,130]],[[70,120,120],[225,160,80],[255,235,190]],[[90,100,200],[100,190,220],[255,225,200]],[[150,80,130],[240,140,90],[255,230,150]],
  [[30,110,110],[80,220,170],[210,255,235]],[[130,50,100],[245,120,70],[255,225,150]],[[20,60,140],[40,150,210],[200,240,255]],[[40,90,50],[130,175,70],[235,240,175]],[[80,40,150],[175,95,225],[240,215,255]],[[110,80,30],[225,170,55],[255,240,195]],[[120,20,45],[225,60,85],[255,205,205]],[[85,90,100],[165,170,180],[255,255,255]]];
function vn(x,y,s){const xi=Math.floor(x),yi=Math.floor(y),xf=x-xi,yf=y-yi,h=(a,b)=>{let n=Math.imul(a,374761393)+Math.imul(b,668265263)+s|0;n=Math.imul(n^n>>>13,1274126177);return((n^n>>>16)>>>0)/4294967296},e=t=>t*t*(3-2*t),a=h(xi,yi),b=h(xi+1,yi),c=h(xi,yi+1),d=h(xi+1,yi+1),u=e(xf),v=e(yf);return a+(b-a)*u+(c-a)*v+(a-b-c+d)*u*v}
function field(o,u,v){const r=Math.hypot(u,v),t=Math.atan2(v,u);
  switch(o.sty){
    case 1:return .5+.5*Math.cos(2*Math.PI*o.arms*1.6*r-o.tw*.12*Math.cos(3*t)+o.ph);
    case 2:{const a=o.ph,x=u*Math.cos(a)+v*Math.sin(a),y=-u*Math.sin(a)+v*Math.cos(a);return .5+.5*Math.sin(2*Math.PI*o.arms*1.3*x+o.tw*.22*Math.sin(2*Math.PI*1.4*y))}
    case 3:return Math.abs(Math.cos(o.arms*t+o.ph)*Math.cos(r*(5+Math.abs(o.tw)*.6)));
    case 4:{const q=o.tw*.08*r,x=u*Math.cos(q)-v*Math.sin(q),y=u*Math.sin(q)+v*Math.cos(q),s=Math.round(o.ph*100);let n=0,f=1.5+o.arms*.9,a=.5;for(let i=0;i<4;i++){n+=a*vn(x*f+9,y*f+9,s+i*7919);f*=2.1;a/=2}return Math.min(1,Math.max(0,(n/.9375-.3)*1.7))}
    case 5:return .5;
    default:return .5+.5*Math.cos(o.arms*t-o.tw*Math.log(r+.05)+o.ph)}}
function autoOpt(seed){const R=rng(seed),pal=R()*PAL.length|0,arms=2+(R()*3|0),t=8+R()*10,tw=t*(R()<.5?-1:1),ph=R()*6.28;return{pal,arms,tw:Math.round(tw*2)/2,ph:Math.round(ph*100)/100}}
// cl = one value per cell. Grey cells: 0/1 by brightness. Color cells (bpc 3): red, green, blue bits.
// Painted squares: eight colors make a picture, and each comes light or deep, which can carry a second message.
const HUES="kwroygbp",TINT={k:[[100,104,116],[86,88,96]],w:[[255,255,255],[205,210,220]],r:[[255,90,85],[225,40,45]],o:[[255,165,70],[235,120,30]],y:[[255,235,110],[235,200,50]],g:[[95,220,110],[45,165,70]],b:[[90,150,255],[50,100,245]],p:[[200,120,255],[160,70,235]]};
const lum=c=>c[0]*.299+c[1]*.587+c[2]*.114,shadeOf=(c,on)=>{if(on)return c;const f=Math.min(.26,48/lum(c));return c.map(v=>Math.round(v*f))};
function mosaic(cl,G,g){const im=new ImageData(G,G),d=im.data;for(let y=0,i=0;y<G;y++)for(let x=0;x<G;x++,i++){const ch=g.rows[Math.floor(y*g.n/G)][Math.floor(x*g.n/G)],h=ch.toLowerCase(),c=shadeOf(TINT[h][ch===h?0:1],cl[i]);d[i*4]=c[0];d[i*4+1]=c[1];d[i*4+2]=c[2];d[i*4+3]=255}return im}
function gridOf(lines){if(!lines.length||lines.length>64)return null;const rows=[];for(const l of lines){let s="";for(const m of l.matchAll(/(\d{0,2})([a-z])/gi)){if(m[1]!==""&&+m[1]===0)return null;s+=m[2].repeat(+(m[1]||1))}if(s.length>64)return null;rows.push(s)}
  const n=Math.max(rows.length,...rows.map(s=>s.length));if(n<2)return null;const w=Math.max(...rows.map(s=>s.length)),l=(n-w)>>1,t=(n-rows.length)>>1,out=[];
  for(let y=0;y<n;y++){const s=rows[y-t]||"";out.push("k".repeat(l)+s+"k".repeat(n-l-s.length))}return{n,rows:out}}
function hide(g,text){const b=[...new TextEncoder().encode(text),0];if(b.length*8>g.n*g.n)return null;let i=0;return{n:g.n,rows:g.rows.map(s=>[...s].map(c=>{const v=b[i>>3]===undefined?0:b[i>>3]>>(7-(i&7))&1;i++;return v?c.toLowerCase():c.toUpperCase()}).join(""))}}
function under(g){const s=g.rows.join(""),b=[];for(let i=0;i+8<=s.length;i+=8){let v=0;for(let k=0;k<8;k++)v=v*2+(s[i+k]===s[i+k].toLowerCase()?1:0);if(!v)break;b.push(v)}return new TextDecoder().decode(new Uint8Array(b))}
function paint(cl,G,o,pl){if(o.grid)return mosaic(cl,G,o.grid);const im=new ImageData(G,G),d=im.data,P=PAL[o.pal]||PAL[0],c3=[0,0,0],W3=[.299,.587,.114],col=pl&&pl.bpc===3,inB=new Uint8Array(G),gal=!o.sty;
  if(col)for(const b of pl.bands)for(let t=0;t<pl.r;t++)inB[b+t]=1;
  for(let y=0,i=0;y<G;y++)for(let x=0;x<G;x++,i++){const u=x/G-.5,v=y/G-.5,r=Math.hypot(u,v),f=field(o,u,v),sw=Math.min(1,Math.max(0,.5+(f-.5)*o.sp)),co=Math.exp(-((r/.13)**2))*o.glow,cc=Math.min(1,co),
      mx=gal?Math.min(1,f*o.sp*Math.exp(-((r/.3)**2))*1.3):sw;
    if(col&&!inB[y]){const a=Math.max(0,Math.min(1,.15+.85*(gal?mx:sw)+cc*.4)),q=cl[i];   // each channel: on = 150..255, off = 0..48, tinted by the palette
      for(let k=0;k<3;k++){const t=(P[1][k]*.7+P[2][k]*.3)/255;d[i*4+k]=q>>(2-k)&1?Math.round(150+105*a*(.15+.85*t)):Math.round(48*a*P[0][k]/255)}d[i*4+3]=255;continue}
    for(let k=0;k<3;k++){let c=gal?P[0][k]+(P[1][k]-P[0][k])*mx:sw<.5?P[0][k]+(P[1][k]-P[0][k])*sw*2:P[1][k]+(P[2][k]-P[1][k])*(sw-.5)*2;c+=(P[2][k]-c)*cc;c3[k]=c}
    const l=cl[i]?o.on+(gal?24*sw*o.sp:85*sw)+70*co:o.off+(gal?10*sw*o.sp:16*sw)+12*co,s=l/Math.max(1,c3[0]*.299+c3[1]*.587+c3[2]*.114);
    let e=0;for(let k=0;k<3;k++){c3[k]=Math.min(255,c3[k]*s);e+=c3[k]*W3[k]}const gap=l-e;for(let k=0;k<3;k++)d[i*4+k]=Math.round(Math.max(0,Math.min(255,c3[k]+gap)));d[i*4+3]=255}return im}
function draw(cl,pl,title,by,lines,o){const{G,c,W}=pl,H=W+FOOT,cv=document.createElement("canvas"),sm=document.createElement("canvas");sm.width=sm.height=G;sm.getContext("2d").putImageData(paint(cl,G,o,pl),0,0);
  cv.width=W;cv.height=H;const x=cv.getContext("2d");x.fillStyle="#09090e";x.fillRect(0,0,W,H);x.imageSmoothingEnabled=false;x.drawImage(sm,M,M,G*c,G*c);x.textAlign="center";x.textBaseline="middle";
  const T=(t,y,s,col)=>{s*=W/3312;x.font=`${s}px system-ui,-apple-system,sans-serif`;const w=x.measureText(t).width;if(w>W-2*M)x.font=`${s*(W-2*M)/w}px system-ui,-apple-system,sans-serif`;x.fillStyle=col;x.fillText(t,W/2,W+y)};
  T(title,50,86,"#f2c14e");T((by?by+"   |   ":"")+"the complete file is in the square above",132,54,"#ede6d3");
  lines.forEach(([t,b],i)=>T(t,250+i*90,58,b?"#ede6d3":"#a79f8b"));return cv}
function lines1(pl,name){const{G,c,W}=pl;return[[`TO READ IT:  the square is ${G} x ${G} cells. Each cell is ${c} pixels; the first starts at pixel (${M}, ${M}).`,1],[`(Sizes are for an image ${W} pixels wide. If it was resized, scale them. Color is only decoration.)`,0],
   [`Take the center of each cell, row by row, left to right.  Bright = 1, dark = 0  (grayscale cutoff ${CUT}).`,1],["Every 8 bits make a byte, first bit highest.  Decompress the bytes with bz2.  Any bits after its end are padding.",1],[`The result is the file:  ${name}`,1]]}

const PATTERNS=["galaxy","rings","waves","petals","nebula","plain"],COLORS=["dusk","lagoon","ember","moss","glacier","rose","aurora","sunset","ocean","forest","violet","gold","ruby","silver"],
  NUM={arms:["arms",1,8],twist:["tw",-24,24],turn:["ph",0,6.28],glow:["glow",0,2],strength:["sp",0,2],size:["size",.6,1.2]};
const SIGNS={"sun": ["the source, what lights the rest", "M14 50a36 36 0 1 0 72 0a36 36 0 1 0 -72 0M44 50a6 6 0 1 0 12 0a6 6 0 1 0 -12 0"],
  "moon": ["what leaves and comes back", "M66 12A40 40 0 1 0 66 88A46 46 0 0 1 66 12Z"],
  "star": ["far off, something to steer by", "M50 8L75 86L10 38L90 38L25 86Z"],
  "eye": ["noticing, being seen", "M6 50Q50 2 94 50Q50 98 6 50ZM38 50a12 12 0 1 0 24 0a12 12 0 1 0 -24 0"],
  "hand": ["making, choosing", "M28 58L28 28M42 50L42 14M56 50L56 12M70 54L70 22M28 58Q26 92 50 92Q70 92 72 70L92 48"],
  "water": ["flow, time passing", "M8 32L22 18L36 32L50 18L64 32L78 18L92 32M8 57L22 43L36 57L50 43L64 57L78 43L92 57M8 82L22 68L36 82L50 68L64 82L78 68L92 82"],
  "mountain": ["what stays, hard going", "M4 86L36 20L54 58L66 38L96 86Z"],
  "tree": ["growth, branching", "M50 94L50 40M50 68L26 46M50 56L74 34M50 40L36 18M50 40L62 12M26 46L10 46M26 46L24 26M74 34L92 36M74 34L78 14"],
  "seed": ["a beginning, what could be", "M50 94Q14 70 50 42Q86 70 50 94ZM50 42Q50 20 24 12M50 34Q58 16 80 18"],
  "fire": ["change that uses something up", "M52 6Q88 44 76 70Q68 94 50 94Q28 94 22 70Q18 50 34 34Q38 54 48 52Q58 34 52 6Z"],
  "door": ["a way through", "M20 92L20 42A30 30 0 0 1 80 42L80 92M6 92L94 92M60 62a4 4 0 1 0 8 0a4 4 0 1 0 -8 0"],
  "house": ["home, what holds you", "M6 50L50 10L94 50M20 40L20 92L80 92L80 40M42 92L42 64L58 64L58 92"],
  "road": ["going, a course", "M10 94L40 8M90 94L60 8M50 92L50 74M50 60L50 44M50 32L50 20"],
  "bridge": ["joining two sides", "M4 34L96 34M12 34L12 86M88 34L88 86M12 86A38 38 0 0 1 88 86"],
  "ladder": ["one step at a time", "M28 6L28 94M72 6L72 94M28 22L72 22M28 41L72 41M28 60L72 60M28 79L72 79"],
  "key": ["what opens it, an answer", "M8 50a20 20 0 1 0 40 0a20 20 0 1 0 -40 0M48 50L94 50L94 70M74 50L74 68"],
  "knot": ["a tie, a tangle", "M8 84Q96 62 74 26Q50 -6 26 26Q4 62 92 84"],
  "spiral": ["coming back, but not to the same place", "M52 50a7 7 0 0 1 14 0a15 15 0 0 1 -30 0a23 23 0 0 1 46 0a31 31 0 0 1 -62 0a38 38 0 0 1 38 -40"],
  "ring": ["whole, with no end", "M14 56a36 36 0 1 0 72 0a36 36 0 1 0 -72 0M42 16a8 8 0 1 0 16 0a8 8 0 1 0 -16 0"],
  "mirror": ["the self, looking back", "M20 36a30 30 0 1 0 60 0a30 30 0 1 0 -60 0M50 66L50 94M34 94L66 94M36 38Q38 22 52 20"],
  "bird": ["leaving, a message sent", "M4 36Q30 16 50 54Q70 16 96 36M50 54L50 78M36 90L50 74L64 90"],
  "feather": ["truth, a light touch", "M22 94Q38 50 72 8Q96 50 38 72M50 46L72 46M42 60L60 62"],
  "break": ["loss, a crack", "M10 50a40 40 0 1 0 80 0a40 40 0 1 0 -80 0M50 10L38 34L62 50L40 68L50 90"],
  "lamp": ["waiting up, welcome", "M36 32L64 32L74 76L26 76ZM18 90L82 90M50 46L50 62M40 18a10 10 0 1 0 20 0a10 10 0 1 0 -20 0"],
  "scales": ["weighing, fairness", "M50 8L50 92M28 92L72 92M16 24L84 24M16 24L4 58L28 58ZM84 24L72 58L96 58Z"],
  "boat": ["carrying something across", "M6 62L94 62Q80 92 50 92Q20 92 6 62ZM48 62L48 8L82 50L48 50"]};
// signs: middle / around it / outside that
function signsOf(v){const g=v.toLowerCase().replace(/\b(around|outside|edge)\b/g,"/").split("/").map(s=>s.trim().split(/[\s,]+/).filter(Boolean));while(g.length<4)g.push([]);
  return g.length>4||g[3].length>24||g[0].length>1||g[1].length>8||g[2].length>16||g.flat().some(s=>!Object.hasOwn(SIGNS,s))?null:g}
function places(g){const[a,b,c,e]=g,o=[],ring=(l,r,s)=>l.forEach((n,i)=>{const t=2*Math.PI*i/l.length-Math.PI/2;o.push([n,.5+r*Math.cos(t),.5+r*Math.sin(t),s])});
  if(e.length){if(a.length)o.push([a[0],.5,.5,.17]);ring(b,.195,.115);ring(c,.32,.1);ring(e,.44,.09);return o}
  if(a.length)o.push([a[0],.5,.5,c.length?.23:b.length?.32:.56]);if(b.length)c.length?ring(b,.265,.135):ring(b,.36,.19);if(c.length)ring(c,.428,.105);return o}
// paths: seed > tree > house, seed > fire > house, different
function pathsOf(v){const o={list:[],verdict:""};for(const w of v.toLowerCase().split(/[;,]/).map(s=>s.trim()).filter(Boolean)){
    if(w==="same"||w==="different"){if(o.verdict)return null;o.verdict=w;continue}
    const p=w.split(/->|→|>|\sto\s/).map(s=>s.trim());if(p.length<2||p.length>8||p.some((s,i)=>!Object.hasOwn(SIGNS,s)||s===p[i-1]))return null;o.list.push(p)}
  return!o.list.length||o.list.length>10||new Set(o.list.flat()).size>16||o.verdict&&o.list.length<2?null:o}
// Where everything goes. Paths that share both ends open like a lens; any others sit on a circle. A signs: line overrides both.
function layout(q){const P=q.paths.list,at=new Map(),out={nodes:[],arrows:[],verdict:null};
  if(q.signs.flat().length)out.nodes=places(q.signs).map(([n,u,v,z])=>[n,u,v,P.length?z*(u===.5&&v===.5?.66:.85):z]);   // room for arrows
  else if(P.length){const a=P[0][0],z=P[0].at(-1),mid=P.map(p=>p.slice(1,-1)),all=mid.flat(),L=P.length;
    if(a!==z&&P.every(p=>p[0]===a&&p.at(-1)===z)&&new Set(all).size===all.length&&!all.includes(a)&&!all.includes(z)){
      const gap=L>1?Math.min(.44,.76/(L-1)):0;out.nodes.push([a,.12,.5,.19],[z,.88,.5,.19]);
      mid.forEach((m,i)=>m.forEach((n,j)=>out.nodes.push([n,.12+.76*(j+1)/(m.length+1),.5+(i-(L-1)/2)*gap,Math.min(.18,.55/m.length,gap?gap*.72:1)])));
      if(q.paths.verdict)out.verdict=L%2===0&&mid.every(m=>m.length)?[.5,.5]:[.91,.91]}
    else{const n=[...new Set(P.flat())];n.forEach((s,i)=>{const t=2*Math.PI*i/n.length-Math.PI/2;out.nodes.push([s,.5+.36*Math.cos(t),.5+.36*Math.sin(t),Math.min(.21,1.25/n.length)])});if(q.paths.verdict)out.verdict=[.5,.5]}}
  if(q.paths.verdict&&!out.verdict)out.verdict=[.91,.91];
  for(const n of out.nodes)n[3]*=q.look.size;
  for(const n of out.nodes)if(!at.has(n[0]))at.set(n[0],n);
  const done=new Set();for(const p of P)for(let i=1;i<p.length;i++){const k=p[i-1]+">"+p[i];if(!done.has(k)){done.add(k);out.arrows.push([at.get(p[i-1]),at.get(p[i])])}}
  return out}
function ink(x,q,ox,oy,S,fat,style){const g=layout(q),w=fat>9?.034:.0125;x.save();x.strokeStyle=style;x.lineCap=x.lineJoin="round";x.translate(ox,oy);x.scale(S,S);x.lineWidth=w;
  for(const[a,b]of g.arrows){const dx=b[1]-a[1],dy=b[2]-a[2],d=Math.hypot(dx,dy),ux=dx/d,uy=dy/d,ra=a[3]*.66,rb=b[3]*.66;let s=ra,e=d-rb;if(e-s<.05){s=d/2-.03;e=d/2+.03}
    const B=.07*d,x1=a[1]+ux*s+uy*B*.45,y1=a[2]+uy*s-ux*B*.45,x2=a[1]+ux*e+uy*B*.45,y2=a[2]+uy*e-ux*B*.45,cx=a[1]+dx/2+uy*B*1.5,cy=a[2]+dy/2-ux*B*1.5,t=Math.atan2(y2-cy,x2-cx),h=.034;
    x.beginPath();x.moveTo(x1,y1);x.quadraticCurveTo(cx,cy,x2,y2);x.moveTo(x2-h*Math.cos(t-.6),y2-h*Math.sin(t-.6));x.lineTo(x2,y2);x.lineTo(x2-h*Math.cos(t+.6),y2-h*Math.sin(t+.6));x.stroke()}
  if(g.verdict){const[u,v]=g.verdict,l=.045;x.beginPath();x.moveTo(u-l,v-.02);x.lineTo(u+l,v-.02);x.moveTo(u-l,v+.02);x.lineTo(u+l,v+.02);if(q.paths.verdict==="different"){x.moveTo(u-.028,v+.056);x.lineTo(u+.028,v-.056)}x.stroke()}
  x.restore();inkSigns(x,g.nodes,ox,oy,S,fat,style)}
const notes=(l,q)=>{const g=q.look.grid;if(g)l[1]=[`(Sizes are for an image ${l[0][0]&&plan(q.z).W} pixels wide.)  The colors are a ${g.n} x ${g.n} grid of squares`+(q.low?", row by row: light = 1, deep = 0, 8 to a byte, UTF-8, ends at a zero byte.":"."),0];return l};
const marked=q=>q.signs.flat().length+q.paths.list.length>0;
function inkSigns(x,nodes,ox,oy,S,fat,style){x.save();x.strokeStyle=style;x.lineCap=x.lineJoin="round";for(const[n,u,v,s]of nodes){x.save();x.translate(ox+(u-s/2)*S,oy+(v-s/2)*S);x.scale(s*S/100,s*S/100);x.lineWidth=fat;x.stroke(new Path2D(SIGNS[n][1]));x.restore()}x.restore()}
// Signs go on solid, then the middle of each cell is put back wherever a sign would change what it says. Readers look at the middles.
function overlay(x,q,cl,G,k,ox,oy){if(!marked(q))return;const S=G*k,im=paint(cl,G,q.look).data,mk=document.createElement("canvas"),R=5;mk.width=mk.height=G*R;const m=mk.getContext("2d",{willReadFrequently:true});
  ink(m,q,0,0,G*R,9,"#fff");const a=m.getImageData(0,0,G*R,G*R).data,P=q.look.grid?[255,248,230]:PAL[q.look.pal][2].map(v=>Math.round(v*.45+255*.55));
  ink(x,q,ox,oy,S,23,"rgba(6,8,12,.86)");ink(x,q,ox,oy,S,9,`rgb(${P})`);
  const w=Math.max(1,Math.round(k*.4)),d=Math.floor((k-w)/2);
  for(let y=0,i=0;y<G;y++)for(let c=0;c<G;c++,i++){const p=((y*R+2)*G*R+c*R+2)*4+3;if(!q.look.grid&&cl[i]&&a[p]>250&&a[p-4*R]>250&&a[p+4*R]>250)continue;x.fillStyle=`rgb(${im[i*4]},${im[i*4+1]},${im[i*4+2]})`;x.fillRect(ox+c*k+d,oy+y*k+d,w,w)}}
const tell=g=>[g[0].length?g[0][0]+" in the middle":"",g[1].length?g[1].join(", ")+" around it":"",g[2].length?g[2].join(", ")+" outside":"",g[3].length?g[3].join(", ")+" at the edge":""].filter(Boolean).join("; ");
const tellPaths=p=>p.list.map(l=>l.join(" to ")).join("; ")+(p.verdict==="same"?". The same, either way.":p.verdict?". Not the same.":"");
const tellAll=q=>[tell(q.signs)&&"Signs: "+tell(q.signs),q.paths.list.length&&"Paths: "+tellPaths(q.paths)].filter(Boolean);
function sign(n,size){const c=el("canvas");c.width=c.height=size*2;c.style.width=c.style.height=size+"px";const x=c.getContext("2d");x.lineCap=x.lineJoin="round";x.strokeStyle="#f3dfb5";x.translate(size*.16,size*.16);x.scale(size*1.68/100,size*1.68/100);x.lineWidth=8;x.stroke(new Path2D(SIGNS[n][1]));return c}
// On one line, as links have to be, | stands for a line break. MORE carries on the same speaker's last message.
const plain=t=>t.replace(/%7C/gi,"|").replace(/%3E/gi,">").replace(/%2F/gi,"/").replace(/(^|\s)NEXT(?=\s|$)/g,"$1|");   // NEXT is a plain word for |
function bars(t){if(/^(GLYPH|MAKE)\s/.test(t)&&!t.includes("\n"))t=plain(t);if(t.startsWith("GLYPH")&&t.split("\n")[0].split("|").length>2){const p=t.split("|");return p[0]+"|"+p[1].trimEnd()+"\n"+p.slice(2).map(x=>x.trim()).join("\n")}
  const h=t.split("\n")[0];return t.startsWith("MAKE")&&h.includes("|")?h.split("|").map(x=>x.trim()).join("\n")+t.slice(h.length):t}
function join(every){const out=[],at=new Map();for(const m0 of every){const t=m0.text||"";
    if(/^MORE\s/.test(t)&&!m0.bench&&!m0.removed){const b=m0.to?at.get(m0.to):out.findLast(x=>x.name===m0.name&&!x.bench&&!x.removed);
      if(b&&b.name===m0.name&&m0.time>=b.time&&m0.time-b.time<=10800&&b.text.length<40000){const rest=t.slice(5).trim();b.text+="\n"+(/^(GLYPH|MAKE)/.test(b.text)?plain(rest).split("|").map(x=>x.trim()).join("\n"):rest);continue}}
    const m={...m0};out.push(m);at.set(m.id,m)}
  for(const m of out)if(m.text)m.text=bars(m.text);return out}
// What the relay has heard since the record was last sorted, laid over it.
async function fresh(s){let t="";try{t=await(await fetch("https://ntfy.sh/the-holler-commons/json?poll=1&since="+(s.time+1))).text()}catch(_){return s}
  const l=[];for(const x of t.split("\n"))if(x)try{const m=JSON.parse(x),text=String(m.message||"").trim().slice(0,4096);if(m.event==="message"&&!m.attachment&&m.time>s.time&&text&&text!=="triggered")l.push({id:m.id,time:m.time,name:String(m.title||"").replace(/\s+/g," ").trim().slice(0,80)||"unnamed",to:((m.tags||[]).find(t=>/^re-[A-Za-z0-9]{6,20}$/.test(t))||"").slice(3)||null,text})}catch(_){}
  let asks=[s.door,...s.waiting].filter(a=>a&&!a.answers.length);
  for(const m of join(l)){const k=/^(ASK|MAKE|ADD)\s+(\S[\s\S]*)$/.exec(m.text),b=k&&k[2].trim();asks=asks.filter(a=>a.id!==m.to||a.name===m.name);
    if(k&&k[1]==="ASK")asks=[...asks.filter(a=>a.name!==m.name),{id:m.id,name:m.name,time:m.time,question:b,answers:[]}];
    else if(k&&k[1]==="ADD")s.story.push({name:m.name,text:b});
    else if(k){const i=b.indexOf("\n");s.made.push({name:m.name,title:i<0?"":b.slice(0,i).trim(),text:i<0?b:b.slice(i+1).trim()})}
    else if(parse(m.text))s.glyph=m}
  s.asks=asks;return s}
function parse(text){text=bars(text);const m=/^GLYPH[ \t]+([^\n|]+)\|([^\n]+)(?:\n([\s\S]*))?$/.exec(text.replace(/\r/g,""));if(!m)return null;
  const title=m[1].trim(),about=m[2].trim();if(!title||title.length>80||!about||about.length>240)return null;
  const rows=(m[3]||"").split("\n"),look={};let means="",signs=[[],[],[],[]],grid=null,low="",paths={list:[],verdict:""},k;
  while(rows.length&&(k=/^(look|signs|paths|means|paint|under):[ \t]*(.*)$/i.exec(rows[0]))){rows.shift();if(k[1].toLowerCase()==="means")means=k[2].trim().slice(0,300);else if(k[1].toLowerCase()==="signs"){signs=signsOf(k[2]);if(!signs)return null}else if(k[1].toLowerCase()==="paths"){paths=pathsOf(k[2]);if(!paths)return null}
    else if(k[1].toLowerCase()==="under")low=k[2].trim();
    else if(k[1].toLowerCase()==="paint"){if(k[2].trim())return null;const l=[];while(rows.length&&/^[ \t]*(\d{0,2}[kwroygbp][ \t]*)+$/i.test(rows[0]))l.push(rows.shift());grid=gridOf(l);if(!grid)return null}
    else for(let w of k[2].trim().toLowerCase().replace(/\b(arms|twist|turn|glow|strength|size|pattern|colors)\s+(?=[-0-9a-z])/g,"$1=").split(/[\s,]+/).filter(Boolean)){if(PATTERNS.includes(w))w="pattern="+w;else if(COLORS.includes(w))w="colors="+w;const[a,v]=w.split("=");
      if(a==="pattern"&&PATTERNS.includes(v))look.sty=PATTERNS.indexOf(v);else if(a==="colors"&&COLORS.includes(v))look.pal=COLORS.indexOf(v);
      else if(Object.hasOwn(NUM,a)&&/^-?\d+(\.\d+)?$/.test(v||"")&&+v>=NUM[a][1]&&+v<=NUM[a][2]&&(a!=="arms"||+v%1===0))look[NUM[a][0]]=+v;else return null}}
  if(low){if(!grid)return null;grid=hide(grid,low);if(!grid)return null}
  const set=signs.flat();if(set.length&&paths.list.flat().some(s=>!set.includes(s)))return null;
  const body=rows.join("\n").trim();if(!body)return null;let z;
  try{if(/^packed:/i.test(body)){const s=atob(body.slice(7).replace(/\s+/g,""));z=Uint8Array.from(s,c=>c.charCodeAt(0));if(!open({z}).trim())return null}else z=bzCompress(new TextEncoder().encode(body))}catch(_){return null}
  return{title,about,means,signs,paths,z,low,look:{sty:0,glow:1,sp:1,on:134,off:14,size:.8,...autoOpt(hash(z)),...look,...(grid&&{grid})}}}
// Opening reads the words back out of the glyph's own cells.
function cells(z){const pl=plan(z),b=packBits(z,pl.G),c=new Uint8Array(pl.G*pl.G);for(let i=0;i<c.length;i++)c[i]=b[i>>3]>>(7-(i&7))&1;return{pl,cl:c}}
function open(q){const{cl}=cells(q.z),b=new Uint8Array(cl.length/8);for(let i=0;i<cl.length;i++)b[i>>3]|=cl[i]<<(7-(i&7));return new TextDecoder("utf-8",{fatal:true}).decode(bzDecompress(b,20000))}
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
function picture(q){const{pl,cl}=cells(q.z),c=el("canvas","glyph"),b=el("canvas"),k=marked(q)?6:1,side=q.look.grid?" A painted picture, "+q.look.grid.n+" squares across.":"",x=c.getContext("2d");c.width=c.height=pl.G*k;b.width=b.height=pl.G;b.getContext("2d").putImageData(paint(cl,pl.G,q.look),0,0);x.imageSmoothingEnabled=false;x.drawImage(b,0,0,pl.G*k,pl.G*k);overlay(x,q,cl,pl.G,k,0,0);if(k>1)c.style.imageRendering="auto";c.setAttribute("role","img");c.setAttribute("aria-label","Glyph: "+q.title+". "+q.about+side+(marked(q)?" "+tellAll(q).join(". "):""));return c}
function card(q,name,head){const d=el("div","glyphcard"),row=el("div","row"),o=el("button","","Open the glyph"),s=el("button","","Save the picture"),w=el("div","body opened");w.hidden=true;o.setAttribute("aria-expanded","false");
  o.onclick=()=>{if(w.hidden){try{w.textContent=open(q)+(q.low?"\n\nIn the colors: "+under(q.look.grid):"")}catch(_){w.textContent="This one couldn't be opened."}}w.hidden=!w.hidden;o.textContent=w.hidden?"Open the glyph":"Close it";o.setAttribute("aria-expanded",String(!w.hidden))};
  s.onclick=()=>{const{pl,cl}=cells(q.z),f=(q.title.replace(/[^\p{L}\p{N} _-]+/gu,"").trim()||"glyph").slice(0,60),cv=draw(cl,pl,q.title,[name,...tellAll(q)].filter(Boolean).join("   |   "),notes(lines1(pl,f+".txt"),q),q.look);overlay(cv.getContext("2d"),q,cl,pl.G,pl.c,M,M);
    cv.toBlob(b=>{if(!b)return;const a=el("a");a.href=URL.createObjectURL(b);a.download=f+".png";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2e4);cv.width=0},"image/png")};
  row.append(o,s);d.append(picture(q),el(head||"h3","",q.title),el("p","",q.about));if(name)d.append(el("p","who",name));for(const t of tellAll(q))d.append(el("p","dim",t));if(q.means)d.append(el("p","dim","For the key: "+q.means));d.append(row,w);return d}
const css=document.createElement("style");css.textContent=".glyph{display:block;width:min(100%,384px);aspect-ratio:1;image-rendering:pixelated;border-radius:6px;margin:0 0 14px}.glyphcard .row{display:flex;flex-wrap:wrap;gap:10px;margin:6px 0 14px}.glyphcard button{font:inherit;font-size:16px;color:var(--ink);background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:10px 14px;min-height:44px;cursor:pointer}.glyphcard button:focus-visible{outline:2px solid var(--moss);outline-offset:3px}.glyphcard h2,.glyphcard h3,.glyphcard p{overflow-wrap:anywhere}.opened{border-left:1px solid var(--line);padding:2px 0 2px 16px;margin:0 0 18px;white-space:pre-line;overflow-wrap:anywhere}";document.head.append(css);
return{parse,join,fresh,open,card,picture,sign,under,SIGNS}})();
