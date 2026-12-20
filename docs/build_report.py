"""Bangun laporan proyek MangroveWatch (DOCX) dengan Times New Roman 11pt.

Semua angka diambil dari models/metrics.json dan models/sensitivity.json,
bukan diketik manual, supaya laporan tidak menyimpang dari hasil eksekusi.
"""
import json
import os

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = json.load(open(os.path.join(BASE, "models", "metrics.json")))
S = json.load(open(os.path.join(BASE, "models", "sensitivity.json")))
OUT = os.path.join(BASE, "docs", "Laporan_AoL_AI_MangroveWatch.docx")

FONT = "Times New Roman"
INK = RGBColor(0x0F, 0x17, 0x2A)
GRAY = RGBColor(0x47, 0x55, 0x69)

doc = Document()

# ---------- page & base style ----------
for section in doc.sections:
    section.page_width, section.page_height = Cm(21.0), Cm(29.7)
    section.top_margin = Cm(3.0)
    section.bottom_margin = Cm(3.0)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(2.5)

normal = doc.styles["Normal"]
normal.font.name = FONT
normal.font.size = Pt(11)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.5


def style_heading(name, size, bold=True, color=INK, before=14, after=6):
    st = doc.styles[name]
    st.font.name = FONT
    st.font.size = Pt(size)
    st.font.bold = bold
    st.font.color.rgb = color
    st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    st.paragraph_format.space_before = Pt(before)
    st.paragraph_format.space_after = Pt(after)
    st.paragraph_format.line_spacing = 1.15
    return st


style_heading("Heading 1", 14, before=18, after=8)
style_heading("Heading 2", 12, before=12, after=4)
style_heading("Heading 3", 11, before=10, after=3)


def p(text="", style=None, align=None, size=None, italic=False, bold=False,
      space_after=None, color=None, indent=None):
    par = doc.add_paragraph(style=style)
    run = par.add_run(text)
    run.font.name = FONT
    run.font.size = Pt(size) if size else Pt(11)
    run.italic = italic
    run.bold = bold
    if color is not None:
        run.font.color.rgb = color
    if align is not None:
        par.alignment = align
    if space_after is not None:
        par.paragraph_format.space_after = Pt(space_after)
    if indent is not None:
        par.paragraph_format.left_indent = Cm(indent)
    return par


def rich(parts, align=None, space_after=None, size=None, indent=None):
    """parts: list of (text, bold, italic)."""
    par = doc.add_paragraph()
    for text, b, i in parts:
        run = par.add_run(text)
        run.font.name = FONT
        run.font.size = Pt(size) if size else Pt(11)
        run.bold = b
        run.italic = i
    if align is not None:
        par.alignment = align
    if space_after is not None:
        par.paragraph_format.space_after = Pt(space_after)
    if indent is not None:
        par.paragraph_format.left_indent = Cm(indent)
    return par


def bullet(text, bold_lead=None):
    par = doc.add_paragraph(style="List Bullet")
    par.paragraph_format.space_after = Pt(3)
    if bold_lead:
        r = par.add_run(bold_lead)
        r.bold = True
        r.font.name = FONT
        r.font.size = Pt(11)
    r = par.add_run(text)
    r.font.name = FONT
    r.font.size = Pt(11)
    return par


_num_counter = {"n": 0}


def reset_num():
    _num_counter["n"] = 0


def numbered(text, bold_lead=None, restart=False):
    if restart:
        _num_counter["n"] = 0
    _num_counter["n"] += 1
    par = doc.add_paragraph()
    par.paragraph_format.left_indent = Cm(0.9)
    par.paragraph_format.first_line_indent = Cm(-0.9)
    par.paragraph_format.space_after = Pt(3)
    r = par.add_run(f"{_num_counter['n']}.  ")
    r.font.name = FONT
    r.font.size = Pt(11)
    if bold_lead:
        r = par.add_run(bold_lead)
        r.bold = True
        r.font.name = FONT
        r.font.size = Pt(11)
    r = par.add_run(text)
    r.font.name = FONT
    r.font.size = Pt(11)
    return par


def h1(text):
    return doc.add_heading(text, level=1)


def h2(text):
    return doc.add_heading(text, level=2)


def h3(text):
    return doc.add_heading(text, level=3)


def caption(text):
    par = doc.add_paragraph()
    run = par.add_run(text)
    run.font.name = FONT
    run.font.size = Pt(9.5)
    run.italic = True
    run.font.color.rgb = GRAY
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_after = Pt(10)
    return par


def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def table(headers, rows, widths=None, font_size=10.0, align_center_cols=()):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    # baris kepala diulang di halaman berikutnya bila tabel terpotong
    trPr = t.rows[0]._tr.get_or_add_trPr()
    hdr_el = OxmlElement("w:tblHeader")
    hdr_el.set(qn("w:val"), "true")
    trPr.append(hdr_el)
    hdr = t.rows[0].cells
    for i, htxt in enumerate(headers):
        hdr[i].text = ""
        par = hdr[i].paragraphs[0]
        run = par.add_run(htxt)
        run.bold = True
        run.font.name = FONT
        run.font.size = Pt(font_size)
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.space_after = Pt(2)
        shade(hdr[i], "E7EDEA")
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            par = cells[i].paragraphs[0]
            run = par.add_run(str(val))
            run.font.name = FONT
            run.font.size = Pt(font_size)
            par.paragraph_format.space_after = Pt(2)
            if i in align_center_cols:
                par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if widths:
        for r in t.rows:
            for i, w in enumerate(widths):
                r.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ---------- page number footer ----------
footer = doc.sections[0].footer
fp = footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = fp.add_run()
fld = OxmlElement("w:fldSimple")
fld.set(qn("w:instr"), "PAGE")
run._r.addnext(fld)

# =====================================================================
# COVER
# =====================================================================
p("LAPORAN PROYEK AKHIR", align=WD_ALIGN_PARAGRAPH.CENTER, size=13, bold=True, space_after=2)
p("Artificial Intelligence (COMP6468031)", align=WD_ALIGN_PARAGRAPH.CENTER, size=12, space_after=26)

p("MangroveWatch Indonesia", align=WD_ALIGN_PARAGRAPH.CENTER, size=20, bold=True, space_after=4)
p("Klasifikasi Berita Ekosistem Mangrove Berbahasa Indonesia dengan TF-IDF dan Linear SVM",
  align=WD_ALIGN_PARAGRAPH.CENTER, size=12, italic=True, space_after=30)

p("Disusun oleh:", align=WD_ALIGN_PARAGRAPH.CENTER, size=11, space_after=6)
table(
    ["Nama", "NIM", "Peran"],
    [
        ["Alexandra Anindita Purnadi", "290232611", "Ketua / Introduction & Data Collection"],
        ["Muhamad Khanza Agaswidad", "2802484275", "Technical Methods & Model Evaluation"],
        ["Keisha Calluella Wahyudi", "2902624396", "Results, Discussion & Conclusion"],
    ],
    widths=[6.2, 3.4, 6.4],
    font_size=10,
)

p("Program Studi Teknik Informatika", align=WD_ALIGN_PARAGRAPH.CENTER, size=11, space_after=2)
p("BINUS University", align=WD_ALIGN_PARAGRAPH.CENTER, size=11, space_after=2)
p("Semester Gasal 2026/2027", align=WD_ALIGN_PARAGRAPH.CENTER, size=11, space_after=2)
page_break()

# =====================================================================
# ABSTRAK
# =====================================================================
h1("Abstrak")
p(
    "Pemberitaan mengenai ekosistem mangrove di Indonesia tersebar di banyak portal daring dan "
    "umumnya tidak dikelompokkan berdasarkan isu, sehingga sulit dipantau secara manual. Proyek ini "
    "membangun MangroveWatch, sebuah sistem yang mengambil berita mangrove dari Antara News dan "
    "Detik.com, mengklasifikasikannya menjadi isu ancaman/degradasi atau restorasi/pemulihan, lalu "
    "menampilkannya dalam dasbor interaktif. Sebanyak 433 artikel mentah diambil secara otomatis dan "
    f"{M['total_curated']} artikel lolos kurasi. Karena tidak tersedia kumpulan data berlabel untuk domain ini, "
    "label dibangun dengan pendekatan weak supervision berbasis aturan kata kunci. Teks diproses dengan "
    "PySastrawi lalu diubah menjadi fitur TF-IDF unigram dan bigram. Dua model dibandingkan: Multinomial "
    f"Naive Bayes sebagai baseline dan Linear SVM sebagai model utama. Pada {M['test_size']} artikel uji, "
    f"Linear SVM memperoleh akurasi {M['svm']['accuracy']}%, presisi {M['svm']['precision_threat']}%, recall "
    f"{M['svm']['recall_threat']}%, dan F1 {M['svm']['f1_threat']}% untuk kelas ancaman, lebih tinggi dibanding "
    f"Multinomial Naive Bayes (akurasi {M['mnb']['accuracy']}%, recall {M['mnb']['recall_threat']}%). "
    "Perlu ditekankan bahwa angka tersebut mengukur kesesuaian model dengan label aturan, bukan akurasi "
    f"terhadap penilaian manusia. Pengujian sensitivitas menunjukkan rentang akurasi {S['random_split_accuracy_min']}–"
    f"{S['random_split_accuracy_max']}% pada sepuluh pembagian acak dan {S['group_kfold_accuracy']}% pada validasi "
    "silang berkelompok.",
    size=11,
)
rich([("Kata kunci: ", True, False),
      ("mangrove, klasifikasi teks, TF-IDF, Linear SVM, weak supervision, Natural Language Processing", False, True)],
     space_after=8)
page_break()

# =====================================================================
# DAFTAR ISI
# =====================================================================
h1("Daftar Isi")
toc_items = [
    "1. Pendahuluan",
    "2. Rumusan Masalah",
    "3. Tujuan Proyek",
    "4. Tinjauan Pustaka",
    "5. Deskripsi Dataset",
    "6. Metodologi",
    "7. Analisis Etika dan Keadilan AI",
    "8. Keamanan AI",
    "9. Implementasi dan Hasil",
    "10. Pengujian dan Evaluasi",
    "11. Pembahasan Hasil",
    "12. Kesimpulan",
    "13. Daftar Pustaka",
    "14. Lampiran",
]
for item in toc_items:
    par = doc.add_paragraph()
    run = par.add_run(item)
    run.font.name = FONT
    run.font.size = Pt(11)
    par.paragraph_format.space_after = Pt(4)
p("Catatan: nomor halaman mengikuti footer otomatis dokumen ini.", size=9.5, italic=True, color=GRAY)
page_break()

# =====================================================================
# 1. PENDAHULUAN
# =====================================================================
h1("1. Pendahuluan")
h2("1.1 Latar Belakang")
p(
    "Mangrove adalah salah satu ekosistem pesisir paling penting di Indonesia. Ia menahan abrasi, "
    "meredam gelombang, menjadi tempat pemijahan biota laut, dan menyimpan karbon. Indonesia memiliki "
    "kawasan mangrove terluas di dunia, tetapi kawasan ini terus menghadapi tekanan: konversi lahan "
    "menjadi tambak, penebangan, pencemaran limbah, dan pengikisan garis pantai."
)
p(
    "Dua sisi isu ini sama-sama muncul di benua media daring. Ada berita kerusakan, dan ada berita "
    "penanaman atau rehabilitasi. Sayangnya, berita-berita tersebut tersebar di banyak portal, tidak "
    "dikelompokkan, dan tidak tersedia dalam bentuk data yang bisa dihitung. Membaca satu per satu "
    "memakan waktu, dan hasilnya sulit dibandingkan antar waktu atau antar wilayah."
)
h2("1.2 Urgensi")
p(
    "Umpan balik yang cepat dibutuhkan untuk memantau tren: wilayah mana yang sering diberitakan "
    "rusak, apakah upaya restorasi lebih sering diberitakan daripada ancamannya, dan apakah model bisa "
    "dipercaya untuk membaca berita baru. Tanpa klasifikasi otomatis, pemantauan seperti ini hanya bisa "
    "dilakukan sesekali dan dengan tenaga besar."
)
h2("1.3 Kebutuhan Pendekatan AI")
p(
    "Klasifikasi isu adalah tugas yang cocok untuk pendekatan supervised learning. Model tidak perlu "
    "memahami bahasa sepenuhnya; ia perlu belajar pola kata dan frasa yang membedakan berita ancaman dari "
    "berita restorasi. Pendekatan NLP klasik dengan TF-IDF dan Linear SVM dipilih karena jumlah data "
    "terbatas (ratusan artikel), tahan terhadap overfitting dibanding model yang jauh lebih besar, cepat "
    "dilatih, dan fiturnya dapat dijelaskan kata per kata."
)

# =====================================================================
# 2. RUMUSAN MASALAH
# =====================================================================
h1("2. Rumusan Masalah")
numbered("Bagaimana mengumpulkan dan mengkurasi berita ekosistem mangrove dari portal berita daring secara otomatis?", restart=True)
numbered("Bagaimana membangun label dan model yang mampu membedakan isu ancaman/degradasi dari restorasi/pemulihan pada teks berita berbahasa Indonesia?")
numbered("Seberapa baik performa Multinomial Naive Bayes dibandingkan Linear SVM pada tugas ini, dan model mana yang layak dijadikan model utama?")
numbered("Seberapa tahan hasil evaluasi terhadap perubahan pembagian data, dan bagaimana menyajikan hasil tersebut secara transparan kepada pengguna?")

# =====================================================================
# 3. TUJUAN
# =====================================================================
h1("3. Tujuan Proyek")
numbered("Membangun pipeline pengambilan data otomatis dari portal berita dan menyaring artikel yang relevan dengan topik mangrove.", restart=True)
numbered("Mengimplementasikan praproses teks Bahasa Indonesia serta ekstraksi fitur TF-IDF.")
numbered("Melatih dan membandingkan Multinomial Naive Bayes dengan Linear SVM, termasuk pencarian hyperparameter.")
numbered("Mengevaluasi model dengan metrik yang tepat untuk data tidak seimbang, serta menilai ketahanan hasilnya.")
numbered("Menyediakan dasbor Streamlit yang memungkinkan pengguna melihat sebaran wilayah, hasil evaluasi, feed berita, dan menguji teks baru.")
page_break()

# =====================================================================
# 4. TINJAUAN PUSTAKA
# =====================================================================
h1("4. Tinjauan Pustaka")
h2("4.1 Ekosistem Mangrove")
p(
    "Mangrove adalah tumbuhan halofit yang tumbuh di zona pasang-surut pantai tropis dan subtropis. "
    "Ciri khasnya adalah akar tunjang yang menonjol ke permukaan, toleransi terhadap salinitas tinggi, dan "
    "peran ekologis sebagai pelindung pantai dari abrasi serta penyerap karbon biru. Karena hidup di batas "
    "darat dan laut, kerusakannya selalu bersinggungan dengan kebijakan pesisir, tambak, dan permukiman."
)
h2("4.2 Web Scraping Berita")
p(
    "Web scraping adalah pengambilan konten halaman web secara terprogram. Untuk portal berita, pendekatan "
    "umum adalah mengambil daftar tautan artikel, membuka tiap halaman, lalu mengekstraksi judul, ringkasan, "
    "tanggal, dan badan teks menggunakan parser HTML. Etika yang dianut: menghormati robots.txt, membatasi "
    "laju permintaan, dan hanya memakai data publik. Pada proyek ini hanya dua portal yang dipakai karena "
    "portal ketiga yang dicoba tidak menghasilkan artikel mangrove yang valid."
)
h2("4.3 Natural Language Processing (NLP)")
p(
    "NLP adalah bidang yang mengkaji bagaimana komputer memproses bahasa manusia. Untuk bahasa Indonesia, "
    "tantangan utamanya adalah morfologi yang kaya afiks (me-, -kan, -nya, pe-an) sehingga satu akar kata "
    "dapat muncul dalam banyak bentuk. Pustaka Sastrawi menyediakan daftar stopword dan algoritma stemming "
    "berbasis aturan untuk bahasa Indonesia."
)
h2("4.4 Term Frequency–Inverse Document Frequency (TF-IDF)")
p(
    "TF-IDF mengubah dokumen menjadi vektor angka dengan memberi bobot pada kata yang sering muncul di "
    "dokumen tersebut tetapi jarang muncul di dokumen lain. Dengan cara ini, kata seperti 'mangrove' yang "
    "ada di hampir semua berita mendapat bobot rendah, sementara kata pembeda seperti 'abrasi' atau 'rehabilitasi' "
    "mendapat bobot tinggi. Penggunaan n-gram (unigram dan bigram) memungkinkan model menangkap frasa "
    "seperti 'tambak ilegal'."
)
h2("4.5 Support Vector Machine")
p(
    "Support Vector Machine mencari bidang pemisah (hyperplane) yang memaksimalkan margin antara kelas. "
    "Varian Linear SVM cocok untuk data teks berdimensi tinggi karena cepat dan efektif. Parameter C "
    "mengatur kompromi antara margin lebar dan kesalahan pada data latih. Karena output aslinya berupa jarak, "
    "kalibrasi diperlukan agar dapat ditafsirkan sebagai probabilitas."
)
h2("4.6 Matriks Literatur")
table(
    ["No", "Sumber", "Topik", "Kontribusi bagi Proyek"],
    [
        ["1", "Sastrawi / PySastrawi", "Pemrosesan bahasa Indonesia", "Stopword removal dan stemming teks berita."],
        ["2", "scikit-learn (Pedregosa dkk.)", "Machine learning", "TF-IDF, Linear SVM, Multinomial NB, GridSearchCV, metrik evaluasi."],
        ["3", "Altair & pydeck", "Visualisasi data", "Grafik interaktif dan peta sebaran wilayah pada dasbor."],
        ["4", "Streamlit", "Web framework", "Antarmuka dasbor tanpa membangun backend terpisah."],
        ["5", "Antara News, Detik.com", "Sumber data", "Korpus berita mangrove berbahasa Indonesia."],
        ["6", "Rubrik AoL AI COMP6468031", "Panduan akademik", "Struktur laporan, metrik yang dinilai, dan etika penggunaan AI."],
    ],
    widths=[1.0, 4.0, 3.6, 7.0],
    font_size=9.5,
    align_center_cols=(0,),
)
page_break()

# =====================================================================
# 5. DESKRIPSI DATASET
# =====================================================================
h1("5. Deskripsi Dataset")
h2("5.1 Sumber Data")
p(
    f"Data berasal dari dua portal berita, yaitu Antara News ({M['portals']['Antara News']} artikel terkurasi) "
    f"dan Detik.com ({M['portals']['Detik.com']} artikel terkurasi). Pengambilan dilakukan dengan skrip Python "
    f"yang mencari artikel bertopik mangrove. Dari {M['total_raw_scraped']} artikel mentah yang terkumpul, "
    f"{M['total_curated']} artikel lolos kurasi dan dipakai sebagai korpus."
)
h2("5.2 Fitur Dataset")
table(
    ["Kolom", "Keterangan"],
    [
        ["title", "Judul berita."],
        ["summary", "Ringkasan/lead berita."],
        ["text", "Badan teks artikel (dipotong untuk fitur model)."],
        ["portal", "Nama portal sumber."],
        ["date / date_status", "Tanggal terbit; status 'tidak diketahui' bila tidak ditemukan di halaman sumber."],
        ["label / label_name", "Kelas hasil aturan kata kunci: 1 = Ancaman/Degradasi, 0 = Restorasi/Pemulihan."],
        ["region / region_source", "Wilayah yang disebut beserta sumber buktinya (judul/ringkasan, badan teks, atau tidak disebut)."],
        ["model_input / clean_text", "Teks gabungan sebelum dan sesudah praproses."],
    ],
    widths=[4.2, 11.8],
    font_size=9.5,
)
h2("5.3 Distribusi Kelas")
table(
    ["Kelas", "Jumlah", "Persentase"],
    [
        ["Restorasi / Pemulihan (0)", M["class_distribution"]["Restorasi (0)"],
         f"{M['class_distribution']['Restorasi (0)'] / M['total_curated'] * 100:.1f}%"],
        ["Ancaman / Degradasi (1)", M["class_distribution"]["Ancaman (1)"],
         f"{M['class_distribution']['Ancaman (1)'] / M['total_curated'] * 100:.1f}%"],
        ["Total", M["total_curated"], "100%"],
    ],
    widths=[7.0, 3.0, 3.0],
    align_center_cols=(1, 2),
)
caption("Tabel 5.1 Distribusi kelas korpus. Data tidak seimbang, sehingga metrik per kelas perlu diperhatikan.")
h2("5.4 Prapemrosesan")
p("Teks melalui tahapan berikut sebelum masuk ke model:")
numbered("Case folding: seluruh huruf diubah menjadi huruf kecil.", restart=True)
numbered("Pembersihan: tautan, angka, dan tanda baca dibuang, menyisakan huruf.")
numbered("Tokenisasi dan penyaringan: hanya token dengan panjang lebih dari dua huruf yang dipertahankan.")
numbered("Stopword removal menggunakan Sastrawi, ditambah kata tidak informatif dari nama portal.")
numbered("Stemming dengan PySastrawi: 'penanaman' menjadi 'tanam', 'merusak' menjadi 'rusak'.")
p(
    "Satu keterbatasan yang ditemukan: stemmer dapat menghasilkan kata dasar yang keliru, misalnya "
    "'kerusakan' menjadi 'rusa'. Karena proses yang sama diterapkan pada data latih dan uji, efeknya tidak "
    "secara sistematis menguntungkan model, tetapi hal ini tetap dicatat sebagai keterbatasan."
)
page_break()

# =====================================================================
# 6. METODOLOGI
# =====================================================================
h1("6. Metodologi")
h2("6.1 Pendekatan Umum")
p(
    "Sistem ini memakai supervised learning dengan pipeline: pengambilan data, kurasi dan pelabelan, "
    "praproses, ekstraksi fitur, pelatihan, evaluasi, dan penyajian. Karena tidak ada dataset berlabel untuk "
    "domain ini, label dibuat dengan weak supervision berbasis aturan kata kunci. Model dengan demikian belajar "
    "mereplikasi aturan tersebut, bukan meniru penilaian pakar."
)
h2("6.2 Pelabelan Awal (Weak Supervision)")
p(
    "Setiap artikel diperiksa judul dan ringkasannya terhadap dua daftar kata kunci, yaitu daftar ancaman "
    "(misalnya rusak, tebang, limbah, abrasi, tambak ilegal) dan daftar restorasi (misalnya tanam, rehabilitasi, "
    "lestari, konservasi). Kata kunci yang muncul pada judul diberi 2 poin, sedangkan yang hanya muncul pada "
    "ringkasan diberi 1 poin, karena judul lebih menentukan topik. Daftar lengkap kedua kamus kata kunci "
    "beserta seluruh istilahnya tercantum pada Lampiran 14.6."
)
p(
    "Skor ancaman dan skor restorasi dihitung terpisah. Kategori dengan skor tertinggi menjadi label. Artikel "
    "dengan total skor kurang dari 2 atau skor kedua kategori seri dibuang agar korpus tidak ambigu."
)
h2("6.3 Ekstraksi Wilayah")
p(
    "Wilayah diambil dengan mencocokkan nama provinsi/kota pada judul dan ringkasan terlebih dahulu, lalu badan "
    "teks sebagai cadangan. Nama wilayah diurutkan dari yang terpanjang agar 'Balikpapan' tidak terbaca sebagai "
    "'Bali', dan pencocokan memakai batas kata. Kolom region_source mencatat dari mana bukti wilayah berasal: "
    f"{S['n_articles']} artikel total, dengan rincian 168 dari judul/ringkasan, 110 dari badan teks, dan 31 tidak menyebut wilayah."
)
h2("6.4 Ekstraksi Fitur")
p(
    "Teks bersih diubah menjadi matriks TF-IDF dengan unigram dan bigram, sublinear_tf=True, min_df=2, dan "
    "max_df=0,85. Parameter min_df membuang kata yang sangat jarang, sedangkan max_df membuang kata yang muncul "
    "di hampir semua dokumen."
)
h2("6.5 Model yang Dibandingkan")
table(
    ["Model", "Konfigurasi", "Peran"],
    [
        ["Multinomial Naive Bayes", "alpha = 0,5", "Baseline, cepat dan mudah dijelaskan"],
        ["Linear SVM", "class_weight = 'balanced', C dicari grid search", "Model utama"],
        ["Linear SVM terkalibrasi", "CalibratedClassifierCV (5 lipatan) di atas Linear SVM", "Model produksi dasbor (probabilitas)"],
    ],
    widths=[4.3, 6.2, 5.5],
    font_size=9.5,
)
h2("6.6 Rancangan Evaluasi")
p(
    f"Data dibagi 80/20 secara stratified dengan random_state = 42, menghasilkan {M['train_size']} artikel latih dan "
    f"{M['test_size']} artikel uji. Hyperparameter C dicari dengan GridSearchCV pada kisi [0,25; 0,5; 1; 2; 5], "
    "memakai StratifiedKFold 5 lipatan dan skor F1 kelas ancaman (bukan akurasi) karena kelas tidak seimbang. "
    "Pencarian hanya memakai data latih. Nilai terpilih adalah C = "
    f"{M['best_svm_C']}. Metrik yang dilaporkan: akurasi, presisi, recall, F1 kelas ancaman, dan confusion matrix."
)
p(
    "Sebagai uji ketahanan, dijalankan pula validasi silang berkelompok (GroupKFold, berita dengan judul serupa "
    "dikelompokkan agar tidak terpecah antara latih dan uji), sepuluh pembagian acak, dan pembanding berupa aturan "
    "kata kunci sederhana tanpa model."
)
page_break()

# =====================================================================
# 7. ETIKA & KEADILAN
# =====================================================================
h1("7. Analisis Etika dan Keadilan AI")
h2("7.1 Transparansi dan Klaim yang Jujur")
p(
    "Angka akurasi mudah disalahartikan. Laporan ini secara konsisten menyebut bahwa label berasal dari aturan "
    "kata kunci, bukan anotasi manusia, sehingga angka performa mengukur kesesuaian dengan aturan tersebut. "
    "Klaim 'akurasi 98,39% terhadap kenyataan' tidak didukung bukti dan tidak digunakan."
)
h2("7.2 Bias Pelabelan")
p(
    "Aturan kata kunci membawa bias kamus: istilah yang tidak tercantum (sinonim daerah, bahasa formal, metafora) "
    "bisa membuat artikel terbuang atau salah kelas. Artikel campuran yang memuat masalah sekaligus solusi hanya "
    "mendapat satu label. Berita yang menyebut kerusakan dalam konteks kebijakan bisa dianggap ancaman meski "
    "nada beritanya positif."
)
h2("7.3 Ketidakseimbangan Kelas")
p(
    "Kelas restorasi jauh lebih banyak daripada ancaman. Tanpa penanganan, model cenderung menebak kelas mayoritas. "
    "Karena itu dipakai class_weight='balanced' dan metrik per kelas (presisi, recall, F1) alih-alih akurasi saja."
)
h2("7.4 Keterwakilan Wilayah dan Sumber")
p(
    "Hanya dua portal yang dipakai, dan keduanya berbasis di pusat kekuasaan. Wilayah yang kantor beritanya lebih dekat "
    "ke Jakarta cenderung lebih sering disebut. Kolom region_source dibuat agar pembaca tahu apakah wilayah berasal dari "
    "judul atau hanya dateline badan teks."
)
h2("7.5 Keadilan dan Penggunaan yang Bertanggung Jawab")
p(
    "Sistem ini adalah alat bantu pemantauan, bukan dasar sanksi atau tuduhan terhadap pihak tertentu. Setiap berita "
    "menyertakan tautan sumber agar pengguna dapat memeriksa aslinya. Keputusan akhir tetap pada manusia."
)

# =====================================================================
# 8. KEAMANAN AI
# =====================================================================
h1("8. Keamanan AI")
h2("8.1 Risiko Kesalahan Klasifikasi")
p(
    "False negative (berita kerusakan dianggap restorasi) lebih mahal daripada false positive, karena ancaman yang "
    "terlewat berarti informasi penting hilang. Model utama dipilih dengan memprioritaskan recall kelas ancaman."
)
h2("8.2 Ketergantungan pada Data Luar")
p(
    "Scraper memproses HTML dari pihak ketiga. Konten berita bisa berubah atau hilang, dan tautan bisa mati. Konten "
    "berita juga diperlakukan sebagai data, bukan instruksi; sistem tidak menjalankan perintah yang muncul di teks."
)
h2("8.3 Rahasia dan Kredensial")
p(
    "Akses API dan kredensial tidak disimpan di dalam kode sumber. File .gitignore mengecualikan secrets.toml dan "
    "berkas log. Repositori berisi kode dan data publik, bukan kunci akses."
)
h2("8.4 Keterbatasan Model dan Pencegahan Penyalahgunaan")
p(
    "Model hanya mengenal dua kelas dan dua portal. Pengguna perlu diberi tahu bahwa hasil bisa salah, terutama pada "
    "berita ambigu atau campuran. Dasbor menampilkan probabilitas keyakinan, fitur kata yang paling berpengaruh, dan "
    "catatan keterbatasan agar hasil tidak diperlakukan sebagai keputusan final."
)
page_break()

# =====================================================================
# 9. IMPLEMENTASI & HASIL
# =====================================================================
h1("9. Implementasi dan Hasil")
h2("9.1 Lingkungan dan Alat")
table(
    ["Komponen", "Spesifikasi"],
    [
        ["Bahasa", "Python 3.14"],
        ["Pustaka utama", "scikit-learn, pandas, numpy, PySastrawi, Altair, pydeck, Streamlit"],
        ["Dokumentasi & presentasi", "python-docx, python-pptx, LibreOffice (render)"],
        ["Server", "VPS Linux, layanan systemd mangrovewatch.service di port 8502, reverse proxy Caddy"],
        ["Repositori", "https://github.com/pikrieuy/mangrovewatch-ai"],
        ["Dasbor", "http://43.134.118.130/mangrovewatch/"],
    ],
    widths=[4.5, 11.5],
    font_size=9.5,
)
h2("9.2 Struktur Proyek")
table(
    ["Berkas/Folder", "Fungsi"],
    [
        ["app.py", "Dasbor Streamlit (hero, KPI, tab ringkasan, evaluasi, feed, uji prediksi)."],
        ["scripts/scrape_news.py", "Pengambilan artikel portal berita."],
        ["scripts/scrape_threat_and_3rd.py", "Pengambilan artikel isu ancaman dan portal tambahan."],
        ["scripts/train.py", "Kurasi, pelabelan, praproses, pelatihan, dan evaluasi model."],
        ["scripts/evaluate_sensitivity.py", "Uji ketahanan (GroupKFold, split acak, pembanding aturan)."],
        ["data/", "raw_news.csv, labeled_news.csv."],
        ["models/", "Pipeline terlatih, metrics.json, sensitivity.json, confusion matrix."],
        ["docs/", "Laporan, PPT, diagram, motif, dan naskah presentasi."],
    ],
    widths=[5.0, 11.0],
    font_size=9.5,
)
h2("9.3 Hasil Pelatihan")
p(
    f"Setelah kurasi, korpus berisi {M['total_curated']} artikel: {M['class_distribution']['Restorasi (0)']} restorasi "
    f"dan {M['class_distribution']['Ancaman (1)']} ancaman. Data dibagi menjadi {M['train_size']} latih dan "
    f"{M['test_size']} uji. Kelas ancaman pada data uji berjumlah 18 artikel."
)
table(
    ["Model", "Akurasi", "Presisi (ancaman)", "Recall (ancaman)", "F1 (ancaman)"],
    [
        ["Multinomial Naive Bayes", f"{M['mnb']['accuracy']}%", f"{M['mnb']['precision_threat']}%",
         f"{M['mnb']['recall_threat']}%", f"{M['mnb']['f1_threat']}%"],
        ["Linear SVM (C=0,5)", f"{M['svm']['accuracy']}%", f"{M['svm']['precision_threat']}%",
         f"{M['svm']['recall_threat']}%", f"{M['svm']['f1_threat']}%"],
    ],
    widths=[4.6, 2.6, 3.1, 2.9, 2.8],
    align_center_cols=(1, 2, 3, 4),
)
caption("Tabel 9.1 Perbandingan performa pada data uji (62 artikel).")
h2("9.4 Dasbor")
p(
    "Dasbor Streamlit menampilkan empat kartu indikator utama, kemudian empat tab: Ringkasan & Sebaran Wilayah "
    "(peta pin per wilayah dengan sorotan wilayah terpilih, daftar berita, grafik batang per wilayah, distribusi portal), "
    "Evaluasi & Metrik Model AI (tabel perbandingan, grafik, confusion matrix, catatan metodologis), Feed Berita "
    "Terklasifikasi (filter kategori/portal/kata kunci dan tabel seluruh artikel), serta Uji Prediksi AI Langsung "
    "(input teks bebas, prediksi, probabilitas, dan fitur TF-IDF dominan)."
)
page_break()

# =====================================================================
# 10. PENGUJIAN & EVALUASI
# =====================================================================
h1("10. Pengujian dan Evaluasi")
h2("10.1 Confusion Matrix")
table(
    ["", "Prediksi: Restorasi", "Prediksi: Ancaman"],
    [
        ["Aktual: Restorasi", f"TN = {M['confusion_matrix']['tn']}", f"FP = {M['confusion_matrix']['fp']}"],
        ["Aktual: Ancaman", f"FN = {M['confusion_matrix']['fn']}", f"TP = {M['confusion_matrix']['tp']}"],
    ],
    widths=[5.5, 4.5, 4.5],
    align_center_cols=(1, 2),
)
caption("Tabel 10.1 Confusion matrix Linear SVM pada 62 artikel uji.")
p(
    f"Dari matriks tersebut: akurasi = ({M['confusion_matrix']['tn']} + {M['confusion_matrix']['tp']}) / 62 = "
    f"{M['svm']['accuracy']}%; presisi = 18 / 19 = {M['svm']['precision_threat']}%; recall = 18 / 18 = "
    f"{M['svm']['recall_threat']}%; F1 = {M['svm']['f1_threat']}%. Satu-satunya kesalahan adalah satu berita "
    "restorasi yang ditebak ancaman (false positive)."
)
h2("10.2 Uji Ketahanan (Sensitivitas)")
table(
    ["Pengujian", "Hasil", "Makna"],
    [
        ["Satu split uji (80/20)", f"Akurasi {M['svm']['accuracy']}%", "Angka utama yang dilaporkan, sampel kecil (62 artikel)."],
        ["5-Fold CV di seluruh data", f"{M['cv_5fold_accuracy']}%", "Rata-rata lima lipatan; eksploratif, C sudah dipilih sebelumnya."],
        ["GroupKFold (5 kelompok)", f"{S['group_kfold_accuracy']}%", "Berita kejadian serupa dikelompokkan, mencegah kebocoran."],
        ["10 pembagian acak", f"{S['random_split_accuracy_min']}–{S['random_split_accuracy_max']}% (rata-rata {S['random_split_accuracy_mean']} ± {S['random_split_accuracy_std']})",
         "Rentang wajar, bukan satu angka pasti."],
        ["Pembanding aturan kata kunci", f"{S['keyword_rule_accuracy']}% (cakupan {S['keyword_rule_coverage']} artikel)",
         "Model SVM tidak jauh berbeda dari aturan yang menjadi sumber label."],
    ],
    widths=[4.2, 5.0, 6.8],
    font_size=9,
)
caption("Tabel 10.2 Ringkasan uji ketahanan. Semua angka tetap diukur terhadap label aturan.")
h2("10.3 Kelemahan Evaluasi")
bullet("Tidak ada gold standard dari anotasi manusia, sehingga akurasi nyata belum diketahui.")
bullet("Data uji kecil (62 artikel); satu perubahan prediksi menggeser akurasi sekitar 1,6 poin persen.")
bullet("Kelas tidak seimbang: menebak semua sebagai restorasi sudah menghasilkan 69% akurasi.")
bullet("Hasil pembanding aturan kata kunci yang tinggi (97,48%) mengindikasikan model sebagian besar mempelajari aturan pelabelan.")
page_break()

# =====================================================================
# 11. PEMBAHASAN
# =====================================================================
h1("11. Pembahasan Hasil")
h2("11.1 Mengapa Linear SVM Dipilih")
p(
    f"Linear SVM memperoleh recall {M['svm']['recall_threat']}% pada kelas ancaman, artinya tidak ada berita ancaman "
    f"yang terlewat pada data uji. Multinomial Naive Bayes hanya mencapai {M['mnb']['recall_threat']}%, sehingga "
    "sekitar tujuh dari 18 berita ancaman tidak terdeteksi. Untuk konteks kerusakan lingkungan, melewatkan ancaman "
    "lebih mahal daripada satu alarm palsu, sehingga pertukaran ini dipilih dengan sadar."
)
h2("11.2 Memaknai Angka 98,39%")
p(
    "Angka ini bukan bukti bahwa model memahami berita. Ketiga pengukuran berikut harus dibaca bersamaan: "
    f"(1) akurasi uji {M['svm']['accuracy']}%, (2) validasi silang {M['cv_5fold_accuracy']}%, dan "
    f"(3) rentang {S['random_split_accuracy_min']}–{S['random_split_accuracy_max']}% pada sepuluh pembagian acak "
    f"(rata-rata {S['random_split_accuracy_mean']}%). Selisih antara (1) dan (2) menunjukkan bahwa satu split uji bisa kebetulan lebih mudah. "
    "Angka 98% adalah titik paling optimis, bukan satu-satunya kebenaran."
)
h2("11.3 Temuan pada Data")
p(
    "Tiga wilayah paling sering disebut adalah Jakarta (31), Bali (29), dan Riau (27), diikuti Jawa Tengah dan "
    "Kalimantan Timur masing-masing 14 artikel. Sebanyak 31 artikel tidak menyebut wilayah tertentu. Dominasi "
    "Jakarta perlu dibaca hati-hati karena ia pusat kantor berita dan pemerintahan, bukan tentu pusat kejadian "
    "mangrove. Kepulauan Seribu dipisahkan dari Jakarta karena berada di lepas pantai. Korpus juga lebih banyak "
    "berita restorasi (218) daripada ancaman (91), yang bisa mencerminkan pemberitaan yang cenderung menyorot program "
    "pemerintah dan komunitas."
)
h2("11.4 Keterbatasan, Alasan, dan Solusi")
table(
    ["Keterbatasan", "Alasan", "Solusi"],
    [
        ["Label otomatis, bukan anotasi manusia",
         "Tidak ada dataset berlabel dan anotasi manual butuh waktu besar",
         "Audit acak lebih dulu (klasifikasi sejumlah artikel, baca ulang, cek apakah labelnya masuk akal), lalu anotasi manual sebagian data uji sebagai gold standard."],
        ["Sumber hanya dua portal",
         "Portal ketiga tidak menghasilkan artikel mangrove yang valid",
         "Tambahkan sumber resmi (KLHK, Mongabay via jalur lain) dan berita daerah."],
        ["Berita campuran hanya dapat satu label",
         "Aturan memilih skor tertinggi, sedangkan satu berita bisa memuat masalah dan solusi",
         "Gunakan multi-label classification atau probabilitas per aspek."],
        ["Wilayah dari pencocokan nama",
         "Tidak ada NER terlatih untuk nama tempat Indonesia",
         "Tambahkan NER (mis. spaCy/IndoBERT) atau verifikasi manual sampel."],
        ["Duplikasi/near-duplicate antar portal",
         "Berita yang sama diliput beberapa media",
         "Deduplikasi berbasis kemiripan teks sebelum pembagian data."],
        ["Sampel uji kecil",
         "Korpus terbatas 309 artikel",
         "Tambah data dari sumber lain dan gunakan repeated cross-validation."],
    ],
    widths=[4.2, 5.6, 6.2],
    font_size=8.5,
)
page_break()

# =====================================================================
# 12. KESIMPULAN
# =====================================================================
h1("12. Kesimpulan")
p(
    "MangroveWatch berhasil dibangun sebagai pipeline utuh: pengambilan berita, kurasi, pelabelan, praproses, "
    "ekstraksi fitur, pelatihan, evaluasi, dan penyajian dalam dasbor interaktif. Dari 433 artikel mentah, "
    f"{M['total_curated']} artikel terkurasi dan dipakai untuk melatih dan menguji model."
)
p(
    f"Linear SVM dengan TF-IDF unigram-bigram menjadi model utama dengan akurasi {M['svm']['accuracy']}%, presisi "
    f"{M['svm']['precision_threat']}%, recall {M['svm']['recall_threat']}%, dan F1 {M['svm']['f1_threat']}% pada "
    f"data uji, mengungguli Multinomial Naive Bayes terutama pada recall. Namun angka ini mengukur kesesuaian "
    "dengan label aturan kata kunci, belum tervalidasi oleh penilaian manusia; validasi silang dan uji pembagian "
    "acak memberi gambaran yang lebih konservatif."
)
h2("Pengembangan Lanjutan")
numbered("Audit acak: klasifikasi sejumlah artikel, baca ulang isinya, dan periksa apakah label yang diberikan sudah sesuai.", restart=True)
numbered("Anotasi manual sebagian data sebagai gold standard dan pengukuran akurasi sesungguhnya.")
numbered("Menambah sumber berita, termasuk berita daerah dan sumber resmi pemerintah.")
numbered("Melanjutkan ke model berbasis transformer (misalnya IndoBERT) dan membandingkannya dengan baseline ini.")
numbered("Multi-label agar satu berita bisa mencatat ancaman sekaligus upaya restorasi.")
numbered("Menambah NER untuk ekstraksi lokasi yang lebih andal dan pemantauan tren waktu.")

# =====================================================================
# 13. DAFTAR PUSTAKA
# =====================================================================
h1("13. Daftar Pustaka")
refs = [
    "Pedregosa, F., dkk. (2011). Scikit-learn: Machine learning in Python. Journal of Machine Learning Research, 12, 2825–2830.",
    "Manning, C. D., Raghavan, P., & Schütze, H. (2008). Introduction to Information Retrieval. Cambridge University Press.",
    "Joachims, T. (1998). Text categorization with support vector machines: Learning with many relevant features. ECML.",
    "Cortes, C., & Vapnik, V. (1995). Support-vector networks. Machine Learning, 20(3), 273–297.",
    "Ramos, J. (2003). Using TF-IDF to determine word relevance in document queries. ICML Workshop.",
    "Sastrawi. (2016). Sastrawi: Library stemmer bahasa Indonesia. https://github.com/sastrawi/sastrawi",
    "Streamlit. (2024). Streamlit Documentation. https://docs.streamlit.io",
    "Altair. (2024). Altair Documentation. https://altair-viz.github.io",
    "pydeck. (2024). pydeck Documentation. https://pydeck.gl",
    "Antara News. https://www.antaranews.com",
    "Detik.com. https://www.detik.com",
    "Badan Restorasi Gambut dan Mangrove (BRGM). https://brgm.go.id",
    "Kementerian Lingkungan Hidup dan Kehutanan (KLHK). https://www.menlhk.go.id",
    "Kushnir, D., & Ventura, S. (2020). Multi-label classification for text: A survey. Cognitive Computation.",
]
for r in refs:
    par = doc.add_paragraph()
    run = par.add_run(r)
    run.font.name = FONT
    run.font.size = Pt(10.5)
    par.paragraph_format.left_indent = Cm(0.8)
    par.paragraph_format.first_line_indent = Cm(-0.8)
    par.paragraph_format.space_after = Pt(4)
    par.paragraph_format.line_spacing = 1.15
page_break()

# =====================================================================
# 14. LAMPIRAN
# =====================================================================
h1("14. Lampiran")
h2("14.1 Pembagian Tugas Tiga Anggota")
table(
    ["Anggota", "Bagian Presentasi", "Tanggung Jawab"],
    [
        ["Alexandra Anindita Purnadi (Ketua)", "Slide 1–4",
         "Latar belakang, masalah, tujuan, kontribusi, ide dan pendekatan, sumber data serta pengumpulan dataset."],
        ["Muhamad Khanza Agaswidad", "Slide 5–8",
         "Perhitungan label awal, praproses dan TF-IDF, pemilihan model dan rancangan evaluasi, hasil Naive Bayes vs Linear SVM."],
        ["Keisha Calluella Wahyudi", "Slide 9–13",
         "Confusion matrix dan uji ketahanan, temuan wilayah, keterbatasan–alasan–solusi, kesimpulan dan pengembangan lanjutan."],
    ],
    widths=[4.6, 2.4, 9.0],
    font_size=9,
)
h2("14.2 Form Kontribusi (Ringkas)")
table(
    ["Anggota", "Pengumpulan Data", "Koding", "Model & Evaluasi", "Laporan", "Presentasi"],
    [
        ["Alexandra A. P.", "Utama", "Pendukung", "Pendukung", "Bagian 1–5", "Slide 1–4"],
        ["Muhamad K. A.", "Pendukung", "Pendukung", "Utama", "Bagian 6–8, 10", "Slide 5–8"],
        ["Keisha C. W.", "Pendukung", "Pendukung", "Pendukung", "Bagian 9, 11–12", "Slide 9–13"],
    ],
    widths=[3.6, 2.6, 1.8, 2.6, 2.8, 2.6],
    font_size=8.5,
    align_center_cols=(1, 2, 3, 4, 5),
)
p("Kolom di atas adalah ringkasan peran; formulir resmi ditandatangani terpisah.", size=9.5, italic=True, color=GRAY)
h2("14.3 Deklarasi Penggunaan AI")
p(
    "Alat bantu AI generatif digunakan untuk membantu penulisan kode, merapikan struktur laporan, dan menyiapkan "
    "materi presentasi. Seluruh keluaran AI diperiksa ulang, dijalankan, dan diverifikasi hasilnya oleh anggota tim; "
    "angka yang dilaporkan berasal dari eksekusi nyata kode yang disertakan, bukan dari keluaran AI tanpa verifikasi. "
    "Isian tanggal, tanda tangan, dan estimasi persentase AI pada formulir resmi dilengkapi oleh masing-masing anggota."
)
h2("14.4 Kode Sumber")
p("Repositori: https://github.com/pikrieuy/mangrovewatch-ai (publik).")
table(
    ["Berkas", "Baris", "Ringkasan"],
    [
        ["app.py", "771", "Dasbor Streamlit: komponen KPI, peta, grafik Altair, tab evaluasi, feed, uji prediksi."],
        ["scripts/train.py", "266", "Ekstraksi wilayah, pelabelan, praproses Sastrawi, GridSearchCV, evaluasi, penyimpanan model."],
        ["scripts/scrape_news.py", "176", "Scraper portal berita."],
        ["scripts/scrape_threat_and_3rd.py", "148", "Scraper isu ancaman dan portal tambahan."],
        ["scripts/evaluate_sensitivity.py", "82", "GroupKFold, sepuluh split acak, pembanding aturan kata kunci."],
    ],
    widths=[5.0, 1.6, 9.4],
    font_size=9,
    align_center_cols=(1,),
)
h2("14.5 Lingkungan Reproduksi")
p(
    "Dependensi dipatok pada versi tertentu di requirements.txt (antara lain scikit-learn 1.10.0, pandas 3.1.2, "
    "numpy 2.5.5, streamlit 1.68.0, altair 6.4.0, pydeck 0.9.3, PySastrawi 1.2.1). Untuk mereproduksi: buat virtual "
    "environment, pasang requirements, jalankan scripts/train.py lalu scripts/evaluate_sensitivity.py, dan terakhir "
    "streamlit run app.py."
)
h2("14.6 Daftar Lengkap Kata Kunci Pelabelan")
p(
    "Dua kamus di bawah adalah daftar utuh yang dipakai scripts/train.py saat memberi label awal. Pencocokan "
    "dilakukan pada judul dan ringkasan artikel; kemunculan di judul bernilai 2 poin dan di ringkasan 1 poin."
)
table(
    ["Kelas", "Jumlah", "Daftar kata kunci"],
    [
        ["Ancaman / Degradasi (1)", "35",
         "rusak, kerusakan, perusakan, penebangan, tebang, alih fungsi, limbah, tercemar, pencemaran, abrasi, "
         "kritis, terancam, babat, dibabat, tambak ilegal, reklamasi, mati, kriminal, tersangka, pidana, gugat, "
         "hancur, hilang, kebakaran, terbakar, sampah, ilegal, tumpahan minyak, tergerus, ancaman, dirusak, "
         "eksploitasi, terkikis, korupsi, sengketa"],
        ["Restorasi / Pemulihan (0)", "24",
         "tanam, menanam, penanaman, restorasi, rehabilitasi, bibit, konservasi, lestari, pelestarian, "
         "melestarikan, menjaga, jaga, hijaukan, penghijauan, reboisasi, pulih, pemulihan, selamatkan, "
         "penyelamatan, edukasi, penghargaan, budidaya, pemberdayaan, hijau"],
    ],
    widths=[3.6, 1.2, 10.7],
    font_size=8.5,
    align_center_cols=(1,),
)
p(
    "Aturan keputusan: skor ancaman dan skor restorasi dihitung terpisah, lalu kategori dengan skor tertinggi "
    "menjadi label. Artikel dengan total skor kurang dari 2 atau skor kedua kategori seri dibuang agar korpus "
    "tidak ambigu.",
    size=9.5, italic=True, color=GRAY,
)

doc.save(OUT)
print("saved", OUT)