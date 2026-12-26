p.add_argument("--ocr",action="store_true")
def report(a,tmp):
    from decimal import Decimal,ROUND_HALF_UP
    from openpyxl import load_workbook
    check(not (a.demo and a.ocr),"模拟示例不需要 OCR。")
    opts=["--demo"] if a.demo else (["--ocr","chi_sim+eng"] if a.ocr else [])+input_list(a,1,10)
    run("tables.py","--out",tmp/"source.xlsx",*opts)
    workbook=load_workbook(tmp/"source.xlsx",read_only=True)
    rows=iter(workbook["表格明细"].values);head=list(next(rows))
    need=["数量","单价","金额","来源文件","原页码","表内行","待核格数"]
    check(all(head.count(k)==1 for k in need),"请核对报价表表头是否为数量、单价、金额。")
    mismatches=[];uncertain=[];matches=0
    for row in rows:
        qty,price,total,source,page,n,doubts=[row[head.index(k)] for k in need]
        values=(qty,price,total)
        if doubts or not all(re.fullmatch(r"\d{1,10}(?:\.\d{1,6})?",str(x)) for x in values):
            uncertain.append([source,page,n,"存疑格或非常规数字，请先核对"]);continue
        raw=(Decimal(str(qty))*Decimal(str(price))).quantize(Decimal("0.01"),rounding=ROUND_HALF_UP)
        amt=Decimal(str(total))
        if raw!=amt:
            mismatches.append([source,page,n,qty,price,total,f"{raw:.2f}",str(amt-raw)])
        else:matches+=1
    overall=[list(row) for row in workbook["原表合计"].values][1:]
    body="<h2>行金额偏差</h2>"+table(["文件","页","行","数量","单价","原额","复算","原额减复算"],mismatches)
    body+="<h2>需先核对的行</h2>"+table(["文件","页","行","原因"],uncertain)
    if overall:
        body+="<h2>原表合计复查</h2>"+table(["来源","页","原表金额","提取时明细和","结论"],[[r[head.index("来源文件")],r[head.index("原页码")],r[head.index("金额")],r[-2],r[-1]] for r in overall])
    return "报价单逐行验算与差异单",f"相符 {matches} 行，差额 {len(mismatches)} 行，待核 {len(uncertain)} 行。按数量乘单价四舍五入至分，折扣、税费和舍入规则需另核。",body
