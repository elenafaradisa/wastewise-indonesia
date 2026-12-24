# Sumber batas wilayah peta

`provinsi_38.geojson`: batas 38 provinsi Indonesia, dipakai peta di halaman Peringkat.

- Sumber: https://github.com/ardian28/GeoJson-Indonesia-38-Provinsi (`Provinsi/38 Provinsi Indonesia - Provinsi.json`)
- Lisensi: MIT, Copyright (c) 2024 Ardian Saputra Hasibuan
- Pengolahan oleh tim: geometri diperkecil (shapely `simplify`, toleransi 0,01 derajat), koordinat dibulatkan
  3 desimal, properti disisakan `provinsi` dan `kode`. Ukuran turun dari 2,8 MB menjadi sekitar 220 KB.
- Nama provinsi cocok 38/38 dengan kolom `provinsi` di data gold, tanpa penyesuaian.
- Peta hanya untuk visualisasi; batas wilayah bukan batas resmi untuk keperluan hukum.
