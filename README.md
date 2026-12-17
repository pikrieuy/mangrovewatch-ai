# MangroveWatch Indonesia

Klasifikasi berita ekosistem mangrove berbahasa Indonesia menggunakan Supervised NLP (TF-IDF unigram-bigram + Linear SVM) dengan dashboard Streamlit.

## Batasan penting (baca dulu)
- **Label dibuat otomatis** dari aturan kata kunci di `scripts/train.py` (*weak supervision*), **bukan anotasi manusia**. Skor akurasi mengukur kesesuaian model dengan aturan tersebut.
- **Akurasi uji 98,39%** berasal dari satu pembagian data (62 artikel uji). Pada 10 pembagian acak hasilnya berkisar **87,1%–98,4%** (rata-rata 92,9%), dan validasi silang berkelompok **91,9%** (lihat `models/sensitivity.json`).
- **Nilai 5-Fold CV 89,62% bersifat eksploratif**, bukan validasi independen.
- **Wilayah** diambil dari nama wilayah yang disebut di judul/ringkasan artikel; posisi pin di peta adalah perkiraan pusat wilayah, bukan lokasi hutan mangrove.
- **Tanggal** sebagian tidak diketahui (167 artikel); sabuk ``date_status`` di dataset menandainya.
- Korpus hanya dari **dua portal** (Antara News, Detik.com) dan didominasi berita 2026.

## Struktur Proyek
- `scripts/scrape_news.py`: Scraper portal berita daring (Antara News & Detik.com).
- `scripts/scrape_threat_and_3rd.py`: Scraper tambahan untuk topik ancaman.
- `scripts/train.py`: Preprocessing (Regex, stopword, PySastrawi), TF-IDF, pelatihan dan evaluasi Linear SVM vs Multinomial Naive Bayes.
- `scripts/evaluate_sensitivity.py`: Uji ketahanan hasil (GroupKFold, variasi split, pembanding aturan kata kunci).
- `app.py`: Dashboard interaktif Streamlit (peta wilayah, grafik, feed, uji prediksi).
- `data/`: Korpus mentah (`raw_news.csv`) dan terkurasi (`labeled_news.csv`).
- `models/`: Model terlatih, `metrics.json`, `sensitivity.json`, `confusion_matrix.png`.

## Cara Menjalankan
Semua path bersifat relatif terhadap folder proyek.

1. Siapkan lingkungan dan dependensi (versi dikunci di `requirements.txt`):
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Scraper (opsional, data bisa berubah dan tanggal mungkin kosong):
   ```bash
   python scripts/scrape_news.py
   ```
3. Latih dan evaluasi model:
   ```bash
   python scripts/train.py
   python scripts/evaluate_sensitivity.py
   ```
4. Jalankan dashboard:
   ```bash
   streamlit run app.py
   ```

## Sumber data
Artikel publik Antara News dan Detik.com. Scraper berjalan dengan jeda antar-request, tetapi tidak secara eksplisit memeriksa `robots.txt`; gunakan secukupnya.
