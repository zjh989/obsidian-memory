import datetime as dt, json, re, stat, zipfile
from pathlib import Path, PureWindowsPath
from memory import digest, clean, fence, require, safe, field, js

def sources(paths):
    for path in paths:
        p=Path(path)
        if p.suffix.lower()=='.json':
            require(p.stat().st_size<=64*1024**2,'单卷超过64MiB，请按会话拆分')
            yield p.name,p.read_bytes()
            continue
        require(p.suffix.lower()=='.zip')
        with zipfile.ZipFile(p) as z:
            items=z.infolist()
            require(len(items)<=20000 and sum(i.file_size for i in items)<=4*1024**3,'压缩包超限')
            selected=[]
            for i in items:
                q=PureWindowsPath(i.filename)
                require(not q.anchor and '..' not in q.parts and ':' not in i.filename and not stat.S_ISLNK(i.external_attr>>16) and not i.external_attr&1024 and i.file_size<=max(1,i.compress_size)*250,'异常压缩成员')
                if re.fullmatch(r'conversations(?:[-_]\d+)?\.json',q.name,re.I):
                    require(i.file_size<=64*1024**2,'请按会话拆分至每卷64MiB以内')
                    selected.append(i)
            require(selected,'未识别会话文件')
            for i in selected: yield i.filename,z.read(i)

def parse(c,src,n,zone):
    warnings=[]; missing=[]
    def time(t):
        try: return dt.datetime.fromtimestamp(float(t),zone).isoformat()
        except (ValueError,TypeError,OSError,OverflowError):
            warnings.append('异常或缺失时间'); return '?'
    title=clean(str(c.get('title') or '无标题'))[:160].replace('\n',' ')
    m=c['mapping']; require(isinstance(m,dict) and m,'无 mapping')
    cur=c.get('current_node'); main=set(); done=set()
    for node in [cur,*m]:
        chain=set()
        while node is not None and node not in done:
            if node in chain or node not in m:
                warnings.append('环或缺失节点'); break
            chain.add(node); node=m[node].get('parent')
        if not done and cur: main=chain
        done.update(chain)
    if not cur: warnings.append('主分支未知')
    messages=[]
    seq=[]; k=cur
    while k in main:
        seq.append(k); main.remove(k); k=m[k].get('parent')
    seq.reverse(); main=set(seq)
    for key in seq+[k for k in m if k not in main]:
        item=m[key]; a=item.get('message') or {}; meta=a.get('metadata') or {}
        role=(a.get('author') or {}).get('role')
        if role not in ('assistant','user') or meta.get('is_visually_hidden_from_conversation') or a.get('recipient','all')!='all': continue
        content=a.get('content') or {}
        parts=[]
        if content.get('content_type','text') in ('text','multimodal_text'):
            for v in content.get('parts',[]):
                if isinstance(v,str): parts.append(clean(v))
                else: missing.append(str(key)+' 非文本占位')
        else: missing.append(str(key)+' 未解析内容')
        for att in meta.get('attachments') or []:
            missing.append(str(key)+' '+clean(str(att.get('name','附件')) if isinstance(att,dict) else '附件'))
        t=time(a.get('create_time'))
        mid=a.get('id') or key or digest([src,role,t,len(messages),parts])
        if not a.get('id'): warnings.append('消息候选键，低置信度')
        messages.append(dict(id=mid,node=key,parent=item.get('parent'),role=role,created=t,updated=time(a['update_time']) if a.get('update_time') else None,branch='主线' if key in main else '旁支/'+key,text='\n'.join(parts)))
    created=time(c.get('create_time'))
    cid=c.get('conversation_id') or c.get('id')
    if not cid:
        cid=digest([src,created,n,messages[:1]]); warnings.append('会话候选键，低置信度')
    return dict(id=str(cid),title=title,created=created,updated=time(c.get('update_time')),messages=messages,missing=missing,warnings=sorted(set(warnings)))

def queue(db):
    used=set()
    for t in db.notes.values():
        if field(t,'type')!='raw':
            for key in field(t,'source_ids',[]) or []:
                if isinstance(key,str): used.add(key)
    result={}
    for p,t in db.notes.items():
        if field(t,'type')=='raw':
            match=re.search(r'<!-- event ([a-f0-9]+) -->',t)
            if match and match[1] not in used: result[db.rel(p)]=match[1]
    return result
def run(db,a,preview):
    require(a.all or a.cid or a.title or a.keyword or a.since or a.until or preview,'请指定导入范围')
    stats=dict(total=0,selected=0,new=0,update=0,skip=0,conflict=0,failed=0,pending=0,attachments=0,roles=[],dates=[],errors=[],warnings=[],risk='含私人文本，自动脱敏不能保证识别全部隐私；附件不复制')
    seen=set(); completed=[]; inputs=[]; remaining=[]
    for src,data in sources(a.files):
        inputs.append(digest(data))
        try:
            rows=json.loads(data.decode('utf-8-sig'))
            if isinstance(rows,dict): rows=rows.get('conversations',[rows])
            require(isinstance(rows,list))
        except (UnicodeError,ValueError):
            stats['failed']+=1; stats['errors'].append('JSON 结构无效'); continue
        for n,c in enumerate(rows):
            stats['total']+=1
            try: r=parse(c,src,n,db.zone)
            except (TypeError,AttributeError,KeyError,ValueError):
                stats['failed']+=1; stats['errors'].append([len(inputs),n,'无法解析 mapping']); continue
            day=r['created'][:10]
            if (a.cid and r['id']!=a.cid) or (a.title and a.title.casefold() not in r['title'].casefold()) or (a.keyword and not any(a.keyword.casefold() in x['text'].casefold() for x in r['messages'])) or ((a.since or a.until) and (day=='?' or not (a.since or '')<=day<=(a.until or '9999'))): continue
            stats['selected']+=1
            stats['roles']=sorted(set(stats['roles'])|{x['role'] for x in r['messages']})
            if day!='?': stats['dates']=[min([day]+stats['dates']),max([day]+stats['dates'])]
            stats['attachments']+=len(r['missing'])
            stats['warnings']=sorted(set(stats['warnings']+r['warnings']))
            i='om-'+digest(['raw',r['id']])[:24]; event=digest(r)
            old=db.notes[db.ids[i][0]] if i in db.ids else ''
            if event in seen or '<!-- event '+event+' -->' in old:
                stats['skip']+=1; continue
            seen.add(event)
            if any(field(t,'type')=='task' and (r['id'] in field(t,'source_ids',[]) or field(t,'title')==r['title']) for t in db.notes.values()):
                stats['warnings'].append('可能已有任务摘要，请核对来源')
            kind='update' if old or i in completed else 'new'
            if not preview:
                if a.limit and len(completed)>=a.limit:
                    remaining.append(event); continue
                known=set(re.findall(r'^消息摘要 ([0-9a-f]{64})$',old,re.M))
                body='## 导出版本 '+r['updated']+'\n'+fence(js(dict(source=clean(src),**{k:v for k,v in r.items() if k!='messages'})))+'\n'
                body+='顺序与版本 '+js([digest(x) for x in r['messages']])+'\n'
                for x in r['messages']:
                    if digest(x) in known: continue
                    body+='消息摘要 '+digest(x)+'\n'+fence(js({k:v for k,v in x.items() if k!='text'})+'\n'+x['text'])+'\n'
                try:
                    body=body.replace('<!--','&lt;!--')
                    db.put(i,'92-ChatGPT原始对话','会话-'+i[-12:],'raw',body,event,dict(coverage='export_text',source_ids=[clean(r['id'])]))
                except (ValueError,OSError) as e:
                    stats['conflict' if isinstance(e,ValueError) else 'failed']+=1
                    stats['errors'].append([n,type(e).__name__]); remaining.append(event); continue
            completed.append(i); stats[kind]+=1
            if not preview: db.state('checkpoint.json',dict(inputs=inputs,completed=completed,pending=remaining,errors=stats['errors'],scanning=True))
    stats['pending']=len(remaining); stats['queue']=len(queue(db))
    if not preview and (completed or remaining or stats['errors']):
        db.state('checkpoint.json',dict(inputs=inputs,completed=completed,pending=remaining,errors=stats['errors']))
    return stats
