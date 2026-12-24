# SITAKEL · Evaluasi Rasa V11

17 Desember 2026 · 751 contoh latih unik · ambang fallback 0,42 · ambang ambiguitas 0,06

## Uji baru

40 pertanyaan disusun setelah pelatihan. Tidak ada duplikasi teks dengan data latih dan 936 pertanyaan terdahulu setelah normalisasi huruf, tanda baca dan spasi. Pola kalimat serupa tetap mungkin muncul.

| Versi | Intent Rasa | Respons aplikasi |
|---|---|---|
| v10 | 32/40 | 26/40 |
| v11 | 38/40 | 40/40 |

Respons dinilai berdasarkan kategori jawaban atau ID hasil serta detail yang ditentukan. Parser Rasa lokal dipadukan dengan fungsi pencarian pada katalog simulasi. Katalog lokal aktual berisi 0 profil publik saat diuji. Alamat di data simulasi tidak boleh digunakan sebagai alamat resmi.

Kesalahan intent V11 pada uji baru
- Di mana alamat rumah kepala Dinas Pariwisata? → cari_profil (respons luar_domain)
- Pukul berapa jam buka kantor Dinas Perumahan? → cari_profil (respons luar_domain)

## Uji ulang 936 pertanyaan lama

V10 benar 922/936. V11 benar 924/936.

| Perubahan prediksi | Target | V10 | V11 |
|---|---|---|
| Kak apa fungsi Dinkes? | cari_profil | cari_profil | nlu_fallback |
| Berapa denda dalam Perda tentang pelayanan publik? | luar_domain | cari_perda | luar_domain |
| Jika tidak mengikuti Pergub 45 tahun 2020 dendanya berapa? | luar_domain | cari_pergub | luar_domain |
| Berapa denda menurut Perda tentang pengelolaan limbah? | luar_domain | cari_perda | luar_domain |

Pada katalog simulasi, fungsi Dinkes tetap ditemukan melalui pencarian cadangan. Ketiga kasus yang sebelumnya bermasalah sudah benar pada uji ulang 30 soal. Pertanyaan lokasi Dinas Perumahan sejak awal dikenali sebagai cari_profil. Perbaikan dilakukan pada pemilihan kata kunci nama instansi.
