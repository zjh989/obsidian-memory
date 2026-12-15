importScripts('db.js','format.js')
chrome.action.onClicked.addListener(()=>chrome.runtime.openOptionsPage())
const stamp=()=>new Date().toLocaleString()
const active=async()=>!!(await chrome.storage.local.get('enabled')).enabled
let queue=Promise.resolve()
async function save(msg,probe){
 if(!probe && !await active())return false
 const dir=await folder()
 if(!dir||await dir.queryPermission({mode:'readwrite'})!=='granted')throw Error('请在设置页重新授权 ChatGPT-Web 文件夹')
 if(msg.layout&&!probe){
   const data=JSON.stringify({version:'2.3.1',time:stamp(),...msg.layout},null,1)
   if(data.length>180000||!await active())return false
   const f=await dir.getFileHandle('OM-Web-layout-latest.json',{create:true})
   const prior=await (await f.getFile()).text()
   if(prior){
     const last=JSON.parse(prior)
     if(last.version!=='2.3.1'||!Array.isArray(last.tree))throw Error('诊断文件重名')

   }
   const stream=await f.createWritable()
   await stream.write(data);await stream.close()
   return (await (await f.getFile()).text())===data
 }
 const name=probe?'OM-Web-test-'+Date.now()+'.md':'chat-'+msg.id+'.md'
 const file=await dir.getFileHandle(name,{create:true})
 const old=await (await file.getFile()).text()
 if(probe && old)throw Error('测试文件已存在')
 const next=probe?'# Obsidian 网页归档后台读写测试\n\n'+name+'\n':await update(old,msg)
 if(next!==old){
   if(!probe && !await active())return false
   const stream=await file.createWritable()
   try {await stream.write(next);await stream.close()}
   catch(e){await stream.abort().catch(()=>{});throw e}
   if(await (await file.getFile()).text()!==next)throw Error('回读不一致，请检查文件')
 }
 if(probe)return {result:'后台写入并回读成功 · '+name}
 await chrome.storage.local.set({status:stamp()+(next===old?' 已核对，无新增 ':' 已写入并回读 ')+name})
 await chrome.action.setBadgeText({text:'OK'})
 return true
}
chrome.storage.onChanged.addListener(c=>{if(c.enabled)chrome.action.setBadgeText({text:''})})
chrome.runtime.onMessage.addListener((m,s,reply)=>{
 const probe=s.url===chrome.runtime.getURL('settings.html') && m.probe===true
 if(!probe){
   if(!/^https:\/\/chatgpt\.com\//.test(s.url))return
   if(typeof m.phase==='string'){
     chrome.storage.session.set({phase:stamp()+' · '+m.phase}).then(()=>reply(true),()=>reply(false))
     return true
   }
   if(!/^[-a-z0-9]{8,100}$/i.test(m.id)||(!Array.isArray(m.messages)&&!Array.isArray(m.layout?.tree)))return
 }
 queue=queue.then(()=>save(m,probe)).then(reply,async e=>{
   const error=e.name+' · '+e.message
   reply(probe?{result:error}:false)
   if(!probe){
     await chrome.storage.local.set({status:stamp()+' 失败 '+error})
     await chrome.action.setBadgeText({text:'!'})
   }
 }).catch(console.error)
 return true
})


