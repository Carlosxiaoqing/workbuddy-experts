def report(a,tmp):
    from openpyxl import load_workbook
    from decimal import Decimal
    opts=["--demo"] if a.demo else ["--files",*input_list(a,1,100)]
    run("expense.py",*opts,"--out",tmp/"scan.xlsx")
    wb=load_workbook(tmp/"scan.xlsx",read_only=True)
    groups=defaultdict(list);pending=[]
    for row in list(wb["逐票明细"].values)[3:]:
        if not row[0]:continue
        if row[1]!="计入草稿" or not row[5]:
            pending.append([row[0],row[1],row[10] or "核对日期"]);continue
        groups[str(row[5])].append((str(row[8]),Decimal(str(row[9])),row[0]))
    check(groups or pending,"没有可核对的发票。")
    summary=[];body=""
    for date,day in sorted(groups.items()):
        total=sum(v for _,v,_ in day);summary.append([date,len(day),f"{total:.2f}","　　　　　"])
        body+=f"<h2>{esc(date)}　/　{total:.2f} 元</h2>"
        cats=defaultdict(list)
        for k,v,n in day:cats[k].append((v,n))
        body+=table(["建议类别","票据输入序号","小计（元）","□ 附票"],[[k,"、".join(str(n) for _,n in lst),f"{sum(v for v,_ in lst):.2f}","□"] for k,lst in sorted(cats.items())])
    body=table(["按开票日汇总","计入张数","合计（元）","行程 / 事由"],summary)+body
    if pending:body+="<h2>未计入　请回看原票</h2>"+table(["序号","状态","说明"],pending)
    total=sum(v for day in groups.values() for _,v,_ in day)
    return "差旅发票按日归档与贴票索引",f"计入 {total:.2f} 元，另有 {len(pending)} 张未计入。按开票日期分组，实际出行日期需本人核对。仅供整理，非票据验真。",body
