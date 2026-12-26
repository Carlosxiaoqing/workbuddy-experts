"""Create locally generated test papers, their expected source text and optional OCR inputs."""

import argparse
from pathlib import Path
from docx import Document
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from pptx import Presentation
from pptx.util import Inches
from PIL import Image, ImageDraw, ImageFont

PHOTO = [
    "计算练习",
    "31. 12 + 15 等于多少？",
    "A. 17    B. 27    C. 37",
    "答案：B",
    "32. 6 × 8 等于多少？",
    "A. 48    B. 42    C. 64",
    "33. 90 - 27 等于多少？",
    "A. 73    B. 67    C. 63",
    "答案：C",
]
WORD = [
    "语文随堂练习",
    "3、下列量词搭配恰当的是哪一项？",
    "A. 一棵树 B. 一张牛 C. 一瓶书",
    "参考答案：A",
    "解析：树木常用“棵”计数。",
    "5、请用“仿佛”写一个比喻句。",
    "答案：雨后的池塘仿佛一面镜子。",
    "解析：可以用其他喻体，但要抓住两者的相似处。",
    "8、你最喜欢哪个季节？写两句理由。",
]
ONLINE = [
    "英语阅读短练",
    "11. Mei walks to school with Lin. Who walks with Mei?",
    "A. Lin  B. Li  C. Max",
    "13. Mei and Lin take the bus on Fridays. When do they take the bus?",
    "A. Tuesdays  B. Sundays  C. Fridays",
    "参考答案",
    "11. A  13. C",
]


def make(folder, font, science):
    folder = Path(folder)
    folder.mkdir()
    lines = Path(science).read_text(encoding="utf-8").splitlines()
    pdfmetrics.registerFont(TTFont("CJK", font))
    p = Canvas(str(folder / "科学试卷.pdf"), pagesize=(595, 842))
    for page, chunk in enumerate([lines[:11], lines[11:]], 1):
        p.setFillColorRGB(0.05, 0.3, 0.28)
        p.setFont("CJK", 12)
        p.drawString(45, 786, f"四年级科学   /   课后练习   /   {page}")
        p.setStrokeColorRGB(0.05, 0.37, 0.32)
        p.line(45, 766, 550, 766)
        y = 715
        for line in chunk:
            info = line.startswith(("答案", "解析"))
            if line[0].isdigit():
                y -= 22
            p.setFillColorRGB(*((0.08, 0.39, 0.3) if info else (0.07, 0.15, 0.15)))
            p.setFont("CJK", 13 if info else (20 if line == lines[0] else 15))
            p.drawString(45, y, line)
            y -= 38
        p.showPage()
    p.save()
    paper = Document()
    for line in WORD:
        paper.add_paragraph(line)
    paper.save(folder / "语文试卷.docx")
    (folder / "在线文档摘录_从第21段开始.txt").write_text(
        "\n".join(ONLINE), encoding="utf-8"
    )
    (folder / "粘贴电子题_不含答案.txt").write_text(
        "\n".join(ONLINE[:-2]), encoding="utf-8"
    )
    image = Image.new("RGB", (1440, 1050), "#f8f7ef")
    draw = ImageDraw.Draw(image)
    face = ImageFont.truetype(str(font), 52)
    for i, line in enumerate(PHOTO):
        draw.text((78, 34 + 105 * i), line, font=face, fill="#162322")
    image.save(folder / "计算题_模拟拍照.jpg", quality=90)
    p = Canvas(str(folder / "计算题_模拟扫描.pdf"), pagesize=(720, 525))
    p.drawImage(ImageReader(image), 0, 0, width=720, height=525)
    p.showPage()
    p.save()
    deck = Presentation()
    for chunk in [WORD[1:5], WORD[5:8], WORD[8:]]:
        s = deck.slides.add_slide(deck.slide_layouts[6])
        for n, line in enumerate(chunk):
            s.shapes.add_textbox(
                Inches(0.6), Inches(0.7 + n * 1.3), Inches(9), Inches(1)
            ).text = line
    deck.save(folder / "语文随堂题.pptx")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--font", required=True)
    p.add_argument("--science", required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    make(a.out, a.font, a.science)
