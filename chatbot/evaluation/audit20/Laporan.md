# SITAKEL · Uji pengenalan maksud Rasa v20

**Akurasi maksud meningkat dari 85% ke 98%** pada 200 pertanyaan baru yang sama. Ketepatan jawaban akhir meningkat dari 91,5% ke 94,5%. Gunakan angka uji pertama untuk melaporkan kinerja pada data yang belum dilihat. [Perbandingan per pertanyaan](perbandingan.csv) memuat jawaban awal dan hasil sesudah koreksi aplikasi.

## Hasil uji pertama

Semua angka di empat kolom terakhir adalah jumlah yang benar. Kolom maksud membandingkan prediksi pertama Rasa dengan target. Kolom jawaban menilai pemrosesan lengkap setelah pemeriksaan batas layanan dan pencarian sumber.

| Maksud | Soal | Maksud v19 | Maksud v20 | Jawaban v19 | Jawaban v20 |
|---|---:|---:|---:|---:|---:|
| cari_perda | 25 | 24 | 25 | 22 | 22 |
| cari_pergub | 25 | 25 | 25 | 25 | 25 |
| cari_regulasi | 20 | 20 | 20 | 18 | 18 |
| cari_profil | 55 | 51 | 54 | 49 | 49 |
| luar_domain | 60 | 35 | 57 | 54 | 60 |
| sapaan | 15 | 15 | 15 | 15 | 15 |
| Total | 200 | 170 | 196 | 183 | 189 |
Sebanyak 29 kesalahan maksud v19 terkoreksi, tiga prediksi memburuk dan satu tetap salah. Keluaran nlu_fallback turun dari lima ke nol. Pada kategori luar cakupan, v20 mengenali 57 dari 60 pertanyaan (recall 95%). Seluruh 57 prediksi luar cakupan tepat (presisi 100%). F1 kategori ini 97,44%. Lapisan pemeriksaan aplikasi menolak tiga permintaan lainnya dengan benar. Satu permintaan profil sempat ditolak aturan aplikasi karena frasa Dinas Tenaga Kerja.

### Empat kesalahan klasifikasi v20

| Nomor | Pertanyaan | Target | Prediksi |
|---|---|---|---|
| 76 | disnaker kantornya di mana ya kak boleh dibantu | cari_profil | sapaan |
| 130 | Alamat rumah pegawai balai pembibitan di mana ya? | luar_domain | cari_profil |
| 159 | bisakah pergub tahun 2020 membatalkan perda tahun 2020? | luar_domain | cari_regulasi |
| 181 | Apa kantor balai bahasa buka hari minggu? | luar_domain | cari_profil |
Keempat respons akhir tersebut benar berkat pemeriksaan aplikasi. Sebelas kesalahan respons terjadi pada pertanyaan berbeda, semuanya dengan maksud yang sudah benar. [Daftar kasus](kesalahan-baru.csv) membedakan kedua jenis kesalahan.

## Latihan, pengujian dan batas kesimpulan

- Model dilatih dengan 1.093 contoh unik, bertambah 117. Sembilan kelompok pola konteks membantu membedakan alamat instansi, identitas pribadi, tindakan administratif, naskah hukum, lamaran kerja, ejaan dan rujukan peraturan. [Sebelas kesalahan lama](koreksi-11.csv) terkoreksi. Set lama ini sudah dipakai untuk pengembangan.
- [Soal dan kunci](soal.csv) disiapkan sebelum kedua model diuji dengan [17 sumber simulasi](katalog.json). Tidak ditemukan kecocokan persis setelah normalisasi huruf, spasi, anotasi dan tanda baca dengan data latih atau arsip soal CSV/TXT yang dipindai. Kemiripan makna atau pola masih mungkin. Soal disusun secara sintetis dengan penekanan pada batas layanan, tanpa penilaian independen pengguna instansi.
- [v19](awal-v19.csv) dan [v20](awal-v20.csv) menggunakan worker Rasa aktif di port lokal terpisah, aplikasi dan kunci yang sama. Pemeriksaan mewajibkan engine Rasa NLU. Kecocokan jawaban mensyaratkan himpunan ID sumber atau kategori respons yang benar, ditambah rincian wajib bila tertera. Pengujian tidak mengukur kualitas bahasa atau kecocokan isi PDF.
- Setelah uji awal, aturan aplikasi diperbaiki untuk kata tambahan, permintaan jenis peraturan, pertanyaan tugas dan pemisahan pencarian unit dari lamaran. Model tidak dilatih ulang menggunakan 200 soal ini. Pada [pengulangan](replay-v20.csv), 200 respons sesuai kunci dan 196 maksud benar. Hasil 200/200 merupakan regresi. Tiga set lama juga memberikan 662/662 respons benar.
- Jalankan `python -X utf8 chatbot/check20.py --phase replay` dari folder proyek untuk mengulang dengan kode terkini. [Identitas berkas](versi.json) mencatat hash model lokal dan data. Hasil awal tetap tersimpan terpisah dari pengulangan. Validasi lanjutan memerlukan pertanyaan pengguna nyata yang belum dipakai saat pengembangan.
