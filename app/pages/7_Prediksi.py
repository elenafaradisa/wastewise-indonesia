import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from components import (
    ABU,
    BIRU,
    JENIS,
    ORANYE,
    batasan,
    cara_membaca,
    filter_panel,
    footer,
    gaya,
    info,
    kartu,
    kosong,
    kpi_row,
    num,
    peringatan,
    persen,
    section,
    setup,
    tabel,
    unduh,
)
from data_access import gold
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline

setup("Prediksi Tingkat Pengelolaan", "🤖", "ANALISIS · MACHINE LEARNING",
      "Model Random Forest memperkirakan apakah pengelolaan sampah suatu daerah cenderung tinggi atau rendah "
      "dari karakteristik daerahnya.")
dt, ev, ft = gold("klasifikasi_data"), gold("klasifikasi_evaluasi"), gold("klasifikasi_fitur")
FITUR = list(ft.sort_values("peringkat").fitur)               # 14 fitur model utama (tanpa TPA)
FITUR = [f for f in ["log_timbulan_harian", "kota", "jawa", "log_luas_wilayah", "persen_luas_rth", *JENIS] if f in FITUR]
utama, base = ev[ev.peran == "utama"].iloc[0], ev[ev.peran == "baseline"].iloc[0]
NAMA_MODEL = {"random_forest": "Random Forest", "logistic_regression": "Logistic Regression",
              "baseline_kelas_terbanyak": "Baseline (tebak kelas terbanyak)"}

kpi_row([("Kemampuan model (AUC)", num(utama.auc_mean, 2), f"tebakan acak = {num(base.auc_mean, 2)}", "🎯", "cobalt"),
         ("Tebakan tepat", persen(100 * utama.akurasi_mean, 0), "pada daerah yang tidak dipakai melatih", "✅", "teal"),
         ("Data model", f"{num(utama.n_daerah, 0)} daerah", f"{num(utama.n_baris, 0)} baris, 2023–2024", "📍", "apricot"),
         ("Batas tinggi/rendah", "median", "persen terkelola tiap tahun", "⚖️", "lavender")])
peringatan("**Asosiasi, bukan sebab-akibat.** Model menunjukkan karakteristik yang berkaitan dengan pengelolaan tinggi "
           "atau rendah. Model tidak dipakai untuk menilai daerah atau memberi rekomendasi.")


@st.cache_resource
def latih(data: pd.DataFrame):
    """Model utama dilatih ulang dari tabel gold (parameter sama dengan config/settings.yaml, blok klasifikasi)."""
    m = make_pipeline(SimpleImputer(strategy="median", add_indicator=True),
                      RandomForestClassifier(n_estimators=500, min_samples_leaf=5, random_state=42, n_jobs=-1))
    return m.fit(data[FITUR], data["kelas_aktual"])


model = latih(dt)

# ---- 1. Coba sendiri ----
with kartu():
    section("Coba sendiri", sub="Pilih daerah sebagai titik awal, lalu ubah karakteristiknya untuk melihat perubahan perkiraan.")
    ref = dt.sort_values("tahun").drop_duplicates("id_kabkota", keep="last")
    pilihan = ["Nilai tengah semua daerah"] + sorted(ref.kabkota + " (" + ref.provinsi + ")")
    awal = st.selectbox("Titik awal", pilihan)
    if awal == pilihan[0]:
        b = dt[FITUR + ["jml_timbulan_harian", "luas_wa_kab_kota"]].median(numeric_only=True)
    else:
        b = ref[(ref.kabkota + " (" + ref.provinsi + ")") == awal].iloc[0]
    c = st.columns(3)
    kota = c[0].radio("Jenis daerah", ["Kabupaten", "Kota"], index=int(b.kota >= 0.5), horizontal=True)
    jawa = c[1].radio("Pulau Jawa", ["Bukan Jawa", "Jawa"], index=int(b.jawa >= 0.5), horizontal=True)
    timb = c[2].number_input("Sampah per hari (ton)", 0.0, 20000.0, float(round(b.jml_timbulan_harian, 1)), step=10.0)
    c = st.columns(3)
    rth_ada = c[0].toggle("Ada data RTH", value=bool(pd.notna(b.persen_luas_rth)))
    rth = c[0].number_input("Persen ruang terbuka hijau (%)", 0.0, 100.0,
                            float(round(b.persen_luas_rth, 2)) if pd.notna(b.persen_luas_rth) else 0.5,
                            step=0.1, disabled=not rth_ada)
    luas_ada = c[1].toggle("Ada data luas wilayah", value=bool(pd.notna(b.luas_wa_kab_kota)))
    luas = c[1].number_input("Luas wilayah", 0.0, 50000.0,
                             float(round(b.luas_wa_kab_kota, 0)) if pd.notna(b.luas_wa_kab_kota) else 1500.0,
                             step=50.0, disabled=not luas_ada, help="Satuan dari SIPSN, diduga km² (belum dikonfirmasi).")
    sm = c[2].slider("Sisa makanan (% komposisi)", 0.0, 100.0, float(round(b["Sisa Makanan"], 1)))
    pl = c[2].slider("Plastik (% komposisi)", 0.0, 100.0, float(round(b["Plastik"], 1)))

    x = {f: b[f] for f in FITUR}
    x.update({"kota": int(kota == "Kota"), "jawa": int(jawa == "Jawa"), "log_timbulan_harian": np.log1p(timb),
              "persen_luas_rth": rth if rth_ada else np.nan, "log_luas_wilayah": np.log1p(luas) if luas_ada else np.nan,
              "Sisa Makanan": sm, "Plastik": pl})
    p = float(model.predict_proba(pd.DataFrame([x])[FITUR])[0, 1])
    kelas = "cenderung TINGGI" if p >= 0.5 else "cenderung RENDAH"
    fig = go.Figure(go.Bar(x=[p * 100], y=[""], orientation="h", marker_color=BIRU if p >= 0.5 else ORANYE,
                           text=[f"{num(p * 100, 0)}%"], textposition="inside", hoverinfo="skip"))
    fig.add_vline(x=50, line_dash="dot", line_color=ABU, annotation_text="batas 50%", annotation_position="top")
    fig.update_xaxes(range=[0, 100], title="Peluang tergolong pengelolaan tinggi (%)")
    st.markdown(f"**Perkiraan model: pengelolaan {kelas}** (peluang tinggi {num(p * 100, 0)}%).")
    st.plotly_chart(gaya(fig, 170), width="stretch", config={"displayModeBar": False})
    st.caption("Jenis sampah lain mengikuti titik awal. Komposisi tidak dinormalkan ke 100%. "
               "Perkiraan hanya berlaku dalam rentang data 2023–2024 yang dipakai melatih model.")

# ---- 2. Faktor ----
with kartu():
    f = ft.sort_values("kepentingan_mean").tail(8)
    section("Karakteristik yang paling berkaitan", "8 teratas dari 14",
            "Seberapa turun kemampuan model (AUC) bila nilai satu karakteristik diacak. Makin panjang, makin berpengaruh.")
    fig = go.Figure(go.Bar(y=f.label, x=f.kepentingan_mean, orientation="h", marker_color=BIRU,
                           error_x={"type": "data", "array": f.kepentingan_sd, "color": ABU},
                           hovertemplate="%{y}: %{x:.3f}<extra></extra>"))
    fig.update_xaxes(title="penurunan AUC")
    st.plotly_chart(gaya(fig, 360), width="stretch", config={"displayModeBar": False})
    rth_kosong = dt.persen_luas_rth.isna()
    info("Catatan RTH", f"Data RTH kosong pada {num(rth_kosong.sum(), 0)} dari {num(len(dt), 0)} baris. Daerah tanpa data RTH "
         f"lebih jarang tergolong tinggi ({persen(100 * dt[rth_kosong].kelas_aktual.mean(), 0)} dibanding "
         f"{persen(100 * dt[~rth_kosong].kelas_aktual.mean(), 0)}). Jadi pengaruh RTH sebagian mencerminkan "
         "**kelengkapan pelaporan daerah**, bukan hanya luas ruang terbuka hijau.")

# ---- 3. Performa ----
with kartu():
    section("Seberapa baik model", f"{int(utama.n_fold)} lipatan, dibagi per daerah",
            "Daerah yang sama tidak pernah dipakai untuk melatih sekaligus menguji.")
    e = ev.assign(Model=ev.model.map(NAMA_MODEL),
                  Fitur=ev.set_fitur.map({"tanpa_tpa": "tanpa TPA", "dengan_porsi_tpa": "dengan porsi TPA"}))
    e = e[["Model", "Fitur", "peran", "auc_mean", "auc_sd", "f1_mean", "akurasi_mean"]].rename(columns={
        "peran": "Peran", "auc_mean": "AUC", "auc_sd": "AUC (simpangan)", "f1_mean": "F1", "akurasi_mean": "Akurasi"})
    tabel(e, {"AUC": 3, "AUC (simpangan)": 3, "F1": 3, "Akurasi": 3})
    st.caption("AUC 0,5 = sama dengan tebakan acak, 1 = sempurna. F1 baseline tinggi semu karena selalu menebak satu kelas. "
               "Model dengan porsi TPA hanya pembanding: sampah ke TPA sanitary ikut dihitung sebagai penanganan, "
               "sehingga fitur itu sebagian sudah berisi jawabannya.")

# ---- 4. Per daerah ----
with filter_panel():
    c = st.columns(2)
    prov = c[0].selectbox("Provinsi", sorted(dt.provinsi.unique()))
    th = c[1].selectbox("Tahun", sorted(dt.tahun.unique()), index=1)
with kartu():
    x = dt[(dt.provinsi == prov) & (dt.tahun == th)].sort_values("prob_tinggi", ascending=False)
    section(f"Hasil model per daerah, {prov} {th}", f"{len(x)} daerah",
            "Peluang dihitung saat daerah itu tidak dipakai melatih model.")
    if x.empty:
        kosong(f"Tidak ada daerah di {prov} tahun {th} dengan data Capaian dan Komposisi valid.")
    else:
        lab = {1: "Tinggi", 0: "Rendah"}
        t = pd.DataFrame({"Kabupaten/kota": x.kabkota, "% terkelola": x.persen_kelola,
                          "Kelas sebenarnya": x.kelas_aktual.map(lab), "Peluang tinggi (%)": 100 * x.prob_tinggi,
                          "Perkiraan model": x.kelas_prediksi.map(lab),
                          "Sesuai": x.prediksi_benar.map({True: "ya", False: "tidak"})})
        tabel(t, {"% terkelola": 1, "Peluang tinggi (%)": 0})
        st.caption(f"Batas kelas tahun {th}: persen terkelola {persen(x.median_tahun.iloc[0])} (median semua daerah di data model).")
    unduh(dt.drop(columns=["porsi_tpa_sanitary"]), "klasifikasi_data")

cara_membaca("Daerah dibagi dua kelas: **tinggi** bila persen terkelolanya di atas median tahun itu, **rendah** bila di bawahnya. "
             "Model hanya memakai data 2023–2024 dan daerah dengan komposisi sampah valid. Kemampuan model sedang "
             f"(AUC {num(utama.auc_mean, 2)}), jadi perkiraan bisa keliru untuk daerah tertentu. Fitur jenis TPA tidak dipakai "
             "pada model utama karena berkaitan langsung dengan cara persen terkelola dihitung.")
batasan(); footer()