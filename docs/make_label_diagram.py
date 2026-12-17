"""Diagram contoh perhitungan label awal (PIL), gaya kartu bersih mengikuti website."""
from PIL import Image, ImageDraw, ImageFont

W, H = 1500, 1180
BG = "#F8FAFC"
CARD = "#FFFFFF"
BORDER = "#CBD5E1"
INK = "#0F172A"
MUTED = "#475569"
GREEN = "#1B4332"
SOFT = "#E7F0EA"
FAINT = "#F1F5F9"

FONT_DIR = "/usr/share/fonts"


def font(family, size, bold=False):
    import glob

    pats = {
        "title": [f"{FONT_DIR}/**/Poppins-SemiBold.ttf", f"{FONT_DIR}/**/Poppins-Medium.ttf"],
        "body": [f"{FONT_DIR}/**/Inter-Regular.otf", f"{FONT_DIR}/**/Inter-Regular.ttf"],
        "bold": [f"{FONT_DIR}/**/Inter-SemiBold.otf", f"{FONT_DIR}/**/Inter-Bold.otf", f"{FONT_DIR}/**/Inter-Medium.otf"],
    }
    key = "title" if family == "title" else ("bold" if bold else "body")
    for p in pats[key]:
        hits = glob.glob(p, recursive=True)
        if hits:
            try:
                return ImageFont.truetype(hits[0], size)
            except OSError:
                pass
    return ImageFont.load_default()


img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

f_title = font("title", 46)
f_sub = font("body", 26)
f_label = font("body", 24)
f_body = font("body", 27)
f_bold = font("bold", 27)
f_score = font("bold", 25)
f_total = font("bold", 42)

# Judul
judul = "Contoh Perhitungan Label Awal Berita"
d.text(((W - d.textlength(judul, font=f_title)) / 2, 48), judul, font=f_title, fill=INK)
ringkas = "Aturan: kata kunci di judul = 2 poin, di ringkasan = 1 poin"
d.text(((W - d.textlength(ringkas, font=f_sub)) / 2, 112), ringkas, font=f_sub, fill=MUTED)

# Kartu berita
x0, y0, x1, y1 = 70, 180, W - 70, 470
d.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=CARD, outline=BORDER, width=2)
d.text((x0 + 40, y0 + 30), "BERITA", font=f_label, fill=MUTED)
headline = "Lindungi Pantai dari Abrasi, BRI Tanam Bibit Mangrove di Demak"
# wrap judul
words, lines, cur = headline.split(), [], ""
for w in words:
    test = (cur + " " + w).strip()
    if d.textlength(test, font=f_bold) > (x1 - x0 - 80):
        lines.append(cur)
        cur = w
    else:
        cur = test
lines.append(cur)
yy = y0 + 70
for ln in lines:
    d.text((x0 + 40, yy), ln, font=f_bold, fill=INK)
    yy += 40
summary = ("Program penanaman bibit mangrove untuk melindungi pesisir dari abrasi\n"
           "dan memulihkan kawasan tambak warga.")
for i, ln in enumerate(summary.split("\n")):
    d.text((x0 + 40, yy + 12 + i * 36), ln, font=f_body, fill=MUTED)

# Kartu skor
cy = 520
cards = [
    ("Ancaman / Degradasi", [("abrasi · judul", 2), ("abrasi · ringkasan", 1)], 3, GREEN),
    ("Restorasi / Pemulihan", [("tanam · judul", 2), ("bibit · judul", 2), ("pemulih · ringkasan", 1)], 5, GREEN),
]
cw = (W - 140 - 40) / 2
for i, (name, items, total, color) in enumerate(cards):
    cx = 70 + i * (cw + 40)
    d.rounded_rectangle([cx, cy, cx + cw, cy + 380], radius=18, fill=CARD, outline=BORDER, width=2)
    d.text((cx + 32, cy + 26), name, font=f_bold, fill=INK)
    d.line([cx + 32, cy + 70, cx + cw - 32, cy + 70], fill=BORDER, width=1)
    oy = cy + 92
    for label, pts in items:
        d.ellipse([cx + 32, oy + 2, cx + 62, oy + 32], fill=SOFT, outline=GREEN, width=2)
        num = str(pts)
        d.text((cx + 47 - d.textlength(num, font=f_score) / 2, oy + 4), num, font=f_score, fill=GREEN)
        d.text((cx + 76, oy + 2), label, font=f_body, fill=INK)
        oy += 50
    d.rounded_rectangle([cx + 32, cy + 292, cx + cw - 32, cy + 350], radius=12, fill=FAINT, outline=BORDER)
    t = f"Total skor {total}"
    d.text((cx + 52, cy + 305), t, font=f_total, fill=color)

# Hasil
ry = 950
d.rounded_rectangle([70, ry, W - 70, ry + 150], radius=18, fill=GREEN, outline=GREEN, width=2)
hasil = "Hasil label: Restorasi / Pemulihan (skor 5 > 3)"
d.text(((W - d.textlength(hasil, font=f_total)) / 2, ry + 48), hasil, font=f_total, fill="#FFFFFF")
catatan = "Berita campuran seperti ini menunjukkan keterbatasan aturan kata kunci."
d.text(((W - d.textlength(catatan, font=f_sub)) / 2, ry + 176), catatan, font=f_sub, fill=MUTED)

img.save("/root/projects/mangrovewatch/docs/label_example.png")
print("saved")
