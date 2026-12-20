import plotly.graph_objects as go
import streamlit as st
from data_access import gold
from components import (setup, kartu, section, kpi_row, filter_panel, cara_membaca, batasan, footer, gaya, num,
                        BIRU, ORANYE)

setup("Tren", "📈", "ANALISIS · TREN PADA DAERAH YANG SAMA",
      "Ikuti perkembangan indikator pada 133 daerah yang melapor di kelima tahun, dibaca per segmen definisi data.")
tr, se, ix, dw = gold("agg_panel_tren"), gold("agg_panel_sensitivitas"), gold("indeks_timbulan_panel"), gold("dim_waktu")

def garis(df, kolom, satuan, tinggi=400):
    fig = go.Figure()
    for nama, warna in zip(sorted(df.rezim_definisi.unique()), [BIRU, ORANYE]):
        s = df[df.rezim_definisi == nama].sort_values("tahun")
        for k, dash, lab in kolom:
            ada_n = "n_daerah" in s
            fig.add_scatter(x=s.tahun, y=s[k], mode="lines+markers", name=f"{lab} ({nama})", line=dict(color=warna, dash=dash),
                            customdata=s[["n_daerah"]] if ada_n else None,
                            hovertemplate=f"{lab}<br>%{{x}}: %{{y:.1f}}{satuan}" + ("<br>n=%{customdata[0]} daerah" if ada_n else "") + "<extra></extra>")
    fig.add_vline(x=2022.5, line_dash="dash", line_color="grey",
                  annotation_text="2023: perubahan struktur data,<br>bukan perbandingan kinerja", annotation_position="top")
    fig.update_xaxes(dtick=1)
    return gaya(fig, tinggi)

n = tr.groupby("rezim_definisi").n_daerah.first()
kpi_row([(f"Daerah, segmen {k}", num(v, 0), "daerah di panel tetap", "🗺️", w) for (k, v), w in zip(n.items(), ["cobalt", "apricot"])]
        + [("Panel tetap", num(se[se.panel == "tetap"].n_daerah.max(), 0), "daerah ada di 5 tahun", "🗄️", "teal")])

with kartu():
    section("Persen terkelola pada panel tetap", f"n = {', '.join(num(v, 0) for v in n.values)} daerah")
    fig = garis(tr, [("kelola_berbobot_pct", "solid", "Rata-rata berbobot"), ("kelola_median_pct", "dot", "Median")], "%", 420)
    fig.update_yaxes(title="% terkelola")
    st.plotly_chart(fig, width="stretch")
    st.caption("Dua segmen sengaja tidak disambung karena definisi data berubah. Rata-rata berbobot dan median ditampilkan berdampingan.")

with filter_panel():
    p = st.radio("Panel untuk cek ketahanan", sorted(se.panel.unique()), horizontal=True)
c1, c2 = st.columns(2)
with c1, kartu():
    s = se[se.panel == p].sort_values("tahun")
    section(f"Cek ketahanan: panel {p}", f"n = {', '.join(num(x, 0) for x in s.n_daerah)} (urut tahun)")
    fig = garis(s, [("kelola_berbobot_pct", "solid", "Berbobot"), ("kelola_median_pct", "dot", "Median")], "%", 380)
    st.plotly_chart(fig, width="stretch")
    st.caption("Panel tetap = ada di 5 tahun; panel longgar = ada di minimal 4 dari 5 tahun. Arah yang berbeda antar panel berarti hasilnya tidak kokoh.")
with c2, kartu():
    section("Indeks timbulan, panel tetap", f"n = {num(n.iloc[0], 0)} daerah")
    i = ix.merge(dw, on="tahun")
    st.plotly_chart(garis(i, [("indeks_total", "solid", "Total"), ("indeks_median_daerah", "dot", "Median daerah")], "", 380), width="stretch")
    st.caption("Tahun pertama = 100. Tiap segmen dibaca sendiri; tidak ada kesimpulan naik atau turun antara 2022 dan 2023.")

cara_membaca("Sejak 2023 definisi dan cakupan data berubah, jadi garis dipisah dua. Selisih di antara dua segmen mencerminkan "
             "perubahan data, bukan perbaikan atau penurunan kinerja. Panel tetap bukan sampel acak dan tidak mewakili seluruh Indonesia.")
batasan(); footer()