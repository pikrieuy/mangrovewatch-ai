import base64
import json
import os
import pickle
import re
import altair as alt
import numpy as np
import pandas as pd
import pydeck as pdk
import streamlit as st
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory

st.set_page_config(
    page_title="MangroveWatch Indonesia — AI News Monitor",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed",
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "labeled_news.csv")
MODEL_PATH = os.path.join(BASE_DIR, "models", "mangrove_pipeline.pkl")
METRICS_PATH = os.path.join(BASE_DIR, "models", "metrics.json")
CM_PATH = os.path.join(BASE_DIR, "models", "confusion_matrix.png")


def _b64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")


MOTIF_BAND_B64 = _b64(os.path.join(BASE_DIR, "docs", "motif_fence.png"))

# Palette & styling. Netral hijau-slate, tanpa aksen warna pada kartu.
st.markdown(
    f"""
    <style>
    :root {{
        --ink: #0F172A;
        --body: #475569;
        --muted: #64748B;
        --line: #CBD5E1;
        --line-soft: #E2E8F0;
        --paper: #FFFFFF;
        --ground: #F1F5F9;
        --deep: #1B4332;
        --gold: #D4A017;
    }}
    .block-container {{ padding-top: 1.1rem; padding-bottom: 2.4rem; max-width: 1180px; }}

    /* ---------- top bar ---------- */
    .mw-topbar {{
        display: flex; align-items: center; justify-content: space-between;
        gap: 1rem; padding: 0.35rem 0.2rem 0.9rem 0.2rem;
        border-bottom: 1px solid var(--line-soft); margin-bottom: 1.4rem;
    }}
    .mw-brand {{ font-weight: 700; font-size: 1.02rem; color: var(--ink); letter-spacing: -0.01em; }}
    .mw-brand span.mw-mark {{ color: var(--deep); }}
    .mw-nav {{ display: flex; gap: 1.5rem; font-size: 0.86rem; color: var(--body); }}
    .mw-nav span {{ white-space: nowrap; }}
    .mw-pill {{
        background: var(--ink); color: #fff; border-radius: 999px;
        padding: 0.42rem 1rem; font-size: 0.8rem; font-weight: 600; white-space: nowrap;
    }}

    /* ---------- hero ---------- */
    .mw-hero {{ padding: 0.4rem 0 1.5rem 0; }}
    .mw-eyebrow {{
        font-size: 0.75rem; letter-spacing: 0.14em; text-transform: uppercase;
        color: var(--muted); font-weight: 600; margin-bottom: 0.7rem;
    }}
    .mw-h1 {{
        font-size: 2.6rem; line-height: 1.13; font-weight: 700; color: var(--ink);
        letter-spacing: -0.025em; margin: 0 0 1rem 0;
    }}
    .mw-h1 em {{ font-style: normal; color: var(--deep); }}
    .mw-lede {{ font-size: 1rem; line-height: 1.65; color: var(--body); margin: 0 0 1.1rem 0; }}
    .mw-chips {{ display: flex; flex-wrap: wrap; gap: 0.5rem; }}
    .mw-chip {{
        border: 1px solid var(--line); border-radius: 999px; padding: 0.3rem 0.8rem;
        font-size: 0.76rem; color: var(--body); background: var(--paper);
    }}
    .mw-chip-solid {{ background: var(--deep); border-color: var(--deep); color: #fff; }}

    /* hero figure: pita motif sebagai "foto" */
    .mw-figure {{
        border: 1px solid var(--line); border-radius: 18px; overflow: hidden;
        background: var(--paper) url("data:image/png;base64,{MOTIF_BAND_B64}") no-repeat center bottom;
        background-size: 118% auto; min-height: 268px; position: relative;
    }}
    .mw-figure::before {{
        content: "MangroveWatch · korpus berita mangrove Indonesia";
        position: absolute; top: 14px; left: 16px;
        font-size: 0.72rem; color: var(--muted); letter-spacing: 0.02em;
    }}
    .mw-figure::after {{
        content: "Antara News · Detik.com";
        position: absolute; top: 12px; right: 16px;
        font-size: 0.72rem; color: var(--body);
        background: rgba(255,255,255,0.9); border: 1px solid var(--line-soft);
        padding: 0.15rem 0.5rem; border-radius: 999px;
    }}

    /* ---------- section shell ---------- */
    .mw-section {{ padding: 1.5rem 0 0.4rem 0; }}
    .mw-sec-head {{
        display: flex; align-items: baseline; justify-content: space-between;
        gap: 1rem; margin-bottom: 0.9rem;
    }}
    .mw-sec-title {{ font-size: 1.32rem; font-weight: 700; color: var(--ink); letter-spacing: -0.015em; margin: 0; }}
    .mw-sec-note {{ font-size: 0.8rem; color: var(--muted); margin: 0; }}
    .mw-eyebrow-sm {{ font-size: 0.7rem; letter-spacing: 0.14em; text-transform: uppercase; color: var(--muted); font-weight: 600; }}

    /* ---------- feature strip ---------- */
    .mw-feature {{
        display: flex; gap: 0.7rem; align-items: flex-start;
        padding: 0.9rem 1rem; background: var(--paper);
        border: 1px solid var(--line-soft); border-radius: 12px; height: 100%;
    }}
    .mw-feature .dot {{
        width: 30px; height: 30px; border-radius: 50%; flex: 0 0 30px;
        border: 1px solid var(--line); display: flex; align-items: center; justify-content: center;
        font-size: 0.72rem; color: var(--deep); font-weight: 700;
    }}
    .mw-feature b {{ display: block; font-size: 0.86rem; color: var(--ink); }}
    .mw-feature small {{ font-size: 0.76rem; color: var(--muted); }}

    /* ---------- KPI cards ---------- */
    .kpi-card {{
        background: var(--paper); border: 1px solid var(--line-soft); border-radius: 12px;
        padding: 1rem 1.1rem; height: 100%;
    }}
    .kpi-label {{ font-size: 0.72rem; color: var(--muted); font-weight: 600; text-transform: uppercase; letter-spacing: 0.06em; }}
    .kpi-val {{ font-size: 1.95rem; font-weight: 700; color: var(--ink); margin: 0.22rem 0 0.1rem 0; line-height: 1.15; }}
    .kpi-sub {{ font-size: 0.78rem; color: var(--body); line-height: 1.45; }}

    /* ---------- steps ---------- */
    .mw-step {{ display: flex; gap: 0.85rem; padding: 0.8rem 0; border-top: 1px solid var(--line-soft); }}
    .mw-step:first-of-type {{ border-top: 0; }}
    .mw-step .num {{
        font-size: 0.72rem; font-weight: 700; color: var(--deep);
        border: 1px solid var(--line); border-radius: 999px;
        width: 26px; height: 26px; flex: 0 0 26px;
        display: flex; align-items: center; justify-content: center;
    }}
    .mw-step b {{ font-size: 0.88rem; color: var(--ink); display: block; margin-bottom: 0.1rem; }}
    .mw-step p {{ font-size: 0.79rem; color: var(--muted); margin: 0; line-height: 1.55; }}

    /* ---------- testimonial-like quote ---------- */
    .mw-quote {{
        background: var(--paper); border: 1px solid var(--line-soft); border-radius: 16px;
        padding: 1.3rem 1.4rem; height: 100%;
    }}
    .mw-quote .stars {{ color: var(--gold); font-size: 0.85rem; letter-spacing: 0.12em; }}
    .mw-quote p {{ font-size: 0.92rem; color: var(--ink); line-height: 1.6; margin: 0.6rem 0 0.8rem 0; }}
    .mw-quote small {{ font-size: 0.76rem; color: var(--muted); }}

    /* ---------- stats band ---------- */
    .mw-stat {{ border-top: 1px solid var(--line-soft); padding-top: 0.7rem; margin-bottom: 1rem; }}
    .mw-stat b {{ display: block; font-size: 1.55rem; color: var(--ink); letter-spacing: -0.02em; line-height: 1.2; }}
    .mw-stat small {{ font-size: 0.76rem; color: var(--muted); }}

    /* ---------- service-like dark card ---------- */
    .mw-svc-dark {{
        background: var(--ink); color: #fff; border-radius: 16px; padding: 1.2rem 1.3rem; height: 100%;
    }}
    .mw-svc-dark .n {{ font-size: 0.72rem; color: #94A3B8; letter-spacing: 0.1em; }}
    .mw-svc-dark b {{ display: block; font-size: 1.02rem; margin: 0.3rem 0 0.5rem 0; }}
    .mw-svc-dark p {{ font-size: 0.8rem; color: #CBD5E1; line-height: 1.6; margin: 0; }}
    .mw-svc {{
        background: var(--paper); border: 1px solid var(--line-soft);
        border-radius: 16px; padding: 1.2rem 1.3rem; height: 100%;
    }}
    .mw-svc .n {{ font-size: 0.72rem; color: var(--muted); letter-spacing: 0.1em; }}
    .mw-svc b {{ display: block; font-size: 1.02rem; margin: 0.3rem 0 0.5rem 0; color: var(--ink); }}
    .mw-svc p {{ font-size: 0.8rem; color: var(--muted); line-height: 1.6; margin: 0; }}

    /* ---------- footer ---------- */
    .mw-footer {{
        margin-top: 2.2rem; padding-top: 0.8rem; border-top: 1px solid var(--line-soft);
        font-size: 0.78rem; color: var(--muted);
        display: flex; justify-content: space-between; gap: 1rem; flex-wrap: wrap;
    }}
    .mw-footer span.mw-leaf {{ color: var(--deep); }}

    /* Streamlit widget polish */
    div[data-testid="stTabs"] button[role="tab"] {{ font-size: 0.86rem; }}
    div[data-testid="stDataFrame"] {{ border: 1px solid var(--line-soft); border-radius: 10px; }}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def load_assets():
    with open(MODEL_PATH, "rb") as f:
        model = pickle.load(f)
    with open(METRICS_PATH, "r", encoding="utf-8") as f:
        metrics = json.load(f)
    stemmer = StemmerFactory().create_stemmer()
    stopwords = set(StopWordRemoverFactory().get_stop_words())
    stopwords.update({"antara", "detik", "detikcom", "cnn", "indonesia", "jakarta", "com", "baca", "juga"})
    return model, metrics, stemmer, stopwords


@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH)


def pct(x, digits=1):
    """Format angka desimal dengan koma, sesuai konvensi Indonesia."""
    return f"{x:.{digits}f}".replace(".", ",")


def preprocess(text, stemmer, stopwords):
    text = str(text).lower()
    text = re.sub(r"http\S+|www\S+", " ", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    tokens = [t for t in text.split() if len(t) > 2 and t not in stopwords]
    return " ".join(stemmer.stem(t) for t in tokens)


model, metrics, stemmer, stopwords = load_assets()
df = load_data()

total_cur = metrics["total_curated"]
n_threat = metrics["class_distribution"]["Ancaman (1)"]
n_restor = metrics["class_distribution"]["Restorasi (0)"]
pct_threat = (n_threat / total_cur) * 100
pct_restor = (n_restor / total_cur) * 100

# ============================================================
# TOP BAR
# ============================================================
st.markdown(
    """
    <div class="mw-topbar">
        <div class="mw-brand">Mangrove<span class="mw-mark">Watch</span></div>
        <div class="mw-nav">
            <span>Ringkasan</span><span>Model AI</span><span>Feed Berita</span><span>Uji Prediksi</span>
        </div>
        <div class="mw-pill">Dashboard Live</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# HERO (split: teks kiri, figur kanan)
# ============================================================
hero_l, hero_r = st.columns([1.05, 1], gap="large")
with hero_l:
    st.markdown(
        f"""
        <div class="mw-hero">
            <div class="mw-eyebrow">COMP6468031 · Artificial Intelligence · AoL</div>
            <div class="mw-h1">Pantau berita mangrove Indonesia, <em>klasifikasikan</em> dengan mudah.</div>
            <p class="mw-lede">MangroveWatch mengumpulkan berita ekosistem mangrove dari Antara News dan
            Detik.com, lalu mengklasifikasikannya menjadi isu ancaman atau restorasi memakai
            TF-IDF dan Linear SVM.</p>
            <div class="mw-chips">
                <span class="mw-chip mw-chip-solid">{total_cur} artikel terkurasi</span>
                <span class="mw-chip">TF-IDF unigram + bigram</span>
                <span class="mw-chip">Linear SVM</span>
                <span class="mw-chip">Streamlit</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with hero_r:
    st.markdown('<div class="mw-figure"></div>', unsafe_allow_html=True)

# ============================================================
# FEATURE STRIP (3 item)
# ============================================================
f_l, f_m, f_r = st.columns(3, gap="small")
with f_l:
    st.markdown(
        '<div class="mw-feature"><div class="dot">01</div><div><b>Data otomatis</b>'
        "<small>Scraper dua portal berita</small></div></div>",
        unsafe_allow_html=True,
    )
with f_m:
    st.markdown(
        '<div class="mw-feature"><div class="dot">02</div><div><b>NLP Bahasa Indonesia</b>'
        "<small>PySastrawi + TF-IDF</small></div></div>",
        unsafe_allow_html=True,
    )
with f_r:
    st.markdown(
        '<div class="mw-feature"><div class="dot">03</div><div><b>Dashboard interaktif</b>'
        "<small>Peta, evaluasi, uji prediksi</small></div></div>",
        unsafe_allow_html=True,
    )

# ============================================================
# KPI ROW
# ============================================================
st.markdown('<div class="mw-section"></div>', unsafe_allow_html=True)
c1, c2, c3, c4 = st.columns(4, gap="small")
with c1:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">Korpus terkurasi</div>'
        f'<div class="kpi-val">{total_cur}</div>'
        f'<div class="kpi-sub">Dari {metrics["total_raw_scraped"]} artikel yang dirayapi</div></div>',
        unsafe_allow_html=True,
    )
with c2:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">Ancaman / degradasi</div>'
        f'<div class="kpi-val">{n_threat}</div>'
        f'<div class="kpi-sub">{pct(pct_threat)}% dari total korpus</div></div>',
        unsafe_allow_html=True,
    )
with c3:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">Restorasi / pemulihan</div>'
        f'<div class="kpi-val">{n_restor}</div>'
        f'<div class="kpi-sub">{pct(pct_restor)}% dari total korpus</div></div>',
        unsafe_allow_html=True,
    )
with c4:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">Akurasi uji (Linear SVM)</div>'
        f'<div class="kpi-val">{pct(metrics["svm"]["accuracy"], 2)}%</div>'
        f'<div class="kpi-sub">5-Fold CV {pct(metrics["cv_5fold_accuracy"], 2)}%</div></div>',
        unsafe_allow_html=True,
    )

st.write("")

# ============================================================
# MAIN PANEL: tabs
# ============================================================
tab1, tab2, tab3, tab4 = st.tabs([
    "Ringkasan & Sebaran Wilayah",
    "Evaluasi & Metrik Model AI",
    "Feed Berita Terklasifikasi",
    "Uji Prediksi AI Langsung",
])

with tab1:
    col_l, col_r = st.columns([1.35, 1], gap="large")
    with col_l:
        st.subheader("Sebaran Wilayah yang Disebut dalam Berita")
        st.caption("Pin menunjukkan perkiraan pusat wilayah yang disebut di berita, bukan koordinat hutan mangrove yang terverifikasi. Kepulauan Seribu dipisah dari Jakarta karena berada di lepas pantai. Pilih pin untuk melihat berita terkait.")
        region_coords = {
            "Aceh": (4.6951, 96.7494), "Sumatera Utara": (2.1154, 99.5451),
            "Sumatera Barat": (-0.7399, 100.8000), "Riau": (0.2933, 101.7068),
            "Kepulauan Riau": (3.9457, 108.1429), "Jambi": (-1.6101, 103.6131),
            "Sumatera Selatan": (-3.3194, 104.9147), "Bangka Belitung": (-2.7411, 106.4406),
            "Bengkulu": (-3.5778, 102.3464), "Lampung": (-4.5586, 105.4068),
            "Banten": (-6.4058, 106.0640), "Jakarta": (-6.2088, 106.8456),
            "Jawa Barat": (-6.9039, 107.6186), "Jawa Tengah": (-7.1500, 110.1403),
            "Yogyakarta": (-7.7956, 110.3695), "Jawa Timur": (-7.5361, 112.2384),
            "Bali": (-8.4095, 115.1889), "Nusa Tenggara Barat": (-8.6529, 117.3616),
            "NTB": (-8.6529, 117.3616), "Nusa Tenggara Timur": (-8.6574, 121.0794),
            "NTT": (-8.6574, 121.0794), "Kalimantan Barat": (-0.2788, 111.4753),
            "Kalimantan Tengah": (-1.6815, 113.3824), "Kalimantan Selatan": (-3.0926, 115.2838),
            "Kalimantan Timur": (0.5387, 116.4194), "Kalimantan Utara": (3.0731, 116.0414),
            "Sulawesi Utara": (0.6247, 123.9750), "Sulawesi Tengah": (-1.4300, 121.4456),
            "Sulawesi Selatan": (-3.6688, 119.9741), "Sulawesi Tenggara": (-4.1449, 122.1746),
            "Gorontalo": (0.6999, 122.4467), "Sulawesi Barat": (-2.8441, 119.2321),
            "Maluku": (-3.2385, 130.1453), "Maluku Utara": (1.5709, 127.8088),
            "Papua": (-4.2699, 138.0804), "Papua Barat": (-1.3361, 133.1747),
            "Papua Barat Daya": (-1.1127, 132.2484), "Papua Tengah": (-3.1456, 136.0311),
            "Papua Pegunungan": (-4.0000, 139.5000), "Papua Selatan": (-7.5000, 139.5000),
            "Surabaya": (-7.2575, 112.7521), "Semarang": (-6.9667, 110.4167),
            "Denpasar": (-8.6705, 115.2126), "Makassar": (-5.1477, 119.4327),
            "Pekanbaru": (0.5071, 101.4478), "Bandung": (-6.9175, 107.6191),
            "Kepulauan Seribu": (-5.6124, 106.5735), "Demak": (-6.8915, 110.6383),
            "Indramayu": (-6.3373, 108.3243), "Karawang": (-6.3017, 107.3057),
        }
        map_data = df[df["region"].isin(region_coords)].groupby("region").size().reset_index(name="artikel")
        map_data["lat"] = map_data["region"].map(lambda x: region_coords[x][0])
        map_data["lon"] = map_data["region"].map(lambda x: region_coords[x][1])
        active_region = None
        if not map_data.empty:
            region_options = ["Pilih wilayah…"] + sorted(map_data["region"].tolist())
            current_choice = st.session_state.get("map_region", "Pilih wilayah…")
            if current_choice not in region_options:
                current_choice = "Pilih wilayah…"
            active_region = None if current_choice == "Pilih wilayah…" else current_choice
            selected_rows = map_data[map_data["region"] == active_region]
            base_layer = pdk.Layer(
                "ScatterplotLayer", id="regional-markers", data=map_data,
                get_position="[lon, lat]", get_radius="artikel * 1800 + 18000",
                radius_min_pixels=6, radius_max_pixels=30,
                get_fill_color=[27, 67, 50, 175], get_line_color=[255, 255, 255, 230],
                line_width_min_pixels=1, stroked=True, pickable=True, auto_highlight=True,
            )
            layers = [base_layer]
            if not selected_rows.empty:
                halo = pdk.Layer(
                    "ScatterplotLayer", id="selected-region-ring", data=selected_rows,
                    get_position="[lon, lat]", get_radius="artikel * 1800 + 39000",
                    radius_min_pixels=13, radius_max_pixels=38,
                    get_fill_color=[255, 255, 255, 0], get_line_color=[212, 160, 23, 255],
                    line_width_min_pixels=4, stroked=True, pickable=False,
                )
                layers.insert(0, halo)
            view = pdk.ViewState(latitude=-2.4, longitude=117.5, zoom=3.2, min_zoom=2, max_zoom=9)
            deck = pdk.Deck(layers=layers, initial_view_state=view, tooltip={"text": "{region}\n{artikel} artikel\nKlik untuk melihat daftar berita"}, map_style="light")
            selected = st.pydeck_chart(deck, use_container_width=True, on_select="rerun", selection_mode="single-object")
            try:
                objs = selected.selection.objects.get("regional-markers", [])
                if objs:
                    clicked = objs[0].get("region")
                    if clicked in region_options and clicked != st.session_state.get("map_region"):
                        st.session_state["map_region"] = clicked
                        st.rerun()
            except (AttributeError, TypeError):
                pass
            st.selectbox("Atau pilih wilayah", region_options, key="map_region")
            active_region = st.session_state["map_region"]
            if active_region == "Pilih wilayah…":
                active_region = None
        else:
            st.info("Belum ada berita dengan wilayah yang dikenali.")

        reg_df = df[df["region"] != "Nasional / Lainnya"]
        reg_grouped = reg_df.groupby(["region", "label_name"]).size().reset_index(name="jumlah")
        chart_data = reg_grouped.copy()
        if active_region:
            top_region_names = reg_df["region"].value_counts().head(7).index.tolist()
            visible_regions = list(dict.fromkeys([active_region] + top_region_names))
            chart_data = chart_data[chart_data["region"].isin(visible_regions)].copy()
            chart_data["selected_order"] = (chart_data["region"] != active_region).astype(int)
            chart_data = chart_data.sort_values(["selected_order", "jumlah"], ascending=[True, False])
            chart_data["region_display"] = chart_data["region"].replace({"Nasional / Lainnya": "Nasional"})
        else:
            chart_data["region_display"] = chart_data["region"].replace({"Nasional / Lainnya": "Nasional"})
        if not active_region:
            top_regs = reg_df["region"].value_counts().head(10).index.tolist()
            chart_data = chart_data[chart_data["region"].isin(top_regs)].copy()
            chart_data["selected_order"] = 0
            chart_data["region_display"] = chart_data["region"]
            chart_data = chart_data.sort_values("jumlah", ascending=False)
        chart_reg = (
            alt.Chart(chart_data)
            .mark_bar(cornerRadiusEnd=3)
            .encode(
                y=alt.Y("region_display:N", sort=alt.SortField(field="selected_order", order="ascending"), title=None, axis=alt.Axis(labelLimit=105, labelFontSize=11)),
                x=alt.X("jumlah:Q", title="Artikel", axis=alt.Axis(labelFontSize=10, tickCount=4)),
                color=alt.Color("label_name:N", title="Kategori", scale=alt.Scale(domain=["Ancaman / Degradasi", "Restorasi / Pemulihan"], range=["#DC2626", "#15803D"]), legend=alt.Legend(orient="bottom", direction="horizontal", columns=1, labelLimit=130, title=None, labelFontSize=10, offset=2, padding=0)),
                opacity=alt.condition(alt.datum.region == active_region, alt.value(1), alt.value(0.35)) if active_region else alt.value(1),
                tooltip=["region", "label_name", "jumlah"],
            ).properties(width="container", height=max(230, min(390, 30 * chart_data["region"].nunique())), padding={"left": 0, "right": 4, "top": 4, "bottom": 8})
        )

        if active_region:
            related = df[df["region"] == active_region]
            article_col, chart_col = st.columns([1.2, 1])
            with article_col:
                st.markdown(f"**{active_region} — {len(related)} artikel terkait**")
                for _, article in related.head(12).iterrows():
                    st.markdown(f"- [{article['title']}]({article['url']}) · {article['label_name']} · {article['portal']}")
                if len(related) > 12:
                    st.caption("Menampilkan 12 artikel pertama; tab Feed Berita memuat pencarian seluruh artikel.")
            with chart_col:
                st.markdown("**Jumlah artikel per wilayah**")
                st.altair_chart(chart_reg, use_container_width=True)
        else:
            st.markdown("**Jumlah artikel per wilayah**")
            st.altair_chart(chart_reg, use_container_width=True)
    with col_r:
        st.subheader("Distribusi Portal Sumber")
        portal_df = df.groupby(["portal", "label_name"]).size().reset_index(name="jumlah")
        chart_portal = (
            alt.Chart(portal_df)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, size=56)
            .encode(
                x=alt.X("portal:N", title="Portal Berita", axis=alt.Axis(labelAngle=0)),
                y=alt.Y("jumlah:Q", title="Jumlah Artikel"),
                color=alt.Color(
                    "label_name:N",
                    legend=None,
                    scale=alt.Scale(
                        domain=["Ancaman / Degradasi", "Restorasi / Pemulihan"],
                        range=["#DC2626", "#15803D"],
                    ),
                ),
                tooltip=["portal", "label_name", "jumlah"],
            )
            .properties(height=220)
        )
        st.altair_chart(chart_portal, use_container_width=True)

        st.subheader("Sorotan Berita Ancaman Terbaru")
        threat_top = df[df["label"] == 1][["title", "portal", "url"]].head(5)
        for _, r in threat_top.iterrows():
            st.markdown(f"- [{r['title']}]({r['url']}) *({r['portal']})*")

with tab2:
    st.subheader("Perbandingan Performa: Linear SVM vs Multinomial Naive Bayes")
    c_m1, c_m2 = st.columns([1.2, 1], gap="large")
    with c_m1:
        eval_df = pd.DataFrame([
            {
                "Model": "Multinomial Naive Bayes (Baseline)",
                "Accuracy (%)": metrics["mnb"]["accuracy"],
                "Precision (%)": metrics["mnb"]["precision_threat"],
                "Recall (%)": metrics["mnb"]["recall_threat"],
                "F1-Score (%)": metrics["mnb"]["f1_threat"],
            },
            {
                "Model": "Linear SVM (C=0.5, Terpilih)",
                "Accuracy (%)": metrics["svm"]["accuracy"],
                "Precision (%)": metrics["svm"]["precision_threat"],
                "Recall (%)": metrics["svm"]["recall_threat"],
                "F1-Score (%)": metrics["svm"]["f1_threat"],
            },
        ])
        st.dataframe(eval_df, use_container_width=True, hide_index=True)

        melted = eval_df.melt(id_vars="Model", var_name="Metrik", value_name="Skor")
        chart_eval = (
            alt.Chart(melted)
            .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
            .encode(
                x=alt.X("Metrik:N", title=None),
                y=alt.Y("Skor:Q", scale=alt.Scale(domain=[0, 105]), title="Skor (%)"),
                xOffset="Model:N",
                color=alt.Color(
                    "Model:N",
                    scale=alt.Scale(range=["#94A3B8", "#1B4332"]),
                    legend=alt.Legend(orient="bottom"),
                ),
                tooltip=["Model", "Metrik", "Skor"],
            )
            .properties(height=250)
        )
        st.altair_chart(chart_eval, use_container_width=True)

    with c_m2:
        st.markdown("**Confusion Matrix (20% Data Uji = 62 Artikel)**")
        if os.path.exists(CM_PATH):
            st.image(CM_PATH, width=360)
        st.info(
            f"Linear SVM dipilih sebagai model produksi karena mencapai **Accuracy {metrics['svm']['accuracy']}%** "
            f"(5-Fold CV **{metrics['cv_5fold_accuracy']}%**) dan **Recall {metrics['svm']['recall_threat']}%** pada kelas Ancaman, "
            "sehingga tidak ada berita kerusakan pesisir yang terlewat pada data uji.\n\n"
            "**Catatan metodologis:** label dataset dibuat otomatis dari aturan kata kunci, bukan anotasi "
            "manusia. Angka ini mengukur kesesuaian model dengan aturan tersebut. Pada 10 pembagian data "
            "acak, akurasi berkisar 87,1%–98,4% (rata-rata 92,9%), dan validasi berkelompok 91,9%."
        )

with tab3:
    st.subheader("Daftar Artikel Berita Terklasifikasi")
    f1, f2, f3 = st.columns(3, gap="small")
    with f1:
        kat = st.selectbox("Filter Kategori", ["Semua", "Ancaman / Degradasi", "Restorasi / Pemulihan"])
    with f2:
        portal = st.selectbox("Filter Portal", ["Semua"] + sorted(df["portal"].unique().tolist()))
    with f3:
        search_q = st.text_input("Cari Kata Kunci Judul / Wilayah", "")

    filtered = df.copy()
    if kat != "Semua":
        filtered = filtered[filtered["label_name"] == kat]
    if portal != "Semua":
        filtered = filtered[filtered["portal"] == portal]
    if search_q.strip():
        q = search_q.strip().lower()
        filtered = filtered[
            filtered["title"].str.lower().str.contains(q, na=False)
            | filtered["region"].str.lower().str.contains(q, na=False)
        ]

    if "date_status" in filtered.columns:
        filtered = filtered.assign(date=filtered.apply(
            lambda r: "Tidak diketahui" if r["date_status"] == "tidak diketahui" else r["date"], axis=1
        ))
    st.caption(f"Menampilkan {len(filtered)} dari {len(df)} artikel terkurasi. Kategori berasal dari aturan kata kunci (bukan anotasi manusia); tanggal 'Tidak diketahui' berarti tidak ditemukan di halaman sumber.")
    view_df = filtered[["date", "portal", "region", "region_source", "label_name", "title", "url"]].copy()
    view_df["date"] = view_df["date"].fillna("").astype(str).str.replace(r"^\s*$", "Tidak diketahui", regex=True)
    view_df = view_df.rename(
        columns={
            "date": "Tanggal",
            "portal": "Portal",
            "region": "Wilayah (perkiraan)",
            "region_source": "Sumber Wilayah",
            "label_name": "Kategori (aturan kata kunci)",
            "title": "Judul Berita",
            "url": "Tautan Sumber",
        }
    )
    st.dataframe(
        view_df,
        use_container_width=True,
        hide_index=True,
        height=420,
        column_config={"Tautan Sumber": st.column_config.LinkColumn("Tautan Sumber")},
    )

with tab4:
    st.subheader("Uji Klasifikasi Teks Berita Baru (Live Inference)")
    col_ex1, col_ex2, col_ex3 = st.columns(3, gap="small")
    sample_threat = (
        "Penebangan Liar dan Limbah Tambak Rusak Ratusan Hektare Hutan Mangrove Pesisir. "
        "Warga melaporkan aktivitas pembabatan bakau secara ilegal untuk pembukaan lahan tambak udang "
        "yang memicu abrasi parah di wilayah pesisir."
    )
    sample_restor = (
        "Pemprov dan Komunitas Pesisir Tanam 10.000 Bibit Mangrove untuk Rehabilitasi Pantai. "
        "Program pelestarian dan penghijauan ekosistem bakau ini melibatkan nelayan lokal guna mencegah "
        "abrasi dan menjaga habitat biota laut."
    )
    sample_mixed = (
        "Cegah Abrasi Makin Parah, Relawan Lakukan Penanaman Bibit Mangrove di Pesisir Utara. "
        "Kegiatan rehabilitasi ini menargetkan pemulihan kawasan yang sebelumnya terdampak pengikisan pantai."
    )
    if "demo_text" not in st.session_state:
        st.session_state.demo_text = sample_threat

    if col_ex1.button("Contoh 1: Berita Ancaman", use_container_width=True):
        st.session_state.demo_text = sample_threat
    if col_ex2.button("Contoh 2: Berita Restorasi", use_container_width=True):
        st.session_state.demo_text = sample_restor
    if col_ex3.button("Contoh 3: Kasus Campuran (Abrasi + Tanam)", use_container_width=True):
        st.session_state.demo_text = sample_mixed

    user_input = st.text_area("Masukkan Judul & Paragraf Berita Mangrove:", key="demo_text", height=130)
    if st.button("Klasifikasikan Berita", type="primary"):
        if not user_input.strip():
            st.warning("Teks berita tidak boleh kosong.")
        else:
            cleaned = preprocess(user_input, stemmer, stopwords)
            pred = int(model.predict([cleaned])[0])
            probs = model.predict_proba([cleaned])[0]
            p_restor, p_threat = float(probs[0]) * 100, float(probs[1]) * 100
            conf = max(p_restor, p_threat)

            if pred == 1:
                st.error(f"Hasil Prediksi: **Ancaman / Degradasi** (Keyakinan: **{conf:.1f}%**)")
            else:
                st.success(f"Hasil Prediksi: **Restorasi / Pemulihan** (Keyakinan: **{conf:.1f}%**)")

            b1, b2 = st.columns(2)
            b1.progress(int(round(p_threat)), text=f"Probabilitas Ancaman: {p_threat:.1f}%")
            b2.progress(int(round(p_restor)), text=f"Probabilitas Restorasi: {p_restor:.1f}%")

            vec = model.named_steps["tfidf"]
            X_vec = vec.transform([cleaned])
            feat_names = np.array(vec.get_feature_names_out())
            nz_idx = X_vec.nonzero()[1]
            top_terms = sorted(
                [(feat_names[i], float(X_vec[0, i])) for i in nz_idx],
                key=lambda x: x[1],
                reverse=True,
            )[:8]
            if top_terms:
                st.markdown("**Fitur TF-IDF Dominan pada Teks:** " + ", ".join(f"`{t}` ({w:.2f})" for t, w in top_terms))

            with st.expander("Lihat Hasil Preprocessing & Stemming PySastrawi"):
                st.code(cleaned, language="text")

# ============================================================
# GUIDE SECTION (4 langkah)
# ============================================================
st.markdown('<div class="mw-section"></div>', unsafe_allow_html=True)
guide_l, guide_r = st.columns([1, 1.25], gap="large")
with guide_l:
    st.markdown(
        """
        <div style="padding-top:0.1rem;">
            <div class="mw-eyebrow-sm">Alur kerja</div>
            <div class="mw-h1" style="font-size:1.9rem;margin:0.45rem 0 0 0;">Panduan singkat<br>untuk pertama kali.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with guide_r:
    st.markdown(
        """
        <div class="mw-step"><div class="num">1</div><div><b>Kumpulkan berita</b>
        <p>Scraper mengambil judul, ringkasan, tanggal, dan tautan dari Antara News dan Detik.com, lalu menyaring duplikat dan artikel di luar topik mangrove.</p></div></div>
        <div class="mw-step"><div class="num">2</div><div><b>Bersihkan teks</b>
        <p>Huruf dikecilkan, angka dan tanda baca dibuang, stopword Bahasa Indonesia dihapus, lalu tiap kata di-stem dengan PySastrawi.</p></div></div>
        <div class="mw-step"><div class="num">3</div><div><b>Latih model</b>
        <p>Teks diubah jadi vektor TF-IDF unigram dan bigram, lalu Linear SVM dilatih dengan pencarian hyperparameter dan validasi silang berlapis.</p></div></div>
        <div class="mw-step"><div class="num">4</div><div><b>Baca hasilnya</b>
        <p>Gunakan tab Evaluasi untuk melihat metrik, tab Feed untuk menelusuri artikel, dan tab Uji Prediksi untuk mencoba teks berita baru.</p></div></div>
        """,
        unsafe_allow_html=True,
    )

# ============================================================
# STATS + QUOTE (testimonial-like)
# ============================================================
st.markdown('<div class="mw-section"></div>', unsafe_allow_html=True)
st_l, st_m, st_r = st.columns([1, 0.9, 1.35], gap="large")
with st_l:
    st.markdown(
        f"""
        <div class="mw-stat"><b>{total_cur}</b><small>artikel terkurasi dari {metrics["total_raw_scraped"]} hasil scraping</small></div>
        <div class="mw-stat"><b>{metrics["svm"]["accuracy"]}%</b><small>akurasi uji Linear SVM pada 62 artikel</small></div>
        <div class="mw-stat"><b>{metrics["cv_5fold_accuracy"]}%</b><small>rata-rata 5-Fold Cross Validation</small></div>
        """,
        unsafe_allow_html=True,
    )
with st_m:
    st.markdown(
        """
        <div class="mw-quote">
            <div class="stars">★★★★★</div>
            <p>“Recall 100% pada kelas ancaman berarti tidak ada berita kerusakan pesisir yang terlewat pada data uji.”</p>
            <small>Catatan evaluasi · Linear SVM</small>
        </div>
        """,
        unsafe_allow_html=True,
    )
with st_r:
    st.markdown(
        """
        <div style="padding-top:0.2rem;">
            <div class="mw-sec-title" style="font-size:1.15rem;">Dari berita mentah menjadi sinyal yang bisa dibaca.</div>
            <p style="font-size:0.84rem;color:#64748B;line-height:1.65;margin-top:0.5rem;">
            Setiap artikel melewati satu pipeline yang sama: pengambilan, pembersihan,
            pelabelan otomatis, vektorisasi, dan klasifikasi. Karena itu angka di dashboard
            selalu bisa dilacak kembali ke teks aslinya lewat tautan sumber.
            </p>
            <p style="font-size:0.84rem;color:#64748B;line-height:1.65;">
            Dashboard ini dibuat untuk membaca pola: wilayah mana yang sering diberitakan,
            isu apa yang dominan, dan seberapa yakin model pada teks baru.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ============================================================
# SERVICES-LIKE BLOCK (3 kartu, satu gelap)
# ============================================================
st.markdown('<div class="mw-section"></div>', unsafe_allow_html=True)
st.markdown('<div class="mw-eyebrow-sm" style="margin-bottom:0.6rem;">Isi aplikasi</div>', unsafe_allow_html=True)
sv1, sv2, sv3 = st.columns(3, gap="small")
with sv1:
    st.markdown(
        '<div class="mw-svc-dark"><div class="n">01</div><b>Ringkasan & peta</b>'
        "<p>Sebaran wilayah yang disebut berita, distribusi portal sumber, dan sorotan isu ancaman terbaru.</p></div>",
        unsafe_allow_html=True,
    )
with sv2:
    st.markdown(
        '<div class="mw-svc"><div class="n">02</div><b>Evaluasi model</b>'
        "<p>Perbandingan SVM dengan baseline Naive Bayes, confusion matrix, dan catatan keterbatasan.</p></div>",
        unsafe_allow_html=True,
    )
with sv3:
    st.markdown(
        '<div class="mw-svc"><div class="n">03</div><b>Feed & uji prediksi</b>'
        "<p>Penelusuran seluruh artikel dengan filter, plus uji klasifikasi teks berita baru secara langsung.</p></div>",
        unsafe_allow_html=True,
    )

# ============================================================
# FOOTER
# ============================================================
st.markdown(
    """
    <div class="mw-footer">
        <span><span class="mw-leaf">MangroveWatch Indonesia</span> · AoL Artificial Intelligence · BINUS University</span>
        <span>Sumber berita: Antara News &amp; Detik.com · Label otomatis berbasis aturan kata kunci</span>
        <span>Alexandra Anindita Purnadi · Muhamad Khanza Agaswidad · Keisha Calluella Wahyudi</span>
    </div>
    """,
    unsafe_allow_html=True,
)
