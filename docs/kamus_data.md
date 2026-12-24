# Kamus data gold

Dibangun otomatis oleh `scripts/build_kamus.py`. Jangan edit file ini langsung: ubah arti di `docs/kamus_arti.csv`, lalu jalankan ulang skrip.

- **Tipe, % kosong, contoh, jumlah baris**: dihitung dari `data/gold/*.parquet`.
- **Status**: `final` = dari kode atau terverifikasi di data; `perlu dicek` = definisi/satuan belum dikonfirmasi ke dokumentasi SIPSN.
- **Catatan tampil**: aturan yang wajib muncul di dashboard (lihat `panduan_dashboard.md` bagian 5).

## Daftar tabel

| tabel | baris | kolom | kunci | dibuat oleh | kegunaan | halaman |
|---|---|---|---|---|---|---|
| [dim_wilayah](#dim_wilayah) | 475 | 4 | id_kabkota | `etl/gold.py` | Daftar 475 kab/kota yang pernah muncul di data 2020-2024. | semua |
| [dim_waktu](#dim_waktu) | 5 | 2 | tahun | `etl/gold.py` | Tahun dan kelompok definisi data. | semua |
| [fact_capaian](#fact_capaian) | 1.545 | 19 | id_kabkota, tahun | `etl/gold.py` | Capaian pengelolaan sampah per kab/kota per tahun (tabel utama). | Rapor Kota, Kualitas Data |
| [fact_komposisi](#fact_komposisi) | 1.190 | 15 | id_kabkota, tahun | `etl/gold.py` | Komposisi 9 jenis sampah; hanya baris valid (jumlah 95-105). | Rapor Kota, Kualitas Data |
| [fact_rth](#fact_rth) | 1.223 | 9 | id_kabkota, tahun | `etl/gold.py` | Luas wilayah dan Ruang Terbuka Hijau. | Kualitas Data |
| [agg_nasional_tahun](#agg_nasional_tahun) | 5 | 4 | tahun | `etl/gold.py` | Ringkasan nasional per tahun (semua daerah yang ada di data). | Beranda |
| [agg_panel_tren](#agg_panel_tren) | 5 | 6 | tahun | `etl/gold.py` | Ringkasan per tahun untuk panel tetap 133 daerah. | Tren |
| [agg_panel_sensitivitas](#agg_panel_sensitivitas) | 10 | 9 | panel, tahun | `analysis/trend.py` | Ringkasan panel tetap vs panel longgar (uji kepekaan tren). | Tren |
| [panel_kabkota](#panel_kabkota) | 1.065 | 11 | id_kabkota, tahun | `analysis/trend.py` | Data per daerah untuk panel longgar (>= 4 tahun). | Tren |
| [indeks_timbulan_panel](#indeks_timbulan_panel) | 5 | 3 | tahun | `analysis/trend.py` | Indeks timbulan panel tetap (2020 = 100). | Tren |
| [agg_provinsi_tahun](#agg_provinsi_tahun) | 186 | 16 | provinsi, tahun | `analysis/ranking.py` | Agregat, interval, dan peringkat provinsi per tahun. | Peringkat |
| [ranking_kabkota_tahun](#ranking_kabkota_tahun) | 1.545 | 16 | id_kabkota, tahun | `analysis/ranking.py` | Peringkat dan persentil kab/kota per tahun. | Peringkat |
| [ketimpangan_tahun](#ketimpangan_tahun) | 15 | 11 | metrik, tahun | `analysis/ranking.py` | Ukuran ketimpangan antardaerah per tahun. | Peringkat |
| [cluster_hasil](#cluster_hasil) | 281 | 15 | id_kabkota | `analysis/cluster.py` | Keanggotaan klaster 281 daerah (data 2024). | Tipologi, Rapor Kota |
| [cluster_profil](#cluster_profil) | 3 | 29 | klaster | `analysis/cluster.py` | Profil median dan rata-rata tiap klaster. | Tipologi |
| [cluster_evaluasi](#cluster_evaluasi) | 4 | 13 | k | `analysis/cluster.py` | Metrik evaluasi untuk k = 3-6. | Tipologi |
| [cluster_sensitivitas](#cluster_sensitivitas) | 5 | 5 | variasi | `analysis/cluster.py` | Kemiripan klaster utama dengan variasi metode. | Tipologi |
| [skenario_potensi](#skenario_potensi) | 870 | 10 | id_kabkota, porsi_kompos_pct | `analysis/scenario.py` | Potensi kompos per daerah per asumsi (2024). | Skenario |
| [skenario_provinsi](#skenario_provinsi) | 102 | 7 | provinsi, porsi_kompos_pct | `analysis/scenario.py` | Potensi kompos per provinsi per asumsi. | Skenario |
| [skenario_ringkasan](#skenario_ringkasan) | 3 | 9 | porsi_kompos_pct | `analysis/scenario.py` | Ringkasan nasional skenario kompos. | Skenario |
| [status_data_wilayah](#status_data_wilayah) | 2.375 | 12 | id_kabkota, tahun | `etl/quality.py` | Grid 475 daerah x 5 tahun: ada/tidaknya dan validitas data tiap tabel. | Kualitas Data, Rapor Kota |
| [cakupan_data](#cakupan_data) | 190 | 11 | provinsi, tahun | `etl/quality.py` | Cakupan pelaporan per provinsi per tahun. | Beranda, Kualitas Data |
| [anomali_data](#anomali_data) | 261 | 9 | (satu baris per catatan) | `etl/quality.py` | Daftar catatan 'perlu dilihat' (261 catatan). | Kualitas Data |
| [klasifikasi_data](#klasifikasi_data) | 577 | 27 | id_kabkota, tahun | `analysis/klasifikasi.py` | Data model klasifikasi 2023-2024: fitur, kelas tinggi/rendah, dan peluang prediksi. | Prediksi |
| [klasifikasi_evaluasi](#klasifikasi_evaluasi) | 4 | 11 | model, set_fitur | `analysis/klasifikasi.py` | Performa model klasifikasi (validasi silang per daerah). | Prediksi |
| [klasifikasi_fitur](#klasifikasi_fitur) | 14 | 7 | fitur | `analysis/klasifikasi.py` | Kepentingan fitur model utama (permutation importance). | Prediksi |
| [profil_kabkota_terbaru](#profil_kabkota_terbaru) | 475 | 44 | id_kabkota | `analysis/profil.py` | Satu baris per daerah: data terbaru, peringkat, komposisi, klaster, status. | Rapor Kota |

Total 27 tabel, 334 kolom; 13 kolom berstatus `perlu dicek`, 0 kolom belum ada arti.

## dim_wilayah

Daftar 475 kab/kota yang pernah muncul di data 2020-2024. Kunci: `id_kabkota`. Dibuat oleh `src/wastewise/etl/gold.py`. 475 baris x 4 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `id_kabkota` | str | 0,0 | aceh__kabacehbarat | Kode wilayah buatan tim (provinsi__kabkota, huruf kecil tanpa spasi), hasil pembakuan nama lewat config/mapping_wilayah.csv. Kunci penghubung antartabel. | kode | clean.py | final |  |
| `provinsi` | str | 0,0 | Aceh | Nama provinsi yang sudah dibakukan. | teks | clean.py (mapping_wilayah) | final |  |
| `kabkota` | str | 0,0 | Kab. Aceh Barat | Nama kabupaten/kota yang sudah dibakukan. | teks | clean.py (mapping_wilayah) | final |  |
| `id_district` | str | 19,4 | 11.05 | Kode district asli dari SIPSN (nilai tahun terakhir yang muncul). | kode | SIPSN | perlu dicek |  |

## dim_waktu

Tahun dan kelompok definisi data. Kunci: `tahun`. Dibuat oleh `src/wastewise/etl/gold.py`. 5 baris x 2 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `tahun` | int64 | 0,0 | 2020 | Tahun data, diambil dari folder file Excel SIPSN (2020-2024). | tahun | load.py | final |  |
| `rezim_definisi` | str | 0,0 | 2020-2022 | Kelompok definisi data: 2020-2022 atau 2023-2024. Struktur data SIPSN berubah di 2023, jadi angka lintas kelompok tidak dibandingkan sebagai naik/turun kinerja. | kategori | clean.py | final | Wajib: garis penanda 2023, 'perubahan struktur data, bukan perbandingan kinerja'. |

## fact_capaian

Capaian pengelolaan sampah per kab/kota per tahun (tabel utama). Kunci: `id_kabkota, tahun`. Dibuat oleh `src/wastewise/etl/gold.py`. 1.545 baris x 19 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `periode` | int64 | 0,0 | 2 | Kolom asli SIPSN; selalu bernilai 2 dan belum dapat ditafsirkan. | - | SIPSN | perlu dicek | Jangan ditampilkan. |
| `jml_timbulan_harian` | float64 | 0,0 | 57.6 | Timbulan sampah per hari. | ton/hari | SIPSN | final | Nilai timbulan dapat berupa estimasi daerah. |
| `jml_timbulan_tahun` | float64 | 0,0 | 2.102e+04 | Timbulan sampah per tahun (= harian x 365, terverifikasi di data). | ton/tahun | SIPSN | final | Nilai timbulan dapat berupa estimasi daerah. |
| `jml_pengurangan_tahun` | float64 | 1,0 | 95.45 | Sampah yang dikurangi per tahun (pembatasan timbulan, pemanfaatan kembali, daur ulang). | ton/tahun | SIPSN; definisi mengikuti Jakstranas (Perpres 97/2017) | perlu dicek |  |
| `persen_pengurangan` | float64 | 1,0 | 0.454 | Persen pengurangan terhadap timbulan tahunan (terverifikasi = jml_pengurangan_tahun / jml_timbulan_tahun x 100). | % | SIPSN | final |  |
| `jml_penanganan_tahun` | float64 | 0,7 | 9275 | Sampah yang ditangani per tahun (pemilahan, pengumpulan, pengangkutan, pengolahan, pemrosesan akhir). | ton/tahun | SIPSN; definisi mengikuti Jakstranas (Perpres 97/2017) | perlu dicek |  |
| `persen_penanganan` | float64 | 0,7 | 44.12 | Persen penanganan terhadap timbulan tahunan. | % | SIPSN | final |  |
| `jml_kelola` | float64 | 0,0 | 9370 | Sampah terkelola per tahun (= pengurangan + penanganan, terverifikasi di data). | ton/tahun | SIPSN | final |  |
| `persen_kelola` | float64 | 0,0 | 44.57 | Persen sampah terkelola dari timbulan tahunan; sama dengan persen pengurangan + persen penanganan (terverifikasi di data). | % | SIPSN | final | Nilai 0 (muncul sejak 2023): 'belum tentu nol nyata'. |
| `jml_daur_ulang` | float64 | 5,8 | 91.25 | Sampah yang didaur ulang per tahun. | ton/tahun | SIPSN | perlu dicek |  |
| `jml_bahan_baku` | float64 | 24,9 | 145.6 | Sampah yang dimanfaatkan sebagai bahan baku per tahun. Banyak kosong di 2020-2022 (45-50%). | ton/tahun | SIPSN | perlu dicek |  |
| `persen_recycling_rate` | float64 | 0,0 | 0.434 | Persen sampah yang didaur ulang atau dipakai sebagai bahan baku, terhadap timbulan tahunan: (jml_daur_ulang + jml_bahan_baku) / jml_timbulan_tahun. | % | SIPSN | final |  |
| `jml_sampah_tpa_sanitary_control` | float64 | 51,6 | 0 | Sampah yang masuk TPA dengan sistem sanitary/controlled landfill. Kosong untuk 2020-2022 (sengaja dikosongkan di clean). | ton/tahun (dugaan) | SIPSN | perlu dicek | 2020-2022 'tidak tersedia', bukan nol. Satuan belum pasti: total TPA median ~2,9x jml_penanganan_tahun. |
| `jml_sampah_tpa_open_dumping` | float64 | 51,6 | 1.278e+04 | Sampah yang masuk TPA open dumping (ditimbun terbuka). Kosong untuk 2020-2022 (sengaja dikosongkan di clean). | ton/tahun (dugaan) | SIPSN | perlu dicek | 2020-2022 'tidak tersedia', bukan nol. Satuan belum pasti (lihat kolom sanitary). |
| `id_kabkota` | str | 0,0 | aceh__kabacehtimur | Kode wilayah buatan tim (provinsi__kabkota, huruf kecil tanpa spasi), hasil pembakuan nama lewat config/mapping_wilayah.csv. Kunci penghubung antartabel. | kode | clean.py | final |  |
| `tahun` | int64 | 0,0 | 2020 | Tahun data, diambil dari folder file Excel SIPSN (2020-2024). | tahun | load.py | final |  |
| `rezim_definisi` | str | 0,0 | 2020-2022 | Kelompok definisi data: 2020-2022 atau 2023-2024. Struktur data SIPSN berubah di 2023, jadi angka lintas kelompok tidak dibandingkan sebagai naik/turun kinerja. | kategori | clean.py | final | Wajib: garis penanda 2023, 'perubahan struktur data, bukan perbandingan kinerja'. |
| `tpa_nol` | bool | 0,0 | False | True bila tahun 2023-2024 dan kedua kolom TPA bernilai 0. Nol dipertahankan, tetapi belum tentu nol nyata. | boolean | clean.py | final | Tampilkan catatan 'belum tentu nol nyata'. |
| `persen_di_luar_rentang` | bool | 0,0 | False | True bila ada kolom persen di baris ini yang < 0 atau > 100. Nilai asli tidak diubah, hanya diberi bendera. | boolean | clean.py | final | Tampilkan sebagai 'perlu dilihat', bukan 'salah'. |

## fact_komposisi

Komposisi 9 jenis sampah; hanya baris valid (jumlah 95-105). Kunci: `id_kabkota, tahun`. Dibuat oleh `src/wastewise/etl/gold.py`. 1.190 baris x 15 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `periode` | int64 | 0,0 | 2 | Kolom asli SIPSN; selalu bernilai 2 dan belum dapat ditafsirkan. | - | SIPSN | perlu dicek | Jangan ditampilkan. |
| `Sisa Makanan` | float64 | 0,5 | 37 | Persen jenis sampah Sisa Makanan terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Kayu Ranting` | float64 | 4,3 | 14 | Persen jenis sampah Kayu Ranting terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Kertas/Karton` | float64 | 0,1 | 5 | Persen jenis sampah Kertas/Karton terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Plastik` | float64 | 0,0 | 26 | Persen jenis sampah Plastik terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Logam` | float64 | 2,5 | 5 | Persen jenis sampah Logam terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Kain` | float64 | 5,1 | 3 | Persen jenis sampah Kain terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Karet/Kulit` | float64 | 10,0 | 2 | Persen jenis sampah Karet/Kulit terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Kaca` | float64 | 5,6 | 4 | Persen jenis sampah Kaca terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Lainnya` | float64 | 5,8 | 4 | Persen jenis sampah Lainnya terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `id_kabkota` | str | 0,0 | aceh__kabacehtimur | Kode wilayah buatan tim (provinsi__kabkota, huruf kecil tanpa spasi), hasil pembakuan nama lewat config/mapping_wilayah.csv. Kunci penghubung antartabel. | kode | clean.py | final |  |
| `tahun` | int64 | 0,0 | 2020 | Tahun data, diambil dari folder file Excel SIPSN (2020-2024). | tahun | load.py | final |  |
| `rezim_definisi` | str | 0,0 | 2020-2022 | Kelompok definisi data: 2020-2022 atau 2023-2024. Struktur data SIPSN berubah di 2023, jadi angka lintas kelompok tidak dibandingkan sebagai naik/turun kinerja. | kategori | clean.py | final | Wajib: garis penanda 2023, 'perubahan struktur data, bukan perbandingan kinerja'. |
| `jumlah_baris` | float64 | 0,0 | 100 | Jumlah persen 9 jenis sampah di baris ini. Di gold hanya baris 95-105 yang disimpan. | % | clean.py | final |  |
| `jumlah_valid` | bool | 0,0 | True | True bila jumlah 9 jenis berada di rentang 95-105. Di fact_komposisi selalu True (baris tidak valid tidak dimuat). | boolean | clean.py | final |  |

## fact_rth

Luas wilayah dan Ruang Terbuka Hijau. Kunci: `id_kabkota, tahun`. Dibuat oleh `src/wastewise/etl/gold.py`. 1.223 baris x 9 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `luas_wa_kab_kota` | float64 | 0,4 | 6041 | Luas wilayah administrasi kabupaten/kota. | km² (dugaan dari besaran: median 1.485) | SIPSN (RTH) | perlu dicek |  |
| `luas_wa_ibukota_kab` | float64 | 22,4 | 77.6 | Luas wilayah ibu kota kabupaten. Sekitar 21-24% kosong. | km² (dugaan) | SIPSN (RTH) | perlu dicek |  |
| `luas_rth` | float64 | 0,9 | 0.0757 | Luas Ruang Terbuka Hijau. | km² (dugaan) | SIPSN (RTH) | perlu dicek |  |
| `persen_luas_rth` | float64 | 1,0 | 0 | Persen luas RTH terhadap luas wilayah kab/kota (terverifikasi = luas_rth / luas_wa_kab_kota x 100). | % | SIPSN (RTH) | final | Ada nilai > 100: tampilkan 'perlu dilihat'. |
| `id_kabkota` | str | 0,0 | aceh__kabacehtimur | Kode wilayah buatan tim (provinsi__kabkota, huruf kecil tanpa spasi), hasil pembakuan nama lewat config/mapping_wilayah.csv. Kunci penghubung antartabel. | kode | clean.py | final |  |
| `tahun` | int64 | 0,0 | 2020 | Tahun data, diambil dari folder file Excel SIPSN (2020-2024). | tahun | load.py | final |  |
| `rezim_definisi` | str | 0,0 | 2020-2022 | Kelompok definisi data: 2020-2022 atau 2023-2024. Struktur data SIPSN berubah di 2023, jadi angka lintas kelompok tidak dibandingkan sebagai naik/turun kinerja. | kategori | clean.py | final | Wajib: garis penanda 2023, 'perubahan struktur data, bukan perbandingan kinerja'. |
| `persen_di_luar_rentang` | bool | 0,0 | False | True bila ada kolom persen di baris ini yang < 0 atau > 100. Nilai asli tidak diubah, hanya diberi bendera. | boolean | clean.py | final | Tampilkan sebagai 'perlu dilihat', bukan 'salah'. |
| `rth_valid` | bool | 0,0 | True | True bila persen_luas_rth <= 100 dan luas_rth <= luas wilayah kab/kota. | boolean | clean.py | final |  |

## agg_nasional_tahun

Ringkasan nasional per tahun (semua daerah yang ada di data). Kunci: `tahun`. Dibuat oleh `src/wastewise/etl/gold.py`. 5 baris x 4 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `tahun` | int64 | 0,0 | 2020 | Tahun data, diambil dari folder file Excel SIPSN (2020-2024). | tahun | load.py | final |  |
| `n_daerah_melapor` | int64 | 0,0 | 234 | Jumlah kab/kota yang ada di data Capaian tahun itu. | daerah | gold.py | final | Total nasional antartahun tidak dibandingkan langsung karena jumlah daerah berubah. |
| `timbulan_juta_ton` | float64 | 0,0 | 27.59 | Total timbulan sampah setahun dari daerah yang dihitung. | juta ton/tahun | turunan (jumlah jml_timbulan_tahun) | final |  |
| `dalam_panel_tetap` | int64 | 0,0 | 133 | Jumlah daerah panel tetap (ada di kelima tahun) pada tahun itu; selalu 133. | daerah | gold.py | final |  |

## agg_panel_tren

Ringkasan per tahun untuk panel tetap 133 daerah. Kunci: `tahun`. Dibuat oleh `src/wastewise/etl/gold.py`. 5 baris x 6 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `tahun` | int64 | 0,0 | 2020 | Tahun data, diambil dari folder file Excel SIPSN (2020-2024). | tahun | load.py | final |  |
| `rezim_definisi` | str | 0,0 | 2020-2022 | Kelompok definisi data: 2020-2022 atau 2023-2024. Struktur data SIPSN berubah di 2023, jadi angka lintas kelompok tidak dibandingkan sebagai naik/turun kinerja. | kategori | clean.py | final | Wajib: garis penanda 2023, 'perubahan struktur data, bukan perbandingan kinerja'. |
| `n_daerah` | int64 | 0,0 | 133 | Jumlah kab/kota yang masuk perhitungan baris ini. | daerah | turunan | final |  |
| `timbulan_juta_ton` | float64 | 0,0 | 18.46 | Total timbulan sampah setahun dari daerah yang dihitung. | juta ton/tahun | turunan (jumlah jml_timbulan_tahun) | final |  |
| `kelola_berbobot_pct` | float64 | 0,0 | 64.45 | Persen sampah terkelola, dirata-rata dengan bobot timbulan (daerah penghasil sampah besar lebih berpengaruh). Menggambarkan porsi sampah yang terkelola. | % | turunan (rata-rata berbobot persen_kelola) | final | Tampilkan berdampingan dengan versi median. |
| `kelola_median_pct` | float64 | 0,0 | 65.99 | Median persen terkelola antardaerah. Menggambarkan kondisi daerah 'tengah', tidak didominasi kota besar. | % | turunan (median persen_kelola) | final |  |

## agg_panel_sensitivitas

Ringkasan panel tetap vs panel longgar (uji kepekaan tren). Kunci: `panel, tahun`. Dibuat oleh `src/wastewise/analysis/trend.py`. 10 baris x 9 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `panel` | str | 0,0 | tetap | Jenis panel: 'tetap' (ada di 5 tahun, 133 daerah) atau 'longgar' (ada di minimal 4 dari 5 tahun). | kategori | trend.py | final |  |
| `tahun` | int64 | 0,0 | 2020 | Tahun data, diambil dari folder file Excel SIPSN (2020-2024). | tahun | load.py | final |  |
| `n_daerah` | int64 | 0,0 | 133 | Jumlah kab/kota yang masuk perhitungan baris ini. | daerah | turunan | final |  |
| `timbulan_juta_ton` | float64 | 0,0 | 18.46 | Total timbulan sampah setahun dari daerah yang dihitung. | juta ton/tahun | turunan (jumlah jml_timbulan_tahun) | final |  |
| `kelola_berbobot_pct` | float64 | 0,0 | 64.45 | Persen sampah terkelola, dirata-rata dengan bobot timbulan (daerah penghasil sampah besar lebih berpengaruh). Menggambarkan porsi sampah yang terkelola. | % | turunan (rata-rata berbobot persen_kelola) | final | Tampilkan berdampingan dengan versi median. |
| `kelola_median_pct` | float64 | 0,0 | 65.99 | Median persen terkelola antardaerah. Menggambarkan kondisi daerah 'tengah', tidak didominasi kota besar. | % | turunan (median persen_kelola) | final |  |
| `recycling_berbobot_pct` | float64 | 0,0 | 9.15 | Recycling rate dirata-rata dengan bobot timbulan. | % | turunan (rata-rata berbobot persen_recycling_rate) | final |  |
| `recycling_median_pct` | float64 | 0,0 | 6.2 | Median recycling rate antardaerah. | % | turunan (median persen_recycling_rate) | final |  |
| `rezim_definisi` | str | 0,0 | 2020-2022 | Kelompok definisi data: 2020-2022 atau 2023-2024. Struktur data SIPSN berubah di 2023, jadi angka lintas kelompok tidak dibandingkan sebagai naik/turun kinerja. | kategori | clean.py | final | Wajib: garis penanda 2023, 'perubahan struktur data, bukan perbandingan kinerja'. |

## panel_kabkota

Data per daerah untuk panel longgar (>= 4 tahun). Kunci: `id_kabkota, tahun`. Dibuat oleh `src/wastewise/analysis/trend.py`. 1.065 baris x 11 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `id_kabkota` | str | 0,0 | aceh__kabacehtimur | Kode wilayah buatan tim (provinsi__kabkota, huruf kecil tanpa spasi), hasil pembakuan nama lewat config/mapping_wilayah.csv. Kunci penghubung antartabel. | kode | clean.py | final |  |
| `provinsi` | str | 0,0 | Aceh | Nama provinsi yang sudah dibakukan. | teks | clean.py (mapping_wilayah) | final |  |
| `kabkota` | str | 0,0 | Kab. Aceh Timur | Nama kabupaten/kota yang sudah dibakukan. | teks | clean.py (mapping_wilayah) | final |  |
| `tahun` | int64 | 0,0 | 2020 | Tahun data, diambil dari folder file Excel SIPSN (2020-2024). | tahun | load.py | final |  |
| `rezim_definisi` | str | 0,0 | 2020-2022 | Kelompok definisi data: 2020-2022 atau 2023-2024. Struktur data SIPSN berubah di 2023, jadi angka lintas kelompok tidak dibandingkan sebagai naik/turun kinerja. | kategori | clean.py | final | Wajib: garis penanda 2023, 'perubahan struktur data, bukan perbandingan kinerja'. |
| `jml_timbulan_tahun` | float64 | 0,0 | 2.102e+04 | Timbulan sampah per tahun (= harian x 365, terverifikasi di data). | ton/tahun | SIPSN | final | Nilai timbulan dapat berupa estimasi daerah. |
| `persen_kelola` | float64 | 0,0 | 44.57 | Persen sampah terkelola dari timbulan tahunan; sama dengan persen pengurangan + persen penanganan (terverifikasi di data). | % | SIPSN | final | Nilai 0 (muncul sejak 2023): 'belum tentu nol nyata'. |
| `persen_recycling_rate` | float64 | 0,0 | 0.434 | Persen sampah yang didaur ulang atau dipakai sebagai bahan baku, terhadap timbulan tahunan: (jml_daur_ulang + jml_bahan_baku) / jml_timbulan_tahun. | % | SIPSN | final |  |
| `n_tahun_ada` | int64 | 0,0 | 4 | Jumlah tahun (0-5) daerah ini ada di data Capaian. | tahun | turunan | final |  |
| `dalam_panel_tetap` | bool | 0,0 | False | True bila daerah ada di data Capaian kelima tahun 2020-2024 (133 daerah). Dipakai untuk tren yang sebanding. | boolean | turunan | final |  |
| `dalam_panel_longgar` | bool | 0,0 | True | True bila daerah ada di minimal 4 dari 5 tahun. Tabel ini hanya berisi daerah panel longgar. | boolean | trend.py | final |  |

## indeks_timbulan_panel

Indeks timbulan panel tetap (2020 = 100). Kunci: `tahun`. Dibuat oleh `src/wastewise/analysis/trend.py`. 5 baris x 3 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `tahun` | int64 | 0,0 | 2020 | Tahun data, diambil dari folder file Excel SIPSN (2020-2024). | tahun | load.py | final |  |
| `indeks_total` | float64 | 0,0 | 100 | Total timbulan panel tetap dibanding 2020 (2020 = 100). | indeks | trend.py | final | Tetap pakai penanda 2023. |
| `indeks_median_daerah` | float64 | 0,0 | 100 | Median indeks timbulan per daerah (tiap daerah: 2020 = 100). | indeks | trend.py | final |  |

## agg_provinsi_tahun

Agregat, interval, dan peringkat provinsi per tahun. Kunci: `provinsi, tahun`. Dibuat oleh `src/wastewise/analysis/ranking.py`. 186 baris x 16 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `provinsi` | str | 0,0 | Aceh | Nama provinsi yang sudah dibakukan. | teks | clean.py (mapping_wilayah) | final |  |
| `tahun` | int64 | 0,0 | 2020 | Tahun data, diambil dari folder file Excel SIPSN (2020-2024). | tahun | load.py | final |  |
| `n_melapor` | int64 | 0,0 | 8 | Jumlah kab/kota di provinsi itu yang ada di data Capaian tahun itu. | daerah | ranking.py | final | Wajib disebut di grafik. |
| `timbulan_ton` | float64 | 0,0 | 2.476e+05 | Total timbulan sampah tahunan provinsi (hanya daerah yang ada di data). | ton/tahun | ranking.py | final |  |
| `kelola_berbobot_pct` | float64 | 0,0 | 70.59 | Persen sampah terkelola, dirata-rata dengan bobot timbulan (daerah penghasil sampah besar lebih berpengaruh). Menggambarkan porsi sampah yang terkelola. | % | turunan (rata-rata berbobot persen_kelola) | final | Tampilkan berdampingan dengan versi median. |
| `kelola_median_pct` | float64 | 0,0 | 67.35 | Median persen terkelola antardaerah. Menggambarkan kondisi daerah 'tengah', tidak didominasi kota besar. | % | turunan (median persen_kelola) | final |  |
| `recycling_berbobot_pct` | float64 | 0,0 | 5.83 | Recycling rate dirata-rata dengan bobot timbulan. | % | turunan (rata-rata berbobot persen_recycling_rate) | final |  |
| `recycling_median_pct` | float64 | 0,0 | 1.61 | Median recycling rate antardaerah. | % | turunan (median persen_recycling_rate) | final |  |
| `kelola_median_ci_bawah` | float64 | 8,6 | 36.13 | Batas bawah interval kepercayaan 95% median persen terkelola (bootstrap 1.000 kali). Kosong bila daerah < 2. | % | ranking.py | final |  |
| `kelola_median_ci_atas` | float64 | 8,6 | 71.78 | Batas atas interval kepercayaan 95% median persen terkelola (bootstrap 1.000 kali). Kosong bila daerah < 2. | % | ranking.py | final |  |
| `timbulan_juta_ton` | float64 | 0,0 | 0.25 | Total timbulan sampah setahun dari daerah yang dihitung. | juta ton/tahun | turunan (jumlah jml_timbulan_tahun) | final |  |
| `rezim_definisi` | str | 0,0 | 2020-2022 | Kelompok definisi data: 2020-2022 atau 2023-2024. Struktur data SIPSN berubah di 2023, jadi angka lintas kelompok tidak dibandingkan sebagai naik/turun kinerja. | kategori | clean.py | final | Wajib: garis penanda 2023, 'perubahan struktur data, bukan perbandingan kinerja'. |
| `lolos_ambang` | bool | 0,0 | True | True bila provinsi punya minimal 5 daerah melapor tahun itu. | boolean | ranking.py | final | False tetap tampil dengan label 'data terbatas'. |
| `label_data` | str | 0,0 | peringkat_utama | 'peringkat_utama' bila lolos ambang, 'data_terbatas' bila tidak. | kategori | ranking.py | final |  |
| `peringkat_kelola_berbobot` | Int64 | 37,1 | 4 | Peringkat provinsi per tahun menurut kelola_berbobot_pct (1 = tertinggi). Hanya provinsi lolos ambang; nilai seri memakai peringkat terkecil. | peringkat | ranking.py | final | Jangan bandingkan peringkat lintas 2022 ke 2023. |
| `peringkat_kelola_median` | Int64 | 37,1 | 7 | Peringkat provinsi per tahun menurut kelola_median_pct (1 = tertinggi). Hanya provinsi lolos ambang. | peringkat | ranking.py | final | Jangan bandingkan peringkat lintas 2022 ke 2023. |

## ranking_kabkota_tahun

Peringkat dan persentil kab/kota per tahun. Kunci: `id_kabkota, tahun`. Dibuat oleh `src/wastewise/analysis/ranking.py`. 1.545 baris x 16 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `id_kabkota` | str | 0,0 | aceh__kabacehtimur | Kode wilayah buatan tim (provinsi__kabkota, huruf kecil tanpa spasi), hasil pembakuan nama lewat config/mapping_wilayah.csv. Kunci penghubung antartabel. | kode | clean.py | final |  |
| `provinsi` | str | 0,0 | Aceh | Nama provinsi yang sudah dibakukan. | teks | clean.py (mapping_wilayah) | final |  |
| `kabkota` | str | 0,0 | Kab. Aceh Timur | Nama kabupaten/kota yang sudah dibakukan. | teks | clean.py (mapping_wilayah) | final |  |
| `tahun` | int64 | 0,0 | 2020 | Tahun data, diambil dari folder file Excel SIPSN (2020-2024). | tahun | load.py | final |  |
| `rezim_definisi` | str | 0,0 | 2020-2022 | Kelompok definisi data: 2020-2022 atau 2023-2024. Struktur data SIPSN berubah di 2023, jadi angka lintas kelompok tidak dibandingkan sebagai naik/turun kinerja. | kategori | clean.py | final | Wajib: garis penanda 2023, 'perubahan struktur data, bukan perbandingan kinerja'. |
| `jml_timbulan_harian` | float64 | 0,0 | 57.6 | Timbulan sampah per hari. | ton/hari | SIPSN | final | Nilai timbulan dapat berupa estimasi daerah. |
| `persen_kelola` | float64 | 0,0 | 44.57 | Persen sampah terkelola dari timbulan tahunan; sama dengan persen pengurangan + persen penanganan (terverifikasi di data). | % | SIPSN | final | Nilai 0 (muncul sejak 2023): 'belum tentu nol nyata'. |
| `persen_recycling_rate` | float64 | 0,0 | 0.434 | Persen sampah yang didaur ulang atau dipakai sebagai bahan baku, terhadap timbulan tahunan: (jml_daur_ulang + jml_bahan_baku) / jml_timbulan_tahun. | % | SIPSN | final |  |
| `peringkat_persen_kelola` | Int64 | 0,0 | 132 | Peringkat nasional menurut persen terkelola pada tahun itu (1 = tertinggi; nilai seri memakai peringkat terkecil). | peringkat | ranking.py | final | Sebutkan n_nasional; jangan bandingkan lintas 2022 ke 2023. |
| `persentil_persen_kelola` | float64 | 0,0 | 44 | Posisi relatif nasional (0-100); tinggi = lebih baik dari kebanyakan daerah. | persentil | ranking.py | final |  |
| `peringkat_prov_persen_kelola` | Int64 | 0,0 | 6 | Peringkat dalam provinsi menurut persen terkelola (1 = tertinggi). | peringkat | ranking.py | final | Sebutkan n_provinsi. |
| `peringkat_persen_recycling_rate` | Int64 | 0,0 | 170 | Peringkat nasional menurut recycling rate (1 = tertinggi). | peringkat | ranking.py | final |  |
| `persentil_persen_recycling_rate` | float64 | 0,0 | 27.8 | Posisi relatif nasional recycling rate (0-100); tinggi = lebih baik. | persentil | ranking.py | final |  |
| `peringkat_prov_persen_recycling_rate` | Int64 | 0,0 | 5 | Peringkat dalam provinsi menurut recycling rate (1 = tertinggi). | peringkat | ranking.py | final |  |
| `n_nasional` | int64 | 0,0 | 234 | Jumlah daerah yang diperingkat secara nasional pada tahun itu. | daerah | ranking.py | final |  |
| `n_provinsi` | int64 | 0,0 | 8 | Jumlah daerah yang diperingkat di provinsinya pada tahun itu. | daerah | ranking.py | final |  |

## ketimpangan_tahun

Ukuran ketimpangan antardaerah per tahun. Kunci: `metrik, tahun`. Dibuat oleh `src/wastewise/analysis/ranking.py`. 15 baris x 11 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `tahun` | int64 | 0,0 | 2020 | Tahun data, diambil dari folder file Excel SIPSN (2020-2024). | tahun | load.py | final |  |
| `n_daerah` | int64 | 0,0 | 234 | Jumlah kab/kota yang masuk perhitungan baris ini. | daerah | turunan | final |  |
| `rata_rata` | float64 | 0,0 | 323.1 | Rata-rata antardaerah. | sesuai metrik | ranking.py | final |  |
| `median` | float64 | 0,0 | 159.5 | Median antardaerah. | sesuai metrik | ranking.py | final |  |
| `p10` | float64 | 0,0 | 47.37 | Persentil 10: 10% daerah berada di bawah nilai ini. | sesuai metrik | ranking.py | final |  |
| `p90` | float64 | 0,0 | 813.6 | Persentil 90: 10% daerah berada di atas nilai ini. | sesuai metrik | ranking.py | final |  |
| `cv` | float64 | 0,0 | 1.253 | Koefisien variasi = simpangan baku / rata-rata. Makin besar, makin timpang. | rasio | ranking.py | final |  |
| `p90_p10` | float64 | 26,7 | 17.18 | Rasio P90 / P10. Kosong bila P10 <= 0. | rasio | ranking.py | final |  |
| `p90_minus_p10` | float64 | 0,0 | 766.3 | Selisih P90 - P10. | sesuai metrik | ranking.py | final |  |
| `metrik` | str | 0,0 | jml_timbulan_harian | Kolom yang diukur ketimpangannya: jml_timbulan_harian, persen_kelola, atau persen_recycling_rate. | kategori | ranking.py | final |  |
| `rezim_definisi` | str | 0,0 | 2020-2022 | Kelompok definisi data: 2020-2022 atau 2023-2024. Struktur data SIPSN berubah di 2023, jadi angka lintas kelompok tidak dibandingkan sebagai naik/turun kinerja. | kategori | clean.py | final | Wajib: garis penanda 2023, 'perubahan struktur data, bukan perbandingan kinerja'. |

## cluster_hasil

Keanggotaan klaster 281 daerah (data 2024). Kunci: `id_kabkota`. Dibuat oleh `src/wastewise/analysis/cluster.py`. 281 baris x 15 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `id_kabkota` | str | 0,0 | aceh__kabacehselatan | Kode wilayah buatan tim (provinsi__kabkota, huruf kecil tanpa spasi), hasil pembakuan nama lewat config/mapping_wilayah.csv. Kunci penghubung antartabel. | kode | clean.py | final |  |
| `provinsi` | str | 0,0 | Aceh | Nama provinsi yang sudah dibakukan. | teks | clean.py (mapping_wilayah) | final |  |
| `kabkota` | str | 0,0 | Kab. Aceh Selatan | Nama kabupaten/kota yang sudah dibakukan. | teks | clean.py (mapping_wilayah) | final |  |
| `tahun` | int64 | 0,0 | 2024 | Tahun data, diambil dari folder file Excel SIPSN (2020-2024). | tahun | load.py | final |  |
| `klaster` | int64 | 0,0 | 1 | Nomor kelompok hasil klaster tahun 2024 (1 = kelompok terbesar). Kosong = belum dikelompokkan. | kategori | cluster.py | final | Label 'pengelompokan deskriptif'; 194 daerah 'belum dikelompokkan'. |
| `k_terpilih` | int64 | 0,0 | 3 | Jumlah klaster yang dipilih. | klaster | cluster.py | final |  |
| `status_stabilitas` | str | 0,0 | stabil | 'stabil' atau 'tidak_stabil' menurut aturan ARI dan ukuran klaster. | kategori | cluster.py | final |  |
| `kategori_silhouette` | str | 0,0 | tidak ada struktur berarti (pengelompoka... | Kategori kekuatan struktur klaster (Kaufman-Rousseeuw): tidak ada struktur berarti / lemah / wajar / kuat. | kategori | cluster.py | final |  |
| `untuk_rekomendasi` | bool | 0,0 | False | True hanya bila silhouette > 0,25 DAN klaster stabil. Saat ini False: klaster tidak dipakai sebagai dasar saran tindakan. | boolean | cluster.py (aturan beku) | final | Saran tindakan tidak boleh bersumber dari klaster. |
| `keterangan` | str | 0,0 | pengelompokan deskriptif; tidak dipakai ... | Teks penggunaan: 'boleh dipakai sebagai gambaran' atau 'pengelompokan deskriptif; tidak dipakai untuk rekomendasi'. | teks | cluster.py | final |  |
| `jarak_ke_pusat` | float64 | 0,0 | 1.061 | Jarak daerah ke pusat klasternya di ruang fitur terstandar (kecil = khas kelompoknya). | SD | cluster.py | final |  |
| `silhouette_titik` | float64 | 0,0 | 0.415 | Silhouette per daerah (-1 s.d. 1); negatif = lebih mirip kelompok lain. | skor | cluster.py | final |  |
| `pca_1` | float64 | 0,0 | -2.179 | Koordinat sumbu 1 hasil PCA, hanya untuk gambar sebaran. | - | cluster.py | final | Hanya untuk visual; jangan ditafsirkan sebagai indikator. |
| `pca_2` | float64 | 0,0 | -0.933 | Koordinat sumbu 2 hasil PCA, hanya untuk gambar sebaran. | - | cluster.py | final | Hanya untuk visual. |
| `nama_klaster` | string | 0,0 | Timbulan lebih kecil; TPA open dumping; ... | Nama deskriptif kelompok, ditulis tim setelah melihat profil (config/nama_klaster.csv). | teks | config/nama_klaster.csv | final |  |

## cluster_profil

Profil median dan rata-rata tiap klaster. Kunci: `klaster`. Dibuat oleh `src/wastewise/analysis/cluster.py`. 3 baris x 29 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `klaster` | int64 | 0,0 | 1 | Nomor kelompok hasil klaster tahun 2024 (1 = kelompok terbesar). Kosong = belum dikelompokkan. | kategori | cluster.py | final | Label 'pengelompokan deskriptif'; 194 daerah 'belum dikelompokkan'. |
| `jml_timbulan_harian_median` | float64 | 0,0 | 110.4 | Median fitur (nama sebelum _median) di dalam klaster. porsi_tpa_sanitary = TPA sanitary / (sanitary + open dumping), skala 0-1; jenis sampah dalam %. | sesuai fitur | cluster.py | final |  |
| `persen_kelola_median` | float64 | 0,0 | 3.555 | Median fitur (nama sebelum _median) di dalam klaster. porsi_tpa_sanitary = TPA sanitary / (sanitary + open dumping), skala 0-1; jenis sampah dalam %. | sesuai fitur | cluster.py | final |  |
| `persen_recycling_rate_median` | float64 | 0,0 | 1.795 | Median fitur (nama sebelum _median) di dalam klaster. porsi_tpa_sanitary = TPA sanitary / (sanitary + open dumping), skala 0-1; jenis sampah dalam %. | sesuai fitur | cluster.py | final |  |
| `porsi_tpa_sanitary_median` | float64 | 0,0 | 0 | Median fitur (nama sebelum _median) di dalam klaster. porsi_tpa_sanitary = TPA sanitary / (sanitary + open dumping), skala 0-1; jenis sampah dalam %. | sesuai fitur | cluster.py | final |  |
| `Sisa Makanan_median` | float64 | 0,0 | 31.07 | Median fitur (nama sebelum _median) di dalam klaster. porsi_tpa_sanitary = TPA sanitary / (sanitary + open dumping), skala 0-1; jenis sampah dalam %. | sesuai fitur | cluster.py | final |  |
| `Kayu Ranting_median` | float64 | 0,0 | 13.4 | Median fitur (nama sebelum _median) di dalam klaster. porsi_tpa_sanitary = TPA sanitary / (sanitary + open dumping), skala 0-1; jenis sampah dalam %. | sesuai fitur | cluster.py | final |  |
| `Kertas/Karton_median` | float64 | 0,0 | 10 | Median fitur (nama sebelum _median) di dalam klaster. porsi_tpa_sanitary = TPA sanitary / (sanitary + open dumping), skala 0-1; jenis sampah dalam %. | sesuai fitur | cluster.py | final |  |
| `Plastik_median` | float64 | 0,0 | 18.64 | Median fitur (nama sebelum _median) di dalam klaster. porsi_tpa_sanitary = TPA sanitary / (sanitary + open dumping), skala 0-1; jenis sampah dalam %. | sesuai fitur | cluster.py | final |  |
| `Logam_median` | float64 | 0,0 | 3.5 | Median fitur (nama sebelum _median) di dalam klaster. porsi_tpa_sanitary = TPA sanitary / (sanitary + open dumping), skala 0-1; jenis sampah dalam %. | sesuai fitur | cluster.py | final |  |
| `Kain_median` | float64 | 0,0 | 3 | Median fitur (nama sebelum _median) di dalam klaster. porsi_tpa_sanitary = TPA sanitary / (sanitary + open dumping), skala 0-1; jenis sampah dalam %. | sesuai fitur | cluster.py | final |  |
| `Karet/Kulit_median` | float64 | 0,0 | 2.2 | Median fitur (nama sebelum _median) di dalam klaster. porsi_tpa_sanitary = TPA sanitary / (sanitary + open dumping), skala 0-1; jenis sampah dalam %. | sesuai fitur | cluster.py | final |  |
| `Kaca_median` | float64 | 0,0 | 2 | Median fitur (nama sebelum _median) di dalam klaster. porsi_tpa_sanitary = TPA sanitary / (sanitary + open dumping), skala 0-1; jenis sampah dalam %. | sesuai fitur | cluster.py | final |  |
| `Lainnya_median` | float64 | 0,0 | 6.55 | Median fitur (nama sebelum _median) di dalam klaster. porsi_tpa_sanitary = TPA sanitary / (sanitary + open dumping), skala 0-1; jenis sampah dalam %. | sesuai fitur | cluster.py | final |  |
| `jml_timbulan_harian_rata2` | float64 | 0,0 | 171.4 | Rata-rata fitur (nama sebelum _rata2) di dalam klaster. | sesuai fitur | cluster.py | final |  |
| `persen_kelola_rata2` | float64 | 0,0 | 8.385 | Rata-rata fitur (nama sebelum _rata2) di dalam klaster. | sesuai fitur | cluster.py | final |  |
| `persen_recycling_rate_rata2` | float64 | 0,0 | 5.141 | Rata-rata fitur (nama sebelum _rata2) di dalam klaster. | sesuai fitur | cluster.py | final |  |
| `porsi_tpa_sanitary_rata2` | float64 | 0,0 | 0.123 | Rata-rata fitur (nama sebelum _rata2) di dalam klaster. | sesuai fitur | cluster.py | final |  |
| `Sisa Makanan_rata2` | float64 | 0,0 | 33.85 | Rata-rata fitur (nama sebelum _rata2) di dalam klaster. | sesuai fitur | cluster.py | final |  |
| `Kayu Ranting_rata2` | float64 | 0,0 | 15.57 | Rata-rata fitur (nama sebelum _rata2) di dalam klaster. | sesuai fitur | cluster.py | final |  |
| `Kertas/Karton_rata2` | float64 | 0,0 | 10.52 | Rata-rata fitur (nama sebelum _rata2) di dalam klaster. | sesuai fitur | cluster.py | final |  |
| `Plastik_rata2` | float64 | 0,0 | 19.21 | Rata-rata fitur (nama sebelum _rata2) di dalam klaster. | sesuai fitur | cluster.py | final |  |
| `Logam_rata2` | float64 | 0,0 | 4.236 | Rata-rata fitur (nama sebelum _rata2) di dalam klaster. | sesuai fitur | cluster.py | final |  |
| `Kain_rata2` | float64 | 0,0 | 3.248 | Rata-rata fitur (nama sebelum _rata2) di dalam klaster. | sesuai fitur | cluster.py | final |  |
| `Karet/Kulit_rata2` | float64 | 0,0 | 3.087 | Rata-rata fitur (nama sebelum _rata2) di dalam klaster. | sesuai fitur | cluster.py | final |  |
| `Kaca_rata2` | float64 | 0,0 | 3.056 | Rata-rata fitur (nama sebelum _rata2) di dalam klaster. | sesuai fitur | cluster.py | final |  |
| `Lainnya_rata2` | float64 | 0,0 | 8.51 | Rata-rata fitur (nama sebelum _rata2) di dalam klaster. | sesuai fitur | cluster.py | final |  |
| `n_daerah` | int64 | 0,0 | 106 | Jumlah kab/kota yang masuk perhitungan baris ini. | daerah | turunan | final |  |
| `pct_daerah` | float64 | 0,0 | 37.7 | Persen daerah yang masuk klaster ini (dari 281). | % | cluster.py | final |  |

## cluster_evaluasi

Metrik evaluasi untuk k = 3-6. Kunci: `k`. Dibuat oleh `src/wastewise/analysis/cluster.py`. 4 baris x 13 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `k` | int64 | 0,0 | 3 | Jumlah klaster yang dicoba (3-6). | klaster | cluster.py | final |  |
| `silhouette` | float64 | 0,0 | 0.197 | Rata-rata silhouette (-1 s.d. 1): makin tinggi, kelompok makin terpisah jelas. | skor | cluster.py | final |  |
| `inertia` | float64 | 0,0 | 1269 | Jumlah kuadrat jarak titik ke pusat klasternya (K-Means). | skor | cluster.py | final |  |
| `calinski_harabasz` | float64 | 0,0 | 76.43 | Indeks Calinski-Harabasz: makin tinggi makin baik. | skor | cluster.py | final |  |
| `davies_bouldin` | float64 | 0,0 | 1.601 | Indeks Davies-Bouldin: makin rendah makin baik. | skor | cluster.py | final |  |
| `ukuran_min_pct` | float64 | 0,0 | 27.4 | Ukuran klaster terkecil sebagai persen dari semua daerah (syarat >= 5%). | % | cluster.py | final |  |
| `selisih_pusat_min_sd` | float64 | 0,0 | 1.221 | Selisih terbesar antarpusat klaster untuk pasangan klaster yang paling mirip, dalam satuan SD (syarat >= 0,5). | SD | cluster.py | final |  |
| `ari_boot_median` | float64 | 0,0 | 0.89 | Median Adjusted Rand Index antara klaster utama dan klaster dari 200 sampel bootstrap 80% (syarat >= 0,70). | skor 0-1 | cluster.py | final |  |
| `ari_boot_p5` | float64 | 0,0 | 0.368 | Persentil 5 ARI bootstrap. | skor 0-1 | cluster.py | final |  |
| `ari_seed_min` | float64 | 0,0 | 0.977 | ARI terendah terhadap 20 seed acak lain. | skor 0-1 | cluster.py | final |  |
| `ari_kmeans_ward` | float64 | 0,0 | 0.536 | ARI antara K-Means dan klaster hierarki Ward (syarat >= 0,50). | skor 0-1 | cluster.py | final |  |
| `terpilih` | bool | 0,0 | True | True untuk k yang dipilih menurut aturan beku. | boolean | cluster.py | final |  |
| `kategori_silhouette` | str | 0,0 | tidak ada struktur berarti (pengelompoka... | Kategori kekuatan struktur klaster (Kaufman-Rousseeuw): tidak ada struktur berarti / lemah / wajar / kuat. | kategori | cluster.py | final |  |

## cluster_sensitivitas

Kemiripan klaster utama dengan variasi metode. Kunci: `variasi`. Dibuat oleh `src/wastewise/analysis/cluster.py`. 5 baris x 5 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `variasi` | str | 0,0 | RobustScaler | Variasi yang diuji: RobustScaler, pengganti nol 0,1/1,0, rentang komposisi 99-101, tanpa outlier. | kategori | cluster.py | final |  |
| `n_daerah` | float64 | 0,0 | 281 | Jumlah kab/kota yang masuk perhitungan baris ini. | daerah | turunan | final |  |
| `n_bersama_dgn_utama` | float64 | 0,0 | 281 | Jumlah daerah yang juga ada di klaster utama (dasar perbandingan ARI). | daerah | cluster.py | final |  |
| `silhouette` | float64 | 0,0 | 0.18 | Silhouette hasil variasi (bandingkan dengan klaster utama). | skor | cluster.py | final |  |
| `ari_vs_utama` | float64 | 0,0 | 0.526 | ARI antara hasil variasi dan klaster utama: makin dekat 1, makin mirip. | skor 0-1 | cluster.py | final |  |

## skenario_potensi

Potensi kompos per daerah per asumsi (2024). Kunci: `id_kabkota, porsi_kompos_pct`. Dibuat oleh `src/wastewise/analysis/scenario.py`. 870 baris x 10 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `id_kabkota` | str | 0,0 | aceh__kabacehselatan | Kode wilayah buatan tim (provinsi__kabkota, huruf kecil tanpa spasi), hasil pembakuan nama lewat config/mapping_wilayah.csv. Kunci penghubung antartabel. | kode | clean.py | final |  |
| `provinsi` | str | 0,0 | Aceh | Nama provinsi yang sudah dibakukan. | teks | clean.py (mapping_wilayah) | final |  |
| `kabkota` | str | 0,0 | Kab. Aceh Selatan | Nama kabupaten/kota yang sudah dibakukan. | teks | clean.py (mapping_wilayah) | final |  |
| `tahun` | int64 | 0,0 | 2024 | Tahun data, diambil dari folder file Excel SIPSN (2020-2024). | tahun | load.py | final |  |
| `timbulan_ton` | float64 | 0,0 | 3.496e+04 | Timbulan tahunan daerah pada 2024. | ton/tahun | scenario.py | final |  |
| `sisa_makanan_pct` | float64 | 0,0 | 30.08 | Persen sisa makanan pada Komposisi valid 2024. | % | scenario.py | final |  |
| `sisa_makanan_ton` | float64 | 0,0 | 1.052e+04 | Perkiraan sisa makanan = timbulan x persen sisa makanan. | ton/tahun | scenario.py | final |  |
| `porsi_kompos_pct` | int64 | 0,0 | 10 | ASUMSI porsi sisa makanan yang dikompos: 10, 30, atau 50%. | % | scenario.py | final | 'perkiraan pada asumsi tertentu, bukan target dan bukan ramalan'. |
| `potensi_ton` | float64 | 0,0 | 1052 | Potensi pengurangan = sisa makanan x porsi dikompos (asumsi). | ton/tahun | scenario.py | final | Jangan dijumlahkan dengan jml_pengurangan_tahun. |
| `asumsi` | str | 0,0 | porsi dikompos 10% (asumsi) | Teks asumsi skenario, mis. 'porsi dikompos 30% (asumsi)'. | teks | scenario.py | final |  |

## skenario_provinsi

Potensi kompos per provinsi per asumsi. Kunci: `provinsi, porsi_kompos_pct`. Dibuat oleh `src/wastewise/analysis/scenario.py`. 102 baris x 7 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `provinsi` | str | 0,0 | Aceh | Nama provinsi yang sudah dibakukan. | teks | clean.py (mapping_wilayah) | final |  |
| `porsi_kompos_pct` | int64 | 0,0 | 10 | ASUMSI porsi sisa makanan yang dikompos: 10, 30, atau 50%. | % | scenario.py | final | 'perkiraan pada asumsi tertentu, bukan target dan bukan ramalan'. |
| `n_daerah` | int64 | 0,0 | 22 | Jumlah kab/kota yang masuk perhitungan baris ini. | daerah | turunan | final |  |
| `timbulan_tercakup_ton` | float64 | 0,0 | 8.866e+05 | Total timbulan 2024 dari daerah yang tercakup skenario. | ton/tahun | scenario.py | final |  |
| `sisa_makanan_ton` | float64 | 0,0 | 2.688e+05 | Perkiraan sisa makanan = timbulan x persen sisa makanan. | ton/tahun | scenario.py | final |  |
| `potensi_ton` | float64 | 0,0 | 2.688e+04 | Potensi pengurangan = sisa makanan x porsi dikompos (asumsi). | ton/tahun | scenario.py | final | Jangan dijumlahkan dengan jml_pengurangan_tahun. |
| `potensi_pct_timbulan_tercakup` | float64 | 0,0 | 3.032 | potensi_ton / timbulan_tercakup_ton x 100. | % | scenario.py | final |  |

## skenario_ringkasan

Ringkasan nasional skenario kompos. Kunci: `porsi_kompos_pct`. Dibuat oleh `src/wastewise/analysis/scenario.py`. 3 baris x 9 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `porsi_kompos_pct` | int64 | 0,0 | 10 | ASUMSI porsi sisa makanan yang dikompos: 10, 30, atau 50%. | % | scenario.py | final | 'perkiraan pada asumsi tertentu, bukan target dan bukan ramalan'. |
| `n_daerah` | int64 | 0,0 | 290 | Jumlah kab/kota yang masuk perhitungan baris ini. | daerah | turunan | final |  |
| `timbulan_tercakup_ton` | float64 | 0,0 | 3.112e+07 | Total timbulan 2024 dari daerah yang tercakup skenario. | ton/tahun | scenario.py | final |  |
| `sisa_makanan_ton` | float64 | 0,0 | 1.327e+07 | Perkiraan sisa makanan = timbulan x persen sisa makanan. | ton/tahun | scenario.py | final |  |
| `potensi_ton` | float64 | 0,0 | 1.327e+06 | Potensi pengurangan = sisa makanan x porsi dikompos (asumsi). | ton/tahun | scenario.py | final | Jangan dijumlahkan dengan jml_pengurangan_tahun. |
| `potensi_pct_timbulan_tercakup` | float64 | 0,0 | 4.264 | potensi_ton / timbulan_tercakup_ton x 100. | % | scenario.py | final |  |
| `n_daerah_capaian_2024` | int64 | 0,0 | 355 | Jumlah daerah di data Capaian 2024 (355), penyebut cakupan. | daerah | scenario.py | final |  |
| `pct_daerah_tercakup` | float64 | 0,0 | 81.69 | n_daerah / n_daerah_capaian_2024 x 100. | % | scenario.py | final | Sebutkan '290 dari 355 daerah'. |
| `catatan` | str | 0,0 | perkiraan pada asumsi tertentu, bukan ta... | Kalimat wajib: 'perkiraan pada asumsi tertentu, bukan target dan bukan ramalan'. | teks | scenario.py | final |  |

## status_data_wilayah

Grid 475 daerah x 5 tahun: ada/tidaknya dan validitas data tiap tabel. Kunci: `id_kabkota, tahun`. Dibuat oleh `src/wastewise/etl/quality.py`. 2.375 baris x 12 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `id_kabkota` | str | 0,0 | aceh__kabacehbarat | Kode wilayah buatan tim (provinsi__kabkota, huruf kecil tanpa spasi), hasil pembakuan nama lewat config/mapping_wilayah.csv. Kunci penghubung antartabel. | kode | clean.py | final |  |
| `tahun` | int64 | 0,0 | 2020 | Tahun data, diambil dari folder file Excel SIPSN (2020-2024). | tahun | load.py | final |  |
| `capaian_ada` | bool | 0,0 | False | True bila daerah ada di data Capaian tahun itu. | boolean | quality.py | final |  |
| `komposisi_ada_baris` | bool | 0,0 | False | True bila daerah punya baris di file Komposisi (walau isinya kosong). | boolean | quality.py | final |  |
| `komposisi_terisi` | bool | 0,0 | False | True bila minimal satu dari 9 jenis terisi. | boolean | quality.py | final |  |
| `komposisi_valid` | bool | 0,0 | False | True bila Komposisi valid (jumlah 95-105, ada di fact_komposisi). | boolean | quality.py | final |  |
| `rth_ada` | bool | 0,0 | False | True bila daerah ada di data RTH tahun itu. | boolean | quality.py | final |  |
| `rth_valid` | bool | 0,0 | False | True bila data RTH lolos aturan rth_valid. | boolean | quality.py | final |  |
| `sumber_terisi` | bool | 0,0 | False | True bila minimal satu kolom Sumber Sampah terisi. | boolean | quality.py | final |  |
| `dalam_panel_tetap` | bool | 0,0 | False | True bila daerah ada di data Capaian kelima tahun 2020-2024 (133 daerah). Dipakai untuk tren yang sebanding. | boolean | turunan | final |  |
| `status_lapor` | str | 0,0 | tidak_ada_di_data | 'ada_di_data' atau 'tidak_ada_di_data' (Capaian). | kategori | quality.py | final | Tidak bisa dibedakan 'belum melapor' dari 'tidak dipublikasikan'; tulis 'tidak ada di data SIPSN'. |
| `status_komposisi` | str | 0,0 | tidak_ada_baris | 'valid', 'terisi_tidak_valid', 'kosong', atau 'tidak_ada_baris'. | kategori | quality.py | final |  |

## cakupan_data

Cakupan pelaporan per provinsi per tahun. Kunci: `provinsi, tahun`. Dibuat oleh `src/wastewise/etl/quality.py`. 190 baris x 11 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `provinsi` | str | 0,0 | Aceh | Nama provinsi yang sudah dibakukan. | teks | clean.py (mapping_wilayah) | final |  |
| `tahun` | int64 | 0,0 | 2020 | Tahun data, diambil dari folder file Excel SIPSN (2020-2024). | tahun | load.py | final |  |
| `n_wilayah_dim` | int64 | 0,0 | 23 | Jumlah kab/kota provinsi itu yang pernah muncul di data 2020-2024 (penyebut cakupan). | daerah | quality.py | final |  |
| `n_capaian` | int64 | 0,0 | 8 | Jumlah kab/kota yang ada di data Capaian tahun itu. | daerah | quality.py | final |  |
| `n_komposisi_terisi` | int64 | 0,0 | 6 | Jumlah kab/kota yang punya minimal satu nilai Komposisi. | daerah | quality.py | final |  |
| `n_komposisi_valid` | int64 | 0,0 | 6 | Jumlah kab/kota dengan Komposisi valid (jumlah 9 jenis 95-105). | daerah | quality.py | final |  |
| `n_rth_valid` | int64 | 0,0 | 5 | Jumlah kab/kota dengan data RTH valid. | daerah | quality.py | final |  |
| `n_sumber_terisi` | int64 | 0,0 | 6 | Jumlah kab/kota yang punya minimal satu nilai Sumber Sampah. | daerah | quality.py | final |  |
| `pct_capaian_dari_dim` | float64 | 0,0 | 34.8 | n_capaian / n_wilayah_dim x 100. | % | quality.py | final |  |
| `pct_komposisi_valid_dari_dim` | float64 | 0,0 | 26.1 | n_komposisi_valid / n_wilayah_dim x 100. | % | quality.py | final |  |
| `n_catatan_anomali` | int64 | 0,0 | 1 | Jumlah catatan di anomali_data untuk provinsi dan tahun itu. | catatan | quality.py | final |  |

## anomali_data

Daftar catatan 'perlu dilihat' (261 catatan). Kunci: `(satu baris per catatan)`. Dibuat oleh `src/wastewise/etl/quality.py`. 261 baris x 9 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `tahun` | int64 | 0,0 | 2020 | Tahun data, diambil dari folder file Excel SIPSN (2020-2024). | tahun | load.py | final |  |
| `provinsi` | str | 0,0 | Aceh | Nama provinsi yang sudah dibakukan. | teks | clean.py (mapping_wilayah) | final |  |
| `kabkota` | str | 0,0 | Kab. Aceh Tengah | Nama kabupaten/kota yang sudah dibakukan. | teks | clean.py (mapping_wilayah) | final |  |
| `id_kabkota` | str | 0,0 | aceh__kabacehtengah | Kode wilayah buatan tim (provinsi__kabkota, huruf kecil tanpa spasi), hasil pembakuan nama lewat config/mapping_wilayah.csv. Kunci penghubung antartabel. | kode | clean.py | final |  |
| `tabel` | str | 0,0 | sumber | Tabel asal catatan: capaian, komposisi, rth, atau sumber. | kategori | quality.py | final |  |
| `kolom` | str | 0,0 | kawasan | Kolom yang ditandai. | teks | quality.py | final |  |
| `aturan` | str | 0,0 | sentinel_99999_99 | Jenis pemeriksaan: persen_di_luar_0_100, tpa_nol, persen_kelola_nol, rth_tidak_valid, komposisi_jumlah_di_luar_rentang, lonjakan_timbulan, sentinel_99999_99. | kategori | quality.py | final | Bendera = 'perlu dilihat', bukan 'salah'. |
| `nilai` | float64 | 10,3 | 1e+05 | Nilai yang ditandai; artinya bergantung pada aturan (persen, rasio lonjakan, jumlah komposisi, atau 99999,99). Kosong untuk tpa_nol. | bergantung aturan | quality.py | final |  |
| `keterangan` | str | 0,0 | nilai 99999,99 (penanda, bukan data) dik... | Penjelasan singkat bahasa awam untuk catatan ini. | teks | quality.py | final |  |

## klasifikasi_data

Data model klasifikasi 2023-2024: fitur, kelas tinggi/rendah, dan peluang prediksi. Kunci: `id_kabkota, tahun`. Dibuat oleh `src/wastewise/analysis/klasifikasi.py`. 577 baris x 27 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `id_kabkota` | str | 0,0 | aceh__kabacehbarat | Kode wilayah buatan tim (provinsi__kabkota, huruf kecil tanpa spasi), hasil pembakuan nama lewat config/mapping_wilayah.csv. Kunci penghubung antartabel. | kode | clean.py | final |  |
| `provinsi` | str | 0,0 | Aceh | Nama provinsi yang sudah dibakukan. | teks | clean.py (mapping_wilayah) | final |  |
| `kabkota` | str | 0,0 | Kab. Aceh Barat | Nama kabupaten/kota yang sudah dibakukan. | teks | clean.py (mapping_wilayah) | final |  |
| `tahun` | int64 | 0,0 | 2023 | Tahun data, diambil dari folder file Excel SIPSN (2020-2024). | tahun | load.py | final |  |
| `persen_kelola` | float64 | 0,0 | 3.87 | Persen sampah terkelola dari timbulan tahunan; sama dengan persen pengurangan + persen penanganan (terverifikasi di data). | % | SIPSN | final | Nilai 0 (muncul sejak 2023): 'belum tentu nol nyata'. |
| `median_tahun` | float64 | 0,0 | 13.86 | Median persen terkelola pada tahun itu di data model; batas kelas tinggi/rendah. | % | analysis/klasifikasi.py | final |  |
| `kelas_aktual` | int64 | 0,0 | 0 | 1 = persen terkelola >= median tahunnya (tinggi), 0 = di bawahnya (rendah). | kategori 0/1 | analysis/klasifikasi.py | final |  |
| `jml_timbulan_harian` | float64 | 0,0 | 100.9 | Timbulan sampah per hari. | ton/hari | SIPSN | final | Nilai timbulan dapat berupa estimasi daerah. |
| `luas_wa_kab_kota` | float64 | 38,3 | 1882 | Luas wilayah administrasi kab/kota (dari fact_rth). | km² (dugaan) | SIPSN (RTH) | perlu dicek |  |
| `log_timbulan_harian` | float64 | 0,0 | 4.624 | log(1 + timbulan harian); fitur model. | log ton/hari | analysis/klasifikasi.py | final |  |
| `kota` | int64 | 0,0 | 0 | 1 bila nama daerah diawali 'Kota', 0 bila kabupaten. | kategori 0/1 | analysis/klasifikasi.py | final |  |
| `jawa` | int64 | 0,0 | 0 | 1 bila provinsi berada di Pulau Jawa. | kategori 0/1 | analysis/klasifikasi.py | final |  |
| `log_luas_wilayah` | float64 | 38,3 | 7.541 | log(1 + luas wilayah); fitur model. Kosong bila data RTH tidak ada. | log km² (dugaan) | analysis/klasifikasi.py | final |  |
| `persen_luas_rth` | float64 | 39,3 | 0.04 | Persen luas RTH terhadap luas wilayah; dikosongkan bila rth_valid = False. Fitur model. | % | SIPSN (RTH) | final |  |
| `Sisa Makanan` | float64 | 0,2 | 48 | Persen jenis sampah Sisa Makanan terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Kayu Ranting` | float64 | 4,2 | 10 | Persen jenis sampah Kayu Ranting terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Kertas/Karton` | float64 | 0,0 | 7 | Persen jenis sampah Kertas/Karton terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Plastik` | float64 | 0,0 | 22 | Persen jenis sampah Plastik terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Logam` | float64 | 2,1 | 4 | Persen jenis sampah Logam terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Kain` | float64 | 5,0 | 3 | Persen jenis sampah Kain terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Karet/Kulit` | float64 | 9,5 | 2 | Persen jenis sampah Karet/Kulit terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Kaca` | float64 | 4,9 | 2 | Persen jenis sampah Kaca terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Lainnya` | float64 | 5,5 | 2 | Persen jenis sampah Lainnya terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `porsi_tpa_sanitary` | float64 | 2,1 | 0 | TPA sanitary / (sanitary + open dumping), 0-1. Hanya dipakai model pembanding karena kemungkinan bocor. | proporsi 0-1 | analysis/klasifikasi.py | final | Jangan ditampilkan sebagai faktor penjelas. |
| `prob_tinggi` | float64 | 0,0 | 0.2629 | Peluang (0-1) daerah tergolong pengelolaan tinggi menurut model utama, dihitung saat daerah itu berada di data uji (out-of-fold). | peluang 0-1 | analysis/klasifikasi.py | final | Asosiasi, bukan penilaian atau sebab. |
| `kelas_prediksi` | int64 | 0,0 | 0 | 1 bila prob_tinggi >= 0,5. | kategori 0/1 | analysis/klasifikasi.py | final |  |
| `prediksi_benar` | bool | 0,0 | True | True bila kelas_prediksi sama dengan kelas_aktual. | boolean | analysis/klasifikasi.py | final |  |

## klasifikasi_evaluasi

Performa model klasifikasi (validasi silang per daerah). Kunci: `model, set_fitur`. Dibuat oleh `src/wastewise/analysis/klasifikasi.py`. 4 baris x 11 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `model` | str | 0,0 | random_forest | Nama model: random_forest, logistic_regression, atau baseline_kelas_terbanyak. | kategori | analysis/klasifikasi.py | final |  |
| `set_fitur` | str | 0,0 | tanpa_tpa | tanpa_tpa (14 fitur) atau dengan_porsi_tpa (15 fitur). | kategori | analysis/klasifikasi.py | final |  |
| `peran` | str | 0,0 | utama | utama, pembanding, baseline, atau pembanding (kemungkinan kebocoran). | kategori | analysis/klasifikasi.py | final | Model utama ditetapkan sebelum skor dilihat. |
| `n_fitur` | int64 | 0,0 | 14 | Jumlah fitur masukan. | fitur | analysis/klasifikasi.py | final |  |
| `auc_mean` | float64 | 0,0 | 0.6885 | Rata-rata AUC pada 5 lipatan uji (0,5 = tebakan acak, 1 = sempurna). | skor 0-1 | analysis/klasifikasi.py | final |  |
| `auc_sd` | float64 | 0,0 | 0.0198 | Simpangan baku AUC antarlipatan. | skor | analysis/klasifikasi.py | final |  |
| `f1_mean` | float64 | 0,0 | 0.6043 | Rata-rata F1 kelas tinggi (ambang 0,5). Untuk baseline tinggi semu karena selalu menebak satu kelas. | skor 0-1 | analysis/klasifikasi.py | final |  |
| `akurasi_mean` | float64 | 0,0 | 0.6102 | Rata-rata akurasi (ambang 0,5). | proporsi 0-1 | analysis/klasifikasi.py | final |  |
| `n_baris` | int64 | 0,0 | 577 | Jumlah baris (daerah x tahun) di data model. | baris | analysis/klasifikasi.py | final |  |
| `n_daerah` | int64 | 0,0 | 343 | Jumlah kab/kota yang masuk perhitungan baris ini. | daerah | turunan | final |  |
| `n_fold` | int64 | 0,0 | 5 | Jumlah lipatan validasi silang (dibagi per daerah). | lipatan | analysis/klasifikasi.py | final |  |

## klasifikasi_fitur

Kepentingan fitur model utama (permutation importance). Kunci: `fitur`. Dibuat oleh `src/wastewise/analysis/klasifikasi.py`. 14 baris x 7 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `peringkat` | int64 | 0,0 | 1 | Urutan kepentingan fitur (1 = paling berpengaruh pada model utama). | peringkat | analysis/klasifikasi.py | final |  |
| `fitur` | str | 0,0 | persen_luas_rth | Nama kolom fitur di klasifikasi_data. | teks | analysis/klasifikasi.py | final |  |
| `label` | str | 0,0 | Persen ruang terbuka hijau | Nama fitur dalam bahasa awam. | teks | analysis/klasifikasi.py | final |  |
| `kepentingan_mean` | float64 | 0,0 | 0.07755 | Rata-rata penurunan AUC bila nilai fitur diacak (permutation importance) pada data uji tiap lipatan. Makin besar makin berpengaruh; sekitar 0 = tidak berpengaruh. | penurunan AUC | analysis/klasifikasi.py | final | Berpengaruh pada model, bukan penyebab. |
| `kepentingan_sd` | float64 | 0,0 | 0.01626 | Simpangan baku kepentingan antarlipatan. | penurunan AUC | analysis/klasifikasi.py | final |  |
| `median_tinggi` | float64 | 0,0 | 0.82 | Median nilai fitur pada daerah kelas tinggi. | sesuai fitur | analysis/klasifikasi.py | final |  |
| `median_rendah` | float64 | 0,0 | 0.03 | Median nilai fitur pada daerah kelas rendah. | sesuai fitur | analysis/klasifikasi.py | final |  |

## profil_kabkota_terbaru

Satu baris per daerah: data terbaru, peringkat, komposisi, klaster, status. Kunci: `id_kabkota`. Dibuat oleh `src/wastewise/analysis/profil.py`. 475 baris x 44 kolom.

| kolom | tipe | % kosong | contoh | arti | satuan | sumber | status | catatan tampil |
|---|---|---|---|---|---|---|---|---|
| `id_kabkota` | str | 0,0 | aceh__kabacehbarat | Kode wilayah buatan tim (provinsi__kabkota, huruf kecil tanpa spasi), hasil pembakuan nama lewat config/mapping_wilayah.csv. Kunci penghubung antartabel. | kode | clean.py | final |  |
| `provinsi` | str | 0,0 | Aceh | Nama provinsi yang sudah dibakukan. | teks | clean.py (mapping_wilayah) | final |  |
| `kabkota` | str | 0,0 | Kab. Aceh Barat | Nama kabupaten/kota yang sudah dibakukan. | teks | clean.py (mapping_wilayah) | final |  |
| `tahun_terbaru` | Int64 | 4,2 | 2024 | Tahun data Capaian terbaru yang dimiliki daerah ini. Kosong = tidak ada data Capaian sama sekali. | tahun | profil.py | final | Tampilkan 'data terakhir: tahun X'. |
| `rezim_definisi` | str | 4,2 | 2023-2024 | Kelompok definisi data: 2020-2022 atau 2023-2024. Struktur data SIPSN berubah di 2023, jadi angka lintas kelompok tidak dibandingkan sebagai naik/turun kinerja. | kategori | clean.py | final | Wajib: garis penanda 2023, 'perubahan struktur data, bukan perbandingan kinerja'. |
| `jml_timbulan_harian` | float64 | 4,2 | 102.6 | Timbulan sampah per hari. | ton/hari | SIPSN | final | Nilai timbulan dapat berupa estimasi daerah. |
| `jml_timbulan_tahun` | float64 | 4,2 | 3.743e+04 | Timbulan sampah per tahun (= harian x 365, terverifikasi di data). | ton/tahun | SIPSN | final | Nilai timbulan dapat berupa estimasi daerah. |
| `persen_kelola` | float64 | 4,2 | 67.49 | Persen sampah terkelola dari timbulan tahunan; sama dengan persen pengurangan + persen penanganan (terverifikasi di data). | % | SIPSN | final | Nilai 0 (muncul sejak 2023): 'belum tentu nol nyata'. |
| `persen_recycling_rate` | float64 | 4,2 | 4.1 | Persen sampah yang didaur ulang atau dipakai sebagai bahan baku, terhadap timbulan tahunan: (jml_daur_ulang + jml_bahan_baku) / jml_timbulan_tahun. | % | SIPSN | final |  |
| `tpa_nol` | boolean | 4,2 | False | True bila tahun 2023-2024 dan kedua kolom TPA bernilai 0. Nol dipertahankan, tetapi belum tentu nol nyata. | boolean | clean.py | final | Tampilkan catatan 'belum tentu nol nyata'. |
| `persen_di_luar_rentang` | boolean | 4,2 | False | True bila ada kolom persen di baris ini yang < 0 atau > 100. Nilai asli tidak diubah, hanya diberi bendera. | boolean | clean.py | final | Tampilkan sebagai 'perlu dilihat', bukan 'salah'. |
| `peringkat_persen_kelola` | Int64 | 4,2 | 60 | Peringkat nasional menurut persen terkelola pada tahun itu (1 = tertinggi; nilai seri memakai peringkat terkecil). | peringkat | ranking.py | final | Sebutkan n_nasional; jangan bandingkan lintas 2022 ke 2023. |
| `persentil_persen_kelola` | float64 | 4,2 | 83.4 | Posisi relatif nasional (0-100); tinggi = lebih baik dari kebanyakan daerah. | persentil | ranking.py | final |  |
| `peringkat_prov_persen_kelola` | Int64 | 4,2 | 3 | Peringkat dalam provinsi menurut persen terkelola (1 = tertinggi). | peringkat | ranking.py | final | Sebutkan n_provinsi. |
| `peringkat_persen_recycling_rate` | Int64 | 4,2 | 214 | Peringkat nasional menurut recycling rate (1 = tertinggi). | peringkat | ranking.py | final |  |
| `persentil_persen_recycling_rate` | float64 | 4,2 | 40 | Posisi relatif nasional recycling rate (0-100); tinggi = lebih baik. | persentil | ranking.py | final |  |
| `n_nasional` | Int64 | 4,2 | 355 | Jumlah daerah yang diperingkat secara nasional pada tahun itu. | daerah | ranking.py | final |  |
| `n_provinsi` | Int64 | 4,2 | 23 | Jumlah daerah yang diperingkat di provinsinya pada tahun itu. | daerah | ranking.py | final |  |
| `prov_n_melapor` | Int64 | 4,2 | 23 | Jumlah daerah melapor di provinsinya pada tahun_terbaru. | daerah | profil.py | final |  |
| `prov_kelola_berbobot_pct` | float64 | 4,2 | 20.78 | Persen terkelola provinsi (berbobot timbulan) pada tahun_terbaru, sebagai pembanding. | % | profil.py | final |  |
| `prov_kelola_median_pct` | float64 | 4,2 | 7.49 | Median persen terkelola provinsi pada tahun_terbaru. | % | profil.py | final |  |
| `prov_label_data` | str | 4,2 | peringkat_utama | 'peringkat_utama' atau 'data_terbatas' untuk provinsinya pada tahun_terbaru. | kategori | profil.py | final |  |
| `tahun_komposisi_valid` | Int64 | 16,8 | 2024 | Tahun Komposisi valid terbaru. Kosong = komposisi tidak tersedia. | tahun | profil.py | final | Kosong: 'komposisi tidak tersedia'. Bisa berbeda dari tahun_terbaru. |
| `komposisi_jumlah` | float64 | 16,8 | 100 | Jumlah persen 9 jenis pada tahun_komposisi_valid (95-105). | % | profil.py | final |  |
| `Sisa Makanan` | float64 | 17,3 | 57 | Persen jenis sampah Sisa Makanan terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Kayu Ranting` | float64 | 19,8 | 3.3 | Persen jenis sampah Kayu Ranting terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Kertas/Karton` | float64 | 16,8 | 6 | Persen jenis sampah Kertas/Karton terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Plastik` | float64 | 16,8 | 24 | Persen jenis sampah Plastik terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Logam` | float64 | 18,9 | 4 | Persen jenis sampah Logam terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Kain` | float64 | 22,1 | 3 | Persen jenis sampah Kain terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Karet/Kulit` | float64 | 26,7 | 1 | Persen jenis sampah Karet/Kulit terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Kaca` | float64 | 21,7 | 1.2 | Persen jenis sampah Kaca terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `Lainnya` | float64 | 21,9 | 0.5 | Persen jenis sampah Lainnya terhadap total komposisi sampah daerah. | % | SIPSN (Komposisi) | final |  |
| `jenis_dominan` | str | 16,8 | Sisa Makanan | Jenis sampah dengan persen terbesar pada tahun_komposisi_valid. | kategori | profil.py | final | Dasar saran tindakan (ditulis umum, tanpa klaim hasil). |
| `jenis_dominan_pct` | float64 | 16,8 | 57 | Persen jenis dominan. | % | profil.py | final |  |
| `n_tahun_ada` | int64 | 0,0 | 3 | Jumlah tahun (0-5) daerah ini ada di data Capaian. | tahun | turunan | final |  |
| `dalam_panel_tetap` | boolean | 0,0 | False | True bila daerah ada di data Capaian kelima tahun 2020-2024 (133 daerah). Dipakai untuk tren yang sebanding. | boolean | turunan | final |  |
| `n_tahun_komposisi_valid` | int64 | 0,0 | 3 | Jumlah tahun (0-5) daerah punya Komposisi valid. | tahun | profil.py | final |  |
| `tahun_tidak_ada_di_data` | str | 28,0 | 2020;2021 | Daftar tahun daerah tidak ada di data Capaian, dipisah titik koma (mis. '2020;2021'). Kosong = ada di semua tahun. | teks | profil.py | final | Tampilkan 'tidak ada di data SIPSN', bukan nol. |
| `tahun_klaster` | Int64 | 40,8 | 2024 | Tahun data yang dipakai klaster (2024). Kosong = belum dikelompokkan. | tahun | profil.py | final |  |
| `klaster` | Int64 | 40,8 | 2 | Nomor kelompok hasil klaster tahun 2024 (1 = kelompok terbesar). Kosong = belum dikelompokkan. | kategori | cluster.py | final | Label 'pengelompokan deskriptif'; 194 daerah 'belum dikelompokkan'. |
| `nama_klaster` | str | 40,8 | TPA sanitary control; terkelola dan daur... | Nama deskriptif kelompok, ditulis tim setelah melihat profil (config/nama_klaster.csv). | teks | config/nama_klaster.csv | final |  |
| `untuk_rekomendasi` | boolean | 40,8 | False | True hanya bila silhouette > 0,25 DAN klaster stabil. Saat ini False: klaster tidak dipakai sebagai dasar saran tindakan. | boolean | cluster.py (aturan beku) | final | Saran tindakan tidak boleh bersumber dari klaster. |
| `status_rapor` | str | 0,0 | lengkap | 'lengkap', 'capaian_tanpa_komposisi_valid', atau 'tidak_ada_data_capaian'. | kategori | profil.py | final | Wajib tampil di Rapor Kota. |
