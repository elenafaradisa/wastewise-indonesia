import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from data_access import gold
from components import (intinya, LAMA, BARU, plot, setup, kartu, section, kpi_row, filter_panel, tabel, badge, cara_membaca, batasan, footer,
                        num, persen, TIDAK_ADA, JENIS, BIRU, ORANYE)

setup("Rapor Kota Saya", "📍", "ANALISIS · PROFIL DAERAH",
      "Lihat kondisi pengelolaan sampah di kabupaten/kota pilihanmu berdasarkan data terakhir yang tersedia.")
pf, sw, fc = gold("profil_kabkota_terbaru"), gold("status_data_wilayah"), gold("fact_capaian")

with filter_panel():
    c = st.columns(2)
    prov = c[0].selectbox("Provinsi", sorted(pf.provinsi.dropna().unique()))
    sub = pf[pf.provinsi == prov].sort_values("kabkota")
    kab = c[1].selectbox("Kabupaten/Kota", sub.kabkota)
r = sub[sub.kabkota == kab].iloc[0]
tt = r.tahun_terbaru
lengkap = str(r.status_rapor) == "lengkap"
st.markdown(f"### {kab}, {prov}")
st.markdown(badge(f"Status rapor: {str(r.status_rapor).replace('_', ' ')}", "teal" if lengkap else "apricot") + " "
            + badge(f"Data terakhir: tahun {int(tt)}" if pd.notna(tt) else f"Capaian: {TIDAK_ADA}", "cobalt"), unsafe_allow_html=True)
if pd.notna(r.tahun_tidak_ada_di_data) and str(r.tahun_tidak_ada_di_data):
    st.caption(f"Tahun yang {TIDAK_ADA}: {str(r.tahun_tidak_ada_di_data).replace(';', ', ')}")
st.write("")

kpi_row([("Timbulan harian", f"{num(r.jml_timbulan_harian, 1)} ton" if pd.notna(r.jml_timbulan_harian) else TIDAK_ADA, "dapat berupa estimasi daerah", "scale", "cobalt"),
         ("Terkelola", persen(r.persen_kelola), "dari timbulan", "recycling", "teal"),
         ("Daur ulang", persen(r.persen_recycling_rate), "recycling rate", "autorenew", "lavender"),
         ("Peringkat di provinsi", f"{num(r.peringkat_prov_persen_kelola, 0)} dari {num(r.n_provinsi, 0)}" if pd.notna(r.peringkat_prov_persen_kelola) else TIDAK_ADA,
          "persen terkelola", "military_tech", "apricot")])
if pd.notna(r.persen_kelola) and r.persen_kelola == 0:
    st.markdown('<div class="banner warn">Persen terkelola 0 belum tentu nol nyata.</div>', unsafe_allow_html=True)
if pd.notna(r.peringkat_persen_kelola):
    st.caption(f"Peringkat nasional {num(r.peringkat_persen_kelola, 0)} dari {num(r.n_nasional, 0)} daerah (tahun {int(tt)}). "
               f"Rata-rata berbobot provinsi: {persen(r.prov_kelola_berbobot_pct)} (n={num(r.prov_n_melapor, 0)} daerah melapor).")

c1, c2 = st.columns([3, 2])
with c1, kartu():
    section("Komposisi sampah", "1 daerah", "Berapa persen tiap jenis sampah dari seluruh sampah di daerah ini.")
    if pd.notna(r.komposisi_jumlah):
        v = [r[j] for j in JENIS]
        urut = sorted(JENIS, key=lambda j: r[j])
        intinya(f"Jenis sampah terbanyak di {kab} adalah **{str(r.jenis_dominan).lower()}** ({persen(r.jenis_dominan_pct)} dari seluruh sampah).")
        fig = go.Figure()
        for nama, warna, ada in [("Jenis terbanyak", ORANYE, lambda j: j == r.jenis_dominan), ("Jenis lain", BIRU, lambda j: j != r.jenis_dominan)]:
            js = [j for j in JENIS if ada(j)]
            fig.add_bar(x=[r[j] for j in js], y=js, orientation="h", name=nama, marker_color=warna,
                        text=[f"{num(r[j], 1)}%" for j in js], textposition="outside", hovertemplate="%{y}: %{x:.1f}%<extra></extra>")
        fig.update_layout(barmode="overlay"); fig.update_yaxes(categoryorder="array", categoryarray=urut)
        fig.update_xaxes(title="% dari timbulan", range=[0, max(v) * 1.2])
        plot(fig, 360)
        st.caption(f"Data komposisi tahun {int(r.tahun_komposisi_valid)}. Jenis dominan: {r.jenis_dominan} ({persen(r.jenis_dominan_pct)}).")
    else:
        st.info("Komposisi tidak tersedia (" + TIDAK_ADA + ").")
with c2, kartu():
    section("Capaian terkelola per tahun", "1 daerah", "Persen sampah terkelola di daerah ini, tiap tahun.")
    f = fc[fc.id_kabkota == r.id_kabkota].set_index("tahun")
    ada = sorted(int(t) for t in f.index)
    intinya(f"Data capaian tersedia untuk **{len(ada)} dari 5 tahun**" + (f"; tahun terakhir ({ada[-1]}) {persen(f.persen_kelola[ada[-1]])} terkelola." if ada else "."))
    th = [int(t) for t in sorted(fc.tahun.unique())]
    y = [f.persen_kelola.get(t) if t in f.index else None for t in th]
    fig = go.Figure()
    for nama, warna, ada in [("2020–2022 (definisi lama)", LAMA, lambda t: t < 2023), ("2023–2024 (definisi baru)", BARU, lambda t: t >= 2023)]:
        ts = [t for t in th if ada(t) and t in f.index]
        fig.add_bar(x=[str(t) for t in ts], y=[f.persen_kelola[t] for t in ts], name=nama, marker_color=warna,
                    hovertemplate="%{x}: %{y:.1f}%<extra></extra>")
    fig.update_xaxes(categoryorder="array", categoryarray=[str(t) for t in th])
    if 2023 in th:
        fig.add_vline(x=th.index(2023) - 0.5, line_dash="dash", line_color="grey", annotation_text="perubahan struktur data", annotation_position="top")
    fig.update_yaxes(title="% terkelola", rangemode="tozero")
    plot(fig, 360)
    st.caption(f"Tahun tanpa batang = {TIDAK_ADA}. Biru (2020–2022) dan ungu (2023–2024) memakai definisi data berbeda, jadi tinggi batangnya tidak dibandingkan langsung.")

with kartu():
    section("Ketersediaan data per tahun")
    s = sw[sw.id_kabkota == r.id_kabkota].sort_values("tahun")
    s = s.assign(Capaian=s.status_lapor.str.replace("_", " ").replace({"tidak ada di data": TIDAK_ADA}), Komposisi=s.status_komposisi.str.replace("_", " "))
    tabel(s[["tahun", "Capaian", "Komposisi"]].rename(columns={"tahun": "Tahun"}))
    st.caption("Dari 25 file SIPSN tidak bisa dibedakan 'belum melapor' dari 'tidak dipublikasikan'.")

with kartu():
    section("Pengelompokan dan saran umum")
    st.write(f"Kelompok (pengelompokan deskriptif): **{r.nama_klaster}**" if pd.notna(r.nama_klaster) else "Daerah ini **belum dikelompokkan** (pengelompokan hanya memakai daerah dengan data capaian dan komposisi valid tahun 2024).")
    if pd.notna(r.jenis_dominan):
        st.write(f"Karena jenis sampah terbanyak adalah **{str(r.jenis_dominan).lower()}**, daerah dengan komposisi serupa biasanya "
                 "mulai dari pemilahan jenis tersebut di sumbernya.")
        st.caption("Ini saran umum, bukan hasil yang dijamin.")
    st.caption("Saran tidak berasal dari kelompok daerah dan tidak mengklaim hasil.")

cara_membaca("Rapor memakai data terakhir yang tersedia untuk tiap daerah, jadi tahunnya bisa berbeda antardaerah. "
             "Data kosong berarti tidak ada di data SIPSN, bukan nol.")
batasan(); footer()