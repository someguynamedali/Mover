const C="mm-v4";
const DB=()=>new Promise((ok,no)=>{const r=indexedDB.open("mm",1);r.onupgradeneeded=()=>r.result.createObjectStore("t",{keyPath:"id"});r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error)});
const rows=db=>new Promise(ok=>{const q=db.transaction("t").objectStore("t").getAll();q.onsuccess=()=>ok(q.result)});
const put=(db,v)=>new Promise(ok=>{const t=db.transaction("t","readwrite");t.objectStore("t").put(v);t.oncomplete=ok;t.onerror=ok});
async function batch(){
 const m=await(await caches.open("mm-meta")).match("cfg");if(!m)return false;const g=await m.json();
 const db=await DB(),list=(await rows(db)).filter(t=>!t.blob&&!t.fail).slice(0,6);if(!list.length)return false;
 const reqs=list.map(t=>new Request(g.base+"/fetch?q="+encodeURIComponent(t.artist+" - "+t.title)+"&dur="+(t.dur||0)+"&tid="+encodeURIComponent(t.id)+(g.key?"&key="+encodeURIComponent(g.key):"")));
 await self.registration.backgroundFetch.fetch("mm-"+Date.now(),reqs,{title:"MusicMover: скачивание ("+list.length+")",downloadTotal:list.length*2e7});
 return true}
async function saveAll(e){
 const db=await DB(),all=await rows(db),recs=await e.registration.matchAll();
 for(const rec of recs){const id=new URL(rec.request.url).searchParams.get("tid"),t=all.find(x=>x.id===id);if(!t)continue;
  try{const r=await rec.responseReady;if(r&&r.ok){const b=await r.blob();if(b.size>3e4){t.blob=b;t.fail=0;t.ex=0}else t.fail=1}else t.fail=1}catch(_){t.fail=1}
  await put(db,t)}}
const tell=m=>clients.matchAll({includeUncontrolled:true}).then(l=>l.forEach(c=>c.postMessage(m)));
self.addEventListener("backgroundfetchsuccess",e=>e.waitUntil((async()=>{await saveAll(e);e.updateUI({title:"MusicMover: готово"});let more=false;try{more=await batch()}catch(_){}await tell({type:"bg",more})})()));
self.addEventListener("backgroundfetchfail",e=>e.waitUntil((async()=>{await saveAll(e);e.updateUI({title:"MusicMover: ошибка загрузки"});await tell({type:"bg",more:false})})()));
self.addEventListener("backgroundfetchclick",e=>e.waitUntil(clients.openWindow("./")));
self.addEventListener("install",e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(["./","manifest.json","icon-192.png","icon-512.png"])));self.skipWaiting()});
self.addEventListener("activate",e=>e.waitUntil(clients.claim()));
self.addEventListener("fetch",e=>{const u=new URL(e.request.url);if(u.origin!==location.origin||e.request.method!=="GET")return;
 const rel=u.pathname.slice(new URL(self.registration.scope).pathname.length);
 if(["","index.html","manifest.json","icon-192.png","icon-512.png"].indexOf(rel)<0)return;
 e.respondWith(fetch(e.request).then(r=>{const k=r.clone();caches.open(C).then(c=>c.put(e.request,k));return r}).catch(()=>caches.match(e.request,{ignoreSearch:true}).then(m=>m||caches.match("./"))))});
