"""Bangun PPT MangroveWatch (Methods - Results - Discussion - Conclusion).

Desain: putih netral, Times New Roman, tanpa aksen warna. Semua angka diambil dari
models/metrics.json dan models/sensitivity.json agar konsisten dengan laporan.
"""
import json
import os

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METRICS = json.load(open(os.path.join(BASE, "models", "metrics.json")))
SENS = json.load(open(os.path.join(BASE, "models", "sensitivity.json")))

INK = RGBColor(0x0F, 0x17, 0x2A)
BODY = RGBColor(0x33, 0x41, 0x55)
MUTED = RGBColor(0x64, 0x74, 0x8B)
RULE = RGBColor(0xCB, 0xD5, 0xE1)
HEAD = RGBColor(0x1B, 0x2A, 0x3A)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Times New Roman"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW = prs.slide_width


def txbox(slide, l, t, w, h, text="", size=16, bold=False, color=BODY, align=PP_ALIGN.LEFT,
          italic=False, spacing=1.0, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    for i, chunk in enumerate(str(text).split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        r = p.add_run()
        r.text = chunk
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return box


def bullets(slide, l, t, w, h, items, size=16, color=BODY, gap=8, bullet="•"):
    box = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    first = True
    for it in items:
        bold_part, rest = (it if isinstance(it, tuple) else (None, it))
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(gap)
        p.line_spacing = 1.08
        if bullet:
            rb = p.add_run()
            rb.text = f"{bullet}  "
            rb.font.name = FONT
            rb.font.size = Pt(size)
            rb.font.color.rgb = MUTED
        if bold_part:
            r1 = p.add_run()
            r1.text = bold_part
            r1.font.name = FONT
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = INK
        r2 = p.add_run()
        r2.text = rest
        r2.font.name = FONT
        r2.font.size = Pt(size)
        r2.font.color.rgb = color
    return box


def header(slide, eyebrow, title, n):
    txbox(slide, 0.75, 0.45, 9, 0.3, eyebrow.upper(), size=11, color=MUTED)
    txbox(slide, 0.75, 0.75, 11.6, 0.8, title, size=30, bold=True, color=HEAD)
    line = slide.shapes.add_connector(1, Inches(0.75), Inches(1.62), Inches(12.58), Inches(1.62))
    line.line.color.rgb = RULE
    line.line.width = Pt(1)
    txbox(slide, 12.0, 0.42, 0.6, 0.3, f"{n + 1:02d}", size=11, color=MUTED, align=PP_ALIGN.RIGHT)


def footer(slide, text="MangroveWatch Indonesia · AoL Artificial Intelligence · BINUS University"):
    txbox(slide, 0.75, 6.95, 10.5, 0.3, text, size=10, color=MUTED)
    txbox(slide, 6.5, 6.95, 6.08, 0.3, "Sumber: Antara News, Detik.com", size=10, color=MUTED,
          align=PP_ALIGN.RIGHT)


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def table(slide, l, t, w, rows, col_widths, header_row=True, size=13, row_h=0.42):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(l), Inches(t), Inches(w),
                                   Inches(row_h * len(rows)))
    tbl = shape.table
    for i, cw in enumerate(col_widths):
        tbl.columns[i].width = Emu(int(Inches(w) * cw))
    for r, row in enumerate(rows):
        tbl.rows[r].height = Inches(row_h)
        for c, val in enumerate(row):
            cell = tbl.cell(r, c)
            cell.margin_left = Inches(0.10)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            r_ = p.add_run()
            r_.text = str(val)
            r_.font.name = FONT
            r_.font.size = Pt(size)
            r_.font.color.rgb = INK if (header_row and r == 0) else BODY
            r_.font.bold = bool(header_row and r == 0)
    # garis tipis horizontal
    for r in range(len(rows) + 1):
        y = Inches(t) + Inches(row_h) * r
        ln = slide.shapes.add_connector(1, Inches(l), y, Inches(l + w), y)
        ln.line.color.rgb = RULE
        ln.line.width = Pt(1 if r in (0, len(rows)) else 0.5)
    return tbl


N = 0


def new_slide(eyebrow=None, title=None, motif=None):
    global N
    N += 1
    s = prs.slides.add_slide(BLANK)
    if title:
        header(s, eyebrow, title, N)
        footer(s)
    if motif:
        # Motif sudut: kecil, di kanan bawah, di atas footer.
        w = motif
        h = w * 300 / 520
        s.shapes.add_picture(os.path.join(BASE, "docs", "motif_corner.png"),
                             Inches(12.58 - w), Inches(6.80 - h), width=Inches(w))
    return s


def motif_band(slide, w=8.0, right=0.75, bottom=0.15):
    """Deretan mangrove rendah di tepi bawah slide (proporsi asli 1400x180)."""
    h = w * 180 / 1400
    slide.shapes.add_picture(os.path.join(BASE, "docs", "motif_band.png"),
                             Inches(13.333 - right - w), Inches(7.5 - bottom - h),
                             width=Inches(w))


svm, mnb, cm = METRICS["svm"], METRICS["mnb"], METRICS["confusion_matrix"]

# 1 ------------------------------------------------------------------ Judul
s = prs.slides.add_slide(BLANK)
txbox(s, 0.9, 1.5, 11.5, 0.4, "AoL PROYEK AKHIR · ARTIFICIAL INTELLIGENCE (COMP6468031)", size=12, color=MUTED)
txbox(s, 0.9, 2.0, 11.5, 1.6, "MangroveWatch Indonesia", size=50, bold=True, color=HEAD)
txbox(s, 0.9, 3.1, 10.8, 1.0,
      "Klasifikasi berita ekosistem mangrove berbahasa Indonesia dengan TF-IDF dan Linear SVM",
      size=20, color=BODY)
ln = s.shapes.add_connector(1, Inches(0.9), Inches(4.25), Inches(6.4), Inches(4.25))
ln.line.color.rgb = RULE
txbox(s, 0.9, 4.45, 7.5, 1.2,
      "Alexandra Anindita Purnadi (290232611) · Muhamad Khanza Agaswidad (2802484275)\n"
      "Keisha Calluella Wahyudi (2902624396)",
      size=13, color=BODY, spacing=1.3)
txbox(s, 0.9, 5.6, 7.5, 0.4, "Program Studi Computer Science · BINUS University · 2026", size=13, color=MUTED)
txbox(s, 7.6, 4.45, 4.9, 0.4, "Methods · Results · Discussion · Conclusion", size=12, color=MUTED,
      align=PP_ALIGN.RIGHT)
motif_band(s, w=8.2, bottom=0.12)
notes(s, "Perkenalkan tim dan satu kalimat inti: sistem memantau berita mangrove lalu mengklasifikasikannya.")

# 2 ------------------------------------------------------------------ Masalah
s = new_slide("Pendahuluan", "Masalah, Tujuan, dan Kontribusi")
bullets(s, 0.75, 1.95, 6.4, 4.4, [
    ("Fragmentasi informasi. ", "Berita kerusakan dan pemulihan mangrove tersebar di banyak portal daring tanpa pengelompokan."),
    ("Pemantauan manual lambat. ", "Membaca dan melabeli artikel satu per satu memakan waktu serta sulit diukur trennya."),
    ("Kebutuhan klasifikasi otomatis. ", "Model NLP bahasa Indonesia harus membedakan Ancaman/Degradasi dan Restorasi/Pemulihan secara transparan."),
], size=16, gap=12)
txbox(s, 7.6, 1.95, 5.0, 0.35, "TARGET SISTEM", size=11, color=MUTED)
table(s, 7.6, 2.35, 5.0, [
    ["Aspek", "Target"],
    ["Akuisisi data", "Scraper otomatis"],
    ["Kinerja model", "Accuracy ≥ 85%"],
    ["Keandalan", "Precision ≥ 85%"],
    ["Antarmuka", "Dashboard Streamlit"],
], col_widths=[0.42, 0.58], size=12, row_h=0.5)
notes(s, "Tekankan masalah nyata: informasi tersebar dan pemantauan manual tidak skalabel.")

# 3 ------------------------------------------------------------------ Methods 1
s = new_slide("Methods 01", "Ide, Pendekatan, dan Alat", motif=3.4)
bullets(s, 0.75, 1.95, 5.6, 4.4, [
    ("Ide. ", "Ubah berita pesisir yang berserakan menjadi sinyal pemantauan terstruktur per wilayah."),
    ("Pendekatan. ", "Supervised text classification: TF-IDF unigram-bigram, lalu Linear SVM; Multinomial Naive Bayes sebagai baseline."),
    ("Cara membuktikan. ", "Evaluasi terukur pada data uji terpisah, confusion matrix, validasi silang, dan uji ketahanan pembagian data."),
], size=15, gap=12)
txbox(s, 6.9, 1.95, 5.7, 0.35, "ALAT DAN BAHAN", size=11, color=MUTED)
table(s, 6.9, 2.35, 5.7, [
    ["Tahap", "Perangkat"],
    ["Akuisisi", "Python, Requests, BeautifulSoup"],
    ["Praproses", "Regex, stopword, PySastrawi"],
    ["Fitur", "TF-IDF (scikit-learn)"],
    ["Model", "LinearSVC + CalibratedClassifierCV, MNB"],
    ["Dashboard", "Streamlit, Altair, PyDeck"],
], col_widths=[0.3, 0.7], size=12, row_h=0.52)
notes(s, "Jelaskan pendekatan eksperimental, bukan simulasi: semua metrik berasal dari eksekusi nyata.")

# 4 ------------------------------------------------------------------ Methods 2
s = new_slide("Methods 02", "Sumber Data dan Korpus")
bullets(s, 0.75, 1.95, 6.3, 4.3, [
    ("Pengambilan. ", "Scraper kata kunci 'hutan mangrove', 'hutan bakau', 'restorasi mangrove', 'penebangan bakau', 'abrasi pantai mangrove'."),
    ("Hasil. ", f"{METRICS['total_raw_scraped']} artikel mentah → {METRICS['total_curated']} artikel terkurasi."),
    ("Pembagian. ", f"{METRICS['train_size']} data latih (80%) dan {METRICS['test_size']} data uji (20%), stratified."),
    ("Kelas. ", "218 Restorasi/Pemulihan (0) dan 91 Ancaman/Degradasi (1)."),
    ("Keterbatasan sumber. ", "Hanya dua portal; mayoritas berita 2026 dan 167 artikel tanpa tanggal terbaca."),
], size=15, gap=10)
txbox(s, 7.4, 1.95, 5.2, 0.35, "SEBARAN PORTAL", size=11, color=MUTED)
table(s, 7.4, 2.35, 5.2, [
    ["Portal", "Artikel"],
    ["Detik.com", str(METRICS["portals"]["Detik.com"])],
    ["Antara News", str(METRICS["portals"]["Antara News"])],
    ["Total", str(METRICS["total_curated"])],
], col_widths=[0.65, 0.35], size=13, row_h=0.5)
txbox(s, 7.4, 4.6, 5.2, 1.4,
      "Mongabay tidak menghasilkan artikel valid saat pengambilan, sehingga tidak masuk korpus. "
      "Bias sumber ini dicatat sebagai keterbatasan, bukan disembunyikan.",
      size=12, color=MUTED, spacing=1.25)
notes(s, "Jujur soal dua portal dan tanggal yang tidak terbaca.")

# 5 ------------------------------------------------------------------ Label
s = new_slide("Methods 02b", "Contoh Perhitungan Label Awal Berita")
s.shapes.add_picture(os.path.join(BASE, "docs", "label_example.png"), Inches(1.35), Inches(1.85),
                     height=Inches(4.55))
txbox(s, 1.35, 6.5, 10.6, 0.35,
      "Label bersifat otomatis (weak supervision), bukan anotasi manusia: skor tertinggi menang, dan skor < 2 atau seri dibuang.",
      size=11, color=MUTED)
notes(s, "Tekankan: ini aturan pelabelan awal, bukan prediksi SVM. Berita campuran bisa salah label.")

# 6 ------------------------------------------------------------------ Methods 3
s = new_slide("Methods 03", "Praproses dan Ekstraksi Fitur")
bullets(s, 0.75, 1.95, 5.5, 4.4, [
    ("Case folding & regex. ", "Huruf kecil, hapus tanda baca, angka, dan URL."),
    ("Tokenisasi & stopword. ", "Buang kata umum bahasa Indonesia."),
    ("Stemming PySastrawi. ", "'penebangan' → 'tebang', 'pelestarian' → 'lestari'."),
    ("TF-IDF. ", "ngram_range=(1,2), min_df=2, max_df=0.85, sublinear_tf=True."),
], size=15, gap=12)
txbox(s, 6.8, 1.95, 5.8, 0.35, "CONTOH BIGRAM YANG TERTANGKAP", size=11, color=MUTED)
table(s, 6.8, 2.35, 5.8, [
    ["Frasa", "Makna"],
    ["penebangan liar", "Ancaman"],
    ["alih fungsi", "Ancaman"],
    ["tanam bibit", "Restorasi"],
    ["rehabilitasi mangrove", "Restorasi"],
], col_widths=[0.55, 0.45], size=12, row_h=0.48)
notes(s, "Bigram penting agar frasa tidak kehilangan makna.")

# 7 ------------------------------------------------------------------ Methods 4
s = new_slide("Methods 04", "Model dan Rancangan Evaluasi")
bullets(s, 0.75, 1.95, 5.7, 4.4, [
    ("Model utama. ", f"Linear SVM, C = {METRICS['best_svm_C']} (hasil grid search), class_weight='balanced'."),
    ("Kalibrasi. ", "CalibratedClassifierCV untuk skor keyakinan di dashboard."),
    ("Baseline. ", "Multinomial Naive Bayes, alpha = 1.0."),
    ("Pemilihan C. ", "5-Fold Stratified CV pada data latih."),
], size=15, gap=12)
txbox(s, 6.9, 1.95, 5.7, 0.35, "PROTOKOL PENGUJIAN", size=11, color=MUTED)
table(s, 6.9, 2.35, 5.7, [
    ["Uji", "Artinya"],
    ["Data uji 62 artikel", "Evaluasi utama"],
    ["5-Fold CV", "Stabilitas, eksploratif"],
    ["10x split acak", "Rentang hasil"],
    ["GroupKFold judul", "Anti-kebocoran"],
], col_widths=[0.5, 0.5], size=12, row_h=0.52)
notes(s, "Buka kartu keterbatasan di sini: CV memakai seluruh data dengan C yang sudah dipilih.")

# 8 ------------------------------------------------------------------ Results 1
s = new_slide("Results 01", "Hasil Evaluasi Model")
table(s, 0.75, 1.9, 7.4, [
    ["Model", "Accuracy", "Precision", "Recall", "F1"],
    ["Multinomial NB", f"{mnb['accuracy']:.2f}%", f"{mnb['precision_threat']:.2f}%", f"{mnb['recall_threat']:.2f}%", f"{mnb['f1_threat']:.2f}%"],
    ["Linear SVM", f"{svm['accuracy']:.2f}%", f"{svm['precision_threat']:.2f}%", f"{svm['recall_threat']:.2f}%", f"{svm['f1_threat']:.2f}%"],
], col_widths=[0.3, 0.18, 0.18, 0.17, 0.17], size=13, row_h=0.5)
bullets(s, 0.75, 3.6, 7.4, 3.0, [
    ("Model terpilih: Linear SVM. ", "Recall 100% pada kelas Ancaman berarti tidak ada berita kerusakan yang terlewat di data uji."),
    ("Perbedaan jelas. ", "MNB hanya mendeteksi 61,11% berita ancaman, sehingga kurang layak untuk pemantauan."),
    ("Ukuran sampel kecil. ", "62 artikel uji dengan 18 ancaman: satu perubahan prediksi menggeser akurasi ~1,6 poin."),
], size=13, gap=8)
txbox(s, 8.6, 1.9, 4.0, 0.35, "CATATAN METODE", size=11, color=MUTED)
txbox(s, 8.6, 2.3, 4.0, 4.2,
      "Label dataset dibuat otomatis dari aturan kata kunci (weak supervision), bukan anotasi manusia. "
      "Karena itu 98,39% mengukur kesesuaian model dengan aturan pelabelan, bukan akurasi terhadap penilaian manusia.",
      size=13, color=BODY, spacing=1.25)
notes(s, "Angka 98,39% harus selalu diucapkan bersama catatan label otomatis.")

# 9 ------------------------------------------------------------------ Results 2
s = new_slide("Results 02", "Confusion Matrix dan Ketahanan Hasil")
table(s, 0.75, 1.95, 5.4, [
    ["", "Pred. Restorasi", "Pred. Ancaman"],
    ["Aktual Restorasi", f"TN = {cm['tn']}", f"FP = {cm['fp']}"],
    ["Aktual Ancaman", f"FN = {cm['fn']}", f"TP = {cm['tp']}"],
], col_widths=[0.38, 0.31, 0.31], size=12, row_h=0.5)
bullets(s, 0.75, 3.55, 5.4, 3.0, [
    ("1 False Positive. ", "Satu berita restorasi diprediksi ancaman."),
    ("0 False Negative. ", "Tidak ada berita ancaman yang lolos."),
], size=13, gap=8)
txbox(s, 6.7, 1.95, 5.9, 0.35, "UJI KETAHANAN PEMBAGIAN DATA", size=11, color=MUTED)
table(s, 6.7, 2.35, 5.9, [
    ["Pengujian", "Akurasi"],
    ["Satu split uji (62 artikel)", f"{svm['accuracy']:.2f}%"],
    ["5-Fold CV (seluruh data)", f"{METRICS['cv_5fold_accuracy']:.2f}%"],
    ["10x split acak (rata-rata)", f"{SENS['random_split_accuracy_mean']:.2f}% ± {SENS['random_split_accuracy_std']:.2f}"],
    ["Rentang split acak", f"{SENS['random_split_accuracy_min']:.2f}% – {SENS['random_split_accuracy_max']:.2f}%"],
    ["GroupKFold per judul", f"{SENS['group_kfold_accuracy']:.2f}%"],
], col_widths=[0.55, 0.45], size=12, row_h=0.52)
notes(s, "Tunjukkan bahwa 98,39% adalah batas atas optimistis; rata-rata realistis sekitar 93%.")

# 10 ----------------------------------------------------------------- Results 3
s = new_slide("Results 03", "Temuan pada Data dan Wilayah")
bullets(s, 0.75, 1.95, 5.8, 4.4, [
    ("28 dari 309 artikel campuran. ", "Memuat kata kunci ancaman sekaligus restorasi, namun hanya mendapat satu label."),
    ("167 artikel tanpa tanggal. ", "Tanggal publikasi tidak terbaca; kolom date_status menandainya."),
    ("247 artikel tahun 2026. ", "Snapshot singkat, bukan tren jangka panjang."),
    ("Kata kunci tumpang tindih. ", "'abrasi' (ancaman) vs 'konservasi' (restorasi); 'hijau' bisa cocok dengan 'penghijauan'."),
], size=14, gap=10)
txbox(s, 6.9, 1.95, 5.7, 0.35, "PERBAIKAN EKSTRAKSI WILAYAH", size=11, color=MUTED)
bullets(s, 6.9, 2.4, 5.7, 4.0, [
    ("Masalah lama. ", "'Bali' dicek lebih dulu sehingga 'Balikpapan' salah masuk Bali (4 artikel)."),
    ("Perbaikan. ", "Nama wilayah terpanjang diperiksa lebih dulu dan dicocokkan sebagai kata utuh."),
    ("Prioritas sumber. ", "Judul/ringkasan didahulukan; badan teks hanya cadangan karena sering memuat dateline."),
    ("Hasil. ", "Bali 29 artikel, Balikpapan 2, Jakarta 31, dan Kepulauan Seribu 11 (dipisah dari Jakarta karena berada di lepas pantai). Kolom region_source menandai bukti: 168 dari judul/ringkasan, 110 hanya badan teks."),
], size=13, gap=8)
notes(s, "Ini contoh perbaikan berbasis bukti, bukan klaim.")

# 11 ----------------------------------------------------------------- Discussion
s = new_slide("Discussion", "Kekurangan, Alasan, dan Solusi")
table(s, 0.75, 1.85, 11.85, [
    ["Kekurangan", "Alasan", "Solusi"],
    ["Label otomatis dari kata kunci", "Keterbatasan waktu dan tenaga anotasi", "Validasi manual sebagian data uji oleh penilai independen"],
    ["Potensi kebocoran aturan", "Teks model memuat judul/ringkasan yang menjadi dasar label", "Uji pada berita baru di luar aturan; latih ulang dengan label manusia"],
    ["CV bukan validasi independen", "C dipilih dari data latih lalu CV memakai seluruh data", "Nested CV atau holdout terpisah yang tidak dipakai saat tuning"],
    ["Data uji kecil (62 artikel)", "Korpus terbatas dua portal", "Tambah portal dan tahun; laporkan interval kepercayaan"],
    ["Wilayah = perkiraan pin", "Dataset tidak menyimpan koordinat lokasi kejadian", "Ekstraksi lokasi dari badan berita + verifikasi peta"],
], col_widths=[0.3, 0.33, 0.37], size=11, row_h=0.78)
notes(s, "Tabel ini menjawab langsung permintaan dosen: limitations, meaning, alternative explanation.")

# 12 ----------------------------------------------------------------- Conclusion
s = new_slide("Conclusion", "Kesimpulan dan Pengembangan Lanjutan", motif=3.6)
bullets(s, 0.75, 1.95, 6.2, 4.4, [
    ("Tujuan tercapai. ", "Pipeline otomatis: scraping → praproses → TF-IDF → Linear SVM → dashboard Streamlit."),
    ("Hasil terukur. ", f"Accuracy {svm['accuracy']:.2f}%, Precision {svm['precision_threat']:.2f}%, Recall {svm['recall_threat']:.2f}%, F1 {svm['f1_threat']:.2f}% pada data uji."),
    ("Kontribusi. ", "Sinyal awal yang transparan per wilayah dan kategori, dengan manusia sebagai pengambil keputusan akhir."),
], size=15, gap=12)
txbox(s, 7.2, 1.95, 5.4, 0.35, "PENGEMBANGAN LANJUTAN", size=11, color=MUTED)
bullets(s, 7.2, 2.4, 5.4, 4.0, [
    "Validasi label manual dan ukuran korpus yang lebih besar.",
    "Ekstraksi lokasi kejadian otomatis, bukan sekadar nama wilayah.",
    "Pemantauan berkala untuk mendeteksi data drift.",
    "Sumber lebih dari dua portal dengan pembobotan kredibilitas.",
], size=13, gap=8, bullet="–")
notes(s, "Tutup dengan batasan yang jujur: ini prototipe pemantauan awal.")

# 13 ----------------------------------------------------------------- Penutup
s = prs.slides.add_slide(BLANK)
txbox(s, 0.9, 1.9, 11.5, 1.0, "Terima kasih", size=44, bold=True, color=HEAD)
ln = s.shapes.add_connector(1, Inches(0.9), Inches(3.05), Inches(5.2), Inches(3.05))
ln.line.color.rgb = RULE
bullets(s, 0.9, 3.35, 11.0, 2.2, [
    ("Dashboard: ", "http://43.134.118.130/mangrovewatch/"),
    ("Source code: ", "github.com/pikrieuy/mangrovewatch-ai"),
    ("Dokumentasi: ", "Laporan proyek, Form of Contributorship, AI Use Declaration"),
], size=15, gap=12)
txbox(s, 0.9, 5.75, 11.0, 0.4, "Pertanyaan dan diskusi dipersilakan.", size=13, color=MUTED)
motif_band(s, w=8.2, bottom=0.12)

out = os.path.join(BASE, "docs", "MangroveWatch_Methods_Results_Discussion.pptx")
prs.save(out)
print("saved", out, len(prs.slides._sldIdLst), "slides")
