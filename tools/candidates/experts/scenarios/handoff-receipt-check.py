DEMO={'files':['模拟1','模拟2']};OPTIONAL=['manifest']

def run(o):
    if o is DEMO:
        demo={'交付说明.txt':b'v1','清单.txt':b'A','样稿.txt':b'v1'}
        entries={k:[len(raw),sha256(raw).hexdigest()] for k,raw in demo.items()}
        before={k:list(v) for k,v in entries.items()};before['交付说明.txt'][1]=sha256(b'v0').hexdigest()
        before.pop('清单.txt');before['报价.txt']=[2,sha256(b'12').hexdigest()]
    else:
        entries={};used=set()
        for path in items(o,'files',500):
            f=selected(path,256_000_000);name=txt(f.name,255)
            check(name==f.name and name.casefold() not in used,'文件名重复或含难以识别的字符。')
            used.add(name.casefold());digest=sha256();length=0;initial=f.stat()
            with f.open('rb') as stream:
                for block in iter(lambda:stream.read(1048576),b''):length+=len(block);digest.update(block)
            check(initial.st_size==length and initial.st_mtime_ns==f.stat().st_mtime_ns,'读取时文件变化，请暂停写入后重试。')
            entries[name]=[length,digest.hexdigest()]
        before=json.loads(selected(o['manifest']).read_text('utf-8-sig'),object_pairs_hook=strict) if o.get('manifest') else None
    files={'实收清单.json' if before is not None else '交付清单.json':json.dumps(entries,ensure_ascii=False,indent=2).encode()}
    if before is None:
        files['校验说明.txt']='接收方另行选择已收到的文件和此清单核对。文件名和 SHA-256 可比对内容，不能证明来源或发送者身份。'.encode()
        return files
    check(type(before) is dict and 1<=len(before)<=500,'清单格式无效。')
    for f,v in before.items():
        check(txt(f,255)==Path(f).name and type(v) is list and len(v)==2 and type(v[0]) is int and v[0]>=0 and re.fullmatch('[0-9a-f]{64}',v[1]),'清单包含无效条目。')
    rows=[['文件名','核对结果','原始字节','实收字节','原SHA256','实收SHA256']]
    for k in sorted(set(before)|set(entries)):
        orig=before.get(k,['','']);actual=entries.get(k,['',''])
        result='多出' if k not in before else '缺失' if k not in entries else '一致' if orig==actual else '内容变动'
        rows.append([k,result,orig[0],actual[0],orig[1],actual[1]])
    files['收件核对.csv']=csvfile(rows);return files
