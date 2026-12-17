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
    """Kanopi: gumpalan kontur + beberapa daun kecil, gaya goresan tangan."""
    out = []
    for _ in range(leaves):
        ox, oy = cx + rng.uniform(-r, r), cy + rng.uniform(-r * 0.7, r * 0.7)
        rr = rng.uniform(r * 0.35, r * 0.62)
        n = rng.randint(6, 8)
        pts = []
        for k in range(n):
            a = 2 * math.pi * k / n + rng.uniform(-0.18, 0.18)
            rad = rr * rng.uniform(0.75, 1.15)
            pts.append(f"{ox + math.cos(a) * rad:.1f},{oy + math.sin(a) * rad * 0.78:.1f}")
        out.append(f'<polygon points="{" ".join(pts)}" fill="none" {stroke(rng, color, 0.5, 0.85)} '
                   f'opacity="{rng.uniform(0.5, 0.8):.2f}"/>')
    # daun lepas
    for _ in range(rng.randint(3, 6)):
        lx, ly = cx + rng.uniform(-r * 1.1, r * 1.1), cy + rng.uniform(-r, r * 0.6)
        out.append(
            f'<ellipse cx="{lx:.1f}" cy="{ly:.1f}" rx="{rng.uniform(1.2, 2.2):.1f}" '
            f'ry="{rng.uniform(0.6, 1.1):.1f}" fill="{color}" opacity="{rng.uniform(0.3, 0.55):.2f}" '
            f'transform="rotate({rng.uniform(0, 180):.0f} {lx:.1f} {ly:.1f})"/>'
        )
    return out


def mangrove(rng, x, ground, s, accent=False):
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
        out += canopy(rng, tx, ty - h * 0.10, h * 0.26, color)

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
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    svg = frame() if a.frame else fence()
    open(a.out, "w").write(svg)
    print("wrote", a.out)
