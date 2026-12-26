DEMO={'demand':[80,120],'quotes':[{'vendor':'甲厂','minimum':25,'pack':10,'shipping':'20','tiers':[[1,'10'],[100,'7.5']]},{'vendor':'乙厂','minimum':50,'pack':12,'shipping':'0','tiers':[[1,'9'],[144,'8']]}]}

def run(o):
    quotes={};rows=[['需求件数','供应商','采购件数','多买件数','箱数','适用阶梯','含税单价','固定运费','到货总价','比仅满足需求少付','同需求参考']]
    for q in items(o,'quotes',100):
        v=txt(q['vendor']);check(v not in quotes,'供应商重复。')
        tiers=[(number(n),money(f)) for n,f in items(q,'tiers',80)]
        check(tiers[0][0]==1 and all(f>0 for _,f in tiers) and [n for n,_ in tiers]==sorted({n for n,_ in tiers}),'阶梯必须从 1 开始且门槛严格递增，价格应大于零。')
        quotes[v]=(number(q['minimum']),number(q['pack']),money(q['shipping']),tiers)
    for d in items(o,'demand',60):
        d=number(d);variants=[]
        for vendor,(minimum,pack,shipping,tiers) in quotes.items():
            def plan(bound):
                n=((max(d,minimum,bound)+pack-1)//pack)*pack
                threshold,price=max((k,p) for k,p in tiers if k<=n)
                return (n*price+shipping,n,threshold,price)
            base=plan(d)[0]
            total,n,threshold,unit=min(plan(k) for k,_ in tiers)
            variants.append([d,vendor,n,n-d,n//pack,threshold,unit,shipping,total,base-total])
        least=min(v[8] for v in variants)
        for line in sorted(variants,key=lambda v:v[8]):rows.append(line+['最低支出，需核实可否超购' if line[8]==least else '其他方案'])
    return {'采购试算.csv':csvfile(rows)}
