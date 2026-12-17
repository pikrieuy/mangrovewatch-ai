"""Analisis sensitivitas untuk menilai seberapa tahan hasil evaluasi.

Fokus:
1. Validasi silang berkelompok (GroupKFold) agar berita tentang kejadian yang sama
   tidak terpecah antara data latih dan uji.
2. Variasi pembagian data acak untuk melihat rentang akurasi, bukan satu angka.
3. Pembanding "aturan sederhana" tanpa model: skor kata kunci pada judul+ringkasan.

Semua label masih berasal dari aturan kata kunci, sehingga hasil ini hanya mengukur
konsistensi terhadap aturan tersebut, bukan akurasi terhadap penilaian manusia.
"""
import json
import os
import re

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score
from sklearn.model_selection import GroupKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE_DIR, "data", "labeled_news.csv")
OUT = os.path.join(BASE_DIR, "models", "sensitivity.json")

THREAT_KW = ["rusak", "kerusakan", "limbah", "abrasi", "tebang", "penebangan", "ilegal", "terancam", "kritis"]
RESTOR_KW = ["tanam", "bibit", "rehabilitasi", "restorasi", "konservasi", "lestari", "pulih", "pemulihan"]

df = pd.read_csv(DATA)
X = df["clean_text"].astype(str).tolist()
y = df["label"].astype(int).to_numpy()

# Kelompokkan berita yang kemungkinan membahas kejadian sama: 35 karakter awal judul.
groups = df["title"].str.lower().str[:35].factorize()[0]

pipe = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=2, max_df=0.85)),
    ("clf", LinearSVC(C=0.5, class_weight="balanced", random_state=42, max_iter=5000)),
])

group_cv = cross_val_score(pipe, X, y, cv=GroupKFold(n_splits=5), groups=groups, scoring="accuracy")

split_acc = []
for seed in range(10):
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=seed, stratify=y)
    pipe.fit(Xtr, ytr)
    split_acc.append(float(accuracy_score(yte, pipe.predict(Xte))))


def rule_label(row):
    text = f"{row['title']} {row['summary']}".lower()
    ts = sum(1 for k in THREAT_KW if k in text)
    rs = sum(1 for k in RESTOR_KW if k in text)
    if ts > rs:
        return 1
    if rs > ts:
        return 0
    return -1


rule_pred = df.apply(rule_label, axis=1).to_numpy()
mask = rule_pred != -1
rule_acc = float(accuracy_score(y[mask], rule_pred[mask]))

result = {
    "note": "Label tetap otomatis dari kata kunci; angka ini bukan akurasi terhadap penilaian manusia.",
    "n_articles": int(len(df)),
    "n_test_single_split": 62,
    "group_kfold_accuracy": round(float(group_cv.mean()) * 100, 2),
    "group_kfold_folds": [round(float(v) * 100, 2) for v in group_cv],
    "random_split_accuracy_mean": round(float(np.mean(split_acc)) * 100, 2),
    "random_split_accuracy_std": round(float(np.std(split_acc)) * 100, 2),
    "random_split_accuracy_min": round(min(split_acc) * 100, 2),
    "random_split_accuracy_max": round(max(split_acc) * 100, 2),
    "keyword_rule_accuracy": round(rule_acc * 100, 2),
    "keyword_rule_coverage": int(mask.sum()),
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2, ensure_ascii=False)
print(json.dumps(result, indent=2, ensure_ascii=False))
