DEMO={'files':['模拟1','模拟2']}

def run(o):
    if o is DEMO:
        notes={Path('/合成/首页.md'):'[方向](选题.md) [记录](沟通.md)',Path('/合成/选题.md'):'[访谈](沟通.md)',Path('/合成/沟通.md'):'[选题](选题.md)',Path('/合成/草稿.md'):'待归档'}
    else:
        notes={};used=set()
        for name in items(o,'files',36):
            path=selected(name,300_000)
            check(path.suffix.lower()=='.md' and path.name.casefold() not in used,'只接受文件名能区分的 .md 资料。')
            used.add(path.name.casefold());notes[path.resolve()]=path.read_text('utf-8-sig')
    paths=list(notes);lookup={str(p):i for i,p in enumerate(paths)};forward=defaultdict(set);back=defaultdict(set)
    for i,p in enumerate(paths):
        fence=None
        for line in notes[p].splitlines():
            if line.startswith(('    ','\t')):continue
            start=re.match(r'^ {0,3}(`{3,}|~{3,})',line)
            if start:
                marker=start[1][0]
                if not fence:fence=marker
                elif fence==marker:fence=None
                continue
            if fence:continue
            cleaned=re.sub(r'`[^`]*`','',line)
            for m in re.finditer(r'(?<![!\\])\[[^\[\]]+\]\((?:<([^>]+)>|([^\s()]+))\)',cleaned):
                dest=unquote((m[1] or m[2]).split('#',1)[0])
                if not dest or dest.startswith('/') or ':' in dest:continue
                j=lookup.get(os.path.normpath(str(p.parent/dest)))
                if j is not None and j!=i:forward[i].add(j);back[j].add(i)
    def anchor(i):return f'<a href="#n{i}">{i+1} · {esc(paths[i].stem)}</a>'
    def listed(indices):return ' '.join(anchor(i) for i in sorted(indices)) or '无'
    n=len(paths)
    pts=[(300+240*math.cos(i*2*math.pi/n),300+240*math.sin(i*2*math.pi/n)) for i in range(n)]
    graph='<svg viewBox="0 0 600 600" aria-label="文档关系图">'
    for i,links in forward.items():
        for j in links:graph+=f'<line x1="{pts[i][0]}" y1="{pts[i][1]}" x2="{pts[j][0]}" y2="{pts[j][1]}" stroke="#7ba99d" stroke-width="2"/>'
    for i,(x,y) in enumerate(pts):
        color='#005245' if back[i] or forward[i] else '#a34c1c'
        graph+=f'<a href="#n{i}"><circle cx="{x}" cy="{y}" r="18" fill="{color}"/><text x="{x}" y="{y+6}" text-anchor="middle" fill="white">{i+1}</text></a>'
    body=graph+'</svg><p>连线表示相互间存在引用，点击数字查看方向。仅计入选中文档的常见行内链接。</p>'
    body+='<p>孤立笔记　'+listed([i for i in range(n) if not back[i] and not forward[i]])+'</p><h2>按引用来源数排列</h2>'
    for i in sorted(range(n),key=lambda i:-len(back[i])):
        body+=f'<article id="n{i}"><b>{anchor(i)}</b><br>反向引用 {len(back[i])}　{listed(back[i])}<br>引用了　{listed(forward[i])}</article>'
    return {'笔记关系图.html':html('笔记关系图',body)}
