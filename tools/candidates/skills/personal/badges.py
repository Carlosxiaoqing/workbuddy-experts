p.add_argument("--name-column",default="姓名")
p.add_argument("--group-column")
def report(a,tmp):
    if a.demo:
        rows=[["姓名","分组"],["林北","研究组"],["蔡小禾","组织组"],["林北","组织组"],["","待定"]];a.group_column="分组"
    else:
        path=input_list(a)[0]
        check(path.stat().st_size<=6*1024**2,"名单最多 6 MiB。")
        if path.suffix.lower()==".csv":
            with path.open(encoding="utf-8-sig",newline="") as f:rows=list(csv.reader(f))
        else:
            check(path.suffix.lower()==".xlsx","请使用 CSV 或 XLSX。")
            from openpyxl import load_workbook
            with zipfile.ZipFile(path) as z:
                check(sum(i.file_size for i in z.infolist())<=48*1024**2,"工作簿过大。")
            book=load_workbook(path,read_only=False,keep_links=False)
            check(len(book.worksheets)==1,"请先导出单张工作表。")
            ws=book.active
            check(ws.max_row<=501 and ws.max_column<=100 and not ws.merged_cells.ranges,"请将名单整理为单行表头，500 行以内，无合并单元格。")
            check(not any(x.hidden for x in list(ws.row_dimensions.values())+list(ws.column_dimensions.values())),"工作表中有隐藏内容，请先核对。")
            check(not any(c.data_type in ("f","e") for row in ws for c in row),"请另存为纯值名单。")
            rows=list(ws.values)
    check(2<=len(rows)<=501,"请提供含表头的 1–500 行名单。")
    head=list(rows[0]);cols=[a.name_column]+([a.group_column] if a.group_column else [])
    check(len(set(cols))==len(cols) and all(head.count(c)==1 for c in cols),"请明确唯一姓名列和可选的分组列。")
    cards=[];pending=[]
    for n,row in enumerate(rows[1:],2):
        if len(row)!=len(head):pending.append(n);continue
        values=[str(row[head.index(c)] or "").strip() for c in cols]
        if not all(0<len(v)<=12 and not re.search(r"[\r\n]",v) for v in values):pending.append(n);continue
        cards.append((n,values[0],values[1] if len(values)>1 else ""))
    count=Counter(name for _,name,_ in cards)
    body=""
    for n,name,group in cards:
        marker=f"同名核对　行 {n}" if count[name]>1 else f"行 {n}"
        body+=f'<div class="badge"><small>{esc(group)}</small><strong class="big" style="font-size:{13 if len(name)>7 else 22}pt">{esc(name)}</strong><small>{marker}</small></div>'
    if pending:body+="<h2>缺项或文字过长，请核对行号</h2><p>"+esc("、".join(map(str,pending)))+"</p>"
    return "活动胸牌与姓名卡",f"生成 {len(cards)} 张，待核 {len(pending)} 行。每张约 88 × 56 毫米，打印请选 A4 原比例，先试印一页。",body
