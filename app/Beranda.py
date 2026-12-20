import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from data_access import gold
from components import (setup, kartu, section, kpi, info, batasan, footer, gaya, num, TIDAK_ADA, BIRU, ORANYE, SKALA)

setup("Memahami kondisi sampah Indonesia.", "♻️", "RINGKASAN NASIONAL",
      "Jelajahi data pengelolaan sampah kabupaten/kota berdasarkan data SIPSN KLHK 2020–2024.", tab="Beranda", hero=True)
nas = gold("agg_nasional_tahun").sort_values("tahun")
cak = gold("cakupan_data")
terbaru = int(nas["tahun"].max())
_, kt = st.columns([5, 1])
tahun = kt.selectbox("Tahun", sorted(nas["tahun"], reverse=True), index=0, label_visibility="collapsed")
r = nas[nas["tahun"] == tahun].iloc[0]

k = st.columns(4)
with k[0]: kpi("Timbulan sampah", num(r.timbulan_juta_ton), "juta ton", "⚖️", "cobalt")
with k[1]: kpi("Daerah melapor", num(r.n_daerah_melapor, 0), "kabupaten/kota", "📍", "apricot")
with k[2]: kpi("Tahun data terbaru", terbaru, "data SIPSN yang tersedia", "📅", "lavender")
with k[3]: kpi("Panel tetap", num(r.dalam_panel_tetap, 0), "daerah konsisten", "🗄️", "teal")
st.write("")
c1, c2 = st.columns([1, 1])
with c1, kartu():
    section("Timbulan sampah nasional", "n daerah")
    d = nas.assign(th=nas.tahun.astype(str))
    fig = go.Figure(go.Bar(
        x=d.th, y=d.timbulan_juta_ton, marker_color=[ORANYE if t == tahun else BIRU for t in d.tahun],
        text=[f"{num(v)}<br>n={num(n, 0)}" for v, n in zip(d.timbulan_juta_ton, d.n_daerah_melapor)], textposition="outside",
        hovertemplate="%{x}: %{y:,.2f} juta ton<extra></extra>"))
    if "2023" in d.th.tolist():
        fig.add_vline(x=d.th.tolist().index("2023") - 0.5, line_dash="dash", line_color="grey",
                      annotation_text="perubahan struktur data", annotation_position="top")
    fig.update_yaxes(title="juta ton", rangemode="tozero")
    st.plotly_chart(gaya(fig, 440), width="stretch")
    st.caption("n = jumlah daerah yang ada di data tiap tahun. Timbulan dapat berupa estimasi daerah. Total antartahun tidak dibandingkan langsung karena cakupan berubah.")
with c2, kartu():
    section("Cakupan pelaporan provinsi")
    pv = cak.pivot_table(index="provinsi", columns="tahun", values="pct_capaian_dari_dim", aggfunc="first")
    pv = pv.reindex(columns=sorted(cak.tahun.unique()))
    fig = px.imshow(pv, aspect="auto", color_continuous_scale=SKALA, zmin=0, zmax=100, labels=dict(color="% daerah"))
    fig.update_traces(hovertemplate="%{y}, %{x}: %{z:.1f}% daerah ada di data<extra></extra>")
    fig.update_xaxes(type="category", side="top")
    st.plotly_chart(gaya(fig, 440), width="stretch")
    st.caption(f"Warna = persen daerah di provinsi yang ada di data SIPSN ({len(pv)} provinsi; penyebut {num(gold("dim_wilayah").id_kabkota.nunique(), 0)} wilayah yang pernah muncul di data 2020–2024). Sel kosong = {TIDAK_ADA}, bukan nol.")

section("Jelajahi data lebih lanjut")
hal = [("pages/1_Peringkat.py", "Peringkat", "Bagaimana daerah dibandingkan?", ":material/emoji_events:"),
       ("pages/2_Rapor_Kota_Saya.py", "Rapor Kota Saya", "Bagaimana kondisi kotaku?", ":material/location_on:"),
       ("pages/3_Kualitas_Data.py", "Kualitas Data", "Seberapa lengkap datanya?", ":material/verified_user:"),
       ("pages/4_Tren.py", "Tren", "Bagaimana perkembangan data?", ":material/trending_up:"),
       ("pages/5_Tipologi.py", "Tipologi", "Daerah mana yang serupa?", ":material/widgets:"),
       ("pages/6_Skenario.py", "Skenario", "Bagaimana potensi pengurangan?", ":material/tune:")]
cols = st.columns(3)
for i, (p, nama, tanya, ik) in enumerate(hal):
    with cols[i % 3], kartu():
        st.page_link(p, label=f"**{nama}**", icon=ik, width="stretch")
        st.caption(tanya)
info("Cara membaca data", "Cakupan pelaporan dapat bervariasi antar tahun dan antar daerah. Sejak 2023 struktur data berubah, "
     "dan tanpa data berarti tidak ada di data SIPSN, bukan nol.")
batasan()
footer()