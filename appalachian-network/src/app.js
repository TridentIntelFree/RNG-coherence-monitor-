/* Appalachian Network — a private two-person messenger that runs entirely on the phone.

   Protocol AN1. Nothing here is new cryptography; it is standard parts, assembled plainly.

   Handshake (once per chat)
     Invite  "AN1I." b64url( 0x01 | X-Wing public key [1216] )
     Reply   "AN1R." b64url( 0x01 | inviteTag [8] | X-Wing ciphertext [1120] )
             inviteTag = SHA-256("AN1/invite|" || invite)[0..8]
     X-Wing  = ML-KEM-768 (NIST FIPS 203) + X25519, draft-connolly-cfrg-xwing-kem,
               from noble-post-quantum, bundled unmodified in this page.
     T       = SHA-256(invite || reply)            the whole transcript
     root    = HKDF-SHA-256(ss, salt "AppalachianNetwork/AN1", info "root|" || T)
     chainA  = HKDF(root, info "chain/A")   inviter sends on A
     chainB  = HKDF(root, info "chain/B")   joiner sends on B
     sid     = HKDF(root, info "sid")[0..4]  names the chat, so a message from
                                             another chat is refused by name
     words   = six words from HKDF(root, info "safety-words")[0..6], 48 bits.
               A man in the middle ends up holding two different roots, so the
               words cannot match on both phones. Comparing them aloud is the
               only authentication there is, and the chat does not open until
               both people confirm.

   Messages
     "AN1M." b64url( hdr | nonce [12] | AES-256-GCM(ct+tag) )
     hdr = 0x01 | role | sid [4] | counter [4]; AAD = "AN1M" || hdr
     Message key i = HKDF(chain, "msg"); chain <- HKDF(chain, "next"); the old
     chain is overwritten. Counters must increase: replays are refused, and a
     skipped message stays unreadable (its key was stepped past and destroyed).
     Plaintext is padded to 64-byte buckets so length leaks less.

   Keys live in memory only. Nothing is written to storage. Closing the app, or
   leaving it in the background for 10 minutes, wipes everything. */
(function(){
'use strict';
var TE=new TextEncoder(),TD=new TextDecoder();
var XW=PQXW.xwing,PK=1216,CT=1120,SALT=TE.encode('AppalachianNetwork/AN1'),IDLE_MS=10*60*1000;
var $=function(id){return document.getElementById(id);};

/* ---------- bytes ---------- */
function cat(a){var n=0,i,o,p=0;for(i=0;i<a.length;i++)n+=a[i].length;o=new Uint8Array(n);for(i=0;i<a.length;i++){o.set(a[i],p);p+=a[i].length;}return o;}
function b64(a){var s='',i;for(i=0;i<a.length;i++)s+=String.fromCharCode(a[i]);return btoa(s).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');}
function unb64(s){s=s.replace(/-/g,'+').replace(/_/g,'/');while(s.length%4)s+='=';var b=atob(s),a=new Uint8Array(b.length),i;for(i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return a;}
function u32(n){return new Uint8Array([(n>>>24)&255,(n>>>16)&255,(n>>>8)&255,n&255]);}
function rd32(a,o){return ((a[o]<<24)|(a[o+1]<<16)|(a[o+2]<<8)|a[o+3])>>>0;}
function eq(a,b){if(a.length!==b.length)return false;var d=0,i;for(i=0;i<a.length;i++)d|=a[i]^b[i];return d===0;}
function sha(b){return crypto.subtle.digest('SHA-256',b).then(function(d){return new Uint8Array(d);});}
function hkdf(ikm,info,len){
  return crypto.subtle.importKey('raw',ikm,'HKDF',false,['deriveBits']).then(function(k){
    return crypto.subtle.deriveBits({name:'HKDF',hash:'SHA-256',salt:SALT,info:TE.encode(info)},k,(len||32)*8);
  }).then(function(b){return new Uint8Array(b);});}
function wipe(a){if(a&&a.fill)a.fill(0);}

/* ---------- state: memory only ---------- */
var S;
function fresh(){return {stage:'idle',sk:null,invite:null,pending:null,reply:null,role:0,sid:null,words:null,
  tx:null,txN:0,rx:null,rxN:0,msgs:[]};}
function wipeAll(){
  if(S){wipe(S.sk);wipe(S.tx);wipe(S.rx);wipe(S.invite);wipe(S.pending);S.msgs.length=0;}
  S=fresh();
  ['text','pasteIn'].forEach(function(id){if($(id))$(id).value='';});}
S=fresh();

/* a single queue, so two taps can never race the ratchet */
var Q=Promise.resolve();
function serial(fn){var p=Q.then(fn,fn);Q=p.catch(function(){});return p;}

/* ---------- handshake ---------- */
function inviteTag(inv){return sha(cat([TE.encode('AN1/invite|'),inv])).then(function(h){return h.slice(0,8);});}
function keyFrom(ss,inv,rep,role){
  var root;
  return sha(cat([inv,rep])).then(function(T){return hkdf(ss,'root|'+b64(T));})
  .then(function(r){root=r;return Promise.all([hkdf(root,'chain/A'),hkdf(root,'chain/B'),hkdf(root,'sid',4),hkdf(root,'safety-words',6)]);})
  .then(function(x){
    wipe(root);wipe(ss);
    S.role=role;S.tx=role===0?x[0]:x[1];S.rx=role===0?x[1]:x[0];
    S.sid=x[2];S.words=Array.prototype.map.call(x[3],function(b){return WORDS[b];});wipe(x[3]);
    S.txN=0;S.rxN=0;S.stage='verify';});}
function makeInvite(){
  wipeAll();
  var kp=XW.keygen();S.sk=kp.secretKey;S.invite=cat([new Uint8Array([1]),kp.publicKey]);S.stage='inviting';
  return 'AN1I.'+b64(S.invite);}
function join(inv){
  if(inv.length!==1+PK||inv[0]!==1)return Promise.reject(new Error('That invite is incomplete — it probably got cut off. Ask them to send it again.'));
  var enc;try{enc=XW.encapsulate(inv.slice(1));}catch(e){return Promise.reject(new Error('That invite is damaged. Ask for a new one.'));}
  return inviteTag(inv).then(function(tag){
    var rep=cat([new Uint8Array([1]),tag,enc.cipherText]);S.reply='AN1R.'+b64(rep);
    return keyFrom(enc.sharedSecret,inv,rep,1);});}
function finish(rep){
  if(S.stage!=='inviting'||!S.sk)return Promise.reject(new Error('This is a reply, but there is no open invite here — the app was closed or the chat ended. Start a new chat.'));
  if(rep.length!==1+8+CT||rep[0]!==1)return Promise.reject(new Error('That reply is incomplete — it probably got cut off. Ask them to send it again.'));
  return inviteTag(S.invite).then(function(tag){
    if(!eq(tag,rep.slice(1,9)))throw new Error('That reply belongs to a different invite. Ask them to answer the one you sent most recently.');
    var ss;try{ss=XW.decapsulate(rep.slice(9),S.sk);}catch(e){throw new Error('Could not open that reply.');}
    var inv=S.invite;wipe(S.sk);S.sk=null;
    return keyFrom(ss,inv,rep,0);});}

/* ---------- messages ---------- */
function pad(b){var need=64-((b.length+2)%64);if(need===64)need=0;var o=new Uint8Array(2+b.length+need);
  o[0]=(b.length>>8)&255;o[1]=b.length&255;o.set(b,2);if(need)crypto.getRandomValues(o.subarray(2+b.length));return o;}
function unpad(b){var n=(b[0]<<8)|b[1];if(n>b.length-2)throw new Error('bad padding');return b.slice(2,2+n);}
function aes(mk){return crypto.subtle.importKey('raw',mk,'AES-GCM',false,['encrypt','decrypt']);}
function seal(text){
  var bytes=TE.encode(text);if(bytes.length>60000)return Promise.reject(new Error('That message is too long.'));
  var hdr=cat([new Uint8Array([1,S.role]),S.sid,u32(S.txN)]),nonce=crypto.getRandomValues(new Uint8Array(12)),mk,next;
  return Promise.all([hkdf(S.tx,'msg'),hkdf(S.tx,'next')]).then(function(x){mk=x[0];next=x[1];return aes(mk);})
  .then(function(k){wipe(mk);return crypto.subtle.encrypt({name:'AES-GCM',iv:nonce,additionalData:cat([TE.encode('AN1M'),hdr])},k,pad(bytes));})
  .then(function(ct){wipe(S.tx);S.tx=next;S.txN++;return 'AN1M.'+b64(cat([hdr,nonce,new Uint8Array(ct)]));});}
function open(blob){
  var hdr=blob.slice(0,10),nonce=blob.slice(10,22),body=blob.slice(22);
  if(blob.length<22+16+2||hdr[0]!==1)return Promise.reject(new Error('That message is damaged or from a newer version.'));
  if(!eq(hdr.slice(2,6),S.sid))return Promise.reject(new Error('That message belongs to a different chat.'));
  if(hdr[1]===S.role)return Promise.reject(new Error('That is your own message — paste what they sent you.'));
  var n=rd32(hdr,6);
  if(n<S.rxN)return Promise.reject(new Error('Already read, or arrived out of order. Its key has been destroyed, so it cannot be opened again.'));
  if(n-S.rxN>1000)return Promise.reject(new Error('That message is too far ahead to be real.'));
  // walk a COPY of the chain forward; commit only if the message authenticates
  var chain=S.rx.slice(),i=S.rxN,mk,skipped=n-S.rxN;
  function step(){if(i===n)return Promise.resolve();
    return hkdf(chain,'next').then(function(c){wipe(chain);chain=c;i++;return step();});}
  return step().then(function(){return Promise.all([hkdf(chain,'msg'),hkdf(chain,'next')]);})
  .then(function(x){mk=x[0];var next=x[1];
    return aes(mk).then(function(k){wipe(mk);
      return crypto.subtle.decrypt({name:'AES-GCM',iv:nonce,additionalData:cat([TE.encode('AN1M'),hdr])},k,body);})
    .then(function(pt){wipe(S.rx);wipe(chain);S.rx=next;S.rxN=n+1;
      return {text:TD.decode(unpad(new Uint8Array(pt))),skipped:skipped};},
      function(){wipe(chain);wipe(next);throw new Error('Could not open that message — it was altered, or it is not from this chat.');});});}

/* ---------- interface ---------- */
function note(t,warn){var el=$('note');el.textContent=t||'';el.className='note'+(warn?' warn':'');}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function btn(id,label,cls){return '<button id="'+id+'" class="b'+(cls?' '+cls:'')+'" type="button">'+label+'</button>';}
function inviteLink(){return location.origin+location.pathname+'#'+'AN1I.'+b64(S.invite);}
function share(text,what){
  if(navigator.share)return navigator.share({text:text}).then(function(){note(what+' handed to your share sheet.');},
    function(e){if(e&&e.name==='AbortError'){note('Not sent. Tap again when ready.');return;}return copy(text,what);});
  return copy(text,what);}
function copy(text,what){
  if(navigator.clipboard&&navigator.clipboard.writeText)
    return navigator.clipboard.writeText(text).then(function(){note(what+' copied. Paste it into any texting app and send it.');},
      function(){showRaw(text);});
  showRaw(text);return Promise.resolve();}
function showRaw(text){var t=$('raw');t.hidden=false;t.value=text;t.select();note('Select the text in the box and copy it.',true);}
function paste(){
  $('pasteBox').hidden=true;
  if(navigator.clipboard&&navigator.clipboard.readText)
    navigator.clipboard.readText().then(function(t){if(t&&t.trim())route(t);else note('Your clipboard is empty. Copy what they sent first.',true);},manual);
  else manual();}
function manual(){$('pasteBox').hidden=false;$('pasteIn').value='';$('pasteIn').focus();}
function route(txt){
  var m=txt.match(/AN1([IRM])\.([A-Za-z0-9\-_]+)/),bytes;
  if(!m){note('Nothing to open in what you pasted. Copy the whole invite, reply or message.',true);return;}
  try{bytes=unb64(m[2]);}catch(e){note('That looks damaged. Ask them to send it again.',true);return;}
  if(m[1]==='I'){
    if(S.invite&&eq(bytes,S.invite)){note('That is your own invite. Send it to them, then paste their reply.',true);return;}
    if(S.stage==='chat'&&!confirm('Join a new chat? The current one will end and its keys will be wiped.'))return;
    wipeAll();S.pending=bytes;S.stage='invited';render();return;}
  if(m[1]==='R'){serial(function(){return finish(bytes);}).then(function(){render();},function(e){note(e.message,true);});return;}
  if(S.stage!=='chat'){note('That is a chat message, but no chat is open. Start or join one first.',true);return;}
  serial(function(){return open(bytes);}).then(function(r){
    S.msgs.push({who:'them',text:r.text,t:Date.now()});renderLog();
    note(r.skipped?(r.skipped+' earlier message'+(r.skipped===1?' was':'s were')+' skipped and can no longer be opened.'):'',!!r.skipped);
  },function(e){note(e.message,true);});}
function send(){
  var t=$('text'),v=t.value;if(!v.trim()){note('Type something first.',true);return;}
  serial(function(){return seal(v);}).then(function(blob){
    S.msgs.push({who:'you',text:v,t:Date.now()});t.value='';renderLog();return share(blob,'Message');},
    function(e){note(e.message,true);});}
function end(msg,warn){wipeAll();render();note(msg||'Chat ended. Every key has been wiped.',warn);}
function renderLog(){
  var box=$('log'),h='',i;
  for(i=0;i<S.msgs.length;i++)h+='<div class="m '+S.msgs[i].who+'"><div class="mh">'+S.msgs[i].who+' · '+
    new Date(S.msgs[i].t).toLocaleTimeString([],{hour:'numeric',minute:'2-digit'})+'</div><div class="mb"></div></div>';
  box.innerHTML=h;var n=box.querySelectorAll('.mb');for(i=0;i<S.msgs.length;i++)n[i].textContent=S.msgs[i].text;
  box.hidden=!S.msgs.length;box.scrollTop=box.scrollHeight;}
function render(){
  var v=$('view'),b=$('btns'),h='',bh='',st=S.stage;
  $('compose').hidden=st!=='chat';$('pasteBox').hidden=true;$('raw').hidden=true;
  $('lock').textContent=st==='chat'?'🔒 sealed':'';note('');
  if(st==='idle'){
    h='<p class="lead">Start a chat and send the invite, or tap Paste if someone sent you something.</p>';
    bh=btn('start','Start a private chat')+btn('paste','Paste');}
  else if(st==='inviting'){
    h='<h2>1 · Send the invite</h2><p>Text it, email it — anything. It holds no secret.</p><div class="row">'+btn('shareInv','Send invite')+'</div>'+
      '<h2>2 · Paste their reply</h2><p>When they send something back, copy it and tap Paste. Keep this app open until then.</p>';
    bh=btn('paste','Paste')+btn('end','Cancel','x');}
  else if(st==='invited'){
    h='<h2>You have been invited to a private chat</h2><p>Joining makes a reply for you to send back.</p>';
    bh=btn('join','Join chat')+btn('end','Decline','x');}
  else if(st==='verify'){
    h=(S.reply?'<h2>1 · Send this reply back</h2><div class="row">'+btn('shareRep','Send reply')+'</div><h2>2 · Check the words together</h2>'
               :'<h2>Check the words together</h2>')+
      '<div class="words">'+S.words.map(esc).join(' · ')+'</div>'+
      '<p>Read them to each other on a call or in person. Same six words on both phones means nobody is in the middle.</p>';
    bh=btn('match','✓ Words match')+btn('nomatch','✗ Different','x');}
  else if(st==='chat'){
    h='<p class="lead">Send a message, then paste it into any app. Tap Paste to read what they send back.</p>';
    bh=btn('send','Send')+btn('paste','Paste')+btn('end','End chat','x');}
  v.innerHTML=h;b.innerHTML=bh;renderLog();
  function on(id,f){var e=$(id);if(e)e.addEventListener('click',f);}
  on('start',function(){makeInvite();render();});
  on('shareInv',function(){share('Appalachian Network invite — open this link: '+inviteLink(),'Invite');});
  on('paste',paste);
  on('join',function(){var inv=S.pending;S.pending=null;
    serial(function(){return join(inv);}).then(function(){wipe(inv);render();},function(e){end(e.message,true);});});
  on('shareRep',function(){share(S.reply,'Reply');});
  on('match',function(){S.reply=null;S.stage='chat';render();$('text').focus();});
  on('nomatch',function(){end('The words did not match, so the chat was ended and its keys wiped. Someone may have tampered with the invite or reply. Start again, ideally sending the invite through a different app.',true);});
  on('send',send);
  on('end',function(){end();});}

/* ---------- idle wipe ---------- */
var hiddenAt=0,lastAct=Date.now();
['pointerdown','keydown'].forEach(function(e){document.addEventListener(e,function(){lastAct=Date.now();},true);});
document.addEventListener('visibilitychange',function(){
  if(document.hidden)hiddenAt=Date.now();
  else if(hiddenAt&&Date.now()-hiddenAt>IDLE_MS&&S.stage!=='idle')end('Wiped after 10 minutes in the background.',true);});
setInterval(function(){if(!document.hidden&&S.stage!=='idle'&&Date.now()-lastAct>IDLE_MS)end('Wiped after 10 minutes without use.',true);},15000);

/* ---------- self-test, then start ---------- */
function selfTest(){
  try{var a=XW.keygen(),e=XW.encapsulate(a.publicKey),d=XW.decapsulate(e.cipherText,a.secretKey);
    var bad=e.cipherText.slice();bad[50]^=1;var x=XW.decapsulate(bad,a.secretKey);
    return eq(d,e.sharedSecret)&&!eq(x,e.sharedSecret)&&a.publicKey.length===PK&&e.cipherText.length===CT;}catch(err){return false;}}
function boot(){
  $('pasteOk').addEventListener('click',function(){var v=$('pasteIn').value;$('pasteIn').value='';$('pasteBox').hidden=true;if(v.trim())route(v);});
  if(!(window.crypto&&crypto.subtle)||!selfTest()){
    $('view').innerHTML='<h2>Unavailable</h2><p>This browser failed the built-in self-test, so the app refuses to run rather than run unsafely.</p>';return;}
  render();
  function fromHash(){var h=location.hash||'';if(!/^#AN1I\./.test(h))return;
    try{history.replaceState(null,'',location.pathname+location.search);}catch(e){}route(h.slice(1));}
  fromHash();window.addEventListener('hashchange',fromHash);
  var ip=null;
  window.addEventListener('beforeinstallprompt',function(e){e.preventDefault();ip=e;$('install').hidden=false;});
  $('install').addEventListener('click',function(){if(ip){ip.prompt();ip=null;$('install').hidden=true;}});
  var standalone=(window.matchMedia&&matchMedia('(display-mode: standalone)').matches)||navigator.standalone;
  if(!standalone&&/iPhone|iPad|iPod/.test(navigator.userAgent))$('iosHint').hidden=false;
  if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(function(){});}

boot();
})();
