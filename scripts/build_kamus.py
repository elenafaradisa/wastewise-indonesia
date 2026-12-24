"""Bangun docs/kamus_data.md dari data/gold/*.parquet + docs/kamus_arti.csv.

Tipe, % kosong, contoh, dan jumlah baris DIHITUNG dari Parquet (tidak diketik manual).
Arti, satuan, sumber, status, dan catatan tampil diambil dari docs/kamus_arti.csv:
  - baris tabel=<nama> berlaku untuk tabel itu saja,
  - baris tabel=* berlaku untuk semua tabel (kolom umum),
  - kolom boleh berpola, mis. *_median.
Kolom yang belum ada artinya ditandai "BELUM ADA ARTI" dan skrip keluar dengan kode 1.

Jalankan dari root repo: python scripts/build_kamus.py
"""
from __future__ import annotations

import sys
from fnmatch import fnmatch
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
GOLD, DOCS = ROOT / "data" / "gold", ROOT / "docs"

# Info tingkat tabel: kunci baris, skrip pembuat, kegunaan, halaman dashboard (panduan_dashboard.md bagian 4)
TABEL = {
    "dim_wilayah": ("id_kabkota", "etl/gold.py", "Daftar 475 kab/kota yang pernah muncul di data 2020-2024.", "semua"),
    "dim_waktu": ("tahun", "etl/gold.py", "Tahun dan kelompok definisi data.", "semua"),
    "fact_capaian": ("id_kabkota, tahun", "etl/gold.py", "Capaian pengelolaan sampah per kab/kota per tahun (tabel utama).", "Rapor Kota, Kualitas Data"),
    "fact_komposisi": ("id_kabkota, tahun", "etl/gold.py", "Komposisi 9 jenis sampah; hanya baris valid (jumlah 95-105).", "Rapor Kota, Kualitas Data"),
    "fact_rth": ("id_kabkota, tahun", "etl/gold.py", "Luas wilayah dan Ruang Terbuka Hijau.", "Kualitas Data"),
    "agg_nasional_tahun": ("tahun", "etl/gold.py", "Ringkasan nasional per tahun (semua daerah yang ada di data).", "Beranda"),
    "agg_panel_tren": ("tahun", "etl/gold.py", "Ringkasan per tahun untuk panel tetap 133 daerah.", "Tren"),
    "agg_panel_sensitivitas": ("panel, tahun", "analysis/trend.py", "Ringkasan panel tetap vs panel longgar (uji kepekaan tren).", "Tren"),
    "panel_kabkota": ("id_kabkota, tahun", "analysis/trend.py", "Data per daerah untuk panel longgar (>= 4 tahun).", "Tren"),
    "indeks_timbulan_panel": ("tahun", "analysis/trend.py", "Indeks timbulan panel tetap (2020 = 100).", "Tren"),
    "agg_provinsi_tahun": ("provinsi, tahun", "analysis/ranking.py", "Agregat, interval, dan peringkat provinsi per tahun.", "Peringkat"),
    "ranking_kabkota_tahun": ("id_kabkota, tahun", "analysis/ranking.py", "Peringkat dan persentil kab/kota per tahun.", "Peringkat"),
    "ketimpangan_tahun": ("metrik, tahun", "analysis/ranking.py", "Ukuran ketimpangan antardaerah per tahun.", "Peringkat"),
    "cluster_hasil": ("id_kabkota", "analysis/cluster.py", "Keanggotaan klaster 281 daerah (data 2024).", "Tipologi, Rapor Kota"),
    "cluster_profil": ("klaster", "analysis/cluster.py", "Profil median dan rata-rata tiap klaster.", "Tipologi"),
    "cluster_evaluasi": ("k", "analysis/cluster.py", "Metrik evaluasi untuk k = 3-6.", "Tipologi"),
    "cluster_sensitivitas": ("variasi", "analysis/cluster.py", "Kemiripan klaster utama dengan variasi metode.", "Tipologi"),
    "skenario_potensi": ("id_kabkota, porsi_kompos_pct", "analysis/scenario.py", "Potensi kompos per daerah per asumsi (2024).", "Skenario"),
    "skenario_provinsi": ("provinsi, porsi_kompos_pct", "analysis/scenario.py", "Potensi kompos per provinsi per asumsi.", "Skenario"),
    "skenario_ringkasan": ("porsi_kompos_pct", "analysis/scenario.py", "Ringkasan nasional skenario kompos.", "Skenario"),
    "status_data_wilayah": ("id_kabkota, tahun", "etl/quality.py", "Grid 475 daerah x 5 tahun: ada/tidaknya dan validitas data tiap tabel.", "Kualitas Data, Rapor Kota"),
    "cakupan_data": ("provinsi, tahun", "etl/quality.py", "Cakupan pelaporan per provinsi per tahun.", "Beranda, Kualitas Data"),
    "anomali_data": ("(satu baris per catatan)", "etl/quality.py", "Daftar catatan 'perlu dilihat' (261 catatan).", "Kualitas Data"),
    "klasifikasi_data": ("id_kabkota, tahun", "analysis/klasifikasi.py", "Data model klasifikasi 2023-2024: fitur, kelas tinggi/rendah, dan peluang prediksi.", "Prediksi"),
    "klasifikasi_evaluasi": ("model, set_fitur", "analysis/klasifikasi.py", "Performa model klasifikasi (validasi silang per daerah).", "Prediksi"),
    "klasifikasi_fitur": ("fitur", "analysis/klasifikasi.py", "Kepentingan fitur model utama (permutation importance).", "Prediksi"),
    "profil_kabkota_terbaru": ("id_kabkota", "analysis/profil.py", "Satu baris per daerah: data terbaru, peringkat, komposisi, klaster, status.", "Rapor Kota"),
}
URUT = list(TABEL)


def lookup(arti: pd.DataFrame, tabel: str, kolom: str) -> dict | None:
    """Cari arti: tabel spesifik dulu, lalu umum (*); kolom boleh berpola."""
    for t in (tabel, "*"):
        sub = arti[arti["tabel"] == t]
        exact = sub[sub["kolom"] == kolom]
        if len(exact):
            return exact.iloc[0].to_dict()
        for _, r in sub.iterrows():
            if "*" in r["kolom"] and fnmatch(kolom, r["kolom"]):
                return r.to_dict()
    return None


def contoh(s: pd.Series) -> str:
    v = s.dropna()
    if v.empty:
        return ""
    x = v.iloc[0]
    txt = f"{x:.4g}" if isinstance(x, float) else str(x)
    return (txt[:40] + "...") if len(txt) > 40 else txt


def ribuan(n: int) -> str:
    """7415 -> '7.415' (format Indonesia)."""
    return f"{n:,}".replace(",", ".")


def cell(x) -> str:
    return "" if pd.isna(x) else str(x).replace("|", "/").replace("\n", " ")


def main() -> int:
    arti = pd.read_csv(DOCS / "kamus_arti.csv", dtype=str, keep_default_na=False)
    files = {f.stem: f for f in GOLD.glob("*.parquet")}
    nama = [t for t in URUT if t in files] + sorted(set(files) - set(URUT))
    out = ["# Kamus data gold", "",
           ("Dibangun otomatis oleh `scripts/build_kamus.py`. Jangan edit file ini langsung: "
           "ubah arti di `docs/kamus_arti.csv`, lalu jalankan ulang skrip."), "",
           "- **Tipe, % kosong, contoh, jumlah baris**: dihitung dari `data/gold/*.parquet`.",
           ("- **Status**: `final` = dari kode atau terverifikasi di data; `perlu dicek` = definisi/satuan belum "
           "dikonfirmasi ke dokumentasi SIPSN."),
           "- **Catatan tampil**: aturan yang wajib muncul di dashboard (lihat `panduan_dashboard.md` bagian 5).", "",
           "## Daftar tabel", "", "| tabel | baris | kolom | kunci | dibuat oleh | kegunaan | halaman |",
           "|---|---|---|---|---|---|---|"]
    detail, kosong, n_cek = [], [], 0
    for t in nama:
        df = pd.read_parquet(files[t])
        kunci, skrip, guna, hal = TABEL.get(t, ("?", "?", "BELUM ADA KETERANGAN TABEL", "?"))
        out.append(f"| [{t}](#{t}) | {ribuan(len(df))} | {df.shape[1]} | {kunci} | `{skrip}` | {guna} | {hal} |")
        detail += [f"## {t}", "", (f"{guna} Kunci: `{kunci}`. Dibuat oleh `src/wastewise/{skrip}`. "
                   f"{ribuan(len(df))} baris x {df.shape[1]} kolom."), "",
                   "| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |",
                   "|---|---|---|---|---|---|---|---|---|"]
        for c in df.columns:
            r = lookup(arti, t, c)
            if r is None:
                kosong.append(f"{t}.{c}")
                r = {"arti": "BELUM ADA ARTI", "satuan": "", "sumber": "", "status": "perlu dicek", "catatan_tampil": ""}
            n_cek += r["status"] != "final"
            pk = f"{100 * df[c].isna().mean():.1f}".replace(".", ",")
            detail.append(f"| `{c}` | {df[c].dtype} | {pk} | {cell(contoh(df[c]))} | {cell(r['arti'])} | "
                          f"{cell(r['satuan'])} | {cell(r['sumber'])} | {r['status']} | {cell(r['catatan_tampil'])} |")
        detail.append("")
    total = sum(pd.read_parquet(files[t]).shape[1] for t in nama)
    out += ["", (f"Total {len(nama)} tabel, {total} kolom; {n_cek} kolom berstatus `perlu dicek`, "
            f"{len(kosong)} kolom belum ada arti."), ""] + detail
    (DOCS / "kamus_data.md").write_text("\n".join(out), encoding="utf-8")
    print(f"docs/kamus_data.md: {len(nama)} tabel, {total} kolom, {n_cek} perlu dicek, {len(kosong)} belum ada arti")
    if kosong:
        print("Belum ada arti:\n  " + "\n  ".join(kosong))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())