def report(a,tmp):
    files=["--demo"] if a.demo else [v for path in input_list(a,1,100) for v in ("--file",path)]
    run("inventory.py",*files,"--output-dir",tmp/"mail")
    data=load(tmp/"mail/inventory.json")["records"]
    items={r["id"]:r for r in data}
    links={r["id"]:r.get("reply_link",{}).get("parent") for r in data if r["state"]!="duplicate"}
    threads=defaultdict(list)
    for k in links:
        path=[k]
        while links.get(path[-1]):
            parent=links[path[-1]]
            if parent in path or parent not in links:
                path.append("引用异常");break
            path.append(parent)
        threads[path[-1]].append(path[::-1])
    body=""
    for root,paths in sorted(threads.items()):
        rows=[]
        for line in sorted(paths):
            r=items[line[-1]]
            copies=[x['id'] for x in data if x.get("same_bytes_as")==r["id"]]
            rows.append([" → ".join(line),r.get('part_counts',{}).get("attachments",0),"、".join(copies) or "—",
                         "待核" if r['state']!="inventoried" else "已清点"])
        body+=f"<h2>线索组　{esc(root)}</h2>"+table(["从原邮件到回复","附件部分数","相同副本","结构"],rows)
    return "邮件回复关系图与附件索引",f"按输入顺序编号，共 {len(data)} 份，{len(threads)} 组。关联依据邮件头，孤立节点可能缺少上文。仅展示编号，不抄收发人和正文。",body
