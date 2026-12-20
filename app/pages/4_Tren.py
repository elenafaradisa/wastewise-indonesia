import plotly.graph_objects as go
import streamlit as st
from data_access import gold
from components import (intinya, LAMA, BARU, plot, warna_legend, setup, kartu, section, kpi_row, filter_panel, cara_membaca, batasan, footer, gaya, num,
                        BIRU, ORANYE)

setup("Tren", "📈", "ANALISIS · TREN PADA DAERAH YANG SAMA",
      "Ikuti perkembangan indikator pada 133 daerah yang melapor di kelima tahun, dibaca per segmen definisi data.")
tr, se, ix, dw = gold("agg_panel_tren"), gold("agg_panel_sensitivitas"), gold("indeks_timbulan_panel"), gold("dim_waktu")

def garis(df, kolom, satuan, tinggi=400):
    fig = go.Figure()
    for nama, warna in zip(sorted(df.rezim_definisi.unique()), [LAMA, BARU]):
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
    section("Persen terkelola pada panel tetap", f"n = {' dan '.join(sorted({num(v, 0) for v in n.values}))} daerah",
            "Persen sampah terkelola pada 133 daerah yang sama. Dua ukuran ditampilkan berdampingan.")
    seg = {k: tr[tr.rezim_definisi == k].sort_values("tahun") for k in sorted(tr.rezim_definisi.unique())}
    def ringkas(kol):
        return "; ".join(f"{k}: {num(v[kol].iloc[0], 1)}% menjadi {num(v[kol].iloc[-1], 1)}%" for k, v in seg.items() if len(v) > 1)
    intinya(f"Rata-rata berbobot, {ringkas('kelola_berbobot_pct')}. Median, {ringkas('kelola_median_pct')}. "
            "Dua segmen dibaca terpisah dan tidak dibandingkan.")
    warna_legend([(LAMA, "Biru = definisi data 2020–2022"), (BARU, "Ungu = definisi data 2023–2024")])
    cc = st.columns(2)
    for col_, (kol, judul) in zip(cc, [("kelola_berbobot_pct", "Rata-rata berbobot"), ("kelola_median_pct", "Median daerah")]):
        with col_:
            st.markdown(f"**{judul}**")
            fig = go.Figure()
            for (k, v), w in zip(seg.items(), [LAMA, BARU]):
                fig.add_scatter(x=v.tahun, y=v[kol], mode="lines+markers+text", name=f"Definisi {k}", line=dict(color=w, width=3),
                                text=[f"{x:.0f}%" for x in v[kol]], textposition="top center", showlegend=False,
                                customdata=v[["n_daerah"]], hovertemplate="%{x}: %{y:.1f}%<br>n=%{customdata[0]} daerah<extra></extra>")
            fig.add_vline(x=2022.5, line_dash="dash", line_color="grey", annotation_text="2023: perubahan struktur data", annotation_position="top")
            fig.update_xaxes(dtick=1); fig.update_yaxes(title="% terkelola", rangemode="tozero")
            plot(fig, 380)
    st.caption("Dua segmen sengaja tidak disambung karena definisi data berubah. Sumbu mulai dari 0 supaya selisih tidak terlihat dilebih-lebihkan.")

with filter_panel():
    p = st.selectbox("Panel untuk cek ketahanan", sorted(se.panel.unique(), reverse=True))
c1, c2 = st.columns(2)
with c1, kartu():
    s = se[se.panel == p].sort_values("tahun")
    warna_legend([("garis", "Penuh = rata-rata berbobot"), ("putus", "Putus-putus = median")], "Garis")
    section(f"Cek ketahanan: panel {p}", f"n = {', '.join(num(x, 0) for x in s.n_daerah)} (urut tahun)")
    fig = garis(s, [("kelola_berbobot_pct", "solid", "Berbobot"), ("kelola_median_pct", "dot", "Median")], "%", 380)
    plot(fig)
    st.caption("Panel tetap = ada di 5 tahun; panel longgar = ada di minimal 4 dari 5 tahun. Arah yang berbeda antar panel berarti hasilnya tidak kokoh.")
with c2, kartu():
    section("Indeks timbulan, panel tetap", f"n = {num(n.iloc[0], 0)} daerah")
    i = ix.merge(dw, on="tahun")
    plot(garis(i, [("indeks_total", "solid", "Total"), ("indeks_median_daerah", "dot", "Median daerah")], "", 380))
    st.caption("Tahun pertama = 100. Tiap segmen dibaca sendiri; tidak ada kesimpulan naik atau turun antara 2022 dan 2023.")

with kartu():
    section("Cara membaca grafik tren")
    st.markdown("- **Setiap titik** = persen sampah terkelola pada **133 daerah yang sama** (melapor di kelima tahun), jadi daerah yang dibandingkan tidak berganti.\n"
                "- **Rata-rata berbobot** (garis penuh) memberi bobot lebih ke daerah dengan sampah banyak; **median** (putus-putus) adalah nilai daerah di tengah. "
                "Jika keduanya berjauhan, artinya daerah besar dan daerah biasa kondisinya berbeda.\n"
                "- **Dua warna tidak disambung** karena sejak 2023 definisi data berubah. Lonjakan atau penurunan di antara keduanya mencerminkan perubahan data, bukan kinerja.")
cara_membaca("Sejak 2023 definisi dan cakupan data berubah, jadi garis dipisah dua. Selisih di antara dua segmen mencerminkan "
             "perubahan data, bukan perbaikan atau penurunan kinerja. Panel tetap bukan sampel acak dan tidak mewakili seluruh Indonesia.")
batasan(); footer()