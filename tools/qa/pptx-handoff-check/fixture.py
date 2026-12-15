import io,zipfile
from xml.sax.saxutils import escape
P="http://schemas.openxmlformats.org/presentationml/2006/main"
A="http://schemas.openxmlformats.org/drawingml/2006/main"
R="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PR="http://schemas.openxmlformats.org/package/2006/relationships"
CT="http://schemas.openxmlformats.org/package/2006/content-types"
C="application/vnd.openxmlformats-officedocument.presentationml."
def rel(t):
    rows="".join(f'<Relationship Id="rId{i}" Type="{R}/{kind}" Target="{escape(addr)}"'+(' TargetMode="External"' if external else "")+'/>' for i,(kind,addr,external) in enumerate(t,1))
    return f'<Relationships xmlns="{PR}">'+rows+"</Relationships>"
def box(s,ph="",num=2,link=False):
    props='<p:nvPr>'+('<p:ph type="'+ph+'"/>' if ph else "")+'</p:nvPr>'
    f='<a:rPr><a:hlinkClick r:id="rId1"/></a:rPr>' if link else ""
    parts="".join(f'<a:r>{f}<a:t>{escape(x)}</a:t></a:r>' for x in s)
    return f'<p:sp><p:nvSpPr><p:cNvPr id="{num}" name="Box"/><p:cNvSpPr/>{props}</p:nvSpPr><p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/><a:p>{parts}</a:p></p:txBody></p:sp>'
def cs(x):
    return '<p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/>'+x+'</p:spTree></p:cSld>'
def node(name,x,attr=""):
    return f'<p:{name} xmlns:p="{P}" xmlns:a="{A}" xmlns:r="{R}" {attr}>{x}</p:{name}>'

def make(flags=None):
    flags=set(flags or ())
    blobs={}
    places={"/ppt/presentation.xml":"presentation.main+xml","/ppt/slides/slide9.xml":"slide+xml",
            "/ppt/slides/slide2.xml":"slide+xml","/ppt/notesSlides/notesSlide2.xml":"notesSlide+xml",
            "/ppt/comments/comment2.xml":"comments+xml","/ppt/commentAuthors.xml":"commentAuthors+xml"}
    ds=''.join(f'<Override PartName="{n}" ContentType="{C+t}"/>' for n,t in places.items())
    if "empty-slide" not in flags: ds+='<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
    blobs["[Content_Types].xml"]=f'<Types xmlns="{CT}"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>{ds}</Types>'
    blobs["_rels/.rels"]=rel([("officeDocument","ppt/presentation.xml",False)]+([] if "empty-slide" in flags else [("metadata/core-properties","docProps/core.xml",False)]))
    if "empty-slide" not in flags:
        blobs["docProps/core.xml"]='<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:creator>SYNTH_AUTHOR_HIDE</dc:creator></cp:coreProperties>'
    order=[(256,1),(257,2)]
    if "reverse" in flags: order.reverse()
    sld=''.join(f'<p:sldId id="{n}" r:id="rId{k}"/>' for n,k in order)
    blobs["ppt/presentation.xml"]=node("presentation",f'<p:sldIdLst>{sld}</p:sldIdLst><p:sldSz cx="9144000" cy="5143500"/><p:notesSz cx="6858000" cy="9144000"/>')
    related=[("slide","slides/slide9.xml",False),("slide","slides/slide2.xml",False)]
    if "no-comment" not in flags: related += [("commentAuthors","commentAuthors.xml",False)]
    rels=rel(related)
    if "duplicate-rel" in flags: rels=rels.replace("rId2","rId1")
    blobs["ppt/_rels/presentation.xml.rels"]=rels
    if "no-external" not in flags:
        blobs["ppt/slides/_rels/slide9.xml.rels"]=rel([("hyperlink","https://example.invalid/SYNTH_URL_HIDE",True)])
    if "deck-external" in flags:
        blobs["ppt/_rels/presentation.xml.rels"]=rels.replace("</Relationships>",f'<Relationship Id="rId88" Type="{R}/image" Target="https://example.invalid/DO_NOT_EXPOSE" TargetMode="External"/></Relationships>')
    blobs["ppt/slides/slide9.xml"]=node("sld",cs(box(["TO","DO 请选择附图"] if "no-placeholder" not in flags else ["Completed"],link="no-external" not in flags)))
    if "unknown-visibility" in flags:
        hidden='show="unknown"'
    elif "visible" in flags: hidden=""
    else: hidden='show="0"'
    blobs["ppt/slides/slide2.xml"]=node("sld",cs(box(["Demo handoff slide"])),hidden)
    sidenotes=[("notesSlide","../notesSlides/notesSlide2.xml",False)]
    if "no-comment" not in flags:
        sidenotes += [("comments","../comments/comment2.xml",False)]
        blobs["ppt/comments/comment2.xml"]=node("cmLst",'<p:cm authorId="0" dt="2026-12-15T00:00:00Z" idx="1"><p:pos x="1" y="1"/><p:text>SYNTH_COMMENT_HIDE</p:text></p:cm>')
        blobs["ppt/commentAuthors.xml"]=node("cmAuthorLst",'<p:cmAuthor id="0" name="Demo Reviewer" initials="DR" lastIdx="1" clrIdx="0"/>')
    if "embedded" in flags:
        sidenotes += [("package","../embeddings/item.bin",False)]
        blobs["ppt/embeddings/item.bin"]=b"SYNTH_EMBED_HIDDEN"
    if "broken-dest" in flags:
        sidenotes += [("package","../embeddings/missing.bin",False)]
    blobs["ppt/slides/_rels/slide2.xml.rels"]=rel(sidenotes)
    notes=box(["1"],ph="sldNum",num=3)
    if "empty-notes" not in flags:
        notes+=box(["SYNTH_NOTE_HIDE: standard note"],ph="body")
    blobs["ppt/notesSlides/notesSlide2.xml"]=node("notes",cs(notes))
    if "orphan-comment" in flags:
        blobs["ppt/comments/comment_unmapped.xml"]=node("cmLst","")
    if "bad-xml" in flags:
        blobs["ppt/slides/slide2.xml"]="<broken"
    if "entity" in flags:
        blobs["ppt/slides/slide2.xml"]='<!DOCTYPE x []>'+blobs["ppt/slides/slide2.xml"]
    if "traversal" in flags:
        blobs["../out.xml"]="<x/>"
    if "macro" in flags:
        blobs["ppt/vbaProject.bin"]=b"not real macro"
    if "orphan-rel" in flags:
        blobs["ppt/slides/_rels/nonexistent.xml.rels"]=rel([])
    if "strict" in flags:
        blobs["ppt/presentation.xml"]=blobs["ppt/presentation.xml"].replace(P,"urn:unsupported")
    handle=io.BytesIO()
    with zipfile.ZipFile(handle,"w") as z:
        for k,v in sorted(blobs.items()):
            info=zipfile.ZipInfo(k,(2026,12,16,0,0,0))
            z.writestr(info,v,compress_type=zipfile.ZIP_DEFLATED)
    return handle.getvalue()

if __name__=="__main__":
    from pathlib import Path
    import sys
    Path(sys.argv[1]).write_bytes(make())
