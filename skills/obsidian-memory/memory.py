"""本地记忆。状态目录独立于笔记与项目。"""
import argparse, contextlib, datetime as dt, hashlib, json, os, re, stat, subprocess, sys, tempfile, uuid
from pathlib import Path
from zoneinfo import ZoneInfo

def js(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True)
def digest(x):
    return hashlib.sha256(x if isinstance(x,bytes) else js(x).encode()).hexdigest()
def require(ok,msg='路径或格式无效'):
    if not ok: raise ValueError(msg)
def safe(root,name='.'):
    root=Path(root)
    p=root/name
    require(root.is_absolute() and '..' not in p.parts and p.is_relative_to(root))
    for q in [p,*p.parents]:
        require(':' not in q.name and not q.name.endswith((' ','.')))
        try: s=q.lstat()
        except FileNotFoundError: continue
        require(not stat.S_ISLNK(s.st_mode) and not getattr(s,'st_file_attributes',0)&1024,'拒绝链接或联接')
    require(p.resolve().is_relative_to(root.resolve()))
    return p
def candidates(path):
    return [v['path'] for v in json.loads(Path(path).read_text('utf-8-sig'))['vaults'].values() if (Path(v['path'])/'.obsidian').is_dir()]
def choose(items):
    require(len(items)==1,'请指定唯一仓库')
    return items[0]
def clean(s):
    return re.sub(r'(?i)(?:password|api[_-]?key|secret|token|密码|密钥|cookie|authorization)\s*[:=]\s*[^\n]+|sk-[\w-]{8,}|[\w.+-]+@[\w.-]+\.\w+|(?<!\d)1[3-9]\d{9}(?!\d)','[已脱敏]',s)
def slug(s):
    t=re.sub(r'[<>:"/\\|?*#\[\]^%\x00-\x1f]','_',s).strip(' .')[:42].rstrip(' .') or '记录'
    return '_'+t if Path(t).is_reserved() else t
def fence(s):
    b='~'*max([3]+[len(x)+1 for x in re.findall('~+',s)])
    return b+'\n'+s+'\n'+b
def read(p):
    return json.loads(Path(p).read_text('utf-8-sig'))
def atomic(p,data,old=None):
    p.parent.mkdir(parents=True,exist_ok=True)
    safe(p.parent,p.name)
    with tempfile.NamedTemporaryFile(dir=p.parent,delete=False) as f:
        f.write(data); f.flush(); os.fsync(f.fileno())
    tmp=Path(f.name)
    try:
        if old is None: (os.rename if os.name=='nt' else os.link)(tmp,p)
        else:
            require(p.read_bytes()==old,'并发变更')
            os.replace(tmp,p)
        require(p.read_bytes()==data,'回读失败')
    finally: tmp.unlink(missing_ok=True)
def walk(root):
    for base,dirs,files in os.walk(root,onerror=lambda e: (_ for _ in ()).throw(e)):
        dirs[:]=[d for d in dirs if not d.startswith('.') and d.lower() not in ('node_modules','venv','dist','build','__pycache__','99-模板','backup','backups','缓存','备份')]
        for d in dirs: safe(root,Path(base)/d)
        for f in files:
            if f.lower()!='local.json' and not f.startswith('.') and not re.search('(?i)credential|password|token|secret|cookie|\\.pem$|\\.key$',f):
                yield safe(root,Path(base)/f)
def policy(mode):
    return mode in ('important','explicit')
def field(s,k,default=''):
    try: return json.loads(re.search('^'+k+r': (.+)$',s.split('\n---\n',1)[0],re.M)[1])
    except (TypeError,ValueError): return default
START='<!-- om:start -->'
END='<!-- om:end -->'
class Store:
    def __init__(self,c):
        self.c=c
        self.v=safe(c['vault']); self.s=safe(c['state'])
        require(safe(self.v,'.obsidian').is_dir() and not self.s.is_relative_to(self.v) and not self.v.is_relative_to(self.s))
        tz=c.get('timezone','Asia/Shanghai')
        self.zone=dt.timezone(dt.timedelta(hours=8)) if tz=='Asia/Shanghai' else ZoneInfo(tz)
        self.today=dt.datetime.now(self.zone).date().isoformat()
        self.scan()
    def scan(self):
        self.notes={}; self.ids={}
        for p in walk(self.v):
            if p.suffix.lower()!='.md': continue
            t=p.read_bytes().decode('utf8').replace('\r\n','\n')
            self.notes[p]=t
            i=field(t,'id')
            if isinstance(i,str) and i.startswith('om-'): self.ids.setdefault(i,[]).append(p)
    def state(self,name,x):
        p=safe(self.s,name)
        old=p.read_bytes() if p.exists() else None
        b=js(x).encode()
        if old!=b: atomic(p,b,old)
    @contextlib.contextmanager
    def lock(self):
        self.s.mkdir(parents=True,exist_ok=True)
        p=safe(self.s,'write.lock')
        with p.open('x') as f: f.write(str(os.getpid()))
        try:
            self.scan()
            yield
        finally: p.unlink()
    def rel(self,p): return p.relative_to(self.v).as_posix()
    def link(self,p): return '[['+self.rel(p)[:-3]+'|'+p.stem+']]'
    def locate(self,i,folder,title):
        a=self.ids.get(i,[])
        require(len(a)<=1,'重复 id')
        if a: return a[0]
        d=safe(self.v,self.c.get('folders',{}).get(folder,folder))
        require(all(not x.startswith('.') for x in d.relative_to(self.v).parts))
        p=safe(d,slug(title)+'.md')
        if p.exists() and p in self.notes and START in self.notes[p]: require(field(self.notes[p],'id') in self.ids,'原有标记缺少 id')
        if p.exists(): p=safe(d,slug(title)+'-'+i[-10:]+'.md')
        require(not p.exists() and len(str(p).encode('utf-16le'))<480)
        return p
    def put(self,i,folder,title,kind,body,event,meta):
        p=self.locate(i,folder,title)
        t=self.notes.get(p,'')
        old=p.read_bytes() if p.exists() else None
        require(old is None or (t and old.decode().replace('\r\n','\n')==t),'文件有变更')
        nl='\r\n' if old and b'\r\n' in old else '\n'
        def conflict():
            self.state('suggestions/'+digest([i,event,body])+'.json',dict(path=self.rel(p),proposed=body))
            raise ValueError('冲突，保留原文及建议')
        if START in body or END in body or '<!-- event ' in body: conflict()
        if t:
            if t.count(START)!=1 or t.count(END)!=1 or t.index(START)>t.index(END): conflict()
            h,rest=t.split(START); prev,tail=rest.split(END)
            if digest(prev)!=field(t,'om_hash'): conflict()
        else:
            attrs=dict(meta,id=i,title=title,type=kind,created=self.today,updated=self.today,om_hash='',status='ongoing')
            h='---\n'+''.join(k+': '+js(v)+'\n' for k,v in attrs.items())+'---\n\n# '+title+'\n\n'
            prev=tail='\n'
        marker='<!-- event '+event+' -->'
        if marker in prev: return p,False
        if kind in ('experiment','task'):
            existing=set(re.findall(r'^- \[[ xX]\] (.+)$',prev,re.M))
            body='\n'.join(line for line in body.split('\n') if not (line.startswith('- [ ] ') and line[6:] in existing))
            sources=field(t,'source_ids',[])
            if t and isinstance(sources,list):
                combined=list(dict.fromkeys(sources+meta.get('source_ids',[])))
                h=re.sub('^source_ids: .+$',lambda m:'source_ids: '+js(combined),h,count=1,flags=re.M)
        block='\n'+marker+'\n'+body.strip()+'\n'+prev
        for k,v in [('updated',self.today),('om_hash',digest(block))]:
            h=re.sub('^'+k+': .+$',k+': '+js(v),h,count=1,flags=re.M)
        data=(h+START+block+END+tail).replace('\n',nl).encode()
        if old:
            b=safe(self.s,'backups/'+i+'/'+digest(old)+'.bak')
            if not b.exists(): atomic(b,old)
            require(b.read_bytes()==old)
        try: atomic(p,data,old)
        except (OSError,ValueError):
            self.state('suggestions/'+digest(data)+'.json',dict(path=self.rel(p),proposed=body))
            raise
        self.notes[p]=data.decode().replace('\r\n','\n'); self.ids[i]=[p]
        self.state('last.json',dict(path=self.rel(p),time=dt.datetime.now(self.zone).isoformat()))
        return p,True
    def project(self,name):
        p=safe(self.c['projects'][name])
        require(p.is_dir() and p!=self.v and not self.v.is_relative_to(p) and not self.s.is_relative_to(p))
        return p
    def snapshot(self,name):
        p=self.project(name)
        def git(*args):
            return subprocess.check_output(['git','--no-optional-locks','-c','core.fsmonitor=false','-C',str(p),*args],stderr=subprocess.DEVNULL).decode('utf8','replace').strip('\n')
        g={}
        if (p/'.git').exists():
            g['status']=clean(git('-c','core.quotePath=false','status','--porcelain','-uall'))
            try:
                g['version']=git('rev-parse','HEAD')
                g['diff']=clean(git('diff','--no-ext-diff','--no-textconv','--stat','HEAD'))
            except subprocess.CalledProcessError: g['version']='无提交'
        files={}
        for f in walk(p):
            st=f.stat()
            files[f.relative_to(p).as_posix()]=[st.st_size,st.st_mtime_ns,digest(f.read_bytes()) if st.st_size<8000000 else None]
        return dict(files=files,git=g)
    def baseline(self,name,task):
        key='base/'+digest([name,task])+'.json'
        require(not safe(self.s,key).exists(),'已有基线')
        self.state(key,self.snapshot(name))
    def evidence(self,x):
        if not x.get('root'): return ''
        name=x['root']; p=self.project(name)
        b=safe(self.s,'base/'+digest([name,x['task']])+'.json')
        lines=['### 项目证据（变化不代表作者）']
        files=set(x.get('files',[]))
        if b.exists():
            before=read(b); after=self.snapshot(name)
            lines+=['起始状态',fence(js(before['git'])),'结束状态',fence(js(after['git']))]
            a=before['files']; z=after['files']
            for label,group in [('新增',z.keys()-a.keys()),('移除',a.keys()-z.keys()),('修改',[k for k in a.keys()&z.keys() if a[k]!=z[k]])]:
                lines.append(label+' '+js(sorted(group))); files.update(group)
        else: lines.append('无基线，归属不明')
        for f in sorted(files):
            q=safe(p,f)
            lines.append(('[文件](<'+q.as_uri()+'>)' if q.is_file() else '缺失')+' '+str(q))
        return clean('\n'.join(lines))
    def archive(self,x,verify=False):
        x=json.loads(clean_json(x))
        for k in ('project','task','topic','title','date','summary','source'): require(isinstance(x.get(k),str) and x[k].strip())
        date=dt.date.fromisoformat(x['date']).isoformat()
        require(all('\n' not in x[k] for k in ('title','project','topic','source')))
        scope={k:x.get(k,'未知') for k in ('project','topic','batch','sample','substrate','thickness','model','direction')}
        if x.get('sample'): require(all(x.get(k) for k in ('batch','thickness','substrate','model')))
        if not x.get('sample'): scope['record']=x.get('record',x['task'])
        i='om-'+digest(scope)[:24]
        cov=x.get('coverage','task_summary')
        require(cov in ('task_summary','visible_excerpt'))
        meta=dict(scope,coverage=cov,aliases=x.get('aliases',[]),tags=x.get('tags',[]),source_ids=[x['source']])
        ev=self.evidence(x)
        event=digest([x,ev])
        body='## '+date+' · '+x['task']+'\n来源 '+x['source']+' · '+cov+'\n'+js(scope)+'\n'
        if x.get('old'):
            require(i in self.ids and x.get('basis'),'修正需有原记录与依据')
            body+='### 修正历史\n已修正（旧） '+x['old']+'\n依据 '+x['basis']+'\n'
        body+='### 当前判断\n'+x['summary']+'\n'+x.get('details','')+'\n'+ev
        for msg in x.get('messages',[]):
            if msg['role'] in ('user','assistant'): body+='\n'+msg['role']+'\n'+fence(msg['text'])
        for target in x.get('links',[]):
            q=safe(self.v,target); require(q in self.notes); body+='\n'+self.link(q)
        for task in x.get('todo',[]): body+='\n- [ ] '+task
        folder='91-项目档案' if x.get('root') else ('01-YIG自旋电子学/'+slug(x['topic']) if x['project']=='YIG自旋电子学' else '00-Inbox')
        self.draft=body
        p,new=self.put(i,folder,x['title'],'experiment' if x.get('sample') else 'task',body,event,meta)
        proj=x['project']
        oi='om-'+digest(['overview',proj])[:24]
        overview='## '+date+' · '+x['task']+'\n'+self.link(p)+' '+js(scope)+'\n目标 '+x.get('goal',x['topic'])+'\n'+x['summary']+'\n依据 '+x.get('basis',x['source'])+'\n版本 '+x.get('version','见记录')+'\n下一步 '+js(x.get('todo',[]))
        o,on=self.put(oi,'01-YIG自旋电子学' if proj=='YIG自旋电子学' else '91-项目档案','00-项目总览' if proj=='YIG自旋电子学' else proj+'总览','overview',overview,event,dict(project=proj,coverage=cov))
        l,ln=self.put('om-'+digest(['log',date])[:24],'90-工作日志',date,'log',self.link(o)+' '+self.link(p)+' '+x['task'],event,dict(coverage=cov))
        result=dict(note=self.rel(p),id=i,writes=sum([new,on,ln]))
        if verify:
            for path in (p,o,l):
                text=path.read_text(encoding='utf8')
                block=text.partition(START)[2].partition(END)[0]
                require(text==self.notes[path] and digest(block)==field(text,'om_hash')
                        and block.count('<!-- event '+event+' -->')==1,
                        '归档回读异常：'+self.rel(path))
            result.update(verified=3,task=x['task'],overview=self.rel(o),log=self.rel(l))
        return result
def clean_json(x):
    if isinstance(x,str): return js(clean(x))
    if isinstance(x,list): return js([json.loads(clean_json(v)) for v in x])
    if isinstance(x,dict): return js({k:json.loads(clean_json(v)) for k,v in x.items()})
    return js(x)


def query(db,op,terms,*,unlimited=False):
    result=[]
    for p,t in db.notes.items():
        kind=field(t,'type')
        if op=='daily':
            if kind=='log' and all(k in p.stem or k in t for k in terms): result.append([db.rel(p),clean(t)])
            continue
        if op=='todo' and kind=='raw': continue
        if op=='todo':
            lines=re.findall(r'^- \[ \] .+',t,re.M)
            if lines: result.append([db.rel(p),[clean(x) for x in lines]])
            continue
        if op=='check':
            if len(db.ids.get(field(t,'id'),[]))>1: result.append([db.rel(p),'重复'])
            if field(t,'om_hash') and (t.count(START)!=1 or t.count(END)!=1 or digest(t.split(START)[1].split(END)[0])!=field(t,'om_hash')): result.append([db.rel(p),'冲突'])
            if kind!='raw':
                for link in re.findall(r'\[\[([^#|\]]+)',t):
                    if not any(q.stem==link or db.rel(q)[:-3]==link for q in db.notes): result.append([db.rel(p),'断链',link])
            continue
        if field(t,'status') in ('obsolete','deprecated'): continue
        parts=t.split('<!-- event ')
        head=parts[0]
        def norm(x): return re.sub(r'\s+','',x.casefold())
        for num,section in enumerate(parts[1:] or [t]):
            text=head+section if len(parts)>1 else t
            if not all(norm(k) in norm(text+db.rel(p)) for k in terms): continue
            priority=0 if kind=='overview' else 5 if kind=='raw' else 1 if all(norm(k) in norm(p.stem+str(field(t,'aliases'))) for k in terms) else 2 if kind else 3
            pos=max(0,section.lower().find(terms[0].lower())-120) if terms else 0
            result.append(dict(rank=priority,history=bool(num),path=db.rel(p),updated=field(t,'updated'),evidence=clean(re.sub(r'^[a-f0-9]{64} -->\n','',section[pos:pos+1600])),latest=clean(parts[1][:800]) if num and kind in ('task','experiment') else '',files=clean(re.findall(r'file://[^>]+',section).__str__()),todo=re.findall(r'^- \[ \] .+',clean(t),re.M) if kind!='raw' else []))
            break
    if unlimited: return result
    return sorted(result,key=lambda r:r['rank'])[:20] if result and isinstance(result[0],dict) else result
def brief_search(db,terms):
    rows=query(db,'search',terms,unlimited=True)
    # Keep project context first, then matching notes. Logs repeat task links.
    def order(row):
        kind=field(db.notes[db.v/row['path']],'type')
        return (kind=='log',row['rank'],row['history'])
    rows.sort(key=lambda row:(row['updated'] or '',(db.v/row['path']).stat().st_mtime_ns),reverse=True)
    rows.sort(key=order)
    hits=[]
    for row in rows[:3]:
        text=row['evidence']
        if '### 当前判断\n' in text:
            text=text.split('### 当前判断\n',1)[1]
        elif '\n目标 ' in text:
            text=text.split('\n目标 ',1)[1]
        text=re.sub(r'<!--.*?-->','',text,flags=re.S)
        text=' '.join(text.split())
        item=dict(path=row['path'],updated=row['updated'],summary=text[:240])
        if row['history']:
            item['history']=True
            item['latest']=row['latest'].partition('### 当前判断\n')[-1][:140]
        if row['todo']:
            item['todo']=[v[:100] for v in row['todo'][:2]]
            item['todo_count']=len(row['todo'])
        if len(text)>240: item['truncated']=True
        hits.append(item)
    return dict(vault=str(db.v),hits=hits,more=len(rows)>3)

def main():
    import history
    ap=argparse.ArgumentParser()
    ap.add_argument('-c',default=str(Path(__file__).with_name('local.json')))
    ap.add_argument('op',choices='help search archive base preview import resume queue index check daily todo probe'.split())
    ap.add_argument('files',nargs='*')
    for k in ('cid','title','keyword','since','until'): ap.add_argument('--'+k)
    ap.add_argument('--all',action='store_true')
    ap.add_argument('--brief',action='store_true')
    ap.add_argument('--verify',action='store_true')
    ap.add_argument('--limit',type=int,default=0)
    ap.add_argument('--mode',default='explicit',choices=['important','explicit','ordinary','pause','readonly'])
    a=ap.parse_args(); op=a.op
    require(not a.brief or op=='search','--brief 仅用于 search')
    require(not a.verify or op=='archive','--verify 仅用于 archive')
    db=Store(read(a.c))
    if a.brief: return brief_search(db,a.files)
    if op=='help':
        last=safe(db.s,'last.json')
        return ['读取 search · 归档 archive · 基线 base · 预览 preview · 导入 import · 继续 resume · 提炼 queue · 日报 daily · 待办 todo · 检查 check · 索引 index',str(db.v),read(last) if last.exists() else '暂无写入',ap.format_help()]
    if op in ('search','daily','todo','check'): return query(db,op,a.files)
    if op=='preview': return history.run(db,a,True)
    if op=='queue': return history.queue(db)
    if not policy(a.mode) or (a.mode=='important' and db.c.get('policy','important')!='important'): return '未写入目标仓库'
    if op=='probe':
        b=uuid.uuid4().hex.encode(); p=safe(db.v,'om-test-'+b.decode()+'.md')
        try:
            with p.open('xb') as f: f.write(b)
            require(p.read_bytes()==b)
        finally:
            if p.exists() and p.read_bytes()==b: p.unlink()
        return ['回读成功',p.name,not p.exists()]
    if op=='archive':
        x=read(a.files[0])
        db.draft='# '+clean(str(x.get('title','')))+'\n'+clean(str(x.get('summary','')))
    try:
        with db.lock():
            if op=='archive':
                result=db.archive(x,verify=a.verify)
                return result
            if op=='base': return db.baseline(*a.files)
            if op=='index':
                db.state('index.json',{i:[db.rel(p) for p in ps] for i,ps in db.ids.items()})
                return len(db.ids)
            return history.run(db,a,False)
    except OSError:
        if op=='archive':
            print('未完成写入，请核对部分结果\n'+db.draft)
            try:
                db.state('drafts/'+digest(x)+'.json',json.loads(clean_json(x)))
            except OSError: pass
        raise
if __name__=='__main__':
    try: print(js(main()))
    except Exception as e:
        print(type(e).__name__,str(e) if type(e)==ValueError else '未完成，请核对路径、权限、锁、格式或分卷。'); sys.exit(1)

