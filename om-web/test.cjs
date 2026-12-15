const assert=require('node:assert/strict')
const updateNote=new Function(require('fs').readFileSync('format.js','utf8')+';return update')()
;(async()=>{
const m={id:'abcdefgh',title:'test',messages:[{role:'user',text:'YIG GST'},{role:'assistant',text:'~~~'}]}
const a=await updateNote('',m)
assert(a.includes('#YIG')&&a.includes('~~~~text'))
assert.equal(a,await updateNote(a,m))
m.messages.push({role:'assistant',text:'new'})
const b=await updateNote(a,m)
assert(b.startsWith(a)&&b.includes('new'))
assert.throws(()=>updateNote('manual',m))
console.log('PASS')
})()
