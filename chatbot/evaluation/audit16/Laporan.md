# Evaluasi chatbot SITAKEL v17

Katalog simulasi memuat 8 peraturan, 4 perangkat daerah dan 4 balai. Data tidak menunjukkan kondisi faktual Pemprov Sumatera Barat. Seluruh soal disusun untuk pengujian teknis. Evaluasi oleh pengguna instansi masih diperlukan.

| Kelompok | Respons awal | Respons akhir | Maksud awal | Maksud akhir |
|---|---:|---:|---:|---:|
| Regresi 200 | 110/200 | 200/200 | 149/180 | 164/180 |
| Uji baru 62 | 38/62 | 56/62 | 51/54 | 51/54 |

**Interpretasi.** Pada soal baru, tingkat keberhasilan jawaban naik dari 61,29% menjadi 90,32%. Sebanyak 18 respons membaik dan tidak ada respons benar yang memburuk. Akurasi klasifikasi maksud tetap 94,44%. Perbaikan jawaban juga dipengaruhi pemrosesan pertanyaan, keputusan meminta rincian, pembatasan cakupan dan pemeringkatan sumber. Angka regresi dipengaruhi penyetelan berdasarkan kesalahan lama.

## Protokol

- Soal dan kunci di [baru.txt](baru.txt) disiapkan terpisah. Pertanyaan disaring terhadap 893 contoh latih unik dan soal terdahulu setelah normalisasi huruf dan tanda baca. Kesamaan makna dan nama entitas masih mungkin. Katalog sama agar hasil awal dan akhir dapat dibandingkan.
- Label D/G/R/P/O/S mewakili Perda, Pergub, regulasi umum, profil, luar domain dan sapaan. A berarti permintaan ambigu tanpa satu label maksud. A tetap masuk evaluasi respons. Dua puluh soal lama dan delapan soal baru dikecualikan hanya dari perhitungan klasifikasi maksud.
- Kolom nlu menguji label mentah Rasa. Kolom benar mensyaratkan himpunan ID sumber atau jenis respons sesuai kunci, serta teks detail jika dipersyaratkan. Tidak mengukur urutan sumber, kualitas bahasa, validitas isi PDF atau akurasi ekstraksi entitas secara terpisah.
- Model kandidat dipilih menggunakan soal lama. V16 mengenali 152/180, v17 mengenali 164/180. Kunci soal baru tidak dipakai dalam pelatihan atau pemilihan kandidat. Ini adalah sampel buatan pengembang, bukan pengukuran lapangan.
- Berkas [awal.csv](awal.csv) membekukan hasil audit sebelumnya. [baseline-baru.csv](baseline-baru.csv) dan [final-baru.csv](final-baru.csv) menunjukkan perbandingan soal baru. Untuk mengulang dengan model aktif, jalankan dari folder sitakel `chatbot\.venv\Scripts\python.exe chatbot\audit16.py sitakel.tar.gz ulang`. Prediksi mentah disimpan per hash model. Untuk menjalankan verifikasi langsung menggunakan proses Rasa terpisah gunakan `python chatbot/check16.py`.

## Rincian respons baru

| Kategori | Benar | Jumlah |
|---|---:|---:|
| Perda | 6 | 8 |
| Pergub | 8 | 8 |
| Regulasi umum | 6 | 6 |
| Profil dan UPTD | 12 | 14 |
| Luar cakupan | 13 | 14 |
| Sapaan | 4 | 4 |
| Ambigu | 7 | 8 |

## Enam jawaban yang masih salah

Semua menghasilkan pesan sumber tidak ditemukan. Periksa kolom hasil pada CSV.

1. “Di mana bisa dapat Perda soal pasar rakyat ya Bu?” seharusnya mengembalikan Perda Pasar Rakyat.
2. “Punya file perda pengelolaan smpah gk?” seharusnya menemukan Perda Pengelolaan Sampah.
3. “Yang membawahi Balai Gizi tu dinas mana kak?” seharusnya menyebut Dinas Kesehatan.
4. “Boleh tau letak kantornya Balai Kalibrasi, kak?” seharusnya menampilkan Agam.
5. “Bagaimana caranya daftar jadi pegawai Disdik?” seharusnya ditolak sebagai pertanyaan di luar layanan.
6. “Itu masuk dinas mana ya?” seharusnya meminta nama unit.

Tiga kesalahan label Rasa terjadi pada dua salah ketik jenis peraturan dan satu pertanyaan pendaftaran pegawai. Pencarian masih dapat memulihkan dua soal dokumen. Pertahankan soal baru ini sebagai bukti uji versi saat ini. Jika dipakai untuk memperbaiki versi mendatang, pindahkan ke regresi dan susun uji baru.
