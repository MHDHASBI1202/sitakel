"""Targeted retrieval probes, independent of Rasa classification."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.search import find

rows=[dict(id=i,kind=kind,number=str(num),year=year,pdf=i,title=title,public=pub)
      for i,(kind,num,year,title,pub) in enumerate([
          ('Pergub',15,2024,'Pengelolaan Sampah Rumah Tangga',1),
          ('Perda',15,2024,'Pengelolaan Sampah Industri',1),
          ('Pergub',16,2024,'Pengelolaan Sampah Industri',1),
          ('Perda',34,2025,'Perlindungan Hutan Kota',1),
          ('Perda',35,2025,'Perlindungan Hujan Asam',1),
          ('Perda',36,2025,'Pencegahan Banjir',0),
          ('Pergub',42,2025,'Jam Kerja Pegawai',1),
          ('Perda',40,2020,'Anggaran Pendapatan dan Belanja Daerah',1),
          ('Perda',41,2020,'Rencana Tata Ruang Wilayah',1)],1)]
cases=[
 ('saya kebetulan lagi butuh salinan pergub ttg sampah rumah tangga buat bahan diskusi',{1}),
 ('mau download pergub15/2024 ada pdf nya ga',{1}),
 ('Pergub tentang pengelolan sampah industri', {3}),
 ('peraturan tentang pengelolaan sampah industri tahun 2024',{2,3}),
 ('Min mintain link perda perlindungan hutan', {4}),
 ('perda perlindungan hujan', {5}),
 ('perda hutan', {4}),
 ('saya butuh pdf perda apbd 2020', {8}),
 ('cari perda rtrw', {9}),
 ('Tolong kirimin aturan ttg jam kerja pegawai buat bahan sosialisasi',{7}),
 ('Boleh dibantu nyariin Pergub soal jam kerja pegawai dalam bentuk file PDF?',{7}),
 ('Pergub 15/2024 sampah industri',set()),
 ('Perda 15/2024 sampah medis',set()),
 ('Perda 36/2025 banjir',set()),
 ('Pergub 15/2021 sampah rumah tangga',set()),
 ('Perda 15/2024 industri', {2}),
 ('perda nomor 40 tahun 2020 tentang energi',set()),
 ('Perda 9999/2025',set())]
def check():
    passed=0
    for q,expected in cases:
        actual={r['id'] for r in find(q,rows)}
        if actual!=expected:print('mismatch',q,actual,expected)
        else:passed+=1
    print('retrieval',passed,len(cases))
    return passed==len(cases)
if __name__=='__main__':sys.exit(0 if check() else 1)
