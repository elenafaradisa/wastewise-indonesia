import plotly.graph_objects as go
import streamlit as st
from data_access import gold
from components import (intinya, LAMA, BARU, plot, warna_legend, setup, kartu, section, kpi_row, cara_membaca, batasan, footer, gaya, num)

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

def selisih(rezim, kol="kelola_berbobot_pct"):
    v = tr[tr.rezim_definisi == rezim].sort_values("tahun")[kol]
    d = v.iloc[-1] - v.iloc[0]
    return ("+" if d > 0 else "") + f"{num(d, 1)} poin"

rz = sorted(tr.rezim_definisi.unique())
idx = ix.sort_values("tahun").iloc[-1]
kpi_row([("Daerah yang sama", num(n.iloc[0], 0), "melapor di kelima tahun (panel tetap)", "groups", "cobalt"),
         (f"Perubahan {rz[0][:4]}–{rz[0][-2:]}", selisih(rz[0]), "% terkelola, rata-rata berbobot", "trending_up", "teal"),
         (f"Perubahan {rz[1][:4]}–{rz[1][-2:]}", selisih(rz[1]), "% terkelola, rata-rata berbobot", "trending_flat", "lavender"),
         (f"Indeks timbulan {int(idx.tahun)}", num(idx.indeks_total, 1), f"{int(ix.tahun.min())} = 100, panel tetap", "scale", "apricot")])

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

c1, c2 = st.columns(2)
with c1, kartu():
    nl = se[se.panel == "longgar"].n_daerah
    section("Cek ketahanan: panel tetap vs longgar", f"n longgar {num(nl.min(), 0)}–{num(nl.max(), 0)}",
            "Bila arah kedua garis sama dalam satu segmen, kesimpulan tren tidak bergantung pada pilihan panel.")
    ukur = st.segmented_control("Ukuran", ["Rata-rata berbobot", "Median daerah"], default="Rata-rata berbobot",
                                key="ukur_ketahanan") or "Rata-rata berbobot"
    kol = "kelola_berbobot_pct" if ukur.startswith("Rata") else "kelola_median_pct"
    w = se.pivot_table(index=["tahun", "rezim_definisi"], columns="panel", values=kol).reset_index()
    warna_legend([("garis", f"Penuh = panel tetap ({num(n.iloc[0], 0)} daerah)"), ("putus", "Putus-putus = panel longgar (≥4 dari 5 tahun)")], "Garis")
    plot(garis(w, [("tetap", "solid", "Panel tetap"), ("longgar", "dot", "Panel longgar")], "%", 380))
    st.caption("Panel longgar = daerah yang ada di minimal 4 dari 5 tahun, sehingga jumlahnya berubah tiap tahun.")
with c2, kartu():
    section("Indeks timbulan, panel tetap", f"n = {num(n.iloc[0], 0)} daerah")
    warna_legend([("garis", "Penuh = total timbulan"), ("putus", "Putus-putus = median daerah")], "Garis")
    i = ix.merge(dw, on="tahun")
    plot(garis(i, [("indeks_total", "solid", "Total"), ("indeks_median_daerah", "dot", "Median daerah")], "", 380))
    st.caption("Tahun pertama = 100. Tiap segmen dibaca sendiri; tidak ada kesimpulan naik atau turun antara 2022 dan 2023.")

cara_membaca("Setiap titik dihitung dari **daerah yang sama** tiap tahun, jadi perubahan bukan karena daerahnya berganti. "
             "**Rata-rata berbobot** memberi bobot lebih pada daerah dengan sampah banyak; **median** adalah daerah di tengah. "
             "Sejak 2023 definisi data berubah, jadi garis dipisah dua warna dan selisih di antaranya bukan perbaikan atau penurunan kinerja. "
             "Panel tetap bukan sampel acak dan tidak mewakili seluruh Indonesia.")
batasan(); footer()