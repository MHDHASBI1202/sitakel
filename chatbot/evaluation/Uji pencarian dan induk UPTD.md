# Pencarian regulasi dan hubungan induk UPTD

17 Desember 2026 · SITAKEL · FR-09 dan UC-09

Keempat kasus awal kini berhasil. Pencarian mengabaikan kata pengantar seperti “bandingkan” dan “coba”, serta kata penghubung “dalam” pada kueri regulasi. Frasa “uji coba” dan “Dalam Negeri” tetap dipertahankan. Pertanyaan tentang induk mencari nama UPTD lalu mengambil nama induk dari profil. Arah sebaliknya mencari UPTD berdasarkan nama perangkat daerah induk. Aturan ini diterapkan di aplikasi tanpa melatih ulang model Rasa.

## Hasil yang dapat dilaporkan

| Paket | Maksud Rasa tepat | Respons sesuai |
|---|---:|---:|
| 36 pertanyaan lama sebelum perbaikan | 32/36 | 32/36 |
| 36 pertanyaan lama setelah perbaikan | 32/36 | 36/36 |
| 50 pertanyaan tambahan saat pertama diuji | 46/50 | 45/50 |
| 50 pertanyaan yang sama setelah koreksi | 46/50 | 50/50 |
| 32 pertanyaan baru setelah koreksi terakhir | 32/32 | 29/32 |

Kedua paket uji ulang digunakan saat menyempurnakan aturan. Untuk menilai kemampuan pada contoh baru, gunakan paket terakhir. Nilai respons 90,63% berasal dari 29 pertanyaan yang tepat di antara 32 soal sintetis. Klasifikasi yang tepat belum menjamin hasil yang tepat.

| Kategori akhir | Sesuai | Hasil |
|---|---:|---:|
| Perda | 4/5 | 80% |
| Pergub | 5/5 | 100% |
| Regulasi umum | 3/4 | 75% |
| Hubungan UPTD | 11/12 | 91,67% |
| Sapaan | 2/2 | 100% |
| Di luar cakupan | 4/4 | 100% |

Pada 26 permintaan pencarian, 23 respons sesuai (88,46%). Tiga kueri menghasilkan jawaban kosong walaupun ada sumber. Dua di antaranya mengandung “kedua” atau “kedua jenis”. Kueri lainnya menggunakan “atasan Balai Konservasi secara organisasi”. Label untuk soal tersebut mengacu pada perangkat daerah induk, bukan nama pejabat.

## Metode dan batasan

Skrip memeriksa bahwa 32 pertanyaan baru tidak identik dengan 320 contoh latih atau 304 soal terdahulu setelah normalisasi huruf, tanda baca dan spasi. Pola bahasa dan entitas dapat beririsan. Katalog uji berisi delapan regulasi, tiga perangkat daerah dan empat UPTD. Model Rasa lokal memproses pertanyaan. Fungsi pencarian menggunakan data sintetis yang terpisah dari basis data aplikasi.

Sumber dinilai berdasarkan kecocokan seluruh ID tanpa memperhatikan urutan, termasuk hasil kosong yang diharapkan. Jika terdapat label detail, teks jawaban juga harus memuat detail tersebut. Untuk sapaan dan penolakan, yang dinilai adalah kategori respons. Uji tambahan memeriksa urutan, nama induk yang mirip nama unit lain, penyembunyian draf, dan mode cadangan. Pengujian ini belum mengukur UAT, kualitas percakapan atau akurasi pada seluruh koleksi resmi.

## Bukti

- [36 soal awal](baru-validasi.csv) dan [hasil uji ulang](baru-ulang36.csv)
- [50 soal tambahan](baru-relasi.csv) dan [hasil uji ulang](baru-ulang50.csv)
- [32 soal validasi terakhir](cek_baru.txt) dan [hasil per pertanyaan](baru-cek_baru.csv)

Saat model aktif, jalankan `python chatbot/evaluation/compare.py cek_baru` dari folder sitakel untuk mengulang validasi. Salin CSV lebih dahulu jika ingin menyimpan hasil saat ini. Uji aturan pencarian dapat dijalankan dengan `python chatbot/evaluation/ranking_check.py`.
