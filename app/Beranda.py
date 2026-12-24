import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from data_access import gold
from components import (setup, kartu, section, kpi_row, filter_panel, info, batasan, footer, plot, num, TIDAK_ADA, BIRU, ORANYE, SKALA)

setup("Memahami kondisi sampah Indonesia.", "♻️", "RINGKASAN NASIONAL",
      "Jelajahi data pengelolaan sampah kabupaten/kota berdasarkan data SIPSN KLHK 2020–2024.", hero=True)
nas = gold("agg_nasional_tahun").sort_values("tahun")
cak = gold("cakupan_data")
terbaru = int(nas["tahun"].max())

with filter_panel():
    c = st.columns([1, 3])
    tahun = c[0].selectbox("Tahun data", sorted(nas["tahun"], reverse=True), index=0)
    c[1].markdown(f'<div class="cap" style="padding-top:1.6rem">Angka di kartu dan grafik menyoroti tahun {tahun}.</div>', unsafe_allow_html=True)
r = nas[nas["tahun"] == tahun].iloc[0]
kpi_row([("Timbulan sampah", num(r.timbulan_juta_ton), "juta ton, dari daerah yang melapor", "scale", "cobalt"),
         ("Daerah melapor", num(r.n_daerah_melapor, 0), "kabupaten/kota ada di data", "location_on", "apricot"),
         ("Tahun data terbaru", terbaru, "data SIPSN tersedia", "calendar_month", "lavender"),
         ("Panel tetap", num(r.dalam_panel_tetap, 0), "daerah melapor di 5 tahun", "inventory_2", "teal")])

c1, c2 = st.columns([3, 2])
with c1, kartu():
    section("Timbulan sampah nasional", "n daerah", "Total tiap tahun dari daerah yang melapor pada tahun itu.")
    d = nas.assign(th=nas.tahun.astype(str))
    fig = go.Figure()
    for nama, warna, mask in [(f"Tahun {tahun} (dipilih)", ORANYE, d.tahun == tahun), ("Tahun lain", BIRU, d.tahun != tahun)]:
        x = d[mask]
        fig.add_bar(x=x.th, y=x.timbulan_juta_ton, name=nama, marker_color=warna,
                    text=[f"{num(v)}<br>n={num(n, 0)}" for v, n in zip(x.timbulan_juta_ton, x.n_daerah_melapor)], textposition="outside",
                    hovertemplate="%{x}: %{y:,.2f} juta ton<extra></extra>")
    if "2023" in d.th.tolist():
        fig.add_vline(x=d.th.tolist().index("2023") - 0.5, line_dash="dash", line_color="grey",
                      annotation_text="perubahan struktur data", annotation_position="top")
    fig.update_xaxes(categoryorder="array", categoryarray=d.th.tolist())   # urut tahun, bukan urutan trace
    fig.update_yaxes(title="juta ton", rangemode="tozero")
    fig.update_layout(barmode="overlay", legend=dict(orientation="h", y=-0.15, x=0))
    plot(fig, 400)
    st.caption("n = jumlah daerah yang ada di data tiap tahun. Timbulan dapat berupa estimasi daerah. "
               "Total antartahun tidak dibandingkan langsung karena cakupan berubah.")
with c2, kartu():
    section("Cara membaca grafik ini")
    st.markdown("- **Tinggi batang** = total timbulan dari daerah yang melapor pada tahun itu.\n"
                "- **n** = jumlah daerah yang melapor. Tahun dengan n lebih besar otomatis punya total lebih besar, "
                "jadi batang antartahun **bukan** ukuran naik-turunnya sampah.\n"
                "- **Garis putus-putus 2023** = struktur data berubah, bukan perbandingan kinerja.")

with kartu():
    section("Cakupan pelaporan provinsi", f"{cak.provinsi.nunique()} provinsi",
            f"Persen daerah di tiap provinsi yang ada di data SIPSN. Penyebut {num(gold('dim_wilayah').id_kabkota.nunique(), 0)} wilayah yang pernah muncul di data 2020–2024.")
    pv = cak.pivot_table(index="provinsi", columns="tahun", values="pct_capaian_dari_dim", aggfunc="first")
    pv = pv.reindex(columns=sorted(cak.tahun.unique()))
    fig = px.imshow(pv, aspect="auto", color_continuous_scale=SKALA, zmin=0, zmax=100, labels=dict(color="% daerah"))
    fig.update_traces(hovertemplate="%{y}, %{x}: %{z:.1f}% daerah ada di data<extra></extra>", xgap=2, ygap=2)
    fig.update_xaxes(type="category", side="top", title=None, tickangle=0)
    fig.update_yaxes(title=None, dtick=1)
    fig.update_layout(coloraxis_colorbar=dict(title="% daerah", len=0.5, thickness=12))
    plot(fig, max(520, 22 * len(pv) + 90))
    st.caption(f"Semakin gelap = semakin banyak daerah provinsi itu yang ada di data. Sel kosong = {TIDAK_ADA}, bukan nol.")

section("Jelajahi data lebih lanjut")
hal = [("pages/1_Peringkat.py", "Peringkat", "Bagaimana daerah dibandingkan?", ":material/emoji_events:"),
       ("pages/2_Rapor_Kota_Saya.py", "Rapor Kota Saya", "Bagaimana kondisi kotaku?", ":material/location_on:"),
       ("pages/3_Kualitas_Data.py", "Kualitas Data", "Seberapa lengkap datanya?", ":material/verified_user:"),
       ("pages/4_Tren.py", "Tren", "Bagaimana perkembangan data?", ":material/trending_up:"),
       ("pages/5_Tipologi.py", "Tipologi", "Daerah mana yang serupa?", ":material/widgets:"),
       ("pages/6_Skenario.py", "Skenario", "Bagaimana potensi pengurangan?", ":material/tune:"),
       ("pages/7_Prediksi.py", "Prediksi", "Apa yang berkaitan dengan pengelolaan?", ":material/psychology:")]
cols = st.columns(4)
for i, (p, nama, tanya, ik) in enumerate(hal):
    with cols[i % 4], kartu():
        st.page_link(p, label=f"**{nama}**", icon=ik, width="stretch")
        st.caption(tanya)
info("Cara membaca data", "Cakupan pelaporan dapat bervariasi antar tahun dan antar daerah. Sejak 2023 struktur data berubah, "
     "dan tanpa data berarti tidak ada di data SIPSN, bukan nol.")
batasan(); footer()