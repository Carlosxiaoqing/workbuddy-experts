import io, zipfile
from xml.sax.saxutils import escape as xe

SML = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PREL = "http://schemas.openxmlformats.org/package/2006/relationships"


def workbook(data, variant=""):
    # Synthetic OOXML: exercise shared and inline strings, direct numeric cells, and sheet selection.
    blob = io.BytesIO()
    with zipfile.ZipFile(blob, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/></Types>')
        z.writestr("_rels/.rels",f'<Relationships xmlns="{PREL}"><Relationship Id="rId1" Target="xl/workbook.xml" Type="{REL}/officeDocument"/></Relationships>')
        sheetlist='<sheet name="询价" sheetId="1" r:id="rId1"/>'
        links=f'<Relationship Id="rId1" Type="{REL}/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId3" Type="{REL}/sharedStrings" Target="sharedStrings.xml"/>'
        if variant=="multi":
            sheetlist+='<sheet name="其余" sheetId="2" r:id="rId2"/>'
            links+=f'<Relationship Id="rId2" Type="{REL}/worksheet" Target="/xl/worksheets/sheet2.xml"/>'
        z.writestr("xl/workbook.xml",f'<workbook xmlns="{SML}" xmlns:r="{REL}"><sheets>{sheetlist}</sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels",f'<Relationships xmlns="{PREL}">{links}</Relationships>')
        z.writestr("xl/sharedStrings.xml",f'<sst xmlns="{SML}" count="1" uniqueCount="1"><si><t>物料编号</t></si></sst>')
        rows=[]
        for n,row in enumerate(data,1):
            attrs=' hidden="1"' if n==2 and variant=="hidden" else ""
            cell=[]
            for j,v in enumerate(row):
                pos=chr(65+j)+str(n)
                if not v: continue
                if pos=="A1": cell.append('<c r="A1" t="s"><v>0</v></c>')
                elif pos=="G2" and variant=="formula": cell.append('<c r="G2"><f>1+1</f><v>2</v></c>')
                elif pos=="A2" and variant=="number-id": cell.append('<c r="A2"><v>12</v></c>')
                elif n>1 and j in (4,6,9,10,11):
                    cell.append(f'<c r="{pos}"><v>{v}</v></c>')
                else: cell.append(f'<c r="{pos}" t="inlineStr"><is><t>{xe(v)}</t></is></c>')
            rows.append(f'<row r="{n}"{attrs}>'+''.join(cell)+'</row>')
        extra='<mergeCells><mergeCell ref="A2:A3"/></mergeCells>' if variant=="merge" else ''
        xml=f'<worksheet xmlns="{SML}"><sheetData>'+''.join(rows)+'</sheetData>'+extra+'</worksheet>'
        if variant=="dtd": xml='<!DOCTYPE worksheet [<!ENTITY n "invalid">]>'+xml
        if variant=="macro":z.writestr("xl/vbaProject.bin",b"test")
        z.writestr("xl/worksheets/sheet1.xml",xml)
        if variant=="multi": z.writestr("xl/worksheets/sheet2.xml",xml)
    return blob.getvalue()
