import plotly.graph_objects as go
import streamlit as st
from data_access import gold
from components import (setup, kartu, section, kpi_row, filter_panel, tabel, kosong, peringatan, cara_membaca,
                        batasan, footer, gaya, num, BIRU)

setup("Simulasi Potensi Pengomposan", "🎚️", "ANALISIS · SKENARIO",
      "Perkirakan berapa ton sisa makanan yang bisa menjadi kompos pada beberapa asumsi porsi pengomposan.")
rg, pv, pt = gold("skenario_ringkasan"), gold("skenario_provinsi"), gold("skenario_potensi")
peringatan("**Perkiraan pada asumsi tertentu, bukan target dan bukan ramalan.** Porsi 10%, 30%, dan 50% adalah asumsi.")

opsi = sorted(rg.porsi_kompos_pct.unique())
with filter_panel():
    c = st.columns([2, 2])
    with c[0]:
        porsi = st.segmented_control("Porsi sisa makanan yang dikompos", opsi, default=opsi[0], format_func=lambda x: f"{int(x)}%") or opsi[0]
    prov = c[1].selectbox("Provinsi (tabel daerah)", sorted(pt.provinsi.unique()))
r = rg[rg.porsi_kompos_pct == porsi].iloc[0]
kpi_row([("Potensi dikompos", f"{num(r.potensi_ton / 1e6)} juta ton", f"pada porsi {int(porsi)}%", "🌱", "teal"),
         ("Setara dengan", f"{num(r.potensi_pct_timbulan_tercakup, 1)}%", "timbulan daerah tercakup", "⚖️", "cobalt"),
         ("Daerah tercakup", f"{num(r.n_daerah, 0)} dari {num(r.n_daerah_capaian_2024, 0)}", "daerah dengan data 2024", "📍", "apricot")])
lo, hi = rg.potensi_ton.min() / 1e6, rg.potensi_ton.max() / 1e6
st.caption(f"Rentang pada asumsi {int(min(opsi))}–{int(max(opsi))}%: {num(lo)}–{num(hi)} juta ton per tahun. "
           "Tidak diekstrapolasi ke daerah lain dan tidak dijumlahkan dengan pengurangan yang sudah ada.")

with kartu():
    d = pv[pv.porsi_kompos_pct == porsi].sort_values("potensi_ton")
    section(f"Potensi per provinsi, porsi {int(porsi)}%", f"{len(d)} provinsi")
    fig = go.Figure(go.Bar(y=d.provinsi, x=d.potensi_ton / 1e3, orientation="h", marker_color=BIRU, customdata=d[["n_daerah"]],
                           text=[f"n={num(n, 0)}" for n in d.n_daerah], textposition="outside",
                           hovertemplate="%{y}: %{x:,.1f} ribu ton<br>n=%{customdata[0]} daerah<extra></extra>"))
    fig.update_xaxes(title="ribu ton per tahun")
    st.plotly_chart(gaya(fig, max(440, 25 * len(d))), width="stretch")
    st.caption("n = jumlah daerah tercakup di provinsi itu (hanya daerah dengan komposisi valid dan sisa makanan terisi).")

with kartu():
    x = pt[(pt.provinsi == prov) & (pt.porsi_kompos_pct == porsi)].sort_values("potensi_ton", ascending=False)
    section(f"Potensi per kabupaten/kota, {prov}", f"{len(x)} daerah")
    if x.empty:
        kosong(f"Tidak ada daerah di {prov} yang tercakup skenario.")
    else:
        tabel(x[["kabkota", "tahun", "timbulan_ton", "sisa_makanan_pct", "sisa_makanan_ton", "potensi_ton", "asumsi"]].rename(columns={
            "kabkota": "Kab./Kota", "tahun": "Tahun", "timbulan_ton": "Timbulan (ton)", "sisa_makanan_pct": "Sisa makanan (%)",
            "sisa_makanan_ton": "Sisa makanan (ton)", "potensi_ton": "Potensi (ton)", "asumsi": "Asumsi"}),
            {"Timbulan (ton)": 0, "Sisa makanan (%)": 1, "Sisa makanan (ton)": 0, "Potensi (ton)": 0}, 380)

cara_membaca(f"Skenario menghitung berapa ton sisa makanan yang bisa menjadi kompos jika {int(porsi)}% dari sisa makanan dikompos. "
             "Ini hitungan sederhana tanpa biaya, fasilitas, dan kemauan warga, dan hanya mencakup daerah dengan data yang cukup.")
batasan(); footer()