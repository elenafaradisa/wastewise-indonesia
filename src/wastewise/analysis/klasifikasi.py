"""Klasifikasi tingkat pengelolaan sampah (supervised learning).

Pertanyaan: dari karakteristik daerah (timbulan, komposisi, jenis daerah, wilayah, luas, RTH), seberapa
baik model membedakan daerah dengan persen terkelola tinggi dan rendah? Fitur apa yang paling berkaitan?

Aturan (docs/keputusan.md bagian 7, revisi 2026-12-21):
- Data 2023-2024 saja (satu rezim definisi), daerah dengan Capaian dan Komposisi valid.
- Target: 1 = persen_kelola >= median tahun itu (di data model), 0 = di bawahnya.
- Model utama ditetapkan sebelum melihat skor: Random Forest TANPA fitur TPA.
  Pembanding: Logistic Regression, baseline (tebakan kelas terbanyak), dan Random Forest DENGAN porsi TPA
  sanitary (kemungkinan kebocoran: TPA sanitary ikut dihitung dalam penanganan = bagian persen terkelola).
- Validasi: StratifiedGroupKFold 5 lipatan, kelompok = id_kabkota (daerah yang sama tidak pernah ada di
  data latih dan uji sekaligus). Metrik: AUC, F1, akurasi.
- Kepentingan fitur: permutation importance (penurunan AUC) pada data uji tiap lipatan, dirata-rata.
- Hasil dibaca sebagai asosiasi, bukan sebab-akibat.

Output (data/gold): klasifikasi_data, klasifikasi_evaluasi, klasifikasi_fitur.
Jalankan dari root repo: python src/wastewise/analysis/klasifikasi.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from common import GOLD, cek, load_capaian, load_cfg, save
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

JENIS = ["Sisa Makanan", "Kayu Ranting", "Kertas/Karton", "Plastik", "Logam",
         "Kain", "Karet/Kulit", "Kaca", "Lainnya"]
JAWA = {"DKI Jakarta", "Jawa Barat", "Jawa Tengah", "DI Yogyakarta", "Jawa Timur", "Banten"}
FITUR_UTAMA = ["log_timbulan_harian", "kota", "jawa", "log_luas_wilayah", "persen_luas_rth", *JENIS]
FITUR_TPA = [*FITUR_UTAMA, "porsi_tpa_sanitary"]
LABEL = {
    "log_timbulan_harian": "Jumlah sampah per hari", "kota": "Kota (bukan kabupaten)",
    "jawa": "Berada di Pulau Jawa", "log_luas_wilayah": "Luas wilayah", "persen_luas_rth": "Persen ruang terbuka hijau",
    "porsi_tpa_sanitary": "Porsi TPA sanitary", **{j: f"Komposisi: {j}" for j in JENIS},
}


def build_data(tahun: list[int]) -> pd.DataFrame:
    """Gabungkan Capaian + Komposisi valid + RTH valid; susun fitur dan target."""
    cap = load_capaian()
    tpa = pd.read_csv(GOLD / "fact_capaian.csv",
                      usecols=["id_kabkota", "tahun", "jml_sampah_tpa_sanitary_control", "jml_sampah_tpa_open_dumping"])
    kom = pd.read_csv(GOLD / "fact_komposisi.csv", usecols=["id_kabkota", "tahun", *JENIS])
    rth = pd.read_csv(GOLD / "fact_rth.csv", usecols=["id_kabkota", "tahun", "luas_wa_kab_kota", "persen_luas_rth", "rth_valid"])
    rth.loc[~rth["rth_valid"].astype(bool), "persen_luas_rth"] = np.nan   # RTH tidak valid -> tidak dipakai

    d = (cap[cap["tahun"].isin(tahun) & cap["persen_kelola"].notna()]
         .merge(tpa, on=["id_kabkota", "tahun"], how="left", validate="1:1")
         .merge(kom, on=["id_kabkota", "tahun"], how="inner", validate="1:1")
         .merge(rth.drop(columns="rth_valid"), on=["id_kabkota", "tahun"], how="left", validate="1:1"))
    d["log_timbulan_harian"] = np.log1p(d["jml_timbulan_harian"])
    d["kota"] = d["kabkota"].str.startswith("Kota").astype(int)
    d["jawa"] = d["provinsi"].isin(JAWA).astype(int)
    d["log_luas_wilayah"] = np.log1p(d["luas_wa_kab_kota"])
    s, o = d["jml_sampah_tpa_sanitary_control"].fillna(0), d["jml_sampah_tpa_open_dumping"].fillna(0)
    d["porsi_tpa_sanitary"] = np.where(s + o > 0, s / (s + o), np.nan)
    d["median_tahun"] = d.groupby("tahun")["persen_kelola"].transform("median")
    d["kelas_aktual"] = (d["persen_kelola"] >= d["median_tahun"]).astype(int)
    return d.sort_values(["tahun", "id_kabkota"]).reset_index(drop=True)


def models(seed: int, p: dict) -> dict:
    """Model yang dievaluasi. Nilai kosong diisi median di dalam pipeline (+ penanda kosong)."""
    imp = lambda: SimpleImputer(strategy="median", add_indicator=True)
    rf = lambda: RandomForestClassifier(n_estimators=p["n_estimators"], min_samples_leaf=p["min_samples_leaf"],
                                        random_state=seed, n_jobs=-1)
    return {
        ("random_forest", "tanpa_tpa", "utama"): (make_pipeline(imp(), rf()), FITUR_UTAMA),
        ("logistic_regression", "tanpa_tpa", "pembanding"):
            (make_pipeline(imp(), StandardScaler(), LogisticRegression(max_iter=2000)), FITUR_UTAMA),
        ("baseline_kelas_terbanyak", "tanpa_tpa", "baseline"): (make_pipeline(imp(), DummyClassifier()), FITUR_UTAMA),
        ("random_forest", "dengan_porsi_tpa", "pembanding (kemungkinan kebocoran)"): (make_pipeline(imp(), rf()), FITUR_TPA),
    }


def run() -> None:
    c = load_cfg()
    p, seed = c["klasifikasi"], c["klasifikasi"]["seed"]
    d = build_data(p["tahun"])
    y, grp = d["kelas_aktual"].to_numpy(), d["id_kabkota"].to_numpy()
    cv = StratifiedGroupKFold(n_splits=p["n_fold"], shuffle=True, random_state=seed)
    folds = list(cv.split(d, y, grp))

    evals, imps = [], []
    for (nama, set_fitur, peran), (model, fitur) in models(seed, p).items():
        X = d[fitur]
        oof = np.zeros(len(d))
        auc, f1, acc = [], [], []
        for i, (tr, te) in enumerate(folds):
            m = model.fit(X.iloc[tr], y[tr])
            prob = m.predict_proba(X.iloc[te])[:, 1]
            oof[te] = prob
            pred = (prob >= 0.5).astype(int)
            auc.append(roc_auc_score(y[te], prob)); f1.append(f1_score(y[te], pred, zero_division=0))
            acc.append(accuracy_score(y[te], pred))
            if peran == "utama":
                pi = permutation_importance(m, X.iloc[te], y[te], scoring="roc_auc",
                                            n_repeats=p["n_repeats_permutasi"], random_state=seed + i)
                imps.append(pd.Series(pi.importances_mean, index=fitur))
        evals.append({"model": nama, "set_fitur": set_fitur, "peran": peran, "n_fitur": len(fitur),
                      "auc_mean": np.mean(auc), "auc_sd": np.std(auc), "f1_mean": np.mean(f1),
                      "akurasi_mean": np.mean(acc), "n_baris": len(d), "n_daerah": d["id_kabkota"].nunique(),
                      "n_fold": p["n_fold"]})
        if peran == "utama":
            d["prob_tinggi"] = oof
    ev = pd.DataFrame(evals)

    d["kelas_prediksi"] = (d["prob_tinggi"] >= 0.5).astype(int)
    d["prediksi_benar"] = d["kelas_prediksi"] == d["kelas_aktual"]
    keep = ["id_kabkota", "provinsi", "kabkota", "tahun", "persen_kelola", "median_tahun", "kelas_aktual",
            "jml_timbulan_harian", "luas_wa_kab_kota", *FITUR_TPA, "prob_tinggi", "kelas_prediksi", "prediksi_benar"]
    data = d[keep]

    imp = pd.concat(imps, axis=1)
    fit = pd.DataFrame({"fitur": FITUR_UTAMA, "label": [LABEL[f] for f in FITUR_UTAMA],
                        "kepentingan_mean": imp.mean(axis=1).to_numpy(), "kepentingan_sd": imp.std(axis=1).to_numpy(),
                        "median_tinggi": [d.loc[d.kelas_aktual == 1, f].median() for f in FITUR_UTAMA],
                        "median_rendah": [d.loc[d.kelas_aktual == 0, f].median() for f in FITUR_UTAMA]})
    fit = fit.sort_values("kepentingan_mean", ascending=False).reset_index(drop=True)
    fit.insert(0, "peringkat", range(1, len(fit) + 1))

    save(data, "klasifikasi_data"); save(ev, "klasifikasi_evaluasi"); save(fit, "klasifikasi_fitur")

    print("\nPemeriksaan:")
    cek("baris data model", len(d), p["cek_n_baris"])
    cek("daerah unik", d["id_kabkota"].nunique(), p["cek_n_daerah"])
    cek("kelas seimbang (selisih <= 2)", abs(int(y.sum()) - int((1 - y).sum())) <= 2, True)
    utama, base = ev[ev.peran == "utama"].iloc[0], ev[ev.peran == "baseline"].iloc[0]
    cek("model utama lebih baik dari baseline (AUC)", bool(utama.auc_mean > base.auc_mean), True)
    print("\nEvaluasi (validasi silang per daerah):")
    print(ev[["model", "set_fitur", "peran", "auc_mean", "auc_sd", "f1_mean", "akurasi_mean"]].round(3).to_string(index=False))
    print("\nFitur terpenting (model utama, penurunan AUC):")
    print(fit[["peringkat", "label", "kepentingan_mean", "kepentingan_sd"]].head(6).round(4).to_string(index=False))


if __name__ == "__main__":
    run()