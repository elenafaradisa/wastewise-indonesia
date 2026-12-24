import plotly.express as px
import streamlit as st
from data_access import gold
from components import (plot, gaya, setup, kartu, section, kpi_row, tabel, peringatan, cara_membaca, batasan, footer, num, PALET)

setup("Tipologi", "🧩", "ANALISIS · PENGELOMPOKAN DAERAH",
      "Lihat kabupaten/kota yang memiliki karakteristik sampah serupa. Ini pengelompokan deskriptif, bukan penilaian.")
ch, cp, ce, cs, dw = (gold("cluster_hasil"), gold("cluster_profil"), gold("cluster_evaluasi"),
                      gold("cluster_sensitivitas"), gold("dim_wilayah"))
n_k, n_all = ch.id_kabkota.nunique(), dw.id_kabkota.nunique()
t = ce[ce.terpilih].iloc[0]
kpi_row([("Dikelompokkan", num(n_k, 0), "kabupaten/kota", "category", "cobalt"),
         ("Belum dikelompokkan", num(n_all - n_k, 0), f"dari {num(n_all, 0)} daerah", "hourglass_empty", "apricot"),
         ("Jumlah kelompok", num(t.k, 0), "terpilih (K-Means)", "target", "lavender"),
         ("Silhouette", num(t.silhouette, 3), str(t.kategori_silhouette).split(" (")[0], "straighten", "teal")])
peringatan("**Pengelompokan deskriptif.** Kelompok ini ringkasan kemiripan data, bukan rekomendasi, dan tidak dipakai untuk saran tindakan.")

nama = ch.drop_duplicates("klaster").set_index("klaster").nama_klaster
with kartu():
    section("Peta kelompok daerah", f"n = {num(n_k, 0)} daerah")
    d = ch.assign(Kelompok=ch.nama_klaster)
    fig = px.scatter(d, x="pca_1", y="pca_2", color="Kelompok", color_discrete_sequence=PALET, hover_name="kabkota",
                     hover_data={"provinsi": True, "pca_1": False, "pca_2": False, "Kelompok": False})
    fig.update_xaxes(title="Komponen utama 1"); fig.update_yaxes(title="Komponen utama 2")
    gaya(fig, 540).update_layout(legend=dict(orientation="v", y=-0.18, x=0, yanchor="top", title=None))   # nama kelompok panjang
    plot(fig)
    st.caption("Sumbu hanya untuk gambar sebaran, bukan indikator. Jarak dua titik menunjukkan kemiripan; kelompok saling tumpang tindih.")

with kartu():
    section("Ciri tiap kelompok (nilai tengah)", f"{len(cp)} kelompok")
    p = cp.assign(Kelompok=cp.klaster.map(nama))
    p = p[["klaster", "Kelompok", "n_daerah", "pct_daerah", "jml_timbulan_harian_median", "persen_kelola_median", "persen_recycling_rate_median"]].rename(columns={
        "klaster": "No.", "n_daerah": "Jumlah daerah", "pct_daerah": "% daerah", "jml_timbulan_harian_median": "Timbulan harian (ton)",
        "persen_kelola_median": "% terkelola", "persen_recycling_rate_median": "% daur ulang"})
    tabel(p, {"Jumlah daerah": 0, "% daerah": 1, "Timbulan harian (ton)": 1, "% terkelola": 1, "% daur ulang": 1})

with kartu():
    section("Evaluasi pengelompokan", "K-Means dan Ward")
    st.write(f"Terpilih **{int(t.k)} kelompok**. Silhouette {num(t.silhouette, 3)}: *{t.kategori_silhouette}*. "
             f"Kemiripan K-Means dengan Ward (ARI) {num(t.ari_kmeans_ward, 3)}.")
    e = ce[["k", "silhouette", "ukuran_min_pct", "ari_boot_median", "ari_kmeans_ward", "terpilih"]].rename(columns={
        "k": "Jumlah kelompok", "silhouette": "Silhouette", "ukuran_min_pct": "Kelompok terkecil (%)", "ari_boot_median": "ARI bootstrap (median)",
        "ari_kmeans_ward": "ARI K-Means vs Ward", "terpilih": "Terpilih"})
    tabel(e, {"Jumlah kelompok": 0, "Silhouette": 3, "Kelompok terkecil (%)": 1, "ARI bootstrap (median)": 3, "ARI K-Means vs Ward": 3})
    st.caption("ARI mendekati 1 = hasil dua metode atau dua pengulangan makin mirip.")
    st.markdown("**Uji kepekaan** (seberapa berubah kelompok jika metode diubah sedikit)")
    s = cs.rename(columns={"variasi": "Variasi", "n_daerah": "n daerah", "n_bersama_dgn_utama": "n sama dengan utama",
                           "silhouette": "Silhouette", "ari_vs_utama": "ARI vs utama"})
    tabel(s, {"n daerah": 0, "n sama dengan utama": 0, "Silhouette": 3, "ARI vs utama": 3})

cara_membaca("Kelompok hanya merangkum daerah yang mirip dalam data. Tidak ada saran tindakan yang diturunkan dari kelompok ini, "
             "dan hasilnya tidak untuk menilai baik-buruknya suatu daerah. Daerah tanpa komposisi sampah yang valid belum dikelompokkan.")
batasan(); footer()