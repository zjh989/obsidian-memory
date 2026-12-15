function update(old,{id,title,messages}){
 const marker='<!-- om-web '+id+' -->'
 if(old&&!old.startsWith(marker))throw Error('File conflict')
 const topics=[['YIG',/\b(YIG|GST|GYSGG|PHE)\b/i],['MXene',/mxene|芳纶/i],['Obsidian',/obsidian/i],['Python',/python/i]]
 const content=messages.map(m=>m.text).join('\n')
 const tags=topics.filter(([,re])=>re.test(content)).map(([name])=>'#'+name).join(' ')
 const clean=s=>s.replace(/[\r\n]+/g,' ').replace(/[[\]<>#]/g,'').slice(0,120)
 const first=messages.find(m=>m.role==='user').text
 let out=old||marker+'\n# '+clean(title)+'\n\nhttps://chatgpt.com/c/'+id+'\n\n首问摘录 · '+clean(first)+'\n\n'
 const known=new Set([...old.matchAll(/^<!-- message ([a-f0-9]+) -->$/gm)].map(m=>m[1]))
 return (async()=>{
 let changed=false
 for(const [i,m] of messages.entries()){
 const data=JSON.stringify([m.key||i,m.role,m.text])
 const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(data))),v=>v.toString(16).padStart(2,'0')).join('')
 if(known.has(hash))continue
 if(!changed)out+='\n## '+new Date().toISOString()+' '+tags+'\n\n'
 changed=true
 const fence='~'.repeat(Math.max(3,...(m.text.match(/~+/g)||[]).map(x=>x.length+1)))
 out+='<!-- message '+hash+' -->\n### '+(m.role==='user'?'用户':'ChatGPT')+'\n\n'+fence+'text\n'+m.text+'\n'+fence+'\n\n'
 }
 return out
 })()
}
