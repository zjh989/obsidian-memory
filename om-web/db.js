async function folder(handle){
 const db=await new Promise((ok,no)=>{
 const r=indexedDB.open('om',1)
 r.onupgradeneeded=()=>r.result.createObjectStore('folders')
 r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error)})
 return new Promise((ok,no)=>{
 const t=db.transaction('folders',handle?'readwrite':'readonly'),s=t.objectStore('folders')
 const r=handle?s.put(handle,'vault'):s.get('vault')
 t.oncomplete=()=>{db.close();ok(r.result)};t.onabort=()=>no(t.error)})
}
