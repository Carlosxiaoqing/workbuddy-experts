def report(a,tmp):
    from PIL import Image
    files=["--demo"] if a.demo else [v for path in input_list(a,1,80) for v in ("--input",path)]
    run("resize.py",*files,"--max-width","420","--max-height","420","--strip-icc","--output-dir",tmp/"images")
    items=load(tmp/"images/report.json")["images"]
    body='<div class="grid">'
    for i in items:
        with Image.open(tmp/"images"/i["file"]) as thumb:
            # Re-encode only pixels, removing camera and profile information.
            clean=Image.new("RGBA",thumb.size)
            clean.paste(thumb.convert("RGBA"))
            data=io.BytesIO();clean.save(data,format="PNG")
        url=base64.b64encode(data.getvalue()).decode("ascii")
        w,h=i['display_pixels']
        body+=f'<div class="tile"><img alt="缩略图" src="data:image/png;base64,{url}"><b>#{i["input_number"]:03d}　{w} × {h}</b><br>□ 留用　 □ 备选　 □ 重拍<br>备注 __________</div>'
    return "照片选片索引与打印小样",f"共 {len(items)} 张。按传入顺序编号，勾选后可用编号回查原图。页面内嵌缩略图，分享前请确认图像内容可以公开。",body+"</div>"
