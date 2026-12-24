# Validasi konteks dokumen dan induk UPTD

17 Desember 2026 · SITAKEL · FR-09 / UC-09

Pada 36 soal baru setelah perbaikan terakhir, 34 respons sesuai harapan (94,44%). Rasa mengenali 31 maksud dengan benar (86,11%). Perubahan dilakukan pada pemrosesan permintaan dan pencarian di aplikasi. Model Rasa tetap menggunakan 320 contoh latih.

## Tiga kasus awal

- “Saya pengin bandingin kedua Perda pembentukan perangkat daerah” menemukan kedua Perda terkait.
- “Saya ingin lihat kedua jenis peraturan nomor 27 tahun 2022” menemukan Perda dan Pergub dengan nomor serta tahun yang diminta.
- “Siapa atasan Balai Konservasi secara organisasi?” menampilkan Dinas Kehutanan sebagai induk pada data uji.

Pemrosesan membedakan jumlah dokumen, nomor peraturan dan judul seperti “Perubahan Kedua”. Frasa organisasi diproses menurut konteks agar nama seperti Balai Organisasi tetap bisa dicari. Pertanyaan tentang identitas atasan pegawai dan kepala unit mendapat pemberitahuan batas layanan.

## Hasil pengujian

| Kelompok pengujian | Maksud tepat | Respons sesuai |
|---|---:|---:|
| 32 soal sebelumnya, sebelum perbaikan | 32/32 | 29/32 |
| 32 soal sebelumnya, uji ulang | 32/32 | 32/32 |
| 48 soal tambahan, uji pertama | 47/48 | 42/48 |
| 48 soal tambahan, setelah penyesuaian frasa | 47/48 | 48/48 |
| 36 soal validasi baru | 31/36 | 34/36 |

Paket 32 dan 48 soal digunakan dalam perbaikan. Hasil uji ulang keduanya tidak digabungkan dengan nilai validasi.

| Kategori validasi baru | Maksud tepat | Respons sesuai |
|---|---:|---:|
| Perda | 6/6 | 6/6 |
| Pergub | 4/5 | 4/5 |
| Regulasi umum dan lintas jenis | 5/6 | 5/6 |
| Relasi UPTD | 10/10 | 10/10 |
| Sapaan | 3/3 | 3/3 |
| Di luar cakupan | 3/6 | 6/6 |

### Dua permintaan yang keliru ditolak

1. “UPTD Balai Pengujian masuk dalam peraturan gubernur nomor berapa?” seharusnya menemukan Pergub 3/2023 pada katalog uji.
2. “Tolong tampilkan Perda dan Pergub nomor 3 secara bersamaan” seharusnya menemukan dua dokumen pada katalog uji.

Rasa memberi label luar_domain pada keduanya. Sebaliknya, pada tiga permintaan di luar cakupan yang diberi label pencarian oleh Rasa, aturan aplikasi tetap menolak permintaan identitas atasan pegawai, nama kepala UPTD dan tafsir pasal.

## Metode dan batasan

Skrip membandingkan 36 kalimat terakhir dengan 320 contoh latih dan 384 soal terdahulu setelah normalisasi huruf, tanda baca dan spasi. Tidak ditemukan duplikat persis. Nama entitas dan pola kalimat masih bisa mirip. Pertanyaan dan katalog bersifat sintetis. Angka ini menggambarkan uji teknis, belum mewakili UAT atau kemampuan pada semua dokumen resmi.

Pengujian memakai model aktif dan fungsi pencarian dengan katalog berisi 11 regulasi, tiga perangkat daerah dan lima UPTD. Respons sumber dinilai dari kecocokan seluruh ID tanpa melihat urutan, termasuk hasil kosong dan teks detail jika labelnya tersedia. Sapaan dan penolakan dinilai dari kategori respons. Uji terpisah memeriksa urutan, visibilitas draf, relasi dua arah, angka pada judul dan penyaringan nomor. Pemeriksaan API lokal mengonfirmasi mode Rasa NLU. Data sintetis tidak dimasukkan ke database aplikasi.

## Bukti

- [Soal akhir](bahasa.txt) dan [hasil 36 soal](baru-bahasa.csv)
- [Hasil pertama 48 soal](baru-konteks.csv) dan [hasil uji ulang](baru-regresi_konteks.csv)
- [Hasil awal 32 soal](baru-cek_baru.csv) dan [hasil uji ulang](baru-ulang32.csv)

Jalankan `python chatbot/evaluation/compare.py bahasa` dari folder sitakel saat layanan Rasa aktif. Simpan salinan CSV terlebih dahulu karena pengujian menulis ulang hasil. Jalankan `python chatbot/evaluation/ranking_check.py` untuk memeriksa aturan pencarian.
