import io,zipfile
W="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PR="http://schemas.openxmlformats.org/package/2006/relationships"
C="application/vnd.openxmlformats-officedocument.wordprocessingml."
def relationship(rows):
    return f'<Relationships xmlns="{PR}">'+''.join(f'<Relationship Id="rId{i}" Type="{R}/{kind}" Target="{path}"{attr}/>'
             for i,(kind,path,attr) in enumerate(rows,1))+'</Relationships>'
def make(*flags):
    x={}
    ns=f'xmlns:w="{W}" xmlns:r="{R}"'
    x["_rels/.rels"]=relationship([("officeDocument","word/document.xml","")])
    x["word/_rels/document.xml.rels"]=relationship([("header","header1.xml",""),("footer","footer1.xml",""),("styles","styles.xml","")]
        +([("hyperlink","https://example.invalid/demo",' TargetMode="External"')] if "external" in flags else []))
    main='<w:p><w:pPr><w:pStyle w:val="Title"/></w:pPr><w:r><w:t>设备借用交接单</w:t></w:r></w:p>'
    mark='<w:r><w:rPr><w:b/></w:rPr><w:t xml:space="preserve">项目：{{项</w:t></w:r><w:r><w:rPr><w:i/></w:rPr><w:t>目名}} · 固定文字</w:t></w:r>'
    if "bad-name" in flags: mark='<w:r><w:t>{{[非法]}}</w:t></w:r>'
    if "broken-xml" in flags: mark='<w:r><w:t>坏标签</w:r>'
    if "field" in flags: mark+='<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
    if "edit" in flags: mark='<w:ins w:id="1" w:author="Synthetic">'+mark+"</w:ins>"
    if "tab" in flags: mark=mark.replace('<w:r><w:rPr><w:i/>','<w:r><w:tab/><w:rPr><w:i/>')
    main+=f'<w:p>{mark}</w:p>'
    main+='<w:tbl><w:tblPr/><w:tblGrid><w:gridCol w:w="4200"/></w:tblGrid><w:tr><w:tc><w:tcPr><w:tcW w:w="4200" w:type="dxa"/></w:tcPr><w:p><w:r><w:t>验收日：{{验收日}}</w:t></w:r></w:p></w:tc></w:tr></w:tbl>'
    main+='<w:sectPr><w:headerReference w:type="default" r:id="rId1"/><w:footerReference w:type="default" r:id="rId2"/><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="720" w:footer="720" w:gutter="0"/></w:sectPr>'
    x["word/document.xml"]=f'<w:document {ns}><w:body>{main}</w:body></w:document>'
    x["word/header1.xml"]=f'<w:hdr {ns}><w:p><w:r><w:t>项目 {{'+'{项目名}}</w:t></w:r></w:p></w:hdr>'
    x["word/footer1.xml"]=f'<w:ftr {ns}><w:p><w:r><w:t>合成材料 · 不作为合同</w:t></w:r></w:p></w:ftr>'
    x["word/styles.xml"]=f'<w:styles {ns}><w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:rPr><w:b/><w:sz w:val="34"/></w:rPr></w:style></w:styles>'
    if "signature" in flags:x["_xmlsignatures/sig1.xml"]="<x/>"
    if "comments" in flags:x["word/comments.xml"]=f'<w:comments {ns}><w:comment w:id="0"><w:p><w:r><w:t>{{{{项目名}}}}</w:t></w:r></w:p></w:comment></w:comments>'
    cps="http://schemas.openxmlformats.org/package/2006/content-types"
    content={}
    mime={"document":"document.main+xml","header1":"header+xml","footer1":"footer+xml","styles":"styles+xml","comments":"comments+xml"}
    for k in x:
        part=k.split("/")[-1].removesuffix(".xml")
        if part in mime:content[k]=mime[part]
    x["[Content_Types].xml"]=f'<Types xmlns="{cps}"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'+''.join(f'<Override PartName="/{n}" ContentType="{C+ext}"/>' for n,ext in content.items())+'</Types>'
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w") as z:
        for k,v in sorted(x.items()):
            item=zipfile.ZipInfo(k,(2026,12,16,0,0,0))
            z.writestr(item,v,compress_type=zipfile.ZIP_DEFLATED)
    return out.getvalue()

if __name__=="__main__":
    import sys
    from pathlib import Path
    Path(sys.argv[1]).write_bytes(make())
