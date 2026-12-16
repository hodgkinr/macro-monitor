const CACHE="macro-monitor-shell-v1";
const SHELL=["./","./index.html","./assets/styles.css","./assets/app.js","./assets/icon.svg","./manifest.webmanifest"];
self.addEventListener("install",event=>{event.waitUntil(caches.open(CACHE).then(c=>c.addAll(SHELL)));self.skipWaiting()});
self.addEventListener("activate",event=>{event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener("fetch",event=>{
  const request=event.request,url=new URL(request.url);
  if(request.method!=="GET"||url.origin!==self.location.origin)return;
  event.respondWith((async()=>{
    const cache=await caches.open(CACHE);
    try{const response=await fetch(request);if(response.ok&&response.type==="basic"){await cache.put(request,response.clone())}return response}
    catch(error){const cached=await cache.match(request)||await cache.match("./index.html");if(cached)return cached;throw error}
  })())
});
