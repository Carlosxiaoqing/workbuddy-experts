DEMO={'orders':[{'id':'A13','due':'120'},{'id':'B34','due':'90'}],'payments':[{'id':'R1','order':'A13','amount':'70'},{'id':'R2','order':'A13','amount':'50'},{'id':'R3','order':'A13','amount':'-20'},{'id':'R4','order':'C5','amount':'50'}]}

def run(o):
    orders={};payments=defaultdict(list);seen=set()
    for n,t in enumerate(items(o,'orders',20000),1):
        k=txt(t['id']);amt=money(t['due'])
        check(k not in orders and amt>0,'订单号重复或金额无效。')
        orders[k]=(n,amt)
    details=[['输入序号','关联订单','流水号','变动金额','类型']]
    for n,p in enumerate(items(o,'payments',40000,0),1):
        k=txt(p['order']);r=txt(p['id']);amt=money(p['amount'],True)
        check(amt and r not in seen,'流水编号重复或金额为零。')
        payments[k].append(amt);seen.add(r);details.append([n,k,r,amt,'收款' if amt>0 else '退款'])
    rows=[['订单号','订单输入序号','应收','到账合计','退款合计','净收','剩余应收','多收','笔数','核销状态']]
    for k in dict.fromkeys([*orders,*payments]):
        n,due=orders.get(k,('',''));entries=payments[k]
        paid=sum((v for v in entries if v>0),D(0));refund=sum((-v for v in entries if v<0),D(0));net=paid-refund
        gap=due-net if k in orders else None
        reason='找不到订单' if gap is None else '退款大于到账，复核' if net<0 else '结清' if not gap else '尚未收齐' if gap>0 else '多收'
        rows.append([k,n,due,paid,refund,net,max(gap,0) if gap is not None else '',max(-gap,0) if gap is not None else '',len(entries),reason])
    return {'核销明细.csv':csvfile(rows),'收款逐笔明细.csv':csvfile(details)}
