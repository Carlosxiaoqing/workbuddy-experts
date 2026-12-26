p.add_argument("--copies",type=Path,nargs="+")
def report(a,tmp):
    if a.demo:
        check(not a.copies,"演示不混入实际副本。")
        a.input=[];a.copies=[]
        for dest,pairs in [(a.input,[("原稿.txt",b"draft"),("报价.csv",b"price"),("收据.pdf",b"stub")]),(a.copies,[("修订.txt",b"draft"),("报价.csv",b"old"),("附记.md",b"other")])]:
            d=tmp/str(len(list(tmp.iterdir())));d.mkdir()
            for n,b in pairs:
                f=d/n;f.write_bytes(b);dest.append(f)
    originals=input_list(a,1,250)
    check(a.copies and 1<=len(a.copies)<=250,"请选择归档副本。")
    def index(paths):
        index=defaultdict(list)
        total=0
        for path in paths:
            check(not path.is_symlink() and path.is_file(),"仅接受普通文件，不处理符号链接。")
            total+=path.stat().st_size
            check(total<=1024**3,"每组总大小不能超过 1 GiB。")
            with path.open("rb") as f:
                h=hashlib.sha256()
                for chunk in iter(lambda:f.read(1024**2),b""):h.update(chunk)
            index[h.hexdigest()].append(path)
        return index
    allfiles=originals+a.copies
    check(len({(f.stat().st_dev,f.stat().st_ino) for f in allfiles})==len(allfiles),"同一文件被重复选择，请检查硬链接和原件副本。")
    src=index(originals);copies=index(a.copies)
    checked=[];seen=set()
    for digest,items in src.items():
        for f in items:
            matches=copies[digest]
            found=next((x for x in matches if x.name==f.name),matches[0] if matches else None)
            if found:
                matches.remove(found);seen.add(found)
                label="同名一致" if f.name==found.name else "已改名，内容一致"
            elif any(x.name==f.name for x in a.copies):label="同名内容不同或缺少副本"
            else:label="缺少同内容副本"
            checked.append([f.name,found.name if found else "—",label,digest[:12]])
    extras=[x.name for x in a.copies if x not in seen]
    body=table(["原件","对应副本","核对结果","原件摘要前 12 位"],checked)
    if extras:body+="<h2>未配对的副本</h2>"+table(["文件名"],[[x] for x in extras])
    return "归档副本完整性核对单",f"{len(originals)} 个原件中 {len(seen)} 个找到独立副本，未配对副本 {len(extras)} 个。按完整 SHA-256 一对一匹配，优先同名。",body
