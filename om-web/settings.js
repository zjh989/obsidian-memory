const el=id=>document.getElementById(id)
async function show(){
 const {enabled,status}=await chrome.storage.local.get(['enabled','status'])
 const {phase}=await chrome.storage.session.get('phase')
 el('status').textContent=enabled?'已开启':'已暂停'
 el('phase').textContent='最近网页活动 · '+(phase||'暂无。请在本浏览器刷新 ChatGPT 对话并保持前台 10 秒。')
 el('save').textContent='最近归档 · '+(status||'暂无')
}
el('pick').onclick=async()=>{
 try{
 const h=await showDirectoryPicker({mode:'readwrite'})
 if(h.name!=='ChatGPT-Web')return alert('请选择 ChatGPT-Web 专用目录')
 await folder(h)
 await chrome.storage.local.set({enabled:true,status:''})
 }catch(e){alert(e.message)}
}
el('pause').onclick=()=>chrome.storage.local.set({enabled:false})
chrome.storage.onChanged.addListener(show)
show()
el('probe').onclick=async()=>{
 const box=el('result')
 box.textContent='正在测试…'
 try{
 const dir=await folder()
 if(!dir)throw Error('请先选择文件夹并开启')
 if(await dir.requestPermission({mode:'readwrite'})!=='granted')throw Error('请重新选择文件夹并授权')
 box.textContent=(await chrome.runtime.sendMessage({probe:true})).result
 }catch(e){box.textContent=e.message}
}
