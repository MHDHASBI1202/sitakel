# Validasi pencarian SITAKEL · 17 Desember 2026

Pada paket terakhir, **32 dari 36 respons sesuai harapan (88,89%)**. Rasa juga mengenali 32 maksud dengan benar, tetapi kesalahan terjadi pada pertanyaan yang berbeda. Aplikasi memakai aturan tambahan untuk memilih sumber dan membatasi layanan.

## Hasil pada soal baru

Paket validasi berisi 36 pertanyaan sintetis yang dibuat setelah perubahan terakhir. Skrip memeriksa bahwa tidak ada kalimat yang sama dengan 320 contoh latih maupun 218 soal sebelumnya setelah normalisasi huruf, spasi dan tanda baca. Topik, pola kalimat dan nama instansi bisa serupa. Ini pengujian teknis dengan katalog sintetis, belum UAT atau ukuran akurasi untuk seluruh dokumen Pemprov.

| Kelompok | Maksud benar oleh Rasa | Respons sesuai oleh aplikasi |
|---|---:|---:|
| Perda | 5/5 | 3/5 |
| Pergub | 5/5 | 4/5 |
| Regulasi umum | 4/5 | 5/5 |
| Profil | 5/5 | 4/5 |
| Sapaan | 6/6 | 6/6 |
| Di luar cakupan | 7/10 | 10/10 |
| Total | 32/36 | 32/36 |

Pada 20 permintaan pencarian, 16 memiliki sumber dan 4 seharusnya kosong. Aplikasi memilih kumpulan ID yang tepat pada 13 dari 16 permintaan bersumber dan mengenali seluruh 4 permintaan kosong. Total ketepatan pemilihan sumber termasuk hasil kosong mencapai **17/20 (85%)**. Jika detail profil yang diminta juga wajib benar, hasilnya **16/20 (80%)**.

Rasa melewatkan tiga pertanyaan di luar cakupan, yaitu permintaan pendapat hukum, isi pasal dan penghapusan profil. Aturan aplikasi menolak ketiganya sehingga tidak ada sumber yang dikirim. Pada satu permintaan gabungan Perda dan Pergub, Rasa hanya memilih Perda tetapi aplikasi tetap menemukan kedua dokumen.

## Empat kegagalan respons yang masih tersisa

- Kata “bandingkan”, “coba” dan “dalam” masih menjadi syarat pencocokan dalam tiga kueri. Ketiganya menghasilkan pemberitahuan kosong meskipun sumber ada.
- Pada pertanyaan “Instansi mana yang menaungi Balai Pengujian?”, sistem menemukan profil yang tepat tetapi belum menampilkan nama induk. Pemetaan frasa “menaungi” ke kolom induk perlu diperluas.

## Perbandingan dan pengujian ulang

| Tahap | Maksud Rasa | Pencarian beserta detail | Respons keseluruhan |
|---|---:|---:|---:|
| Versi 2 pada 80 soal | 66/80 | 25/48 | 46/80 |
| Versi 3 awal pada 80 soal yang sama | 71/80 | 41/48 | 72/80 |
| Pemeriksaan 48 soal baru setelah perbaikan pertama | 47/48 | 23/28 | 43/48 |
| Validasi terakhir pada 36 soal baru | 32/36 | 16/20 | 32/36 |

Pada paket 80 soal, pengenalan di luar cakupan oleh Rasa naik dari 9/20 menjadi 14/20. Versi 2 menggunakan pesan bantuan umum untuk beberapa kasus. Skrip menghitung pesan tersebut sebagai sapaan, sehingga angka respons keseluruhan perlu dibaca dengan mempertimbangkan perubahan bentuk penolakan. Perbandingan pencarian memasukkan efek model dan kode pencarian sekaligus.

Setelah koreksi, respons pada paket 80 dan 48 soal masing-masing lulus 80/80 dan 48/48. Kedua paket tersebut sudah digunakan untuk menemukan dan memperbaiki masalah. Jangan menggabungkan hasil uji ulang ini dengan validasi 36 soal untuk mengklaim akurasi umum.

## Metode dan berkas

Katalog di `compare.py` memuat delapan regulasi, tiga perangkat daerah dan satu UPTD. Model aktif memproses setiap pertanyaan melalui layanan Rasa lokal. Skrip menggunakan kembali hasil itu pada fungsi pencarian dengan data uji, tanpa menambahkan contoh ke basis data. Skor sumber membandingkan seluruh ID tanpa melihat urutan. Detail diperiksa jika label menyertakan teks yang diharapkan. Sapaan dan penolakan dinilai dari kategori respons, tanpa penilaian kualitas bahasa. Sepuluh kasus terpisah di `ranking_check.py` memeriksa urutan, pembatasan metadata, draf dan salah ketik. Delapan pemeriksaan di `chatbot/check.py` juga lulus.

Paket terakhir tersedia di [validasi.txt](validasi.txt) dan [hasil per pertanyaan](baru-validasi.csv). Hasil awal tersimpan di [versi 2](baru-v2.csv), [versi 3](baru-v3.csv), dan [48 soal](baru-akhir.csv). Hasil uji ulang tersedia di [80 soal](baru-regresi.csv) dan [48 soal](baru-ulang48.csv).

Untuk menjalankan ulang dari folder sitakel, tunggu layanan Rasa siap lalu jalankan `python chatbot/evaluation/compare.py validasi`. Perintah ini menulis ulang CSV validasi sesuai model yang aktif. Simpan salinan sebelum menguji versi berikutnya. Gunakan paket baru dari calon pengguna dan dokumen resmi untuk penilaian lanjutan.
