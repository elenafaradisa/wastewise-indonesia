import plotly.express as px
import streamlit as st
from data_access import gold
from components import (setup, kartu, section, kpi_row, filter_panel, tabel, unduh, kosong, cara_membaca, batasan,
                        footer, gaya, num, BIRU, ORANYE, LAV, TEAL, ABU)

setup("Kualitas Data", "🛡️", "ANALISIS · KUALITAS DATA",
      "Periksa seberapa lengkap data tiap provinsi dan bagian data yang perlu dilihat lebih teliti.")
cak, an, sw = gold("cakupan_data"), gold("anomali_data"), gold("status_data_wilayah")
LABEL = {"lonjakan_timbulan": "perubahan timbulan di luar kisaran umum panel",
         "persen_kelola_nol": "persen terkelola 0 (belum tentu nol nyata)"}
an = an.assign(aturan=an.aturan.map(lambda a: LABEL.get(a, str(a).replace("_", " "))))

with filter_panel():
    c = st.columns(3)
    th = sorted(cak.tahun.unique())
    tahun = c[0].selectbox("Tahun", th, index=len(th) - 1)
    semua = c[1].selectbox("Catatan perlu dilihat", ["Tahun terpilih", "Semua tahun"])
y = sw[sw.tahun == tahun]; a = an[an.tahun == tahun] if semua == "Tahun terpilih" else an
if y.empty:
    kosong(); st.stop()
kpi_row([("Capaian ada di data", f"{num((y.status_lapor == 'ada_di_data').sum(), 0)} dari {num(len(y), 0)}", "wilayah", "📋", "cobalt"),
         ("Komposisi valid", f"{num(y.komposisi_valid.sum(), 0)} dari {num(len(y), 0)}", "wilayah", "🧪", "teal"),
         ("RTH valid", f"{num(y.rth_valid.sum(), 0)} dari {num(len(y), 0)}", "wilayah", "🌳", "lavender"),
         ("Perlu dilihat", num(len(a), 0), "catatan pada data", "🔎", "apricot")])

c1, c2 = st.columns([3, 2])
with c1, kartu():
    d = cak[cak.tahun == tahun].sort_values("pct_capaian_dari_dim")
    section(f"Kelengkapan per provinsi, {tahun}", f"{len(d)} provinsi")
    fig = px.bar(d, y="provinsi", x=["pct_capaian_dari_dim", "pct_komposisi_valid_dari_dim"], barmode="group", orientation="h",
                 color_discrete_sequence=[BIRU, ORANYE], labels={"value": "% dari daerah di provinsi", "variable": ""})
    fig.for_each_trace(lambda t: t.update(name={"pct_capaian_dari_dim": "Capaian ada", "pct_komposisi_valid_dari_dim": "Komposisi valid"}[t.name]))
    st.plotly_chart(gaya(fig, max(440, 28 * len(d))), width="stretch")
    st.caption("Persen dihitung dari semua wilayah yang pernah muncul di data 2020–2024 pada provinsi itu.")
with c2, kartu():
    section("Status komposisi per tahun", f"n={num(sw.id_kabkota.nunique(), 0)} wilayah")
    g = sw.groupby(["tahun", "status_komposisi"]).size().reset_index(name="wilayah")
    g["status_komposisi"] = g.status_komposisi.str.replace("_", " ")
    fig = px.bar(g, x="tahun", y="wilayah", color="status_komposisi", color_discrete_sequence=[TEAL, LAV, ABU, ORANYE],
                 labels={"wilayah": "jumlah wilayah", "status_komposisi": ""})
    fig.update_xaxes(type="category")
    st.plotly_chart(gaya(fig, 440), width="stretch")
    st.caption("Komposisi kosong atau berjumlah di luar 95–105 tidak dipakai dalam analisis.")

with kartu():
    section("Data yang perlu dilihat", f"{len(a)} catatan")
    if a.empty:
        kosong()
    else:
        agg = a.groupby("aturan").size().reset_index(name="jumlah").sort_values("jumlah")
        fig = px.bar(agg, y="aturan", x="jumlah", orientation="h", color_discrete_sequence=[BIRU])
        st.plotly_chart(gaya(fig, max(240, 48 * len(agg))), width="stretch")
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