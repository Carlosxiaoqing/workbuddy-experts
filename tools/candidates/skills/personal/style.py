def report(a,tmp):
    import runpy
    from docx import Document
    from docx.oxml import OxmlElement
    util=runpy.run_path(str(ROOT/"format_docx.py"))
    if a.demo:
        src,ref=[Document(io.BytesIO(util["demo"](is_ref))) for is_ref in (False,True)]
    else:
        paths=input_list(a,2,2)
        check(not paths[0].samefile(paths[1]),"请分别选择原稿和样稿。")
        try:src,ref=[util["read"](path)[1] for path in paths]
        except util["Stop"] as ex:raise ValueError(str(ex))
    source=util["classify"](src,{})
    check(len(source)<=2500,"请按章节核对，每批不超过 2500 个顶层段落。")
    profiles,origins=util["sample_profiles"](ref,util["classify"](ref,{}),{r for _,_,r,_ in source if r!="skip"},{})
    fonts=util["theme_fonts"](src)
    defaults=src.styles.element.find(util["w"]("docDefaults"))
    if defaults is None:defaults=OxmlElement("w:docDefaults")
    items=[];skipped=[]
    fields={"east":"中文字体","latin":"西文字体","size":"字号（磅）","align":"对齐","before":"段前（磅）","after":"段后（磅）","bold":"加粗"}
    def fmt(k,v):
        if v is None:return "未指定"
        if k=="size":return str(v/2)
        if k in ("before","after"):return str(v/20)
        return {"True":"是","False":"否","center":"居中","left":"左对齐","right":"右对齐","both":"两端对齐"}.get(str(v),str(v))
    for n,para,r,why in source:
        if r not in profiles:
            skipped.append([n,why or "样稿无对应样式"]);continue
        current=util["get_profile"](para.style,defaults,fonts,para)
        target=profiles[r]
        for key,desc in fields.items():
            if key in target and current.get(key)!=target[key]:
                items.append([n,util["LABEL"][r],desc,fmt(key,current.get(key)),fmt(key,target[key]),origins[r]])
    body=table(["原稿段号","层级","属性","原稿","样稿","参考段或样式"],items)
    if skipped:body+="<h2>人工检查</h2>"+table(["段号","原因"],skipped)
    return "Word格式差异对照单",f"发现 {len(items)} 处属性差异。按顶层段落比对，以段中最长的普通文字和样稿同层最常见格式为准。未逐字核对混合样式，不改原稿。",body
