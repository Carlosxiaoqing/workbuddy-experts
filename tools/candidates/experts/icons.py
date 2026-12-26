"""Draw original 512px package icons with geometric primitives."""

from PIL import Image, ImageDraw
from pathlib import Path as P
import io


def avatar(kind):
    bg = [
        "#19476b",
        "#7e3b32",
        "#4f4684",
        "#324b96",
        "#126357",
        "#204e4a",
        "#603357",
        "#155181",
        "#3f4662",
    ][kind]
    paper = "#fff8e9"
    accent = "#ffc468" if kind % 2 == 0 else "#95edd2"
    img = Image.new("RGB", (1536, 1536), bg)
    d = ImageDraw.Draw(img)

    def rect(x, y, w, h, rad=15, c=paper):
        d.rounded_rectangle((x * 3, y * 3, (x + w) * 3, (y + h) * 3), radius=rad * 3, fill=c)

    def line(coords, c=bg, w=16):
        d.line([i * 3 for i in coords], fill=c, width=w * 3, joint="curve")

    def ball(x, y, r, c):
        d.ellipse(((x - r) * 3, (y - r) * 3, (x + r) * 3, (y + r) * 3), fill=c)

    def check(x, y):
        ball(x, y, 73, accent)
        line([x - 38, y - 4, x - 12, y + 27, x + 40, y - 30], bg, 19)

    if kind == 0:
        rect(110, 73, 280, 359, 29)
        for i in range(3):
            y = 144 + i * 85
            rect(145, y, 34, 34, 10, bg)
            rect(202, y + 9, 137 - i * 16, 17, 8, bg)
        check(365, 373)
    elif kind == 1:
        rect(105, 78, 300, 356, 28)
        rect(139, 109, 231, 78, 12, bg)
        for y in [217, 285, 353]:
            for x in [140, 200, 260]:
                rect(x, y, 42, 42, 10, bg)
        rect(322, 217, 48, 42, 11, bg)
        rect(322, 285, 48, 110, 12, accent)
    elif kind == 2:
        pts = [(136, 118), (362, 132), (111, 322), (322, 390)]
        for x, y in pts:
            line((255, 247, x, y), paper, 18)
            ball(x, y, 43, paper)
        ball(255, 247, 75, accent)
        ball(255, 247, 34, bg)
    elif kind == 3:
        rect(75, 110, 168, 286, 24)
        rect(269, 110, 168, 286, 24, accent)
        for x in [111, 300]:
            for y in [165, 218, 271, 324]:
                rect(x, y, 104 if y != 324 else 75, 14, 7, bg)
        for y in [169, 237, 305]:
            rect(222, y, 66, 17, 8, bg)
    elif kind == 4:
        rect(94, 84, 324, 335, 31)
        for y in [138, 211, 284]:
            rect(131, y, 127, 18, 9, bg)
            rect(288, y, 82, 18, 9, bg)
        check(369, 383)
    elif kind == 5:
        for i in range(4):
            h = [82, 143, 185, 235][i]
            rect(91 + i * 88, 403 - h, 65, h, 13, accent if i == 3 else paper)
        line((93, 257, 179, 190, 263, 194, 401, 85), accent, 17)
        line((331, 84, 401, 85, 395, 145), accent, 17)
    elif kind == 6:
        rect(74, 174, 356, 228, 25, paper)
        rect(74, 119, 165, 80, 17, paper)
        rect(106, 211, 210, 18, 9, bg)
        rect(106, 265, 145, 18, 9, bg)
        check(367, 367)
    elif kind == 7:
        rect(78, 126, 352, 290, 30)
        rect(78, 95, 352, 90, 22, accent)
        for x in [149, 330]:
            rect(x, 68, 34, 79, 12, paper)
        for x in [120, 195, 270, 345]:
            for y in [223, 296]:
                rect(x, y, 40, 40, 9, bg)
        check(364, 364)
    else:
        rect(137, 76, 292, 295, 26, accent)
        rect(107, 111, 292, 295, 26, bg)
        rect(80, 145, 292, 295, 26, paper)
        for y in [204, 258, 312]:
            rect(119, y, 200 if y != 312 else 118, 18, 9, bg)
        check(363, 365)
    f = io.BytesIO()
    img.resize((512, 512), Image.Resampling.LANCZOS).save(f, format="PNG")
    return f.getvalue()
