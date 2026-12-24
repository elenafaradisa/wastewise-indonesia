import plotly.express as px
import streamlit as st
from data_access import gold
from components import (plot, gaya, warna_legend, setup, kartu, section, kpi_row, filter_panel, tabel, unduh, kosong, cara_membaca, batasan,
                        footer, num, BIRU, ORANYE, LAV, TEAL, ABU)

setup("Kualitas Data", "🛡️", "ANALISIS · KUALITAS DATA",
      "Periksa seberapa lengkap data tiap provinsi dan bagian data yang perlu dilihat lebih teliti.")
cak, an, sw = gold("cakupan_data"), gold("anomali_data"), gold("status_data_wilayah")
LABEL = {"lonjakan_timbulan": "perubahan timbulan di luar kisaran umum panel",
         "persen_kelola_nol": "persen terkelola 0 (belum tentu nol nyata)"}
an = an.assign(aturan=an.aturan.map(lambda a: LABEL.get(a, str(a).replace("_", " "))))

th = sorted(cak.tahun.unique())
with filter_panel():
    c = st.columns([2, 2, 3], vertical_alignment="bottom")
    lingkup = c[0].selectbox("Catatan perlu dilihat", ["Semua tahun", "Pilih tahun"])
    tahun = c[1].selectbox("Tahun", th, index=len(th) - 1) if lingkup == "Pilih tahun" else th[-1]
    ket = (f"Kelengkapan dan catatan: tahun {tahun}" if lingkup == "Pilih tahun" else
           f"Catatan: {th[0]}–{th[-1]} · Kelengkapan: {tahun} (terbaru)")
    c[2 if lingkup == "Pilih tahun" else 1].caption(ket)
y = sw[sw.tahun == tahun]; a = an[an.tahun == tahun] if lingkup == "Pilih tahun" else an
if y.empty:
    kosong(); st.stop()
kpi_row([("Capaian ada di data", f"{num((y.status_lapor == 'ada_di_data').sum(), 0)} dari {num(len(y), 0)}", "wilayah", "assignment", "cobalt"),
         ("Komposisi valid", f"{num(y.komposisi_valid.sum(), 0)} dari {num(len(y), 0)}", "wilayah", "science", "teal"),
         ("RTH valid", f"{num(y.rth_valid.sum(), 0)} dari {num(len(y), 0)}", "wilayah", "park", "lavender"),
         ("Perlu dilihat", num(len(a), 0), "catatan pada data", "search", "apricot")])

c1, c2 = st.columns([3, 2])
with c1, kartu():
    d = cak[cak.tahun == tahun].sort_values("pct_capaian_dari_dim")
    section(f"Kelengkapan per provinsi, {tahun}", f"{len(d)} provinsi")
    fig = px.bar(d, y="provinsi", x=["pct_capaian_dari_dim", "pct_komposisi_valid_dari_dim"], barmode="group", orientation="h",
                 color_discrete_sequence=[BIRU, ORANYE], labels={"value": "% dari daerah di provinsi", "variable": ""})
    fig.for_each_trace(lambda t: t.update(name={"pct_capaian_dari_dim": "Capaian ada", "pct_komposisi_valid_dari_dim": "Komposisi valid"}[t.name]))
    gaya(fig, 34 * len(d) + 50).update_layout(showlegend=False, margin=dict(l=10, r=10, t=30, b=10))
    fig.update_xaxes(side="top", title=None, range=[0, 104], ticksuffix="%"); fig.update_yaxes(title=None)
    warna_legend([(BIRU, "Capaian ada di data"), (ORANYE, "Komposisi valid")], "Warna")
    with st.container(height=430, border=False):   # sekitar 10 provinsi terlihat, sisanya di-scroll
        plot(fig)
    st.caption("Geser ke bawah untuk provinsi lain. Persen dihitung dari semua wilayah yang pernah muncul di data 2020–2024 pada provinsi itu.")
with c2, kartu():
    section("Status komposisi per tahun", f"n={num(sw.id_kabkota.nunique(), 0)} wilayah")
    g = sw.groupby(["tahun", "status_komposisi"]).size().reset_index(name="wilayah")
    g["status_komposisi"] = g.status_komposisi.str.replace("_", " ")
    fig = px.bar(g, x="tahun", y="wilayah", color="status_komposisi", color_discrete_sequence=[TEAL, LAV, ABU, ORANYE],
                 labels={"wilayah": "jumlah wilayah", "status_komposisi": ""})
    fig.update_xaxes(type="category")
    plot(fig, 440)
    st.caption("Komposisi kosong atau berjumlah di luar 95–105 tidak dipakai dalam analisis.")

with kartu():
    section("Data yang perlu dilihat", f"{len(a)} catatan, " + (f"tahun {tahun}" if lingkup == "Pilih tahun" else "semua tahun"))
    if a.empty:
        kosong()
    else:
        agg = a.groupby("aturan").size().reset_index(name="jumlah").sort_values("jumlah")
        fig = px.bar(agg, y="aturan", x="jumlah", orientation="h", color_discrete_sequence=[BIRU])
        plot(fig, max(240, 48 * len(agg)))
        tabel(a[["tahun", "provinsi", "kabkota", "tabel", "kolom", "aturan", "nilai", "keterangan"]].rename(columns=str.capitalize), {"Nilai": 2}, 360)
        st.caption("Ini penanda 'perlu dilihat', bukan berarti data salah. Tidak dipakai untuk membuang daerah dari analisis.")

with kartu():
    section("Unduh data")
    cc = st.columns(4)
    for col, nama in zip(cc, ["fact_capaian", "fact_komposisi", "fact_rth", "anomali_data"]):
        with col:
            unduh(gold(nama), nama)

cara_membaca("Halaman ini menunjukkan kelengkapan data tiap provinsi. Cakupan rendah berarti datanya tidak ada atau tidak "
             "dipublikasikan di SIPSN, bukan berarti daerahnya tidak mengelola sampah.")
batasan(); footer()