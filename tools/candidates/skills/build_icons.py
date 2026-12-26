"""Render original 512 px marketplace icons from geometry. Requires Pillow."""

from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PALETTES = {
    "course-progress-companion": ("#18455D", "#1C8077", "#FFCD61", "book"),
    "rewrite-in-my-voice": ("#562756", "#AE4F6E", "#FFCC70", "voice"),
    "email-reply-map": ("#253771", "#376EBD", "#FFD865", "mail"),
    "meeting-slot-ranker": ("#203956", "#226E73", "#A3EA9A", "clock"),
    "photo-proof-sheets": ("#38365D", "#9575C6", "#FFD37C", "photos"),
    "event-signin-sheets": ("#133F42", "#188B79", "#FFD37C", "list"),
    "slide-rehearsal-cards": ("#84344C", "#D25B38", "#FFDA69", "slides"),
    "travel-invoice-packet": ("#273360", "#396998", "#FFC168", "bag"),
    "archive-copy-audit": ("#18474D", "#347CA6", "#A2F3B6", "backup"),
    "print-name-badges": ("#5D3268", "#A44B8C", "#FFBE67", "badge"),
    "docx-style-audit": ("#17386C", "#436CC9", "#59E4D6", "style"),
    "quote-line-check": ("#0F4241", "#378855", "#FFE079", "calc"),
}
S = 3
PAPER = "#FFFBEE"


def render(bg, mid, accent, mode):
    image = Image.new("RGB", (512 * S, 512 * S), bg)
    d = ImageDraw.Draw(image)

    def box(x, y, w, h, r, color):
        d.rounded_rectangle((x * S, y * S, (x + w) * S, (y + h) * S), r * S, fill=color)

    def dot(x, y, r, color):
        d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=color)

    def poly(points, color):
        d.polygon([(x * S, y * S) for x, y in points], fill=color)

    def line(points, width, color):
        d.line(
            [(x * S, y * S) for x, y in points],
            width=width * S,
            fill=color,
            joint="curve",
        )
        for x, y in points:
            dot(x, y, width / 2, color)

    def checked(x, y, size=61):
        dot(x, y, size + 8, bg)
        dot(x, y, size, accent)
        line([(x - 26, y), (x - 8, y + 18), (x + 28, y - 20)], 14, bg)

    def clock(x, y, r, fill):
        dot(x, y, r + 10, bg)
        dot(x, y, r, fill)
        line([(x, y - r * 0.57), (x, y), (x + r * 0.40, y + r * 0.23)], 16, bg)
        dot(x, y, 10, bg)

    def bars(x, y, widths, color=None):
        for i, w in enumerate(widths):
            box(x, y + 42 * i, w, 14, 7, color or mid)

    # A subdued sweep keeps the small marks legible at market thumbnail size.
    sweep = tuple(
        (int(mid[n : n + 2], 16) * 2 + int(bg[n : n + 2], 16) * 3) // 5
        for n in (1, 3, 5)
    )
    dot(460, 515, 355, sweep)
    dot(515, 565, 295, bg)
    if mode == "book":
        poly(
            [
                (84, 129),
                (215, 147),
                (256, 170),
                (299, 147),
                (428, 129),
                (428, 360),
                (295, 377),
                (256, 402),
                (214, 377),
                (84, 360),
            ],
            accent,
        )
        for x in (102, 266):
            box(x, 116, 144, 230, 15, PAPER)
            bars(x + 21, 158, [96, 70, 100], mid)
        poly([(289, 92), (341, 92), (341, 182), (315, 162), (289, 182)], accent)
        checked(363, 346, 56)
    elif mode == "voice":
        box(93, 112, 326, 230, 42, PAPER)
        poly([(137, 323), (139, 409), (241, 327)], PAPER)
        for x, h in [(147, 48), (192, 99), (237, 148), (282, 75)]:
            box(x, 224 - h / 2, 20, h, 10, mid)
        line([(248, 380), (403, 212)], 57, bg)
        line([(248, 380), (403, 212)], 37, accent)
        poly([(228, 374), (256, 401), (209, 423)], PAPER)
        line([(359, 234), (385, 259)], 11, bg)
    elif mode == "mail":
        box(78, 115, 340, 224, 32, PAPER)
        line([(93, 143), (247, 250), (403, 143)], 17, mid)
        line([(101, 309), (192, 230)], 12, mid)
        line([(397, 309), (301, 230)], 12, mid)
        box(202, 265, 245, 127, 29, bg)
        line([(239, 330), (399, 330)], 14, accent)
        for x, y in [(240, 330), (404, 330), (323, 390)]:
            line([(323, 330), (x, y)], 12, accent)
            dot(x, y, 24, accent)
            dot(x, y, 10, bg)
    elif mode == "clock":
        dot(209, 217, 133, PAPER)
        dot(209, 217, 116, mid)
        for b in (64, 92):
            d.ellipse(
                ((209 - b) * S, 101 * S, (209 + b) * S, 333 * S),
                outline=PAPER,
                width=10 * S,
            )
        for y, w in ((217, 119), (163, 103), (271, 103)):
            line([(209 - w, y), (209 + w, y)], 11, PAPER)
        clock(335, 320, 101, accent)
    elif mode == "photos":
        box(77, 87, 352, 336, 27, PAPER)
        for x, y in [(99, 109), (264, 109), (99, 269)]:
            box(x, y, 142, 131, 13, mid)
            dot(x + 103, y + 31, 16, accent)
            poly(
                [
                    (x + 10, y + 113),
                    (x + 50, y + 52),
                    (x + 83, y + 91),
                    (x + 100, y + 75),
                    (x + 132, y + 113),
                ],
                PAPER,
            )
        checked(335, 335, 57)
    elif mode == "list":
        box(110, 98, 286, 319, 26, PAPER)
        box(177, 74, 153, 68, 18, bg)
        box(189, 82, 129, 47, 12, accent)
        for y in (183, 254, 325):
            box(145, y, 35, 35, 7, mid)
            box(154, y + 9, 17, 17, 3, PAPER)
            box(204, y + 6, 144 if y < 300 else 65, 21, 9, mid)
        checked(361, 356)
    elif mode == "slides":
        box(75, 107, 340, 238, 23, PAPER)
        box(64, 91, 359, 29, 12, accent)
        line([(244, 359), (244, 405)], 17, PAPER)
        line([(167, 408), (307, 408)], 15, PAPER)
        poly([(169, 164), (169, 282), (276, 223)], mid)
        clock(357, 333, 73, accent)
    elif mode == "bag":
        box(169, 92, 154, 107, 22, accent)
        box(196, 119, 100, 71, 10, bg)
        box(68, 162, 346, 237, 32, accent)
        for x in (116, 172):
            box(x, 163, 19, 236, 8, bg)
        box(229, 120, 176, 256, 12, bg)
        box(238, 105, 169, 255, 9, PAPER)
        bars(261, 144, [107, 127, 76, 106])
        poly(
            [
                (238, 359),
                (263, 387),
                (291, 359),
                (320, 387),
                (350, 359),
                (377, 387),
                (407, 359),
            ],
            PAPER,
        )
    elif mode == "backup":
        box(83, 136, 144, 78, 18, accent)
        box(83, 170, 345, 217, 28, accent)
        box(113, 114, 281, 206, 17, PAPER)
        bars(144, 145, [123, 201])
        box(73, 231, 359, 181, 24, mid)
        box(106, 267, 174, 12, 6, PAPER)
        box(106, 298, 114, 12, 6, PAPER)
        checked(357, 337, 61)
    elif mode == "badge":
        line([(175, 66), (254, 162), (341, 66)], 25, accent)
        box(85, 138, 342, 260, 27, PAPER)
        box(209, 160, 91, 17, 7, bg)
        dot(178, 255, 37, mid)
        box(119, 303, 117, 52, 23, mid)
        bars(267, 228, [119, 102, 71])
    elif mode == "style":
        box(79, 107, 213, 279, 22, PAPER)
        bars(112, 144, [98, 140, 94, 146, 98])
        box(213, 132, 222, 270, 26, bg)
        box(228, 146, 207, 256, 17, PAPER)
        box(265, 195, 133, 20, 7, mid)
        box(318, 206, 26, 131, 7, mid)
        box(288, 328, 87, 16, 7, mid)
        checked(216, 358, 50)
    elif mode == "calc":
        box(107, 79, 280, 348, 37, PAPER)
        box(137, 111, 220, 86, 15, bg)
        for x, h in ((241, 28), (276, 43), (311, 58)):
            box(x, 179 - h, 19, h, 6, accent)
        for x in (142, 220, 304):
            for y in (223, 285, 348):
                box(x, y, 47, 41, 11, mid)
        checked(366, 352)
    return image.resize((512, 512), Image.Resampling.LANCZOS)


def main():
    out = HERE / "icons"
    out.mkdir(exist_ok=True)
    for slug, palette in PALETTES.items():
        img = render(*palette)
        img.save(out / (slug + ".png"), optimize=True)


if __name__ == "__main__":
    main()
