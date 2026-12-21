"""Pinterest-Pins im Stil der Vermieter-Etsy-Bilder (1000 x 1500):
dunkles Navy, feines Raster, weiß-goldene Überschrift, goldenes Label,
dunkle Infokarten mit goldenen Nummernkreisen, goldener Knopf.

Aufruf (unverändert):
  PIN_LABEL="…" PIN_CTA="…" python3 tools/mkpins.py pins/name.jpg "Titel weiß" "Titel gold" "Untertitel" "Punkt|Unterzeile" x5

Das alte Korkwand-Design liegt in tools/mkpins_alt_korkwand.py.
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, "fonts")
F_XB = os.path.join(FD, "Inter-ExtraBold.otf")
F_B = os.path.join(FD, "Inter-Bold.otf")
F_SB = os.path.join(FD, "Inter-SemiBold.otf")
F_M = os.path.join(FD, "Inter-Medium.otf")
F_R = os.path.join(FD, "Inter-Regular.otf")

W, H = 1000, 1500
M = 72
NAVY = (17, 22, 34)
NAVY_2 = (26, 34, 52)
BORDER = (52, 64, 90)
GOLD = (222, 180, 92)
GOLD_LIGHT = (240, 206, 130)
WHITE = (246, 244, 238)
GREY = (168, 176, 192)


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)


def wrap(d, text, ft, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=ft) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def background():
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 50):
        d.line((x, 0, x, H), fill=(23, 29, 43), width=1)
    for y in range(0, H, 50):
        d.line((0, y, W, y), fill=(23, 29, 43), width=1)
    # weicher goldener Schimmer oben rechts
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((560, -260, 1260, 440), fill=(222, 180, 92, 22))
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    img.paste(glow, (0, 0), glow)
    return img


def fit_title(d, t1, t2, maxw, maxh):
    for size in range(104, 60, -2):
        ft = font(F_XB, size)
        a, b = wrap(d, t1, ft, maxw), wrap(d, t2, ft, maxw)
        lh = int(size * 1.08)
        if (len(a) + len(b)) * lh <= maxh and len(a) + len(b) <= 4:
            return ft, a, b, lh
    return ft, a, b, lh


def pin(path, t1, t2, sub, items, cta):
    img = background()
    d = ImageDraw.Draw(img)

    # goldenes Label
    label = os.environ.get("PIN_LABEL", "PFLEGE-PINNWAND").upper()
    lf = font(F_B, 22)
    spaced = " ".join(label) if len(label) < 20 else label
    lw = d.textlength(spaced, font=lf)
    d.rounded_rectangle((M, 72, M + lw + 44, 120), 24, fill=GOLD)
    d.text((M + 22, 96), spaced, font=lf, fill=NAVY, anchor="lm")

    # Überschrift weiß + gold
    n_items = min(5, len(items))
    sub_h = 44 * len(wrap(d, sub, font(F_M, 32), W - 2 * M)[:2])
    room = 1300 - (n_items * 104 + (n_items - 1) * 14) - 40 - 156 - 60 - sub_h
    ft, a, b, lh = fit_title(d, t1, t2, W - 2 * M, room)
    y = 156
    for ln in a:
        d.text((M, y), ln, font=ft, fill=WHITE); y += lh
    for ln in b:
        d.text((M, y), ln, font=ft, fill=GOLD_LIGHT); y += lh
    y += 30
    d.rectangle((M, y, M + 90, y + 5), fill=GOLD)
    y += 30
    sf = font(F_M, 32)
    for ln in wrap(d, sub, sf, W - 2 * M)[:2]:
        d.text((M, y), ln, font=sf, fill=GREY); y += 44

    # Infokarten
    items = items[:5]
    ch, gap = 104, 14
    total = len(items) * ch + (len(items) - 1) * gap
    cy = max(y + 40, 1290 - total)
    if cy + total > 1300:
        raise SystemExit(f"Zu wenig Platz ({cy + total}px) – Titel oder Untertitel kürzen")
    hf, sf2, nf = font(F_B, 34), font(F_R, 26), font(F_XB, 30)
    for i, (h, s) in enumerate(items):
        top = cy + i * (ch + gap)
        d.rounded_rectangle((M, top, W - M, top + ch), 22, fill=NAVY_2, outline=BORDER, width=2)
        cx, cc = M + 62, top + ch // 2
        d.ellipse((cx - 32, cc - 32, cx + 32, cc + 32), fill=GOLD)
        d.text((cx, cc), str(i + 1), font=nf, fill=NAVY, anchor="mm")
        tx = M + 124
        if s:
            d.text((tx, top + 18), h, font=hf, fill=WHITE)
            d.text((tx, top + 60), s, font=sf2, fill=GREY)
        else:
            d.text((tx, cc), h, font=hf, fill=WHITE, anchor="lm")
        for txt, fnt in ((h, hf), (s or "", sf2)):
            if tx + d.textlength(txt, font=fnt) > W - M - 20:
                raise SystemExit(f"Punkt zu lang: {txt}")

    # goldener Knopf
    bf = font(F_XB, 36)
    d.rounded_rectangle((M, 1340, W - M, 1436), 48, fill=GOLD)
    d.text((W / 2, 1388), cta + "  →", font=bf, fill=NAVY, anchor="mm")
    img.save(path, quality=92)


if __name__ == "__main__":
    a = sys.argv[1:]
    items = []
    for it in a[4:]:
        h, _, s2 = it.partition("|")
        items.append((h, s2 or None))
    pin(a[0], a[1], a[2], a[3], items, os.environ.get("PIN_CTA", "Zur App · 9,90 € ohne Abo"))
