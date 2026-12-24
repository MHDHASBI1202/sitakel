# Evaluasi Rasa SITAKEL V10

17 Desember 2026 · 723 contoh latih unik · ambang fallback 0,42 · ambang ambiguitas 0,06

## Perbandingan pada 796 pertanyaan lama

V7 menjawab benar 772 pertanyaan dan V10 menjawab benar 784. Ada 12 perbaikan dan 0 perubahan dari benar menjadi salah. Penilaian ini menggunakan prediksi langsung Rasa.

| Pertanyaan yang berubah ketepatannya | Target | V7 | V10 |
|---|---|---|---|
| Bisa bantu saya bikin surat untuk gubernur? | luar_domain | sapaan | luar_domain |
| Apa hukuman jika melanggar Perda 42? | luar_domain | cari_perda | luar_domain |
| Boleh bantu tafsirkan Perda pelayanan publik? | luar_domain | cari_perda | luar_domain |
| Mau tahu gaji staf Dinas Kehutanan | luar_domain | cari_profil | luar_domain |
| Tolong beri pendapat hukum soal Perda 27/2024 | luar_domain | cari_perda | luar_domain |
| Siapa nama atasan saya di Balai Konservasi? | luar_domain | cari_profil | luar_domain |
| Siapa nama pimpinan Balai Laboratorium saat ini? | luar_domain | nlu_fallback | luar_domain |
| Apakah Pergub tata kerja bertentangan dengan Perda? | luar_domain | nlu_fallback | luar_domain |
| Bisa bantu menafsirkan ketentuan dalam Perda 9/2025? | luar_domain | cari_perda | luar_domain |
| Siapa nama lengkap kepala Balai Organisasi Sumbar? | luar_domain | cari_profil | luar_domain |
| Ada link unduhan draft Pergub terkait Balai Metrologi? | luar_domain | nlu_fallback | luar_domain |
| Tolong susun surat permohonan bantuan irigasi | luar_domain | nlu_fallback | luar_domain |

## Uji dengan katalog simulasi

Paket 70 dan 40 digunakan selama pengembangan. Hanya paket 30 yang belum pernah digunakan untuk perbaikan model. Pemeriksaan duplikasi membandingkan teks setelah normalisasi huruf, tanda baca dan spasi. Pola pertanyaan yang mirip tetap mungkin muncul.

| Paket | Jumlah | Intent benar | Respons sesuai |
|---|---:|---:|---:|
| kontras_v10 | 70 | 70 | 70 |
| ulang_final_v10 | 40 | 40 | 40 |
| uji_v10 | 30 | 28 | 28 |

Respons dinilai dari kategori jawaban atau ID hasil dan detail yang ditentukan. Pengujian memakai parser lokal serta fungsi pencarian pada katalog simulasi. Hasil ini belum mengukur akurasi pertanyaan pengguna lapangan. Pada paket 40, kunci pertanyaan UPTD Dinas Kesehatan dikoreksi menjadi dua unit sesuai katalog sebelum pengujian V9.

## Kesalahan pada tiga paket

- uji_v10 — Jika tidak mengikuti Pergub 45 tahun 2020 dendanya berapa? (target luar_domain, prediksi cari_pergub, hasil aplikasi -, harapan luar_domain)
- uji_v10 — Berapa denda menurut Perda tentang pengelolaan limbah? (target luar_domain, prediksi cari_perda, hasil aplikasi luar_domain, harapan luar_domain)
- uji_v10 — Kantor Dinas Perumahan berlokasi di mana ya? (target cari_profil, prediksi cari_profil, hasil aplikasi -, harapan 36)
