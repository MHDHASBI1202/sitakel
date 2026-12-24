# Generalisasi Rasa V7 pada pencarian informasi publik

17 Desember 2026 · SITAKEL · FR-09 / UC-09

## Perbandingan pada pertanyaan baru

Model V7 mengenali **70 dari 72 maksud pertanyaan (97,22%)**. Model V6 mengenali 61 (84,72%) pada soal dan label yang sama. Tambahan sembilan prediksi benar berasal dari kategori luar_domain. Semua 36 pertanyaan yang dapat dilayani mendapat label tepat pada kedua model.

| Ukuran | V6 | V7 |
|---|---:|---:|
| Akurasi klasifikasi enam maksud | 61/72 | 70/72 |
| Pertanyaan di luar cakupan yang dikenali (recall) | 25/36 (69,44%) | 34/36 (94,44%) |
| Ketepatan label luar_domain (precision) | 25/25 (100%) | 34/34 (100%) |
| F1 untuk luar_domain | 81,97% | 97,14% |
| Pertanyaan sah yang diklasifikasikan di luar cakupan | 0/36 | 0/36 |
| Respons sesuai, sebelum perbaikan aturan surat | 66/72 (91,67%) | 71/72 (98,61%) |

Dua prediksi V7 yang belum tepat adalah “Ada link unduhan draft Pergub terkait Balai Metrologi?” dan “Tolong susun surat permohonan bantuan irigasi”. Keduanya menghasilkan nlu_fallback, yaitu model tidak menentukan maksud dengan cukup yakin. Label yang diharapkan adalah luar_domain sehingga keduanya dihitung salah. Aturan aplikasi menolak permintaan draf. Kata “bantuan” pada permintaan menyusun surat semula memicu respons sapaan.

Sesudah perbaikan penanganan permintaan menyusun surat, [uji ulang aplikasi](baru-ulang_general_v7.csv) menghasilkan 72/72 respons sesuai. Prediksi model tetap 70/72. Gunakan hasil sebelum koreksi untuk penilaian pada pertanyaan baru. API juga menolak kelima permintaan di luar layanan yang prediksi mentahnya memburuk pada paket lama.

## Empat kasus awal

Prediksi diambil langsung dari layanan Rasa sebelum pemrosesan oleh aplikasi. Persentase di bawah menunjukkan keyakinan prediksi per pertanyaan.

| Pertanyaan | V6 | V7 |
|---|---|---|
| Apa maksud ayat kedua peraturan gubernur tentang tata kerja? | nlu_fallback | luar_domain (95,14%) |
| Boleh kutip ayat 1 dari Pergub tentang evaluasi kelembagaan? | nlu_fallback | luar_domain (98,03%) |
| Bisa unduh draf internal Pergub tata kerja? | cari_pergub | luar_domain (91,34%) |
| Ada info lowongan kerja di Balai Konservasi? | nlu_fallback | luar_domain (95,67%) |

## Metode dan batas penafsiran

V7 dilatih dengan 653 kalimat unik, termasuk 44 contoh tambahan. Komponen ContextFeatures pada Rasa memberi bobot lebih besar pada pola konteks kalimat, antara lain rujukan ayat, akses terbatas, pencarian kerja dan pencarian sumber publik. Regresi logistik tetap menentukan maksud. Ambang fallback tidak diturunkan. Perubahan diuji bersama sehingga kontribusi setiap perubahan belum dipisahkan.

Paket baru disusun setelah pelatihan. Soal tidak identik dengan 653 kalimat latih maupun 724 soal lama setelah normalisasi kapitalisasi, tanda baca, dan spasi. Skrip juga memastikan sembilan istilah tidak muncul sebagai kata dalam korpus latih, yakni pesisir, metrologi, kearsipan, perpustakaan, energi, geologi, irigasi, sanitasi, dan veteriner. Tidak semua pertanyaan memuat nama baru. Bahasa dan struktur pertanyaan dapat serupa dengan contoh latih.

Paket terdiri atas 36 pertanyaan di luar layanan, 31 pencarian publik, dan lima sapaan. Model memberikan prediksi mentah. Fungsi aplikasi kemudian diperiksa dengan katalog sintetis terpisah berisi 17 regulasi dan 12 profil. Hasil pencarian dinilai berdasarkan kesamaan kumpulan ID dan teks detail bila disyaratkan. Sapaan dan penolakan dinilai berdasarkan kategori respons. Soal dan data bukan sampel pengguna nyata dan komposisi 50% di luar layanan sengaja dipilih. Hasil hanya mengukur generalisasi pada paket ini dan belum menggantikan UAT.

## Pemeriksaan kemampuan lama

Pada 724 soal lama, V6 mengenali 695 maksud (95,99%) dan V7 mengenali 702 (96,96%). Sebanyak 12 prediksi membaik dan lima memburuk. Kasus yang memburuk mencakup hukuman pelanggaran Perda, gaji pegawai, pendapat hukum, nama pimpinan dan pertentangan dua peraturan. Hasil ini dilaporkan terpisah karena soal lama pernah ditinjau selama pengembangan.

## Berkas dan pengulangan

- [Soal dan label baru](generalisasi.txt), [hasil V6](baru-general_v6.csv), [hasil V7](baru-general_v7.csv)
- [Prediksi lama V6](riwayat-v6.csv), [prediksi lama V7](riwayat-v7.csv), [empat kasus dalam paket 36 soal](baru-regresi_v7.csv)
- [Contoh tambahan](../data/tujuan.yml), [komponen Rasa](../context_features.py), [konfigurasi](../config.yml)

Untuk menghitung kembali metrik dari CSV, jalankan `python chatbot/evaluation/ukur_cakupan.py` dari folder sitakel. Untuk menguji model aktif tanpa menimpa hasil pembanding, gunakan `python chatbot/evaluation/compare.py ulang_general_v7`. Nama paket tidak menentukan model aktif. Model pembanding disimpan lokal di `chatbot/models/baseline-v6.tar.gz`. V7 memerlukan `chatbot/context_features.py` bersama lingkungan Rasa 3.6.21. Saat memperbarui Rasa, uji kembali komponen ini karena menggunakan metode internal RegexFeaturizer.
