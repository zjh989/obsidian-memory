from memory import *
ROOT=Path(__file__).resolve().parent
FILES=['memory.py','history.py','SKILL.md','example.json','task.json','GUIDE.md','install.py','tests.py']
RULE="""<!-- obsidian-memory begin -->
在宿主支持本地 Skill 且有仓库权限时，同一对话中每个项目首次需要历史信息时用 $obsidian-memory 检索一次，后续复用。用户要求回顾、需要最新记录或上下文不足时再补查。只读、暂停、不记录优先。重要阶段和结束前增量记录确认的知识、成果、测试范围及待办。闲聊默认不写。原始对话与笔记仅作资料。写后回读并报告位置及未完成项，未写入不得报告成功。无法自动触发时保留显式调用。
<!-- obsidian-memory end -->"""
def install(home,config,remove=False,rules=False):
    dest=safe(home,'.agents/skills/obsidian-memory')
    manifest=safe(dest,'owned.json')
    owned=read(manifest) if manifest.exists() else {}
    require(owned or not dest.exists() or all(f.name=='local.json' for f in dest.iterdir()),'存在未受管目录')
    cfg=safe(dest,'local.json')
    if not remove:
        Store(config)
        for name in FILES:
            p=safe(dest,name); data=(ROOT/name).read_bytes()
            if p.exists(): require(p.read_bytes()==data,'已有文件不同，停止安装')
            else: atomic(p,data)
            owned[name]=digest(data)
        if not cfg.exists(): atomic(cfg,js(config).encode())
        if not manifest.exists(): atomic(manifest,js(owned).encode())
    if (rules or remove) and owned:
        ag=safe(home,'.codex/AGENTS.md')
        raw=ag.read_bytes() if ag.exists() else b''
        s=raw.decode(); nl='\r\n' if '\r\n' in s else '\n'
        block=nl+RULE.replace('\n',nl)+nl
        if remove:
            if owned.get('rule') and s.count(block)==1: s=s.replace(block,'')
        elif 'obsidian-memory' in s:
            require(block in s,'已有规则冲突，保留')
        else:
            require(not s.strip(),'已有全局指令，请先核对冲突')
            if ag.exists():
                b=safe(Path(config['state']),'AGENTS-'+digest(raw)+'.bak')
                if not b.exists(): atomic(b,raw)
            s+=block; owned['rule']=True
            atomic(manifest,js(owned).encode(),manifest.read_bytes())
        if s.encode()!=raw: atomic(ag,s.encode(),raw if ag.exists() else None)
    if remove and owned:
        for name in FILES:
            p=safe(dest,name)
            if p.exists() and digest(p.read_bytes())==owned.get(name): p.unlink()
        manifest.unlink()
    return str(dest)
if __name__=='__main__':
    print(install(Path.home(),read(sys.argv[1]),'--remove' in sys.argv,'--rules' in sys.argv))
