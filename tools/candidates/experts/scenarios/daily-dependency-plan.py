DEMO={'budget':180,'tasks':[{'id':'A','name':'核实报价','minutes':35,'after':[],'done':False},{'id':'B','name':'拟采购清单','minutes':50,'after':['A'],'done':False},{'id':'C','name':'开评审会','minutes':120,'after':['B'],'done':False},{'id':'D','name':'整理照片','minutes':25,'after':[],'done':False}]}

def run(o):
    budget=number(o['budget'],1,1440);pending={};done=set()
    for t in items(o,'tasks'):
        k=txt(t['id']);check(k not in pending and k not in done and type(t['done']) is bool,'任务编号重复或完成状态无效。')
        deps={txt(i) for i in items(t,'after',200,0)}
        if t['done']:done.add(k)
        else:pending[k]=(txt(t['name']),number(t['minutes']),deps)
    allids=set(pending)|done
    check(all(t[2]<=allids for t in pending.values()),'缺少前置任务，请核对编号。')
    visited=set()
    def visit(k,path):
        if k in visited or k in done:return
        check(k not in path,'循环依赖，请复核任务 '+k)
        for d in pending[k][2]:visit(d,path|{k})
        visited.add(k)
    for k in pending:visit(k,set())
    left=budget;chosen=[]
    while True:
        hit=next((k for k,(name,n,deps) in pending.items() if deps<=done and n<=left),None)
        if hit is None:break
        name,n,deps=pending.pop(hit);left-=n;done.add(hit)
        chosen.append(f'<article><label><input type="checkbox"> {len(chosen)+1}　{esc(name)} · {n} 分钟</label><br><small>{esc(hit)}　前置 {esc("、".join(sorted(deps)) or "无")}</small></article>')
    note=f'预算 {budget} 分钟，已排 {budget-left} 分钟，余 {left} 分钟。未排任务共需 {sum(t[1] for t in pending.values())} 分钟。'
    body=note+'<h2>今日顺序</h2>'+(''.join(chosen) or '暂无可排任务')+'<h2>留待后续</h2>'
    for k,(name,n,deps) in pending.items():
        reason='等待 '+ '、'.join(sorted(deps-done)) if deps-done else '时间不足'
        body+=f'<article>{esc(k)} · {esc(name)}　{n} 分钟　{esc(reason)}</article>'
    return {'今日任务计划.html':html('今日任务计划',body+'<p>前置任务实际完成后再继续。勾选仅在本页有效。</p>')}
