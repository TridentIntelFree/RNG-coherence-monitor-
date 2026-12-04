/* Appalachian Network service worker: keeps the app on the phone so it opens offline
   and does not reload its code from the web every launch. It never sees a message —
   the app makes no network requests at all. Version is the hash of index.html, so a
   published update replaces the cache once, on the next launch after it downloads. */
var V='an-d8f9cc92e6c8',FILES=['./','index.html','manifest.webmanifest','icon-180.png','icon-192.png','icon-512.png'];
self.addEventListener('install',function(e){e.waitUntil(caches.open(V).then(function(c){return c.addAll(FILES);}));});
self.addEventListener('activate',function(e){e.waitUntil(caches.keys().then(function(ks){
  return Promise.all(ks.filter(function(k){return k!==V;}).map(function(k){return caches.delete(k);}));}).then(function(){return self.clients.claim();}));});
self.addEventListener('fetch',function(e){
  if(e.request.method!=='GET')return;
  e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(function(r){
    return r||(e.request.mode==='navigate'?caches.match('index.html'):fetch(e.request));}));});
