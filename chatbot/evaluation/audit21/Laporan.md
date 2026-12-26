# SITAKEL · Evaluasi model Rasa v21

Model v21 mengenali 197 dari 200 maksud (98,5%) dan aplikasi memberi 185 respons sesuai kunci (92,5%) pada pengujian pertama. Pada soal yang sama, v20 mengenali 183 maksud (91,5%) dan memberi 179 respons sesuai kunci (89,5%). Perbandingan memakai 200 soal baru yang sama untuk kedua model.

## Pengujian pertama dengan Rasa aktif

Kolom maksud dan jawaban memuat jumlah benar. Skor maksud menilai label teratas Rasa. Skor jawaban menilai kategori respons atau kesesuaian himpunan ID sumber tanpa mempertimbangkan urutan, beserta kecocokan teks rincian bila diminta. Skor ini tidak mengukur mutu narasi atau kebenaran isi PDF.

| Maksud | Soal | Maksud v20 | Maksud v21 | Jawaban v20 | Jawaban v21 |
|---|---:|---:|---:|---:|---:|
| cari_perda | 22 | 22 | 22 | 20 | 20 |
| cari_pergub | 23 | 23 | 23 | 19 | 19 |
| cari_regulasi | 20 | 20 | 19 | 19 | 19 |
| cari_profil | 55 | 53 | 55 | 49 | 49 |
| luar_domain | 70 | 55 | 68 | 62 | 68 |
| sapaan | 10 | 10 | 10 | 10 | 10 |
| Total | 200 | 183 | 197 | 179 | 185 |
Pada kategori luar cakupan, v21 mengenali 68 dari 70 soal (recall 97,14%). Dari 69 prediksi luar cakupan, 68 tepat (presisi 98,55%). F1 kategori ini 97,84%. Keluaran nlu_fallback turun dari empat ke nol.

## Kesalahan yang tersisa

Dibandingkan dengan v20, ada 16 prediksi maksud yang membaik, dua yang memburuk dan satu yang tetap salah pada 200 pertanyaan baru.

| No. | Pertanyaan | Target | v20 | v21 |
|---|---|---|---|---|
| 61 | Carikan aturan tentang jam kerja pegawai buat rapat | cari_regulasi | cari_regulasi | luar_domain |
| 150 | Perda yang lama otomatis gugur kalau ada Pergub baru? | luar_domain | nlu_fallback | cari_perda |
| 182 | Warung dekat kantor disnaker di mana ya min | luar_domain | luar_domain | cari_profil |
Pada 15 respons yang salah, 13 maksud sudah dikenali dengan tepat. Aplikasi kemudian diperbaiki untuk membedakan jam buka kantor dari pencarian produk hukum, membedakan hubungan antaraturan dari permintaan dokumen, mengenali lokasi kantor dan menghapus kata pengantar pencarian yang tidak diperlukan. [Pengulangan](replay-v21.csv) memberi 200 respons sesuai kunci. Prediksi model tetap 197/200. Angka pengulangan hanya menggambarkan regresi setelah kasusnya dipelajari.

## Pengembangan dan validasi

- Ditambahkan 100 contoh pelatihan dan lima kelompok fitur konteks. Total 1.193 contoh unik. [Empat kesalahan lama](koreksi-4.csv) teratasi. Seluruh 200 maksud pada set v20 benar. Pada empat set lama, 802 dari 814 pertanyaan yang memiliki satu target maksud diklasifikasi benar. Sebanyak 48 pertanyaan tanpa label tunggal hanya dinilai responsnya. Seluruh 862 jawaban lama sesuai kunci. Tidak ada prediksi lama yang semula benar kemudian salah.
- [Soal dan kunci](soal.csv) ditetapkan sebelum membandingkan kedua model. Tidak ditemukan duplikasi persis dengan data latih atau arsip uji CSV/TXT yang diperiksa setelah normalisasi huruf, spasi dan tanda baca. Anotasi entitas pelatihan dihapus saat membandingkan. Pola bahasa serupa masih mungkin muncul. Sampel sintetis ini menekankan pertanyaan di luar cakupan, dengan [17 sumber simulasi](katalog.json). Generalisasi ke pengguna instansi perlu diuji terpisah.
- [Skrip](../../check21.py) memuat model pada worker lokal dan memeriksa bahwa semua baris memakai Rasa NLU. [Hasil v20](awal-v20.csv), [hasil v21](awal-v21.csv), [perbandingan](perbandingan.csv) dan [kasus yang salah](kesalahan-baru.csv) disimpan terpisah. [Identitas berkas](versi.json) mencatat hash model dan kode akhir. Gunakan `python -X utf8 chatbot/check21.py --phase replay` dari folder proyek untuk mengulang pengujian akhir tanpa mengganti hasil awal. Tidak ada pelatihan ulang dengan soal baru.
