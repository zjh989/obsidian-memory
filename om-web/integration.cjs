const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const path=require('node:path'),tmp=fs.mkdtempSync(path.join(require('node:os').tmpdir(),'omcheck-'))
const file=path.join(tmp,'chat-abcdefgh.md')
let scan,listener,change,stop=false,permission='granted',state={enabled:true}
const url='https://chatgpt.com/c/abcdefgh'
const ext='chrome-extension://test/'
const chrome={
 action:{onClicked:{addListener(){}},async setBadgeText(){}},
 storage:{local:{async get(){return state},async set(s){Object.assign(state,s)}},
 session:{async set(s){Object.assign(state,s)}},onChanged:{addListener(f){change=f}}},
 runtime:{id:'test',getURL:s=>ext+s,onMessage:{addListener(f){listener=f}},
 sendMessage:m=>new Promise(ok=>{if(!listener(m,{url},ok))ok(false)})}}
const rows=['user','assistant'].map((role,i)=>({dataset:{messageAuthorRole:role,messageId:String(i)},innerText:i?'测试完成':'模拟测试',getClientRects:()=>[1],closest:()=>null}))
const ctx=vm.createContext({chrome,crypto,TextEncoder,console,URLSearchParams,location:new URL(url),
 getComputedStyle:()=>({visibility:'visible'}),document:{addEventListener(){},title:'模拟',querySelector:()=>stop,querySelectorAll:s=>s==='[data-message-author-role]'?rows:[]},
 setInterval:f=>{scan=f},importScripts(){},folder:async()=>({queryPermission:async()=>permission,
 getFileHandle:async name=>{
 const p=path.join(tmp,name)
 return {getFile:async()=>({text:async()=>fs.existsSync(p)?fs.readFileSync(p,'utf8'):''}),
 createWritable:async()=>({write:async text=>fs.writeFileSync(p,text),async close(){}})}
 }})})
for(const f of ['format.js','worker.js','reader.js','capture.js'])vm.runInContext(fs.readFileSync(f,'utf8'),ctx)
const wait=()=>new Promise(r=>setImmediate(r))
;(async()=>{
 await wait()
 stop=true;await scan();assert(!fs.existsSync(file))
 stop=false;await scan();await scan()
 const first=fs.readFileSync(file,'utf8')
 assert(first.includes('测试完成'))
 await scan();assert.equal(fs.readFileSync(file,'utf8'),first)
 state.enabled=false;change({enabled:{newValue:false}},'local')
 rows[1].innerText='新增';await scan();await scan();assert.equal(fs.readFileSync(file,'utf8'),first)
 state.enabled=true;permission='denied';change({enabled:{newValue:true}},'local');await wait();await scan();await wait()
 assert(state.status.includes('重新授权'))
 permission='granted';await scan();assert(fs.readFileSync(file,'utf8').includes('新增'))
 ctx.location=new URL(url+'?temporary-chat=true')
 rows[1].innerText='禁止写入';await scan();await scan();assert(!fs.readFileSync(file,'utf8').includes('禁止写入'))
 const layout={tree:[[0,'main']],marker:true}
 assert(await chrome.runtime.sendMessage({layout,id:'abcdefgh'}))
 assert(JSON.parse(fs.readFileSync(path.join(tmp,'OM-Web-layout-latest.json'),'utf8')).marker)
 assert(await chrome.runtime.sendMessage({layout:{tree:[[0,'section']],marker:false},id:'ijklmnop'}))
 assert.equal(JSON.parse(fs.readFileSync(path.join(tmp,'OM-Web-layout-latest.json'),'utf8')).tree[0][1],'section')
 const probe=await new Promise(ok=>listener({probe:true},{url:ext+'settings.html'},ok))
 assert(probe.result.includes('回读成功'))
 console.log('PASS capture -> worker -> disk, pause, permission recovery, temporary chat, probe')
})().finally(()=>{for(const name of fs.readdirSync(tmp))fs.unlinkSync(path.join(tmp,name));fs.rmdirSync(tmp)})




