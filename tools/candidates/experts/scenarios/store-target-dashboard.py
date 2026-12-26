DEMO={'stores':[{'name':'西路店','target':'48000','sales':'18000','days':30,'elapsed':15},{'name':'东桥店','target':'30000','sales':'34000','days':30,'elapsed':15},{'name':'北站店','target':'20500','sales':'19200','days':25,'elapsed':25}]}

def run(o):
    rows=[];names=set()
    for t in items(o,'stores',500):
        n=txt(t['name']);target=money(t['target']);sales=money(t['sales']);days=number(t['days'],1,366);used=number(t['elapsed'],0,days)
        check(target>0 and n not in names,'目标须为正数，门店名称不能重复。');names.add(n)
        p=sales/target;pace=D(used)/days;remaining=days-used;gap=max(D(0),target-sales)
        daily=(gap/remaining).quantize(D('0.01'),rounding=ROUND_CEILING) if remaining else None
        status='已达标' if not gap else '营业期已结束' if not remaining else '落后于时间进度' if p<pace else '达到时间进度'
        info=f'余 {remaining} 天，日均至少 {daily:,.2f} 元' if remaining else '无剩余营业日'
        rows.append((p-pace,f'<article><b>{esc(n)}　{status}</b><br>完成 {p:.1%}　时间 {pace:.1%}<progress value="{min(1,p)}" max="1"></progress>累计 {sales:,.2f} 元　目标 {target:,.2f} 元<br>差额 {gap:,.2f} 元　{info}</article>'))
    body='<p>按实际达成率与时间进度之差从低到高排列。按日均匀分配仅供排期参考。</p>'+''.join(x[1] for x in sorted(rows))
    return {'销售进度.html':html('门店销售目标进度',body)}
