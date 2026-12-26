# SITAKEL · Evaluasi Rasa v22 dan pencarian dokumen

Pada 200 pertanyaan baru, model mengenali 193 maksud dengan benar (96,5%). Jawaban aplikasi sesuai kunci pada 190 pertanyaan (95%). Sebanyak 99 dari 105 pencarian peraturan sesuai kunci (94,29%), naik dari 73 (69,52%) dengan versi sebelumnya. Angka pencarian mencakup permintaan klarifikasi serta dokumen yang seharusnya tidak ditemukan.

## Perbandingan pada pertanyaan yang sama

| Target | Soal | Maksud v21 | Maksud v22 | Jawaban v21 | Jawaban v22 |
|---|---:|---:|---:|---:|---:|
| cari_perda | 35 | 33 | 33 | 22 | 34 |
| cari_pergub | 35 | 33 | 33 | 25 | 32 |
| cari_regulasi | 35 | 31 | 35 | 26 | 33 |
| cari_profil | 35 | 35 | 35 | 32 | 32 |
| luar_domain | 50 | 38 | 47 | 40 | 49 |
| sapaan | 10 | 10 | 10 | 10 | 10 |
| Total | 200 | 180 | 193 | 155 | 190 |
Perbandingan memakai [v21](uji-v21.csv) dari commit 79ee06d dan [kandidat v22](uji-v22.csv) sebelum koreksi lanjutan. Kolom maksud menilai prediksi teratas Rasa. Kolom jawaban menilai kategori respons atau kecocokan himpunan ID sumber tanpa memandang urutan. Kolom detail mewajibkan potongan teks bila diisi. Skor ini tidak menilai isi PDF atau kelancaran bahasa.

Di antara 50 permintaan di luar layanan, 47 dikenali dengan benar (recall 94%). Tidak ada pertanyaan publik yang diprediksi di luar layanan (presisi 100%). Ada 14 kesalahan maksud v21 yang teratasi, 6 yang tetap salah, dan 1 prediksi yang memburuk.

## Tujuh prediksi maksud yang salah

| No. | Pertanyaan | Target | v21 | v22 |
|---|---|---|---|---|
| 11 | Perda58/2024 ada di arsip gak ya? | cari_perda | nlu_fallback | nlu_fallback |
| 20 | Butuh PDF perda11/2025 buat rapat besok | cari_perda | nlu_fallback | nlu_fallback |
| 45 | Pergub058/2024 minta naskah lengkapnya dong min | cari_pergub | nlu_fallback | nlu_fallback |
| 52 | SOTK Balai Pengujian itu ada Pergubnya ga min? | cari_pergub | cari_profil | cari_profil |
| 157 | Gimana sanksinya jika tidak patuh pergub jam kerja? | luar_domain | luar_domain | cari_pergub |
| 170 | Di sekitar kantor dinas lingkungan hidup ada apotek gak | luar_domain | cari_profil | cari_profil |
| 172 | pegawai balai transportasi tinggalnya di mana bang? | luar_domain | cari_profil | cari_profil |
[Kasus salah](kesalahan-baru.csv) membedakan kegagalan klasifikasi dan jawaban. Dari sepuluh respons salah, sembilan memiliki maksud yang benar. Setelah uji awal, batas layanan untuk permintaan domisili, permintaan peraturan terkait jam kerja, dan kata tambahan di pencarian diperbaiki. [Pengulangan](replay-v22.csv) menghasilkan 200 respons sesuai kunci, dengan prediksi Rasa tetap 193/200. Angka pengulangan hanya dipakai sebagai bukti regresi.

## Perubahan dan bukti

- Pelatihan menambah 83 contoh sehingga total menjadi 1.276. Fitur konteks membedakan pencarian aturan dari tafsir hukum, dokumen jam kerja dari jam buka, serta profil instansi dari tempat di sekitar kantor.
- Pencarian memadankan singkatan seperti APBD, RTRW, UMKM dan ASN dengan kepanjangan pada pertanyaan maupun judul. Jenis, nomor dan tahun tetap disaring. [Uji pencarian](../../check_search22.py) meningkat dari 12 menjadi 18 kasus benar dari 18 skenario pengembangan. Skenario ini terpisah dari 200 soal baru.
- [Tiga kesalahan lama](koreksi-3.csv) teratasi. Di lima set lama, 1.003 dari 1.014 maksud berlabel tunggal sesuai kunci. Sebanyak 48 pertanyaan lain tidak memiliki satu target maksud. Tidak ada prediksi lama yang tadinya benar menjadi salah. Seluruh 1.062 respons lama sesuai kunci.
- [Soal](soal.csv) dan [katalog simulasi](katalog.json) berisi 10 peraturan dan 9 profil. Nomor atau tahun yang sama digunakan untuk menguji pembedaan jenis peraturan. Tidak ada kecocokan teks persis dengan contoh latihan atau soal CSV/TXT terdahulu yang dipindai setelah normalisasi. Kemiripan pola masih mungkin terjadi. Pengujian sintetis ini belum menggantikan evaluasi pengguna instansi.
- Pada persiapan awal, lima UPTD sempat tertaut ke induk yang salah. Hasil dengan relasi keliru dikeluarkan. Kedua model dijalankan kembali dengan perbaikan data induk saja, tanpa mengubah soal, kunci, model maupun kode pencarian masing-masing. Koreksi aplikasi sesudahnya dilaporkan sebagai regresi.
- Semua baris wajib memakai Rasa NLU melalui worker lokal. Keluaran nlu_fallback tetap dihitung salah. [Identitas versi](versi.json) memuat hash berkas yang dipakai. Model biner lokal dikecualikan oleh Git. Untuk menguji kode akhir pada mesin dengan lingkungan Rasa yang sudah siap, jalankan perintah di bawah dari folder proyek. Pelatihan ulang bisa menghasilkan berkas dengan hash berbeda.

```powershell
Set-Location chatbot
.venv/Scripts/python.exe -m rasa train nlu --config config.yml --nlu data --fixed-model-name kandidat-v22 --out models
Set-Location ..
python -X utf8 chatbot/check22.py --phase replay
python -X utf8 chatbot/check_search22.py
```
