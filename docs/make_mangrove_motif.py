"""Motif mangrove bergaya sketsa tinta + cat air sage, untuk latar slide.

Dua varian:
  --corner   : kelompok mangrove kecil untuk sudut kanan bawah
  --band     : deretan mangrove rendah di sepanjang tepi bawah

Dijalankan: python docs/make_mangrove_motif.py --corner --out docs/motif_corner.svg
Hasil SVG lalu dikonversi ke PNG transparan: rsvg-convert -w 1000 in.svg -o out.png
"""
import argparse
import math
import random

INK = "#1F2933"
SAGE = "#A9C0A6"
SAGE_DARK = "#7E9C7C"

# Pengali opasitas global (diatur via --strength). 1.0 = versi asli paling pudar.
STRENGTH = 1.0


def op(base):
    """Opasitas akhir, dijepit ke [0, 1] agar tidak melebihi batas SVG."""
    return min(1.0, base * STRENGTH)


def water_drop(rng, x, y, w, h, color=SAGE, opacity=0.30):
    """Genangan cat air tak beraturan (beberapa elips bertumpuk + tepi bergelombang)."""
    parts = []
    for _ in range(4):
        dx, dy = rng.uniform(-w * 0.06, w * 0.06), rng.uniform(-h * 0.06, h * 0.06)
        rw, rh = w * rng.uniform(0.92, 1.05), h * rng.uniform(0.9, 1.04)
        parts.append(
            f'<ellipse cx="{x + dx:.1f}" cy="{y + dy:.1f}" rx="{rw / 2:.1f}" ry="{rh / 2:.1f}" '
            f'fill="{color}" opacity="{op(opacity * rng.uniform(0.7, 1.0)):.2f}"/>'
        )
    return parts


def prop_root(rng, x, y, length, lean):
    """Akar tunjang mangrove: garis lengkung tipis ke bawah lalu ke tanah."""
    ex = x + lean * length
    ey = y + length
    c1x, c1y = x + lean * length * 0.2, y + length * 0.45
    path = (
        f'M {x:.1f} {y:.1f} C {c1x:.1f} {c1y:.1f} {c1x + lean * 6:.1f} {y + length * 0.8:.1f} '
        f'{ex:.1f} {ey:.1f}'
    )
    return (f'<path d="{path}" fill="none" stroke="{INK}" stroke-width="{rng.uniform(0.9, 1.5):.2f}" '
            f'stroke-linecap="round" opacity="{op(rng.uniform(0.55, 0.85)):.2f}"/>')


def mangrove(rng, x, ground, scale, density=1.0):
    """Satu pohon mangrove: batang bercabang, akar tunjang menyirip, kanopi + wash sage."""
    out = []
    h = 70 * scale
    trunk_top = ground - h * 0.55
    base_y = ground - h * 0.28

    # akar tunjang menyirip: sudut teratur kiri-kanan, kaki jatuh di garis yang sama
    n_roots = 8
    for i in range(n_roots):
        frac = (i / (n_roots - 1)) - 0.5          # -0.5 .. 0.5
        sx = x + frac * 12 * scale
        ex = x + frac * 46 * scale
        ey = ground
        sy = base_y + abs(frac) * 4 * scale
        out.append(
            f'<path d="M {sx:.1f} {sy:.1f} Q {(sx + ex) / 2:.1f} {sy + (ey - sy) * 0.55:.1f} '
            f'{ex:.1f} {ey:.1f}" fill="none" stroke="{INK}" '
            f'stroke-width="{rng.uniform(0.8, 1.3):.2f}" stroke-linecap="round" '
            f'opacity="{op(rng.uniform(0.55, 0.8)):.2f}"/>'
        )

    # batang + percabangan
    out.append(
        f'<path d="M {x:.1f} {base_y:.1f} C {x - 3 * scale:.1f} {ground - h * 0.42:.1f} '
        f'{x + 2 * scale:.1f} {trunk_top:.1f} {x:.1f} {trunk_top:.1f}" fill="none" '
        f'stroke="{INK}" stroke-width="{rng.uniform(1.4, 2.0):.2f}" stroke-linecap="round"/>'
    )
    tips = [(x, trunk_top)]
    for _ in range(4):
        ang = rng.uniform(-1.3, 1.3)
        ln = h * rng.uniform(0.18, 0.32)
        sx, sy = x + rng.uniform(-4, 4) * scale, trunk_top + rng.uniform(0, h * 0.15)
        ex, ey = sx + math.sin(ang) * ln, sy - math.cos(ang) * ln * 0.8
        out.append(
            f'<path d="M {sx:.1f} {sy:.1f} Q {(sx + ex) / 2 + rng.uniform(-4, 4):.1f} '
            f'{(sy + ey) / 2:.1f} {ex:.1f} {ey:.1f}" fill="none" stroke="{INK}" '
            f'stroke-width="{rng.uniform(1.0, 1.5):.2f}" stroke-linecap="round"/>'
        )
        tips.append((ex, ey))

    # kanopi + wash sage yang dikurung di dalam batas kanopi
    for tx, ty in tips:
        cx, cy = tx, ty - h * 0.12
        cw, ch = h * rng.uniform(0.30, 0.38), h * rng.uniform(0.22, 0.28)
        out += water_drop(rng, cx, cy, cw, ch, SAGE, 0.20 * density)
        for _ in range(int(4 * density)):
            ox = cx + rng.uniform(-cw * 0.22, cw * 0.22)
            oy = cy + rng.uniform(-ch * 0.22, ch * 0.22)
            rr = rng.uniform(5, 9) * scale
            pts = []
            k_n = rng.randint(6, 8)
            for k in range(k_n):
                a = 2 * math.pi * k / k_n + rng.uniform(-0.20, 0.20)
                rad = rr * rng.uniform(0.75, 1.1)
                pts.append(f"{ox + math.cos(a) * rad:.1f},{oy + math.sin(a) * rad * 0.8:.1f}")
            out.append(
                f'<polygon points="{" ".join(pts)}" fill="none" stroke="{INK}" '
                f'stroke-width="{rng.uniform(0.6, 0.9):.2f}" opacity="{op(rng.uniform(0.45, 0.75)):.2f}"/>'
            )
    # daun lepas (sedikit, hanya dekat kanopi)
    for _ in range(int(5 * density)):
        lx = x + rng.uniform(-h * 0.25, h * 0.25)
        ly = trunk_top - rng.uniform(0, h * 0.35)
        w_, h_ = rng.uniform(1.5, 2.6) * scale, rng.uniform(0.7, 1.3) * scale
        rot = rng.uniform(0, 180)
        out.append(
            f'<ellipse cx="{lx:.1f}" cy="{ly:.1f}" rx="{w_:.1f}" ry="{h_:.1f}" fill="{INK}" '
            f'opacity="{op(rng.uniform(0.25, 0.5)):.2f}" transform="rotate({rot:.0f} {lx:.1f} {ly:.1f})"/>'
        )
    # garis tanah
    out.append(
        f'<path d="M {x - h * 0.42:.1f} {ground:.1f} Q {x:.1f} {ground - rng.uniform(1, 3):.1f} '
        f'{x + h * 0.42:.1f} {ground:.1f}" fill="none" stroke="{INK}" '
        f'stroke-width="0.8" opacity="{op(0.45):.2f}" stroke-linecap="round"/>'
    )
    return out


def birds(rng, x, y, scale):
    out = []
    for _ in range(rng.randint(2, 3)):
        bx, by = x + rng.uniform(-40, 40) * scale, y + rng.uniform(-20, 20) * scale
        s = rng.uniform(3, 5) * scale
        out.append(
            f'<path d="M {bx - s:.1f} {by:.1f} Q {bx - s / 2:.1f} {by - s * 0.6:.1f} {bx:.1f} {by:.1f} '
            f'Q {bx + s / 2:.1f} {by - s * 0.6:.1f} {bx + s:.1f} {by:.1f}" fill="none" '
            f'stroke="{INK}" stroke-width="0.9" opacity="{op(0.45):.2f}" stroke-linecap="round"/>'
        )
    return out


def build(mode):
    rng = random.Random(7 if mode == "corner" else 11)
    body = []
    if mode == "corner":
        W, H = 520, 300
        body += birds(rng, 300, 90, 1.2)
        for i, (x, s) in enumerate([(120, 0.85), (230, 1.15), (330, 0.7), (410, 0.45)]):
            body += mangrove(rng, x, 280 - abs(i - 1) * 10, s, density=0.9 if i > 1 else 1.1)
    elif mode == "header":
        # Band rendah tapi pohon jelas terbaca: lebih sedikit pohon, skala lebih besar.
        # Tanpa burung: di ukuran header kecil, garis burung terbaca sebagai artefak.
        W, H = 900, 260
        x = 30
        while x < W - 70:
            body += mangrove(rng, x, 250, rng.uniform(0.85, 1.25), density=0.9)
            x += rng.uniform(150, 210)
    elif mode == "fence":
        # Pager/kebun mangrove: pohon rapat saling menempel, garis tanah menyambung.
        # Canvas lebar & pipih supaya bisa dipasang full-width tanpa menutupi teks.
        W, H = 1600, 150
        ground = 142
        # garis tanah menerus dulu, supaya pohon-pohon terlihat berdiri di satu bidang
        body.append(
            f'<path d="M 6 {ground} Q {W / 2:.0f} {ground - 3} {W - 6} {ground}" fill="none" '
            f'stroke="{INK}" stroke-width="0.9" opacity="{op(0.5):.2f}" stroke-linecap="round"/>'
        )
        x = 14
        while x < W - 14:
            # tinggi hampir seragam (pager), variasi kecil supaya tetap hidup
            s = 0.62 + rng.uniform(-0.07, 0.07)
            body += mangrove(rng, x, ground, s, density=0.6)
            x += rng.uniform(20, 27)
    else:
        W, H = 1400, 180
        body += birds(rng, 1050, 55, 1.0)
        x = 40
        while x < W - 60:
            body += mangrove(rng, x, 172, rng.uniform(0.28, 0.5), density=0.7)
            x += rng.uniform(110, 170)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
            f'viewBox="0 0 {W} {H}">\n' + "\n".join(body) + "\n</svg>\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--corner", action="store_true")
    ap.add_argument("--band", action="store_true")
    ap.add_argument("--header", action="store_true")
    ap.add_argument("--fence", action="store_true")
    ap.add_argument("--out", required=True)
    ap.add_argument("--strength", type=float, default=1.0,
                    help="Pengali opasitas tinta/wash; >1 lebih tegas, <1 lebih pudar")
    a = ap.parse_args()
    globals()["STRENGTH"] = a.strength
    mode = ("corner" if a.corner else "band" if a.band else
            "header" if a.header else "fence" if a.fence else "corner")
    open(a.out, "w").write(build(mode))
    print("wrote", a.out, mode, "strength", STRENGTH)
