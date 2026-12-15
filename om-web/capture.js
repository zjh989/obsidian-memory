(() => {
  let misses=0, enabled=false, path='', pending='', saved='', phase='', busy=false, timer
  const send = message => chrome.runtime.sendMessage(message)
  function report(value) {
    if (phase === value) return
    phase=value
    return send({phase:value})
  }
  function reset() {misses=0;pending=saved=phase=''}
  async function scan() {
    if (!chrome.runtime.id) return clearInterval(timer)
    if (!enabled || document.hidden || busy) return
    busy=true
    try {
      if (path!==location.href) {path=location.href; reset()}
      const id=location.pathname.match(/\/c\/([a-z0-9-]{8,100})\/?$/i)?.[1]
      if (!id || new URLSearchParams(location.search).has('temporary-chat')) {
        pending=''
        await report('等待普通对话页面（网址含 /c/）')
        return
      }
      if (document.querySelector('[data-testid="stop-button"]')) {
        pending=''
        await report('正在生成回复')
        return
      }
      const {messages,detail}=readChat()
      const count='识别到 '+messages.length+' 条消息'
      if (messages.at(-1)?.role!=='assistant'||!messages.some(m=>m.role==='user')) {
        pending=''
        if(++misses===3 || misses===6){
          const layout=inspectLayout()
          if(await send({layout,id}))await report(count+'（'+detail+'），已保存结构诊断')
          return
        }
        await report(count+'（'+detail+'），等待完整问答')
        return
      }
      misses=0
      const signature=JSON.stringify(messages)
      if (signature!==pending) {
        pending=signature
        await report(count+'，等待内容稳定')
        return
      }
      if (saved===signature) return
      const current=path
      if (await send({id,messages,title:document.title}) && current===location.href && enabled) {
        saved=signature
        await report(count+'，后台已核对文件')
      }
    } catch(e) {
      phase=''
      if (!chrome.runtime.id) clearInterval(timer)
      else await report('读取异常 · '+e.name).catch(()=>{})
    } finally { busy=false }
  }
  chrome.storage.onChanged.addListener((changes,area)=>{
    if (area==='local' && changes.enabled) {
      enabled=!!changes.enabled.newValue
      reset()
      scan()
    }
  })
  document.addEventListener('visibilitychange',()=>{phase='';scan()})
  timer=setInterval(scan,3000)
  chrome.storage.local.get('enabled').then(v=>{enabled=!!v.enabled;scan()})
})()


