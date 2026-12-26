p.add_argument("--key")
p.add_argument("--name-column")
def report(a,tmp):
    from openpyxl import load_workbook
    if a.demo:
        a.key="报名号";a.name_column="姓名"
        a.input=[]
        for i,rows in enumerate(["001,小夏\n002,小林\n","002,小林\n003,小冬\n,小江\n"]):
            f=tmp/f"第{i+1}组.csv";f.write_text("报名号,姓名\n"+rows,encoding="utf-8");a.input.append(f)
    check(a.key and a.name_column and a.name_column!=a.key,"请指定不同的报名编号列和姓名列。")
    run("merge.py","--key",a.key,"--out",tmp/"merged.xlsx",*input_list(a,1,20))
    book=load_workbook(tmp/"merged.xlsx",read_only=True)
    rows=iter(book["合并明细"].values);headers=list(next(rows))
    check(all(headers[4:].count(x)==1 and x not in headers[:4] for x in (a.key,a.name_column)),"请核对姓名列和编号列。")
    seat=[];errors=[]
    for row in rows:
        name=row[headers.index(a.name_column)];key=row[headers.index(a.key)]
        if row[0]!="唯一" or not str(name or "").strip():
            errors.append([row[1],row[3],"缺姓名" if not name else row[0]]);continue
        seat.append([len(seat)+1,name,"…"+str(key)[-4:],"　　　　　　　","　　　　"])
    check(len(seat)+len(errors)<=3000,"请分批处理，每批至多 3000 行。")
    body=table(["序号","姓名","编号尾号","本人签到","时间"],seat)
    if errors:body+='<div style="break-before:page"><h2>主办人核查页　请勿随签到表传阅</h2>'+table(["来源","行号","原因"],errors)+"</div>"
    return "活动报名名单与签到表",f"签到表 {len(seat)} 人，另有 {len(errors)} 行待核。重复编号整组暂缓，请核对后再纳入。",body
