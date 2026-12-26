p.add_argument("--minutes",type=int,default=10)
p.add_argument("--include-notes",action="store_true")
def report(a,tmp):
    from pptx import Presentation
    check(1<=a.minutes<=240,"总时长为 1–240 整分钟。")
    if a.demo:
        doc=Presentation()
        for title,points in [("开场","介绍试点目的"),("试点结果","借阅量变化\n回访读者的建议\n需要进一步确认的样本"),("下一步","确定下一次走访时间")]:
            slide=doc.slides.add_slide(doc.slide_layouts[1])
            slide.shapes.title.text=title;slide.placeholders[1].text=points
            slide.notes_slide.notes_text_frame.text="模拟备注，仅在明确允许后使用"
    else:
        f=input_list(a)[0]
        check(f.suffix.lower()==".pptx","请提供 PPTX 文件。")
        with zipfile.ZipFile(f) as z:
            check(len(z.infolist())<5000 and sum(i.file_size for i in z.infolist())<160*1024**2,"演示稿太大，请分段处理。")
        doc=Presentation(f)
    cards=[];skip=[]
    for n,slide in enumerate(doc.slides,1):
        if slide._element.get("show","1").lower() in ("0","false","off"):
            skip.append(n);continue
        lines=[s.text.strip() for s in sorted(slide.shapes,key=lambda s:(s.top or 0,s.left or 0)) if s.has_text_frame and s.text.strip()]
        notes=""
        if a.include_notes and slide.has_notes_slide:
            frame=slide.notes_slide.notes_text_frame
            if frame:notes=frame.text.strip()
        words="　".join(lines)
        cards.append((n,words[:240] or "图表页，请补入口头提示。",notes[:380],min(360,max(40,len(words)+len(notes)))))
    check(cards and len(cards)<=240 and len(cards)<=a.minutes*60,"有效幻灯片太多或没有可见页，请调整范围或时长。")
    total=sum(t[-1] for t in cards);progress=0;start=0;body=""
    clock=lambda x:f"{x//60:02d}:{x%60:02d}"
    for i,(n,words,notes,weight) in enumerate(cards,1):
        progress+=weight
        end=round((a.minutes*60-len(cards))*progress/total)+i
        body+=f"<section><b>第 {n} 页　{clock(start)} 至 {clock(end)}　/　{end-start} 秒</b><p>{esc(words)}</p>"
        if notes:body+=f"<p>备注摘录　{esc(notes)}</p>"
        body+="过渡句 _____________________　□ 已练习</section>";start=end
    return "PPT逐页计时与演讲提示卡",f"总时长 {a.minutes} 分钟，按可见页文本量分配。跳过隐藏页 {len(skip)} 张。仅摘录普通文本框前 240 字，备注选用时最多 380 字。",body
