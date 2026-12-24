import json
from pathlib import Path

import numpy as np
import plotly.graph_objects as go
import streamlit as st
from data_access import gold
from components import (gaya, SKALA, NAVY, TIDAK_ADA, plot, setup, kartu, section, kpi_row, filter_panel, tabel, kosong, batasan, footer, num, BIRU, ABU)

setup("Peringkat", "🏆", "ANALISIS · PERINGKAT DAN KESENJANGAN",
      "Bandingkan persen sampah terkelola dan daur ulang antarprovinsi dan antardaerah, tahun demi tahun.")
ap, rk, kt = gold("agg_provinsi_tahun"), gold("ranking_kabkota_tahun"), gold("ketimpangan_tahun")


@st.cache_data
def peta_provinsi():
    """Batas 38 provinsi (GeoJSON diperkecil; sumber dan lisensi di app/assets/SUMBER_PETA.md)."""
    return json.loads((Path(__file__).resolve().parents[1] / "assets" / "provinsi_38.geojson").read_text(encoding="utf-8"))


def _cincin(geom):
    """Semua cincin luar poligon (Polygon/MultiPolygon) -> list koordinat."""
    polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
    return [p[0] for p in polys]


def peta(d, col, zmax):
    """Peta provinsi digambar langsung dari GeoJSON (tanpa unduhan peta dasar dari internet)."""
    from plotly.colors import sample_colorscale
    data = d.set_index("provinsi")
    fig = go.Figure()
    for f in peta_provinsi()["features"]:
        nama = f["id"]
        xs, ys = [], []
        for ring in _cincin(f["geometry"]):
            xs += [c[0] for c in ring] + [None]; ys += [c[1] for c in ring] + [None]
        if nama not in data.index:
            warna, teks = "#F4F3EF", f"<b>{nama}</b><br>{TIDAK_ADA}"
        else:
            r = data.loc[nama]
            v = r[col]
            ket = f"{num(v, 1)}% · {num(r.n_melapor, 0)} daerah melapor" if v == v else TIDAK_ADA
            if r.lolos_ambang and v == v:
                warna = sample_colorscale(SKALA, min(max(v / zmax, 0), 1))[0]
            else:
                warna = ABU
                ket += " · data terbatas" if not r.lolos_ambang else ""
            teks = f"<b>{nama}</b><br>{ket}"
        fig.add_trace(go.Scatter(x=xs, y=ys, fill="toself", fillcolor=warna, mode="lines", line=dict(color="#FFFFFF", width=0.6),
                                 hoveron="fills", hoverinfo="text", text=teks, showlegend=False))
    # skala warna (titik tak terlihat yang membawa colorbar)
    fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers", hoverinfo="skip", showlegend=False,
                             marker=dict(colorscale=SKALA, cmin=0, cmax=zmax, color=[0], showscale=True,
                                         colorbar=dict(title=dict(text="%", font=dict(color=NAVY)), tickfont=dict(color=NAVY),
                                                       thickness=12, len=0.7, ticksuffix="%"))))
    gaya(fig, 430).update_layout(margin=dict(l=0, r=0, t=10, b=0), dragmode=False, hovermode="closest")
    fig.update_xaxes(visible=False, range=[94.5, 141.5], fixedrange=True)
    fig.update_yaxes(visible=False, range=[-11.5, 6.5], scaleanchor="x", scaleratio=1, fixedrange=True)
    return fig

with filter_panel():
    c = st.columns(4)
    th = sorted(ap.tahun.unique())
    tahun = c[0].selectbox("Tahun", th, index=len(th) - 1)
    ind = c[1].selectbox("Indikator", ["% terkelola", "% daur ulang"])
    ukur = c[2].selectbox("Ukuran provinsi", ["Rata-rata berbobot", "Median daerah"])
    rkt = rk[rk.tahun == tahun]
    prov = c[3].selectbox("Provinsi (tabel daerah)", ["Semua"] + sorted(rkt.provinsi.unique()))

kel, bobot = ind.startswith("% terkelola"), ukur.startswith("Rata")
col = {(1, 1): "kelola_berbobot_pct", (1, 0): "kelola_median_pct",
       (0, 1): "recycling_berbobot_pct", (0, 0): "recycling_median_pct"}[(int(kel), int(bobot))]
pk = ("peringkat_kelola_berbobot" if bobot else "peringkat_kelola_median") if kel else None

d = ap[ap.tahun == tahun].copy()
if d.empty:
    kosong(); st.stop()
kpi_row([("Provinsi di data", num(len(d), 0), f"tahun {tahun}", "map", "cobalt"),
         ("Lolos ambang", f"{int(d.lolos_ambang.sum())} dari {len(d)}", "minimal 5 daerah melapor", "task_alt", "teal"),
         ("Daerah melapor", num(d.n_melapor.sum(), 0), "kabupaten/kota", "location_on", "apricot")])

with kartu():
    section(f"{ind} per provinsi, {tahun}", f"{len(d)} provinsi")
    tampil = st.segmented_control("Tampilan", ["Batang", "Peta"], default="Batang", key="tampil_prov") or "Batang"
    d["nama"] = np.where(d.lolos_ambang, d.provinsi, d.provinsi + " (data terbatas)")
    d = d.sort_values(["lolos_ambang", col], ascending=True)   # data terbatas di bawah grafik, tidak ikut "puncak"
    if tampil == "Peta":
        plot(peta(d, col, 100 if kel else max(10, float(np.ceil(d[col].max() / 10) * 10))))
        st.caption("Warna makin gelap = persen makin tinggi. Abu-abu = data terbatas (daerah melapor kurang dari 5), tidak diberi "
                   "peringkat. Putih = tidak ada di data SIPSN tahun ini. Arahkan kursor untuk melihat angka dan jumlah daerah. "
                   "Provinsi hasil pemekaran 2022 di Papua baru muncul di data sejak 2023. Persen 0 belum tentu nol nyata. "
                   "Batas wilayah: GeoJSON 38 provinsi (lisensi MIT).")
    else:
        err = None
        if kel and not bobot:
            err = dict(type="data", symmetric=False, array=(d.kelola_median_ci_atas - d[col]).fillna(0),
                       arrayminus=(d[col] - d.kelola_median_ci_bawah).fillna(0), color="#7B8190", thickness=1)
        fig = go.Figure(go.Bar(y=d.nama, x=d[col], orientation="h", error_x=err,
                               marker_color=[BIRU if o else ABU for o in d.lolos_ambang],
                               text=[f"{num(v, 1)}% · n={num(n, 0)}" for v, n in zip(d[col], d.n_melapor)], textposition="outside",
                               hovertemplate="%{y}<br>%{x:.1f}%<extra></extra>"))
        fig.update_xaxes(title=ind, range=[0, 118])
        plot(fig, max(440, 25 * len(d)))
        st.caption("n = jumlah daerah melapor di provinsi. Abu-abu = data terbatas (daerah melapor kurang dari 5), "
                   "ditempatkan terpisah di bagian bawah dan tidak diberi peringkat. "
                   + ("Garis di ujung batang = rentang kepercayaan 95% median (bootstrap). " if err else "")
                   + "Persen 0 belum tentu nol nyata. Peringkat dihitung per tahun, tidak dibandingkan antara 2022 dan 2023.")
    with st.expander("Lihat tabel peringkat provinsi"):
        t = d.assign(Catatan=np.where(d.lolos_ambang, "", "data terbatas"))
        kolom = ([pk] if pk else []) + ["provinsi", "n_melapor", col] + (["kelola_median_ci_bawah", "kelola_median_ci_atas"] if kel and not bobot else []) + ["Catatan"]
        t = t.sort_values(pk) if pk else t.sort_values(col, ascending=False)
        t = t[kolom].rename(columns={pk: "Peringkat", "provinsi": "Provinsi", "n_melapor": "Daerah melapor", col: ind,
                                     "kelola_median_ci_bawah": "Median batas bawah", "kelola_median_ci_atas": "Median batas atas"})
        tabel(t, {"Peringkat": 0, "Daerah melapor": 0, ind: 1, "Median batas bawah": 1, "Median batas atas": 1}, 420, na="–")

with kartu():
    r = rkt if prov == "Semua" else rkt[rkt.provinsi == prov]
    pkab, pprov = (("peringkat_persen_kelola", "peringkat_prov_persen_kelola") if kel else
                   ("peringkat_persen_recycling_rate", "peringkat_prov_persen_recycling_rate"))
    vcol = "persen_kelola" if kel else "persen_recycling_rate"
    section(f"Peringkat kabupaten/kota, {tahun}", f"{len(r)} daerah")
    if r.empty:
        kosong()
    else:
        r = r.sort_values(pkab)[["kabkota", "provinsi", vcol, pkab, "n_nasional", pprov, "n_provinsi"]].rename(columns={
            "kabkota": "Kab./Kota", "provinsi": "Provinsi", vcol: ind, pkab: "Peringkat nasional", "n_nasional": "dari (nasional)",
            pprov: "Peringkat provinsi", "n_provinsi": "dari (provinsi)"})
        tabel(r, {ind: 1, "Peringkat nasional": 0, "dari (nasional)": 0, "Peringkat provinsi": 0, "dari (provinsi)": 0}, 420, na="–")
        st.caption("Peringkat nasional selalu disertai jumlah daerah pembandingnya (n).")

with kartu():
    section("Kesenjangan antardaerah", "per tahun")
    k = kt[kt.tahun == tahun][["metrik", "n_daerah", "median", "p10", "p90", "p90_minus_p10", "cv"]].rename(columns={
        "metrik": "Ukuran", "n_daerah": "n daerah", "median": "Median", "p10": "P10", "p90": "P90",
        "p90_minus_p10": "Selisih P90−P10", "cv": "Koefisien variasi"})
    tabel(k, {"n daerah": 0, "Median": 1, "P10": 1, "P90": 1, "Selisih P90−P10": 1, "Koefisien variasi": 2})
    st.caption("P10 dan P90 = daerah di urutan 10% terbawah dan 10% teratas. Rasio P90/P10 tidak ditampilkan karena tidak stabil "
               "saat P10 mendekati nol; dipakai selisih P90−P10.")

batasan(); footer()