# Panduan dashboard

## 1. Menjalankan
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest -q tests
streamlit run app/Beranda.py   # http://localhost:8501
```
Python 3.11. Excel asli dan Docker tidak diperlukan karena `data/gold` sudah ada di Git.

| Cara | Perintah | Sumber data |
|---|---|---|
| Lokal | `streamlit run app/Beranda.py` | `data/gold/*.parquet` |
| Docker | `docker compose --profile dashboard up -d` | PostgreSQL schema `gold` |

Kalau PostgreSQL di Docker sedang aktif, `streamlit run` di laptop juga membaca dari sana (`localhost:5433`).
Sumber yang sedang dipakai tertulis di bagian bawah tiap halaman.

## 2. Aturan kerja
- Halaman membaca data lewat `gold("nama_tabel")`, tidak langsung dari file atau database.
- Peringkat, tren, dan klaster dihitung di `src/wastewise/analysis`. Halaman hanya memfilter dan menampilkan.
  Pengecualian: halaman Prediksi melatih ulang Random Forest untuk simulasi.
- Commit untuk dashboard diawali `app:`.

## 3. Struktur
```
app/
  Beranda.py
  data_access.py      gold() dan sumber_data()
  components/ui.py    komponen tampilan dan CSS
  assets/             batas provinsi untuk peta
  pages/              Peringkat, Rapor Kota Saya, Kualitas Data, Tren, Tipologi, Skenario, Prediksi
```
```python
from data_access import gold

df = gold("profil_kabkota_terbaru")
```
Hasil `gold()` disimpan di cache selama 10 menit. Alamat database diatur lewat env `WASTEWISE_DB_URL`.

## 4. Halaman dan tabel
Arti setiap kolom ada di `kamus_data.md` (27 tabel). Satuan kolom TPA dan luas RTH belum dikonfirmasi ke SIPSN.

| Halaman | Tabel gold |
|---|---|
| Beranda | `agg_nasional_tahun`, `cakupan_data`, `dim_wilayah` |
| Peringkat | `agg_provinsi_tahun`, `ranking_kabkota_tahun`, `ketimpangan_tahun` |
| Rapor Kota Saya | `profil_kabkota_terbaru`, `status_data_wilayah`, `fact_capaian` |
| Kualitas Data | `cakupan_data`, `status_data_wilayah`, `anomali_data`, `fact_*` |
| Tren | `agg_panel_tren`, `agg_panel_sensitivitas`, `indeks_timbulan_panel`, `dim_waktu` |
| Tipologi | `cluster_hasil`, `cluster_profil`, `cluster_evaluasi`, `cluster_sensitivitas`, `dim_wilayah` |
| Skenario | `skenario_ringkasan`, `skenario_provinsi`, `skenario_potensi` |
| Prediksi | `klasifikasi_data`, `klasifikasi_evaluasi`, `klasifikasi_fitur` |

## 5. Aturan tampilan
1. Grafik mencantumkan jumlah daerah (n). Total nasional antartahun tidak dibandingkan karena cakupannya berubah.
2. Daerah atau tahun tanpa data ditulis "tidak ada di data SIPSN", bukan nol.
3. Tren dibagi dua segmen (2020-2022 dan 2023-2024) dengan garis penanda 2023. Rata-rata berbobot dan median
   ditampilkan berdampingan.
4. Peringkat dihitung per tahun. Provinsi dengan kurang dari 5 daerah diberi label "data terbatas".
5. Persen terkelola 0 diberi catatan "belum tentu nol nyata".
6. Klaster diberi label "pengelompokan deskriptif" dan tidak dipakai untuk saran.
7. Rapor Kota menampilkan tahun data terakhir dan status kelengkapannya.
8. Skenario ditulis sebagai perkiraan dengan asumsi, beserta jumlah daerah tercakup (290 dari 355).
9. Catatan di Kualitas Data ditulis "perlu dilihat", bukan "salah".
10. Kotak "Batasan data" ada di setiap halaman.
11. Angka memakai format Indonesia (`1,33 juta ton`, `7.415`).
12. Sumber dan tanggal akses SIPSN dicantumkan di bagian bawah halaman.
