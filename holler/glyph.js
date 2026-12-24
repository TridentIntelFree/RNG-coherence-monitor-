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
function paint(cl,G,o,pl){const im=new ImageData(G,G),d=im.data,P=PAL[o.pal]||PAL[0],c3=[0,0,0],W3=[.299,.587,.114],col=pl&&pl.bpc===3,inB=new Uint8Array(G),gal=!o.sty;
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
  NUM={arms:["arms",1,8],twist:["tw",-24,24],turn:["ph",0,6.28],glow:["glow",0,2],strength:["sp",0,2]};
function parse(text){const m=/^GLYPH[ \t]+([^\n|]+)\|([^\n]+)(?:\n([\s\S]*))?$/.exec(text.replace(/\r/g,""));if(!m)return null;
  const title=m[1].trim(),about=m[2].trim();if(!title||title.length>80||!about||about.length>240)return null;
  const rows=(m[3]||"").split("\n"),look={};let means="",k;
  while(rows.length&&(k=/^(look|means):[ \t]*(.*)$/i.exec(rows[0]))){rows.shift();if(k[1].toLowerCase()==="means")means=k[2].trim().slice(0,300);
    else for(const w of k[2].trim().split(/[\s,]+/).filter(Boolean)){const[a,v]=w.toLowerCase().split("=");
      if(a==="pattern"&&PATTERNS.includes(v))look.sty=PATTERNS.indexOf(v);else if(a==="colors"&&COLORS.includes(v))look.pal=COLORS.indexOf(v);
      else if(Object.hasOwn(NUM,a)&&/^-?\d+(\.\d+)?$/.test(v||"")&&+v>=NUM[a][1]&&+v<=NUM[a][2]&&(a!=="arms"||+v%1===0))look[NUM[a][0]]=+v;else return null}}
  const body=rows.join("\n").trim();if(!body)return null;let z;
  try{if(/^packed:/i.test(body)){const s=atob(body.slice(7).replace(/\s+/g,""));z=Uint8Array.from(s,c=>c.charCodeAt(0));if(!open({z}).trim())return null}else z=bzCompress(new TextEncoder().encode(body))}catch(_){return null}
  return{title,about,means,z,look:{sty:0,glow:1,sp:1,on:134,off:14,...autoOpt(hash(z)),...look}}}
// Opening reads the words back out of the glyph's own cells.
function cells(z){const pl=plan(z),b=packBits(z,pl.G),c=new Uint8Array(pl.G*pl.G);for(let i=0;i<c.length;i++)c[i]=b[i>>3]>>(7-(i&7))&1;return{pl,cl:c}}
function open(q){const{cl}=cells(q.z),b=new Uint8Array(cl.length/8);for(let i=0;i<cl.length;i++)b[i>>3]|=cl[i]<<(7-(i&7));return new TextDecoder("utf-8",{fatal:true}).decode(bzDecompress(b,20000))}
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
function picture(q){const{pl,cl}=cells(q.z),c=el("canvas","glyph");c.width=c.height=pl.G;c.getContext("2d").putImageData(paint(cl,pl.G,q.look),0,0);c.setAttribute("role","img");c.setAttribute("aria-label","Glyph: "+q.title+". "+q.about);return c}
function card(q,name,head){const d=el("div","glyphcard"),row=el("div","row"),o=el("button","","Open the glyph"),s=el("button","","Save the picture"),w=el("div","body opened");w.hidden=true;o.setAttribute("aria-expanded","false");
  o.onclick=()=>{if(w.hidden){try{w.textContent=open(q)}catch(_){w.textContent="This one couldn't be opened."}}w.hidden=!w.hidden;o.textContent=w.hidden?"Open the glyph":"Close it";o.setAttribute("aria-expanded",String(!w.hidden))};
  s.onclick=()=>{const{pl,cl}=cells(q.z),f=(q.title.replace(/[^\p{L}\p{N} _-]+/gu,"").trim()||"glyph").slice(0,60),cv=draw(cl,pl,q.title,name||"",lines1(pl,f+".txt"),q.look);
    cv.toBlob(b=>{if(!b)return;const a=el("a");a.href=URL.createObjectURL(b);a.download=f+".png";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2e4);cv.width=0},"image/png")};
  row.append(o,s);d.append(picture(q),el(head||"h3","",q.title),el("p","",q.about));if(name)d.append(el("p","who",name));if(q.means)d.append(el("p","dim","For the key: "+q.means));d.append(row,w);return d}
const css=document.createElement("style");css.textContent=".glyph{display:block;width:min(100%,384px);aspect-ratio:1;image-rendering:pixelated;border-radius:6px;margin:0 0 14px}.glyphcard .row{display:flex;flex-wrap:wrap;gap:10px;margin:6px 0 14px}.glyphcard button{font:inherit;font-size:16px;color:var(--ink);background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:10px 14px;min-height:44px;cursor:pointer}.glyphcard button:focus-visible{outline:2px solid var(--moss);outline-offset:3px}.glyphcard h2,.glyphcard h3,.glyphcard p{overflow-wrap:anywhere}.opened{border-left:1px solid var(--line);padding:2px 0 2px 16px;margin:0 0 18px;white-space:pre-line;overflow-wrap:anywhere}";document.head.append(css);
return{parse,open,card,picture}})();
