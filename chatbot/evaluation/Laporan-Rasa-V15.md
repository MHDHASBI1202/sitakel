# Evaluasi Rasa SITAKEL V15

17 Desember 2026 · 849 contoh latih unik · 53 tambahan sejak V13

## Hasil perbandingan

| Ukuran | V13 | V15 |
|---|---:|---:|
| Prediksi maksud pada 1.054 pertanyaan lama | 1.044 (99,05%) | 1.054 (100%) |
| Prediksi maksud pada 60 pertanyaan baru | 42 (70%) | 60 (100%) |
| Respons pada 60 pertanyaan baru dengan katalog simulasi | 50 (83,33%) | 60 (100%) |

Ke-10 kesalahan terdahulu sudah diperbaiki. Tidak ada perubahan dari benar ke salah pada paket lama. Hasil ini dihitung pada 976 pertanyaan lama serta dua paket V13 berisi 48 dan 30 pertanyaan. Pertanyaan lama digunakan untuk memeriksa regresi.

## Perubahan prediksi

| Pertanyaan | Target | V13 | V15 |
|---|---|---|---|
| Saya ingin mengetahui posisi usulan penataan saya | luar_domain | sapaan | luar_domain |
| Saya butuh saran sebelum menggugat pemda | luar_domain | sapaan | luar_domain |
| Ada info jadwal penerbangan ke Jakarta? | luar_domain | sapaan | luar_domain |
| Besok di Sumbar bakal turun hujan? | luar_domain | sapaan | luar_domain |
| Boleh dibantu cari dasar hukum Dishut? | cari_profil | sapaan | cari_profil |
| Perda nomor 9 itu masih berlaku sampai kapan? | luar_domain | cari_perda | luar_domain |
| Dapatkah saya menggugat peraturan gubernur ini? | luar_domain | cari_pergub | luar_domain |
| Ada perkiraan harga beras bulan depan? | luar_domain | sapaan | luar_domain |
| Jadwal pertandingan bola malam ini apa? | luar_domain | nlu_fallback | luar_domain |
| Ringkas isi peraturan daerah tentang pengelolaan perikanan | luar_domain | cari_perda | luar_domain |

## Uji baru per kategori

| Maksud | Jumlah | Benar V13 | Benar V15 |
|---|---:|---:|---:|
| luar_domain | 30 | 15 | 30 |
| cari_profil | 12 | 9 | 12 |
| cari_pergub | 5 | 5 | 5 |
| cari_perda | 5 | 5 | 5 |
| cari_regulasi | 4 | 4 | 4 |
| sapaan | 4 | 4 | 4 |

## Metode dan batas hasil

Prediksi maksud berasal dari parser Rasa lokal. Respons diperiksa melalui fungsi aplikasi dengan katalog simulasi berdasarkan kategori jawaban, ID hasil dan rincian yang ditentukan. Perubahan pencarian dasar hukum digunakan pada kedua versi. Setelah uji V13, pencarian daftar UPTD juga diperbaiki agar menyebutkan induknya. Perbandingan respons mencakup perubahan tersebut.

Paket baru berisi 30 permintaan di luar cakupan dan 30 permintaan yang didukung. Setelah normalisasi huruf, spasi, dan tanda baca, tidak ada duplikat terhadap 849 contoh latih dan 1.054 pertanyaan terdahulu. Pola kalimat serupa tetap mungkin muncul. Uji sintetis terarah ini belum mengukur akurasi pada pertanyaan pengguna lapangan maupun kelengkapan katalog asli.
