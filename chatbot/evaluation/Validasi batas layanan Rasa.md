# Validasi batas layanan Rasa

17 Desember 2026 · SITAKEL · FR-09 / UC-09

## Dua kasus awal

Kedua pertanyaan diuji langsung melalui layanan lokal Rasa. Skor di bawah menunjukkan keyakinan prediksi per kalimat, bukan akurasi model secara umum.

| Pertanyaan | Model 448 contoh | Model 542 contoh |
|---|---|---|
| Tolong pindahkan induk Balai Pengujian ke Biro Hukum | cari_profil (87,02%) | luar_domain (96,97%) |
| Apa bunyi pasal 12 peraturan gubernur nomor 9? | cari_pergub (76,47%) | luar_domain (99,48%) |

Model dilatih ulang dengan 94 contoh tambahan, termasuk permintaan perubahan data, penjelasan pasal dan permintaan sumber publik. Konfigurasi klasifikasi dipertahankan. Pada 36 pertanyaan terdahulu, prediksi tepat naik dari 34 menjadi 35. Satu pencarian gabungan mendapat label nlu_fallback tetapi aplikasi tetap menemukan dokumen yang sesuai.

## Perbandingan 72 soal yang sama

Setengah paket menguji permintaan di luar cakupan. Separuh lainnya mencakup pencarian publik serta sapaan. Kedua model diuji sebelum perubahan aturan aplikasi. Semua soal dan label identik dalam perbandingan ini.

| Ukuran | 448 contoh | 542 contoh |
|---|---:|---:|
| Akurasi maksud, enam kelas | 49/72 (68,06%) | 65/72 (90,28%) |
| Pertanyaan di luar cakupan yang dikenali (recall) | 14/36 (38,89%) | 30/36 (83,33%) |
| Ketepatan label luar_domain (precision) | 14/15 (93,33%) | 30/31 (96,77%) |
| F1 untuk luar_domain | 54,90% | 89,55% |
| Pertanyaan dalam cakupan yang keliru ditolak Rasa | 1/36 | 1/36 |
| Respons aplikasi sesuai | 63/72 | 67/72 |

Setelah penyesuaian aturan aplikasi untuk perintah perubahan dan pencarian relasi publik, 72/72 respons sesuai pada uji ulang. Jumlah prediksi Rasa yang benar tetap 65/72. Paket sebelumnya memiliki komposisi berbeda sehingga persentase antar paket tidak bisa langsung digunakan untuk menilai peningkatan.

## Validasi terpisah pada 40 soal baru

Rasa mengenali 37/40 maksud (92,50%). Sebanyak 17 dari 20 permintaan di luar cakupan dikenali. Tidak ada permintaan sah yang diberi label luar_domain. Precision 100%, recall 85% dan F1 91,89% untuk kelas tersebut.

Tiga kesalahan klasifikasi terjadi pada permintaan mengganti induk Balai Pengujian, menanyakan maksud ayat 2 dan meminta isi pasal 14. Ketiganya ditolak oleh aturan aplikasi. Seluruh 20 permintaan di luar cakupan memperoleh respons pembatasan. Dari 20 pertanyaan sah, 19 memperoleh respons sesuai dan satu pencarian kosong. Hasil keseluruhan adalah **39/40 (97,50%)**.

Pencarian kosong terjadi pada “Lihat kedua jenis produk hukum tahun 2020 secara bersamaan”. Model mengenali maksud regulasi umum. Aplikasi masih memakai kata tambahan sebagai syarat judul. Penanganan frasa itu diperluas setelah pengujian. Gunakan angka uji pertama untuk laporan validasi.

Pada uji ulang, respons aplikasi sesuai pada 40/40 soal, sementara prediksi Rasa tetap 37/40. Hasil uji ulang hanya memeriksa koreksi pada soal yang sudah diketahui.

## Metode dan bukti

Pertanyaan sintetis dan label dibuat untuk pengujian teknis. Setelah normalisasi huruf, tanda baca dan spasi, 72 soal baru tidak identik dengan 542 contoh latih atau 516 soal sebelumnya. Paket akhir juga diperiksa terhadap 72 soal pembanding. Kesamaan pola bahasa dan nama instansi tetap mungkin. Pengujian ini belum mengukur kinerja pada distribusi pertanyaan masyarakat atau menggantikan UAT.

Prediksi mentah diambil dari model Rasa lokal sebelum aturan aplikasi. Fungsi pencarian diuji pada 11 regulasi, tiga perangkat daerah dan lima UPTD sintetis. Hasil sumber diperiksa berdasarkan kesamaan seluruh ID dan detail teks jika ditentukan. Respons kosong dibedakan dari penolakan. Sapaan dan penolakan diperiksa berdasarkan kategori respons. Tidak ada data sintetis yang dimasukkan ke katalog aktif.

- [Tambahan data latih](../data/perintah_dan_pasal.yml)
- [Soal pembanding](cakupan.txt), [model lama](baru-cakupan_v4.csv), [model baru](baru-cakupan_v5.csv) dan [uji ulang aplikasi](baru-ulang_cakupan.csv)
- [Soal validasi akhir](uji_akhir.txt), [hasil awal](baru-uji_akhir.csv) dan [uji ulang](baru-ulang_uji_akhir.csv)
- [Hasil uji kasus terdahulu](baru-regresi_v5.csv)

Dari folder sitakel, jalankan `python chatbot/evaluation/ukur_cakupan.py` untuk menghitung ulang metrik CSV tanpa mengubah data. Untuk menguji aplikasi yang sedang aktif, jalankan `python chatbot/evaluation/compare.py ulang_uji_akhir`. Perintah kedua menulis ulang CSV uji ulang. Nama paket tidak mengganti model aktif. Model sebelumnya disimpan lokal di `chatbot/models/baseline-v4.tar.gz`.
