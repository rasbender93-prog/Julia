// Previous shell cache identifiers: jarvis-shell-v52 and jarvis-shell-v62 (retired on activation).
const CACHE="jarvis-shell-v739";
const SHELL=["/","/static/style.css","/static/app.js","/static/manifest.webmanifest","/static/icons/jarvis.svg","/static/icons/jarvis-192.png","/static/icons/jarvis-512.png","/static/julia_conversation_v739.js"];
self.addEventListener("install",event=>event.waitUntil(caches.open(CACHE).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting())));
self.addEventListener("activate",event=>event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener("fetch",event=>{
 const u=new URL(event.request.url);
 if(u.origin!==location.origin||u.pathname.startsWith("/api/")||event.request.method!=="GET")return;
 if(event.request.mode==="navigate"){
  event.respondWith(fetch(event.request).then(r=>{if(r.ok){const copy=r.clone();caches.open(CACHE).then(c=>c.put("/",copy));}return r;}).catch(()=>caches.match("/")));
  return;
 }
 if(SHELL.includes(u.pathname))event.respondWith(caches.match(event.request).then(hit=>hit||fetch(event.request)));
});
