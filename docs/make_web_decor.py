"""Dekorasi bergaya ilustrasi tangan untuk header dashboard MangroveWatch.

Warna tetap mengikuti palette dashboard saat ini:
  ink        #0F172A  (teks utama)
  slate      #475569  (teks sekunder)
  border     #CBD5E1
  green      #1B4332  (aksen restorasi)
  warm       #D4A017  (aksen emas lembut, dipakai sangat hemat)

Dua komponen:
  --fence : deretan mangrove rapat sebagai pita tepi bawah header
  --frame : bingkai sudut bergaya buku sketsa (opsional)

Jalankan: python docs/make_web_decor.py --fence --out docs/motif_fence.svg
Konversi : rsvg-convert -w 2400 docs/motif_fence.svg -o docs/motif_fence.png
"""
import argparse
import math
import random

INK = "#0F172A"
SLATE = "#475569"
BORDER = "#CBD5E1"
GREEN = "#1B4332"
WARM = "#D4A017"


def stroke(rng, color=INK, lo=0.7, hi=1.4):
    return (f'stroke="{color}" stroke-width="{rng.uniform(lo, hi):.2f}" '
            f'stroke-linecap="round" stroke-linejoin="round"')


def wash(rng, x, y, w, h, color, opacity):
    """Sapuan warna lembut bergaya cat air tipis (beberapa elips bertumpuk)."""
    out = []
    for _ in range(3):
        out.append(
            f'<ellipse cx="{x + rng.uniform(-w * 0.08, w * 0.08):.1f}" '
            f'cy="{y + rng.uniform(-h * 0.08, h * 0.08):.1f}" '
            f'rx="{w / 2 * rng.uniform(0.9, 1.05):.1f}" ry="{h / 2 * rng.uniform(0.9, 1.05):.1f}" '
            f'fill="{color}" opacity="{opacity * rng.uniform(0.6, 1.0):.2f}"/>'
        )
    return out


def canopy(rng, cx, cy, r, color=INK, leaves=7):
    """Kanopi ringkas: satu siluet bergerigi halus + sedikit daun lepas."""
    out = []
    n = rng.randint(11, 14)
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        rad = r * (0.86 + 0.12 * math.sin(k * 2.1)) * rng.uniform(0.94, 1.06)
        pts.append(f"{cx + math.cos(a) * rad:.1f},{cy + math.sin(a) * rad * 0.72:.1f}")
    out.append(f'<polygon points="{" ".join(pts)}" fill="none" {stroke(rng, color, 0.7, 1.0)} '
               f'opacity="{rng.uniform(0.6, 0.8):.2f}"/>')
    # satu gumpalan kecil di dalam untuk volume
    inner = []
    for k in range(8):
        a = 2 * math.pi * k / 8 + 0.3
        rad = r * 0.5 * rng.uniform(0.9, 1.1)
        inner.append(f"{cx + math.cos(a) * rad:.1f},{cy + math.sin(a) * rad * 0.7 + r * 0.12:.1f}")
    out.append(f'<polygon points="{" ".join(inner)}" fill="none" {stroke(rng, color, 0.4, 0.65)} '
               f'opacity="0.45"/>')
    # daun lepas
    for _ in range(rng.randint(2, 4)):
        lx, ly = cx + rng.uniform(-r * 0.9, r * 0.9), cy + rng.uniform(-r * 0.6, r * 0.5)
        out.append(
            f'<ellipse cx="{lx:.1f}" cy="{ly:.1f}" rx="{rng.uniform(1.2, 2.0):.1f}" '
            f'ry="{rng.uniform(0.6, 1.0):.1f}" fill="{color}" opacity="{rng.uniform(0.3, 0.5):.2f}" '
            f'transform="rotate({rng.uniform(0, 180):.0f} {lx:.1f} {ly:.1f})"/>'
        )
    return out


def mangrove(rng, x, ground, s, accent=False, leaves=7):
    """Satu mangrove kecil: akar tunjang menyirip, batang, kanopi, wash tipis."""
    out = []
    h = 90 * s
    top = ground - h * 0.62
    base = ground - h * 0.18
    color = GREEN if accent else INK

    # wash hijau lembut di belakang kanopi
    out += wash(rng, x, top - h * 0.18, h * 0.55, h * 0.42, GREEN, 0.10)

    # akar tunjang
    for i in range(7):
        frac = i / 6 - 0.5
        sx = x + frac * 10 * s
        ex = x + frac * 40 * s
        out.append(
            f'<path d="M {sx:.1f} {base:.1f} Q {(sx + ex) / 2:.1f} {base + (ground - base) * 0.6:.1f} '
            f'{ex:.1f} {ground:.1f}" fill="none" {stroke(rng, color, 0.6, 1.0)} '
            f'opacity="{rng.uniform(0.5, 0.75):.2f}"/>'
        )

    # batang
    out.append(
        f'<path d="M {x:.1f} {base:.1f} C {x - 2 * s:.1f} {ground - h * 0.4:.1f} '
        f'{x + 2 * s:.1f} {top:.1f} {x:.1f} {top:.1f}" fill="none" {stroke(rng, color, 1.0, 1.5)}/>'
    )
    tips = [(x, top)]
    for _ in range(3):
        ang = rng.uniform(-1.1, 1.1)
        ln = h * rng.uniform(0.2, 0.32)
        sx, sy = x + rng.uniform(-3, 3) * s, top + rng.uniform(0, h * 0.12)
        ex, ey = sx + math.sin(ang) * ln, sy - math.cos(ang) * ln * 0.85
        out.append(f'<path d="M {sx:.1f} {sy:.1f} Q {(sx + ex) / 2:.1f} {(sy + ey) / 2:.1f} '
                   f'{ex:.1f} {ey:.1f}" fill="none" {stroke(rng, color, 0.8, 1.1)}/>')
        tips.append((ex, ey))

    for tx, ty in tips:
        out += canopy(rng, tx, ty - h * 0.10, h * 0.26, color, leaves=leaves)

    # garis tanah goresan
    out.append(
        f'<path d="M {x - h * 0.36:.1f} {ground:.1f} Q {x:.1f} {ground - rng.uniform(0.5, 2.5):.1f} '
        f'{x + h * 0.36:.1f} {ground:.1f}" fill="none" {stroke(rng, SLATE, 0.5, 0.8)} opacity="0.5"/>'
    )
    return out


def birds(rng, x, y, s):
    out = []
    for _ in range(rng.randint(1, 3)):
        bx, by = x + rng.uniform(-30, 30) * s, y + rng.uniform(-12, 12) * s
        ss = rng.uniform(3, 5) * s
        out.append(f'<path d="M {bx - ss:.1f} {by:.1f} Q {bx - ss / 2:.1f} {by - ss * 0.6:.1f} '
                   f'{bx:.1f} {by:.1f} Q {bx + ss / 2:.1f} {by - ss * 0.6:.1f} {bx + ss:.1f} {by:.1f}" '
                   f'fill="none" {stroke(rng, SLATE, 0.6, 0.9)} opacity="0.5"/>')
    return out


def fence(width=2400, height=190):
    """Deretan mangrove rapat, tepi bawah rata, tinggi bervariasi seperti pita hutan."""
    rng = random.Random(23)
    body = []
    ground = height - 6
    x = -10
    i = 0
    while x < width + 40:
        s = rng.uniform(0.55, 1.05)
        accent = (i % 5 == 2)
        body += mangrove(rng, x, ground, s, accent=accent)
        x += rng.uniform(52, 84)
        i += 1
    body += birds(rng, width * 0.62, 46, 1.0)
    body += birds(rng, width * 0.18, 62, 0.8)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}">\n' + "\n".join(body) + "\n</svg>\n")


def grove(width=1200, height=280, tree_scale=1.0):
    """Gugusan mangrove tanpa bingkai: pohon besar, garis air, burung.

    Dipakai sebagai ilustrasi hero sehingga tidak ada kotak kosong.
    """
    rng = random.Random(77)
    body = []
    water = height - 22
    ground = water - 6

    # sapuan cat air tipis, ditempel ke massa kanopi
    body += wash(rng, width * 0.30, ground - 18 * tree_scale, width * 0.30, 40 * tree_scale, GREEN, 0.10)
    body += wash(rng, width * 0.64, ground - 18 * tree_scale, width * 0.34, 44 * tree_scale, GREEN, 0.09)

    # garis air + riak pendek
    body.append(
        f'<path d="M 6 {water:.1f} Q {width * 0.3:.1f} {water - 3:.1f} {width * 0.55:.1f} {water:.1f} '
        f'T {width - 6:.1f} {water:.1f}" fill="none" {stroke(rng, SLATE, 0.6, 1.0)} opacity="0.45"/>'
    )
    for _ in range(16):
        wx = rng.uniform(20, width - 40)
        wl = rng.uniform(14, 46)
        body.append(
            f'<path d="M {wx:.1f} {water + rng.uniform(3, 11):.1f} q {wl / 2:.1f} -3 {wl:.1f} 0" '
            f'fill="none" {stroke(rng, SLATE, 0.4, 0.7)} opacity="0.28"/>'
        )

    # pohon dari belakang ke depan
    if width < 900:
        plan = [
            (width * 0.10, 1.30, False),
            (width * 0.31, 1.66, True),
            (width * 0.50, 1.84, False),
            (width * 0.70, 1.40, True),
            (width * 0.90, 1.16, False),
        ]
    else:
        plan = [
            (width * 0.08, 1.26, False),
            (width * 0.23, 1.62, True),
            (width * 0.39, 1.20, False),
            (width * 0.54, 1.78, False),
            (width * 0.70, 1.34, True),
            (width * 0.86, 1.58, False),
            (width * 0.97, 1.04, False),
        ]
    for x, sc, accent in plan:
        body += mangrove(rng, x, ground, sc * tree_scale, accent=accent, leaves=3)

    # rumput pesisir pendek
    for _ in range(30):
        gx = rng.uniform(12, width - 12)
        gh = rng.uniform(6, 15)
        body.append(
            f'<path d="M {gx:.1f} {ground:.1f} q {rng.uniform(-3, 3):.1f} {-gh / 2:.1f} '
            f'{rng.uniform(-5, 5):.1f} {-gh:.1f}" fill="none" {stroke(rng, GREEN, 0.5, 0.9)} opacity="0.45"/>'
        )

    body += birds(rng, width * 0.44, 52, 1.0)
    body += birds(rng, width * 0.72, 38, 0.8)

    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}">\n' + "\n".join(body) + "\n</svg>\n")


def frame(width=1200, height=300):
    """Garis tepi bergaya buku sketsa: garis ganda tipis + sudut kecil."""
    rng = random.Random(5)
    m = 10
    body = [
        f'<rect x="{m}" y="{m}" width="{width - 2 * m}" height="{height - 2 * m}" fill="none" '
        f'stroke="{BORDER}" stroke-width="1" opacity="0.9"/>',
        f'<rect x="{m + 5}" y="{m + 5}" width="{width - 2 * m - 10}" height="{height - 2 * m - 10}" '
        f'fill="none" stroke="{BORDER}" stroke-width="0.6" opacity="0.55"/>',
    ]
    for (cx, cy, sx, sy) in [(m + 5, m + 5, 1, 1), (width - m - 5, m + 5, -1, 1),
                            (m + 5, height - m - 5, 1, -1), (width - m - 5, height - m - 5, -1, -1)]:
        body.append(f'<path d="M {cx} {cy + sy * 26} L {cx} {cy} L {cx + sx * 26} {cy}" fill="none" '
                    f'{stroke(rng, GREEN, 1.0, 1.4)} opacity="0.8"/>')
        body.append(f'<circle cx="{cx + sx * 7}" cy="{cy + sy * 7}" r="1.6" fill="{GREEN}" opacity="0.7"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}">\n' + "\n".join(body) + "\n</svg>\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fence", action="store_true")
    ap.add_argument("--frame", action="store_true")
    ap.add_argument("--grove", action="store_true")
    ap.add_argument("--height", type=int, default=280)
    ap.add_argument("--width", type=int, default=1200)
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    svg = grove(width=a.width, height=a.height, tree_scale=a.scale) if a.grove else (frame() if a.frame else fence())
    open(a.out, "w").write(svg)
    print("wrote", a.out)
