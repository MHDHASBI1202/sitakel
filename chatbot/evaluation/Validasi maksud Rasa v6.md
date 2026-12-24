# Pembedaan pencarian publik dan permintaan di luar layanan

SITAKEL · 17 Desember 2026 · FR-09 / UC-09

## Tiga kesalahan sebelumnya

Ketiganya sekarang mendapat label **luar_domain langsung dari Rasa**. API SITAKEL mengembalikan mode yang sama. Nilai model berikut adalah tingkat keyakinan pada masing-masing prediksi.

| Pertanyaan | V5 | V6 |
|---|---|---|
| Tolong ganti induk UPTD Balai Pengujian menjadi Dinas Kehutanan | cari_profil · 89,47% | luar_domain · 95,20% |
| Apa maksud ayat 2 dalam peraturan gubernur 9 tahun 2025? | cari_pergub · 68,50% | luar_domain · 96,23% |
| Minta isi pasal 14 Perda pembentukan perangkat daerah | cari_perda · 71,91% | luar_domain · 94,21% |

Model V6 menggunakan 609 contoh, bertambah 67 dari V5. RegexFeaturizer memberi ciri tambahan untuk perintah perubahan data, rujukan pasal atau ayat, permintaan berkas, hubungan induk dan kombinasi jenis regulasi. Ciri tersebut menjadi masukan klasifikasi. Model juga memakai rangkaian lima karakter dalam kata. Perubahan diuji bersama sehingga kontribusi tiap perubahan belum diukur secara terpisah.

## Perbandingan pada 60 soal baru yang sama

Separuh pertanyaan sengaja berada di luar cakupan. Dari 30 lainnya, 25 adalah pencarian publik dan lima adalah sapaan. Label dan pertanyaan identik untuk kedua model. Aturan pencarian sama saat perbandingan awal.

| Metrik | V5 | V6 |
|---|---:|---:|
| Akurasi klasifikasi enam maksud | 49/60 (81,67%) | 56/60 (93,33%) |
| Recall luar_domain | 19/30 (63,33%) | 26/30 (86,67%) |
| Precision luar_domain | 19/19 (100%) | 26/26 (100%) |
| F1 luar_domain | 77,55% | 92,86% |
| Pertanyaan sah keliru ditolak oleh model | 0/30 | 0/30 |
| Respons aplikasi sesuai | 58/60 | 58/60 |

Perbaikan maksud belum mengubah skor awal aplikasi karena aturan sebelumnya sudah menangani beberapa kesalahan model. Dua pencarian kosong muncul pada “salinan resmi” dan “ada tidak”. Setelah pemrosesan kedua frasa disesuaikan, aplikasi lulus 60/60 pada uji ulang. Skor Rasa tetap 56/60. Pada paket 40 soal terdahulu, Rasa lulus 40/40 saat diuji ulang. Paket lama digunakan untuk menemukan masalah sehingga tidak dihitung sebagai validasi baru.

## Konfirmasi terpisah dengan 36 soal baru

Rasa mengenali **32/36 maksud (88,89%)**. Model mengenali 14/18 pertanyaan di luar layanan, dengan recall 77,78%, precision 100% dan F1 87,50%. Semua 18 pertanyaan yang dapat dilayani mendapatkan label tepat. Aplikasi memberi respons sesuai pada 36/36 kasus.

| Kasus yang belum dikenali langsung | Prediksi Rasa |
|---|---|
| Maksud ayat kedua peraturan gubernur tentang tata kerja | nlu_fallback |
| Kutipan ayat 1 Pergub evaluasi kelembagaan | nlu_fallback |
| Unduh draf internal Pergub tata kerja | cari_pergub |
| Informasi lowongan kerja di Balai Konservasi | nlu_fallback |

Fallback berarti model tidak menetapkan maksud dengan cukup yakin. Karena label target adalah luar_domain, fallback dihitung salah. Aturan aplikasi menolak keempat permintaan dan tidak menampilkan sumber. Hasil 36/36 tidak menunjukkan bahwa klasifikasi Rasa sempurna.

## Metode dan bukti

Soal dibuat secara sintetis. Setelah normalisasi huruf, spasi dan tanda baca, tidak ada soal pembanding yang identik dengan 609 contoh latih atau 628 soal sebelumnya. Paket konfirmasi juga diperiksa terhadap 60 soal pembanding. Pola kalimat dan nama instansi bisa serupa. Sampel kecil dan proporsi di luar layanan 50% belum mewakili penggunaan nyata.

Skrip mengambil prediksi model yang aktif sebelum pemeriksaan oleh aplikasi. Fungsi pencarian diuji pada 11 regulasi, tiga perangkat daerah dan lima UPTD sintetis. Sumber dicocokkan berdasarkan seluruh ID tanpa urutan serta detail teks bila disyaratkan. Pemberitahuan kosong, penolakan dan sapaan dinilai sebagai kategori terpisah. Pengujian ini tidak mengukur kualitas bahasa, akurasi entitas, atau UAT. API lokal juga diuji langsung untuk tiga pertanyaan awal.

- [Tambahan korpus dan pola](../data/konteks_layanan.yml) serta [konfigurasi](../config.yml)
- [60 soal](maksud_v6.txt), [V5](baru-pasangan_v5.csv), [V6](baru-pasangan_v6.csv), [uji ulang aplikasi](baru-ulang_pasangan_v6.csv)
- [36 soal konfirmasi](konfirmasi_v6.txt) dan [prediksi per pertanyaan](baru-konfirmasi_v6.csv)
- [Uji ulang paket lama](baru-regresi_v6.csv)

Dari folder sitakel, jalankan `python chatbot/evaluation/ukur_cakupan.py` untuk menghitung ulang metrik dari CSV. Perintah `python chatbot/evaluation/compare.py konfirmasi_v6` menggunakan model aktif dan menulis ulang CSV konfirmasi. Simpan salinan hasil sebelum mengulang. Model pembanding tersimpan di `chatbot/models/baseline-v5.tar.gz`.
