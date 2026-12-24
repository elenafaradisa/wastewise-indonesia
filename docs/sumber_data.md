# Sumber Data — WasteWise Indonesia

## 1. Identitas & Portal Resmi

Seluruh dataset mentah (_raw data_) yang digunakan dalam proyek **WasteWise Indonesia** diperoleh dari **Sistem Informasi Pengelolaan Sampah Nasional (SIPSN)** yang dikelola oleh **Kementerian Lingkungan Hidup (KLH) Republik Indonesia**.

- **Nama Sistem:** Sistem Informasi Pengelolaan Sampah Nasional (SIPSN)
- **Instansi Pengelola:** Kementerian Lingkungan Hidup (KLH) RI
- **Tautan Portal:** [https://sipsn.menlhk.go.id](https://sipsn.menlhk.go.id)
- **Cakupan Spasial:** Kabupaten/Kota di seluruh provinsi di Indonesia
- **Cakupan Temporal:** Tahun 2020 – 2024 (5 tahun)
- **Tanggal Akses (Unduh):** 5 Desember 2026
- **Format & Jumlah File:** Microsoft Excel (`.xlsx`), terdiri dari **25 file mentah** (5 domain data × 5 tahun) yang disimpan di direktori `data/source/<tahun>/` (tidak diunggah ke Git).

---

## 2. Daftar Domain & File Data Mentah

| No  | Domain Data                    | Daftar File (2020–2024)                       | Deskripsi Singkat                                                                                                                                       |
| :-- | :----------------------------- | :-------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 1   | **Capaian Pengelolaan Sampah** | `Capaian_2020.xlsx` – `Capaian_2024.xlsx`     | Rekapitulasi timbulan sampah, pengurangan sampah, penanganan sampah, sampah terkelola, serta persentase capaian pengelolaan tingkat kabupaten/kota.     |
| 2   | **Timbulan Sampah**            | `Timbulan_2020.xlsx` – `Timbulan_2024.xlsx`   | Data volume timbulan sampah harian (ton/hari) dan timbulan sampah tahunan (ton/tahun) berdasarkan wilayah administratif.                                |
| 3   | **Komposisi Sampah**           | `Komposisi_2020.xlsx` – `Komposisi_2024.xlsx` | Persentase komposisi jenis sampah (sisa makanan, kayu/ranting, kertas/karton, plastik, logam, kain, karet/kulit, kaca, dan lainnya).                    |
| 4   | **Sumber Sampah**              | `Sumber_2020.xlsx` – `Sumber_2024.xlsx`       | Distribusi asal timbulan sampah berdasarkan sumber penghasilnya (rumah tangga, perkantoran, pasar, perniagaan, fasilitas publik, kawasan, dan lainnya). |
| 5   | **Ruang Terbuka Hijau (RTH)**  | `RTH_2020.xlsx` – `RTH_2024.xlsx`             | Data luasan Ruang Terbuka Hijau (RTH) publik dan privat tingkat kabupaten/kota sebagai indikator pendukung kondisi lingkungan.                          |

---

## 3. Catatan Karakteristik Data Mentah

1. **Pelaporan Mandiri Daerah (_Self-Reported_):** Data SIPSN dihimpun dari pelaporan pemerintah kabupaten/kota setiap tahun, sehingga jumlah daerah yang melapor bervariasi antar tahun.
2. **Perbedaan Struktur Antar Tahun:** Terdapat variasi nama kolom dan satuan pada beberapa file lintas tahun yang telah dipetakan sebelum proses ETL.
3. **Keterbatasan Kelengkapan Awal:** Beberapa indikator infrastruktur (seperti nilai `0` pada TPA di tahun 2020–2022) merepresentasikan data yang belum dilaporkan (_missing_), bukan nilai nol absolut.

---

## 4. Dokumentasi Terkait

Untuk detail teknis lanjutan mengenai struktur dan hasil pemrosesan dataset ini, silakan merujuk pada dokumen berikut di folder `docs/`:

- **`profil_data.md`** — Profil statistik, kelengkapan, dan temuan anomali pada data mentah.
- **`rowcount_raw.csv` & `skema_kolom_per_tahun.csv`** — Rincian jumlah baris dan pemetaan struktur kolom untuk setiap file per tahun.
- **`log_pembersihan.csv` & `keputusan.md`** — Aturan pra-pemrosesan (_cleaning_) dan keputusan metodologis dalam pipeline ETL.
- **`kamus_data.md` & `kamus_arti.csv`** — Definisi skema dan kolom akhir pada 24 tabel _Gold_ di database PostgreSQL.
