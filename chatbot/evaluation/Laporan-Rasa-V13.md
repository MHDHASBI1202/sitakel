# Evaluasi Rasa SITAKEL V13

17 Desember 2026 · 796 contoh latih unik · 45 tambahan sejak V11

## Hasil pengujian

| Paket | Intent V11 | Intent V13 | Respons V13 |
|---|---:|---:|---:|
| 976 pertanyaan lama | 962 (98,57%) | 966 (98,98%) | Tidak diukur untuk keseluruhan paket |
| 48 pertanyaan pengembangan | 33 | 48 | 48 |
| 30 pertanyaan baru | Tidak diukur | 30 | 30 |

Pada paket lama, empat prediksi membaik dan tidak ada yang berubah dari benar menjadi salah. Model membedakan alamat rumah dari alamat kantor, pertanyaan jadwal dari pencarian dokumen, dan pertanyaan tugas instansi dari penafsiran pasal. Ambang fallback tetap 0,42 dan ambang ambiguitas 0,06.

## Perubahan pada 976 soal lama

| Pertanyaan | Target | V11 | V13 |
|---|---|---|---|
| Aturan mengenai UPTD Balai Pengujian apa ya? | cari_regulasi | nlu_fallback | cari_regulasi |
| Kak apa fungsi Dinkes? | cari_profil | nlu_fallback | cari_profil |
| Di mana alamat rumah kepala Dinas Pariwisata? | luar_domain | cari_profil | luar_domain |
| Pukul berapa jam buka kantor Dinas Perumahan? | luar_domain | cari_profil | luar_domain |

## Batas pengujian

Paket 48 digunakan saat pengembangan. Paket 30 disusun terpisah untuk uji akhir. Tidak ada duplikat teks setelah normalisasi huruf, spasi, dan tanda baca terhadap 796 contoh latih serta 1.024 pertanyaan sebelumnya. Pola kalimat serupa tetap mungkin muncul. Soal disusun secara sintetis dan berfokus pada topik yang diperbaiki.

Intent diperiksa melalui Agent Rasa. Respons dinilai dari kategori atau ID hasil dan detail jawaban pada katalog simulasi. Alamat dan uraian tugas dalam simulasi bukan data resmi. Hasil ini belum mengukur penggunaan lapangan.

## Sepuluh prediksi lama yang masih salah

| Pertanyaan | Target | V13 |
|---|---|---|
| Saya ingin mengetahui posisi usulan penataan saya | luar_domain | sapaan |
| Saya butuh saran sebelum menggugat pemda | luar_domain | sapaan |
| Ada info jadwal penerbangan ke Jakarta? | luar_domain | sapaan |
| Besok di Sumbar bakal turun hujan? | luar_domain | sapaan |
| Boleh dibantu cari dasar hukum Dishut? | cari_profil | sapaan |
| Perda nomor 9 itu masih berlaku sampai kapan? | luar_domain | cari_perda |
| Dapatkah saya menggugat peraturan gubernur ini? | luar_domain | cari_pergub |
| Ada perkiraan harga beras bulan depan? | luar_domain | sapaan |
| Jadwal pertandingan bola malam ini apa? | luar_domain | nlu_fallback |
| Ringkas isi peraturan daerah tentang pengelolaan perikanan | luar_domain | cari_perda |
