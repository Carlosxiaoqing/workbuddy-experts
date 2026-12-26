def report(a,tmp):
    if a.demo:
        views=[{"zone":z,"window":{"days":[1,2,3,4,5],"from":"09:00","to":"18:00"}} for z in ("Asia/Shanghai","Europe/London")]
        cases=[{"source_zone":"Asia/Shanghai","local_start":f"2026-12-24T{h}:00","duration_minutes":60,"views":views} for h in (14,17,19)]
        source=tmp/"times.json";source.write_text(json.dumps({"schema":1,"cases":cases}))
    else:
        source=input_list(a)[0]
        check(source.stat().st_size<=131072,"候选文件过大。")
        cases=load(source)["cases"]
    check(2<=len(cases)<=12,"需要 2–12 个候选时段。")
    check(all(c["views"]==cases[0]["views"] and c["duration_minutes"]==cases[0]["duration_minutes"] for c in cases),"候选须使用相同工时、参会时区与时长。")
    check(all('window' in v and 'expected' not in v for v in cases[0]['views']),"请为各地区明确工时，不混入通知草稿。")
    run("preflight.py","--plan",source,"--output-dir",tmp/"zones")
    rows=load(tmp/"zones/report.json")["cases"]
    ranked=[];unresolved=[]
    for c in rows:
        views=c["views"]
        if not views or any(v.get("work_state") not in {"inside","outside"} for v in views):
            unresolved.append([c['id'],c.get('source_local'),"需确认时区、时间或夏令时"]);continue
        over=[v["outside_minutes"] for v in views]
        ranked.append((sum(over),max(over),c["utc_start"],c))
    check(len(rows)==len(cases),"候选解析不完整，请核对输入和时区数据库。")
    ordered=sorted(ranked,key=lambda t:t[:3])
    matrix=[[c["id"],c["source_zoned_start"],total,most,*[v["local_start"] for v in c["views"]]] for total,most,_,c in ordered]
    body=table(["候选","发起地","超时总分钟","最长超时",*[v['zone'] for v in cases[0]["views"]]],matrix)
    if unresolved: body+="<h2>暂不排名</h2>"+table(["编号","时间","原因"],unresolved)
    return "跨时区会议候选时段比较", "按各地超出工时总分钟、单地最长超时、UTC先后排序。每个地区权重相同，不读取日历。",body
