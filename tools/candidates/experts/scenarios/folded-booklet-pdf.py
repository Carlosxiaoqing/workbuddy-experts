DEMO={'pdf':'六页演示'}
def run(o):
    try:
        import pypdf
        from pypdf import PdfReader, PdfWriter, Transformation
        from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
    except ImportError as exc:
        raise ValueError('需要 pypdf 7.4.2 或更新兼容版。') from exc
    check(tuple(map(int,pypdf.__version__.split('.')[:3]))>=(7,4,2),'请使用 pypdf 7.4.2 或更新兼容版。')
    if o is DEMO:
        demo=PdfWriter()
        for k in range(1,7):
            page=demo.add_blank_page(width=420,height=595)
            font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')})
            page[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):demo._add_object(font)})})
            data=DecodedStreamObject()
            data.set_data(f'BT /F1 28 Tf 110 480 Td (Sample page {k}) Tj ET'.encode())
            page[NameObject('/Contents')]=demo._add_object(data)
        buffer=io.BytesIO();demo.write(buffer);buffer.seek(0);doc=PdfReader(buffer)
    else:
        p=selected(o['pdf'],32_000_000)
        check(p.suffix.lower()=='.pdf','请选择普通 PDF。');doc=PdfReader(io.BytesIO(p.read_bytes()),strict=True)
    check(not doc.is_encrypted,'加密文件无法拼版。')
    check(not any(k in doc.root_object for k in ['/OpenAction','/AcroForm','/AA','/Names','/Perms','/Collection']),'此文件含交互或附件结构，请先导出普通 PDF。')
    count=len(doc.pages);check(1<=count<=240,'请分成 1–240 页的文件。')
    for page in doc.pages:
        box=page.mediabox
        check(not page.rotation and box==page.cropbox and tuple(box[:2])==(0,0) and page.user_unit==1,'含旋转、非标准原点或裁剪页面，请先导出标准页面。')
        check(not any(k in page for k in ['/Annots','/AA','/A']) and 0<box.width<=5000 and 0<box.height<=5000,'不支持带批注或超大页面的文件。')
    width,height=297*72/25.4,210*72/25.4
    padded=4*((count+3)//4);result=PdfWriter()
    rows=[['纸张','面','左侧原页','右侧原页']]
    for i in range(padded//4):
        for side,indices in [('正面',[padded-2*i,2*i+1]),('背面',[2*i+2,padded-1-2*i])]:
            out=result.add_blank_page(width=width,height=height)
            rows.append([i+1,side,*[n if n<=count else '补白' for n in indices]])
            for slot,num in enumerate(indices):
                if num>count:continue
                page=doc.pages[num-1];w=float(page.mediabox.width);h=float(page.mediabox.height)
                scale=min((width/2-24)/w,(height-24)/h)
                dx=slot*width/2+(width/2-w*scale)/2;dy=(height-h*scale)/2
                out.merge_transformed_page(page,Transformation().scale(scale,scale).translate(dx,dy))
    buffer=io.BytesIO();result.write(buffer)
    info=f'原件 {count} 页，补白 {padded-count} 页，共 {padded//4} 张 A4 纸。横向、实际大小、双面短边翻转。先用第一张纸试印，沿中线对折，确认正反方向后再批印。从外到内依序套叠，对折后左侧装订。关闭打印机自带小册子与多页合一。'
    return {'小册子拼版.pdf':buffer.getvalue(),'折页对照.csv':csvfile(rows),'打印说明.txt':info.encode()}
