# Pengujian pengenalan maksud Rasa

SITAKEL · 17 Desember 2026 · FR-09 / UC-09

## Perbandingan pada 60 pertanyaan yang sama

Pengenalan maksud meningkat dari 55/60 (91,67%) menjadi 58/60 (96,67%). Tiga prediksi tambahan benar pada paket ini. Selisih 5 poin persentase belum membuktikan peningkatan sebesar itu pada populasi pengguna.

| Maksud | Model 320 contoh | Model 448 contoh |
|---|---:|---:|
| Perda | 10/10 | 10/10 |
| Pergub | 10/10 | 10/10 |
| Regulasi umum atau lintas jenis | 8/10 | 10/10 |
| Profil | 10/10 | 10/10 |
| Sapaan | 10/10 | 10/10 |
| Di luar cakupan | 7/10 | 8/10 |

Korpus bertambah 128 contoh, termasuk pencarian nomor peraturan, pencarian dua jenis dokumen, pertanyaan hierarki dan permintaan di luar kewenangan. Model memanfaatkan kata tunggal, pasangan kata dan rangkaian 4–5 karakter. Rasa memakai regresi logistik untuk klasifikasi dan pola untuk ekstraksi entitas. Pengujian ini mengukur dampak gabungan perubahan korpus dan fitur. Akurasi entitas tidak dinilai ulang.

Dalam perbandingan awal, kode pencarian dan katalog sama untuk kedua model. Respons sesuai meningkat dari 53/60 menjadi 54/60. Setelah penyesuaian pencarian serta pembatasan permintaan perubahan data, pengujian ulang mencapai 60/60. Hasil ulang tidak digunakan sebagai nilai validasi independen.

## Dua pertanyaan awal

| Pertanyaan | Prediksi lama | Prediksi baru | Sumber pada katalog uji |
|---|---|---|---|
| UPTD Balai Pengujian masuk dalam peraturan gubernur nomor berapa? | luar_domain | cari_pergub | Pergub 3/2023 |
| Tolong tampilkan Perda dan Pergub nomor 3 secara bersamaan | luar_domain | cari_regulasi | Perda 3/2023 dan Pergub 3/2023 |

Nomor dan judul adalah data sintetis. Pada API lokal, kedua permintaan masuk jalur pencarian publik tetapi tidak menemukan dokumen yang cocok di katalog aktif.

## Validasi terpisah pada 36 pertanyaan baru

Rasa memprediksi 34/36 maksud dengan tepat (94,44%). Respons aplikasi sesuai pada 35/36 pertanyaan (97,22%). Dari 24 permintaan pencarian, 23 sesuai (95,83%). Dua pertanyaan di luar cakupan salah diklasifikasikan sebagai pencarian, yaitu permintaan memindahkan induk dan pertanyaan bunyi pasal. Aturan aplikasi menolak keduanya sehingga seluruh enam pertanyaan di luar cakupan ditangani sesuai harapan.

Kegagalan respons terjadi pada pertanyaan “Peraturan gubernur nomor berapakah yang memuat UPTD Balai Pengujian?”. Rasa mengenali pencarian Pergub. Kata “memuat” ikut disyaratkan pada judul sehingga hasilnya kosong. Perbaikan berikutnya memisahkan kata pengantar topik dan menguji ulang tanpa mengubah data latih. Hasil awal tetap dipertahankan.

Pada uji ulang, 36/36 respons aplikasi sesuai, sedangkan prediksi maksud tetap 34/36. Angka 36/36 adalah hasil pemeriksaan setelah koreksi pada soal yang sudah diketahui.

## Batasan dan bukti

Kedua paket bersifat sintetis dan masing-masing berisi jumlah pertanyaan yang sama per kategori. Setelah normalisasi huruf, spasi, dan tanda baca, tidak ada soal identik dengan 448 contoh latih. Paket 60 soal dibandingkan dengan 420 soal terdahulu. Paket 36 soal terakhir juga dibandingkan dengan 60 soal tersebut. Pola dan nama instansi tetap dapat serupa. Pengujian memanggil Rasa lokal dan menjalankan fungsi pencarian dengan 11 peraturan, tiga perangkat daerah dan lima UPTD sintetis. Kecocokan ID lengkap dinilai tanpa urutan, ditambah detail yang ditentukan pada soal. Sapaan dan penolakan dinilai dari kategori respons. Penilaian oleh pengguna dan pengujian pada katalog resmi masih diperlukan.

- [Korpus tambahan](../data/pencarian_lanjutan.yml) dan [konfigurasi](../config.yml)
- [60 soal](maksud.txt), [model lama](baru-maksud_lama.csv), [model baru](baru-maksud_baru.csv) dan [uji ulang aplikasi](baru-ulang_maksud.csv)
- [36 soal validasi](validasi_nlu.txt), [hasil awal](baru-validasi_nlu.csv) dan [uji ulang setelah koreksi](baru-ulang_validasi_nlu.csv)
- [Dua kasus awal dalam paket sebelumnya](baru-ulang_bahasa.csv)

Untuk mengulang pengujian dari folder sitakel saat Rasa aktif, jalankan `python chatbot/evaluation/compare.py ulang_validasi_nlu`. Simpan salinan CSV sebelum menjalankan ulang. Nama paket memilih soal serta berkas keluaran, sedangkan model mengikuti layanan yang aktif. Arsip model awal tersimpan secara lokal di `chatbot/models/baseline-v3.tar.gz`.
