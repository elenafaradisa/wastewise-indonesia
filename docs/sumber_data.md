# Sumber data

Data diambil dari Sistem Informasi Pengelolaan Sampah Nasional (SIPSN), Kementerian Lingkungan Hidup.

- Portal: https://sampahnasional.kemenlh.go.id
- Tanggal unduh: 5 Desember 2026
- Cakupan: kabupaten/kota se-Indonesia, 2020-2024
- Jumlah: 25 file Excel (5 tabel x 5 tahun), 7.415 baris

File Excel tidak diunggah ke Git. Simpan di `data/source/<tahun>/` dengan nama asli dari SIPSN.

## Daftar file

| Tabel | Nama file | Isi |
|---|---|---|
| Capaian | `Data_Capaian_SIPSN_KLHK_<tahun>.xlsx` | Timbulan, pengurangan, penanganan, sampah terkelola, daur ulang, dan TPA |
| Timbulan | `Data_Timbulan_Sampah_SIPSN_KLHK_<tahun>.xlsx` | Timbulan sampah harian dan tahunan (ton) |
| Komposisi | `Data_Komposisi_Sampah_SIPSN_KLHK_<tahun>.xlsx` | Persentase 9 jenis sampah |
| Sumber | `Data_Sumber_Sampah_SIPSN_KLHK_<tahun>.xlsx` | Asal sampah: rumah tangga, perkantoran, pasar, dan lainnya |
| RTH | `Data_RTH_SIPSN_KLHK_<tahun>.xlsx` | Luas wilayah dan ruang terbuka hijau |

## Catatan

- Data dilaporkan oleh pemerintah daerah, jadi jumlah daerah berbeda tiap tahun: 234, 232, 331, 393, dan 355
  (2020-2024, tabel Capaian).
- Isi tabel Timbulan sama persis dengan kolom timbulan di Capaian, jadi analisis memakai Capaian saja.
- Tabel Sumber tidak dipakai di analisis karena banyak baris kosong atau jumlahnya tidak wajar.
- Kolom TPA bernilai 0 di semua baris 2020-2022. Nilai itu dianggap tidak tersedia dan dikosongkan.
- Struktur data berubah mulai 2023, sehingga 2020-2022 dan 2023-2024 dianalisis terpisah.

Aturan pembersihan ada di `keputusan.md`, hasil pemeriksaan data mentah di `profil_data.md`, dan arti kolom
tabel gold di `kamus_data.md`.
