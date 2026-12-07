import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
TEAL = (14, 138, 122)
INK = (28, 28, 28)
MUTED = (95, 88, 82)
SUB = (120, 112, 105)
W, H = 1000, 1500


def f(p, s):
    return ImageFont.truetype(p, s)


def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


NOTE_COLORS = [(255, 236, 140), (190, 228, 255), (255, 205, 190), (200, 240, 200), (230, 215, 255)]


def board(img, top, bottom, labels):
    """Korkwand mit schräg angepinnten, farbigen Zetteln im freien Bereich."""
    h = bottom - top
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((64, top, 936, bottom), 28, fill=(201, 161, 114))
    import random
    rnd = random.Random(sum(map(ord, "".join(labels))))
    for _ in range(900):  # Korkstruktur
        x, yy = rnd.randint(70, 930), rnd.randint(top + 4, bottom - 4)
        c = rnd.choice([(186, 146, 100), (214, 176, 130), (176, 136, 92)])
        d.ellipse((x, yy, x + 3, yy + 3), fill=c)
    k = min(4, len(labels))
    nh = min(h - 40, 190)
    nw = min(200, int((872 - 30 * (k + 1)) / k))
    ft = f(B, 27)
    for i in range(k):
        note = Image.new("RGBA", (nw + 30, nh + 30), (0, 0, 0, 0))
        nd = ImageDraw.Draw(note)
        nd.rectangle((18, 20, nw + 18, nh + 20), fill=(0, 0, 0, 45))
        note = note.filter(ImageFilter.GaussianBlur(5))
        nd = ImageDraw.Draw(note)
        nd.rectangle((10, 10, nw + 10, nh + 10), fill=NOTE_COLORS[i % len(NOTE_COLORS)])
        size = 27
        while size > 16:
            ft = f(B, size)
            lines = wrap(nd, labels[i], ft, nw - 28)
            if len(lines) <= 3 and all(nd.textlength(l, font=ft) <= nw - 24 for l in lines):
                break
            size -= 1
        lh = size + 8
        ly = 10 + (nh - len(lines) * lh) // 2 + 6
        for ln in lines[:3]:
            nd.text((10 + nw // 2, ly), ln, font=ft, fill=INK, anchor="mt"); ly += lh
        nd.ellipse((10 + nw // 2 - 11, 14, 10 + nw // 2 + 11, 36), fill=(214, 48, 49))
        nd.ellipse((10 + nw // 2 - 5, 18, 10 + nw // 2 + 1, 24), fill=(255, 150, 150))
        note = note.rotate(rnd.choice([-6, -4, -2, 2, 4, 6]), resample=Image.BICUBIC, expand=True)
        x = 64 + 30 + i * (nw + 30) - 8
        yy = top + (h - note.height) // 2
        img.paste(note, (x, yy), note)


def pin(path, title_black, title_teal, sub, items, cta):
    img = Image.new("RGB", (W, H))
    top, bot = (226, 243, 239), (245, 244, 240)
    for y in range(H):
        t = min(1, y / 900)
        img.paste(tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)), (0, y, W, y + 1))
    d = ImageDraw.Draw(img)
    d.text((64, 70), " ".join(os.environ.get("PIN_LABEL","PFLEGE-PINNWAND")), font=f(B, 26), fill=TEAL)
    y = 130
    tf = f(B, 84)
    for line in wrap(d, title_black, tf, 870):
        d.text((64, y), line, font=tf, fill=INK); y += 92
    for line in wrap(d, title_teal, tf, 870):
        d.text((64, y), line, font=tf, fill=TEAL); y += 92
    y += 20
    sf = f(R, 36)
    for line in wrap(d, sub, sf, 870):
        d.text((64, y), line, font=sf, fill=MUTED); y += 50
    # card
    n = len(items)
    rowh = [110 if s else 88 for _, s in items]
    card_h = sum(rowh) + 60
    cy = 1310 - card_h
    cy = max(cy, y + 40)
    if cy - y >= 170:
        board(img, y + 10, cy - 24, [h for h, _ in items])
        d = ImageDraw.Draw(img)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((64, cy + 8, 936, cy + card_h + 8), 32, fill=(0, 0, 0, 40))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    img.paste(sh, (0, 0), sh)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((64, cy, 936, cy + card_h), 32, fill="white")
    yy = cy + 30
    for i, ((head, s), h) in enumerate(zip(items, rowh)):
        cx, ccy = 127, yy + h // 2
        d.ellipse((cx - 27, ccy - 27, cx + 27, ccy + 27), fill=TEAL)
        d.text((cx, ccy), str(i + 1), font=f(B, 30), fill="white", anchor="mm")
        if s:
            d.text((176, yy + 14), head, font=f(B, 34), fill=INK)
            d.text((176, yy + 62), s, font=f(R, 26), fill=SUB)
        else:
            d.text((176, ccy), head, font=f(B, 34), fill=INK, anchor="lm")
        yy += h
        if i < n - 1:
            d.line((100, yy, 900, yy), fill=(235, 232, 228), width=2)
    d.rounded_rectangle((64, 1338, 936, 1430), 46, fill=TEAL)
    d.text((500, 1384), cta + "  →", font=f(B, 36), fill="white", anchor="mm")
    img.save(path, quality=90)



if __name__ == "__main__":
    # Optional: PIN_LABEL="PATTYS ALLTAGSKRAM" PIN_CTA="Vorlage ansehen" setzen.
    # Aufruf: python3 tools/mkpins.py pins/name.jpg "Titel schwarz" "Titel grün" "Untertitel" "Punkt1|Unterzeile" ... (5 Punkte, Unterzeile optional)
    a = sys.argv[1:]
    items = []
    for it in a[4:]:
        h, _, s2 = it.partition("|")
        items.append((h, s2 or None))
    pin(a[0], a[1], a[2], a[3], items, os.environ.get("PIN_CTA", "Zur App · 9,90 € ohne Abo"))
