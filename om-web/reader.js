function readChat(root=document) {
  const author='[data-message-author-role]'
  const turn='[data-turn="user"],[data-turn="assistant"],[data-testid^="conversation-turn-"]'
  const authors=[...root.querySelectorAll(author)]
  const turns=[...root.querySelectorAll(turn)]
  const articles=[...root.querySelectorAll('main article,main section[aria-labelledby],[role="main"] article')]
  const visible=e=>!e.closest('aside,nav,[hidden],[inert],[aria-hidden="true"],[contenteditable="true"],form,dialog') &&
    (e.getClientRects().length || [...e.children].some(c=>c.getClientRects().length)) &&
    getComputedStyle(e).visibility==='visible'
  const messages=[]
  function add(e,role,key) {
    if (!['user','assistant'].includes(role)||!visible(e)) return
    const text=e.innerText?.trim()
    if(text)messages.push({role,text,key})
  }
  const blocks=(turns.some(visible)?turns:articles).filter(visible)
  const outer=blocks.filter(e=>!blocks.some(b=>b!==e&&b.contains(e)))
  function extract(block){
    const start=messages.length
    const nodes=block.matches(author)?[block]:[...block.querySelectorAll(author)]
    for(const e of nodes)add(e,e.dataset.messageAuthorRole,e.dataset.messageId)
    if(messages.length>start||!visible(block))return
    const heading=block.querySelector('h1,h2,h3,h4,h5,h6,[role="heading"]')?.textContent.trim()||''
    let role=block.dataset.turn||block.querySelector('[data-turn]')?.dataset.turn
    if(!role && /^(?:你说|您说|用户|你|您|You said|You|User)\s*[:：]?$/i.test(heading))role='user'
    if(!role && /^(?:ChatGPT(?: 说|说| said)?|助手|Assistant)\s*[:：]?$/i.test(heading))role='assistant'
    if(!['user','assistant'].includes(role))return
    const selector=role==='user'?'.user-message-bubble-color,[data-testid="user-message"],.whitespace-pre-wrap':'.markdown,[data-testid="assistant-message"],.prose'
    const parts=[...block.querySelectorAll(selector)].filter(e=>visible(e)&&!e.closest('pre,code,button'))
    const text=parts.filter(e=>!parts.some(p=>p!==e&&p.contains(e))).map(e=>e.innerText.trim()).filter(Boolean).join('\n\n')
    if(text)messages.push({role,text,key:block.dataset.messageId||block.dataset.turnId||block.dataset.testid})
  }
  if(outer.length)outer.forEach(extract)
  if(!messages.length)for(const e of authors)add(e,e.dataset.messageAuthorRole,e.dataset.messageId)
  // Conversation layout with generated CSS names. Identify the user body
  // before considering prose blocks, and keep actions and the editor out.
  if(!messages.length && !authors.length){
    const main=root.querySelector('main,[role="main"]')
    if(main){
      // In some layouts a speaker heading and its message are siblings.
      const heads=[...main.querySelectorAll('h4,[role="heading"]')]
      for(const head of heads){
        if(!visible(head)||head.closest('pre,code,button,[class*="prose" i],[class*="markdown" i]'))continue
        const label=head.textContent.trim()
        const role=/^(你说|您说|用户|你|您|You said|You|User)\s*[:：]?$/i.test(label)?'user':
          /^(ChatGPT(?:\s*说| said)?|助手|Assistant)\s*[:：]?$/i.test(label)?'assistant':''
        const block=head.nextElementSibling
        if(!role||!block||!visible(block)||block.querySelector('form,textarea,[contenteditable],h4[class*="conversation" i]'))continue
        const body=role==='user'?
          block.querySelector('.whitespace-pre-wrap,[class*="user" i][class*="rich-text" i],[class*="user" i][class*="markdown" i]')||
          block.querySelector('[class*="break-words" i],[dir="auto"]'):
          block.querySelector('[class*="prose" i]:not([class*="not-prose" i]),.markdown,[class*="markdown" i]')
        if(body&&!body.closest('button,pre,code,[role="textbox"]'))add(body,role,block.dataset.messageId)
      }
      if(messages.length!==heads.filter(h=>visible(h)&&/^(?:你说|您说|用户|你|您|You said|You|User|ChatGPT(?:\s*说| said)?|助手|Assistant)\s*[:：]?$/i.test(h.textContent.trim())).length||!messages.some(m=>m.role==='user')||!messages.some(m=>m.role==='assistant'))messages.length=0
      if(!messages.length){
      const candidates=main.querySelectorAll('[class*="user" i][class*="message" i][class*="break-words" i],.whitespace-pre-wrap,[class*="user" i][class*="markdown" i],[class*="user" i][class*="rich-text" i],[class*="prose" i]')
      const selected=[]
      for(const el of candidates){
        if(!visible(el)||el.closest('button,pre,code,header,footer,[role="textbox"],[role="navigation"],[contenteditable]'))continue
        if(selected.some(p=>p.contains(el)))continue
        const bubble=el.closest('[class*="user" i][class*="message" i]')
        const body='[class*="user" i][class*="markdown" i],[class*="user" i][class*="rich-text" i]'
        const user=el.matches(body)||(bubble===el&&el.classList.contains("break-words")&&!el.querySelector("button"))||(el.matches('.whitespace-pre-wrap')&&(bubble||el.querySelector(body)))
        const prose=[...el.classList].some(c=>/prose/i.test(c)&&!/not-prose/i.test(c))
        if(!user&&(!prose||bubble||!messages.some(m=>m.role==='user')))continue
        selected.push(el)
        add(el,user?'user':'assistant',el.dataset.messageId)
      }
      }
    }
  }
  // Explicit role attributes and message bubbles in layouts without turn wrappers.
  if(!messages.length){
    const scope=root.querySelector('main,[role="main"]')||root
    const user='[data-role="user"],[data-author="user"],[data-testid="user-message"],.user-message-bubble-color,.user-message,[data-message-role="user"]'
    const bot='[data-role="assistant"],[data-author="assistant"],[data-testid="assistant-message"],.assistant-message,[data-message-role="assistant"]'
    const blocks=[...scope.querySelectorAll(user+','+bot+',.markdown,.prose')]
      .filter(e=>visible(e)&&!e.closest('button,pre,code,header,footer,[role="textbox"],[role="navigation"]'))
    for(const e of blocks){
      if(blocks.some(p=>p!==e&&p.contains(e)))continue
      const role=e.matches(user)?'user':'assistant'
      if(!e.matches(user+','+bot)&&!messages.some(m=>m.role==='user'))continue
      add(e,role,e.dataset.messageId)
    }
  }
  const detail='角色节点 '+authors.length+'，轮次 '+turns.length+'，文章 '+articles.length+'，正文 '+root.querySelectorAll('.markdown,.whitespace-pre-wrap,.user-message-bubble-color').length
  return {messages,detail}
}


// Use only fixed labels for diagnostics. Never serialize page text or raw attributes.
function inspectLayout(){
  const counts={}
  const selectors=['main','[role="main"]','iframe','article','section','[data-testid]','[data-message-id]','[data-message-author-role]','[data-turn]','.markdown','.prose','.whitespace-pre-wrap','.user-message-bubble-color','[contenteditable="true"]','[dir="auto"]','[data-role]','[data-author]','[data-index]','[role="log"]']
  for(const selector of selectors)counts[selector]=document.querySelectorAll(selector).length
  const labels=['user','assistant','human','bot','response','bubble','message','turn','markdown','prose','whitespace-pre-wrap','whitespace-pre-line','self-end','items-end','justify-end','text-right','ml-auto','max-w','break-words','conversation','thread','composer','prompt','copy','code','group','agent','chat','reply','query','output','input','scroll','flex-col','text-token','bg-token','rounded','leading','text-base','rich-text']
  const tags='main article section div span p code pre strong h1 h2 h3 h4 h5 h6 ol li button a textarea form aside nav header footer table blockquote'.split(' ')
  const tree=[]
  let marker=false,shadow=0,visited=0
  function walk(el,depth){
    if(!el||depth>60||visited++>4000||tree.length>=550)return
    if(el.matches('script,style,svg,template,noscript,aside,nav,form,dialog,textarea,input,select,[contenteditable="true"],[hidden],[aria-hidden="true"]'))return
    if(!el.getClientRects().length&&getComputedStyle(el).display==='none')return
    const attrs=[el.className,el.dataset?.testid,el.dataset?.role,el.dataset?.author,el.dataset?.turn,el.dataset?.messageAuthorRole].join(' ').toLowerCase()
    const flags=labels.filter(k=>attrs.includes(k))
    const direct=[...el.childNodes].filter(n=>n.nodeType===3&&n.nodeValue.trim())
    if(direct.length)flags.push('text')
    if(direct.some(n=>/OM-WEB-TEST-\d+/.test(n.nodeValue))){flags.push('test-marker');marker=true}
    if(el.shadowRoot){shadow++;flags.push('shadow')}
    tree.push([depth,tags.includes(el.localName)?el.localName:'other',...flags])
    for(const child of el.shadowRoot?.children||el.children)walk(child,depth+1)
  }
  walk(document.querySelector('main,[role="main"]')||document.body,0)
  return {counts,marker,shadow,tree}
}




