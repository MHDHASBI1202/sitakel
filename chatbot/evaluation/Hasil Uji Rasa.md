# Uji chatbot SITAKEL · 16 Desember 2026

**82 dari 90 maksud pertanyaan dikenali dengan benar (91,11%).** Pada 60 pertanyaan pencarian, sistem memberikan kumpulan sumber atau respons tidak ditemukan yang sesuai pada 46 pertanyaan (76,67%). Keduanya mengukur hal yang berbeda.

## Desain pengujian

Mengacu pada proposal final bagian NLP, pencarian repositori dan fallback serta dokumen kebutuhan Revisi Bimbingan Final FR-09 / UC-09. Data latih bertambah dari 60 menjadi 240 pertanyaan unik, 40 per kategori. Kategori baru cari_regulasi meliputi pertanyaan lintas jenis atau tanpa jenis dokumen. Perda, Pergub dan profil tetap dipisah. Klasifikasi memakai Rasa 3.6.21, fitur kata dan karakter serta regresi logistik. Ekstraksi entitas menggunakan pola RegexEntityExtractor. Flask menangani filter dan penyusunan respons.

Semua pertanyaan uji disusun secara sintetis. Paket A berisi 60 pertanyaan yang dipisahkan sebelum penambahan korpus. Paket B berisi 30 pertanyaan tambahan yang ditulis setelah pelatihan dan perubahan pencarian selesai. Keduanya di luar folder data latih. Tidak ada pertanyaan identik dengan data latih setelah normalisasi huruf, tanda baca dan spasi. Kesamaan nama entitas atau pola bahasa masih mungkin. Paket A diketahui saat penyusunan aturan pencarian sehingga paket B lebih tepat untuk melihat kinerja pada variasi baru.

| Ukuran | Lama, A | Baru, A | Baru, B | Baru, A+B |
|---|---:|---:|---:|---:|
| Maksud tepat | 42/60 | 55/60 | 27/30 | 82/90 |
| Semua entitas persis sesuai label awal | 25/40 | 38/40 | 19/20 | 57/60 |
| Hasil pencarian sesuai | 9/40 | 32/40 | 14/20 | 46/60 |
| Respons sesuai kategori hasil, termasuk sapaan dan penolakan | 27/60 | 52/60 | 24/30 | 76/90 |

Pada lima kategori yang sudah dimiliki model lama, akurasi maksud paket A naik dari 42/50 (84%) menjadi 46/50 (92%). Kategori baru menyumbang 9/10 jawaban maksud benar. Perbandingan hasil pencarian juga mencakup perubahan kode pencarian. Peningkatannya tidak dapat dikaitkan dengan data latih saja.

## Hasil tiap kategori pada kedua paket baru

| Target | Maksud tepat | Hasil sesuai |
|---|---:|---:|
| Perda | 15/15 | 12/15 |
| Pergub | 15/15 | 12/15 |
| Regulasi umum atau lintas jenis | 13/15 | 12/15 |
| Profil dan UPTD | 15/15 | 10/15 |
| Sapaan dan bantuan | 15/15 | 15/15 |
| Di luar cakupan | 9/15 | 15/15 |

## Cara membaca angka

- Maksud benar jika nama intent persis sama. Prediksi nlu_fallback tetap dihitung salah jika labelnya luar_domain.
- Entitas dinilai per pertanyaan pencarian. Semua pasangan jenis dan nilai harus cocok, urutan diabaikan. Nilai 95% ini bukan F1 per entitas. Dua label awal tidak mencantumkan semua entitas yang ditemukan, yaitu Balai Pelatihan dan UPTD. Pada contoh ketiga, kata “letaknya” ikut terbaca sebagai nama dinas. Skor di atas tetap menggunakan label awal.
- Evaluasi memakai model aktif dan fungsi pencarian aplikasi dengan tujuh sumber sintetis di evaluate.py. Dua Perda dan dua Pergub berbagi nomor dan tahun untuk menguji pemisahan jenis. Tiga profil mewakili dua perangkat daerah dan satu UPTD. Tidak ada data contoh yang dimasukkan ke database aplikasi.
- Hasil benar jika seluruh ID sumber sama tanpa memperhatikan urutan atau pemberitahuan kosong sesuai harapan. Detail jawaban juga diperiksa jika kolom detail_target terisi. Untuk sapaan dan luar cakupan, pengujian hanya memeriksa bahwa tidak ada sumber dan respons bukan pesan tidak ditemukan. Uji ini tidak menilai kualitas bahasa, tautan PDF, akses antarpengguna, atau peringkat hasil.
- Contoh kegagalan adalah “Saya butuh rujukan regulasi tentang UPTD”. Maksud dan topik dikenali, tetapi pencarian mewajibkan semua kata tersisa cocok. “Apa saja Perda maupun Pergub nomor 18?” diklasifikasikan sebagai Pergub meski kedua sumber berhasil ditemukan. Pertanyaan sensitif seperti permintaan peringkat OPD masih dapat dikenali sebagai profil, lalu ditolak oleh aturan aplikasi.

## Pengulangan dan tindak lanjut

Dari folder sitakel saat worker sudah aktif, jalankan `python chatbot/evaluation/evaluate.py ulangA` untuk paket A dan `python chatbot/evaluation/evaluate.py challenge` untuk paket B. Perintah kedua menulis ulang challenge.csv. baseline.csv adalah hasil model awal yang disimpan sebelum pembaruan, v2.csv adalah hasil paket A model baru. Nama berkas keluaran tidak memilih model. Skrip menguji worker yang sedang aktif dan berhenti jika tidak tersedia.

Gunakan hasil ini sebagai pengujian teknis awal. Untuk penelitian, mintalah variasi bahasa dari calon pengguna, validasi label dengan Biro dan uji pada koleksi publik terverifikasi. Prioritaskan pertanyaan di luar cakupan dan pemisahan frasa percakapan dari kata kunci. Setelah memperbaiki model berdasarkan kesalahan ini, gunakan paket baru untuk pengukuran akhir.
