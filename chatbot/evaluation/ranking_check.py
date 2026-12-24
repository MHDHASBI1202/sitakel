"""Guard strict metadata and ordering independently from the NLU model."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from backend.search import find
from backend.chat import respond
from unittest.mock import patch

def law(i,k,n,y,title,public=1):
    return dict(id=i,kind=k,number=n,year=y,title=title,pdf=i,public=public)
rows=[law(1,'Perda',5,2018,'Kehutanan'),
      law(2,'Perda',5,2025,'Tata Kelola Kehutanan'),
      law(3,'Pergub',5,2025,'Kehutanan'),
      law(4,'Perda',51,2025,'Kehutanan',0),
      law(5,'Perda',6,2026,'Kehutanan dan Ekonomi'),
      law(6,'Perda',6,2025,'Kehutanan'),
      dict(id=7,kind='Perangkat daerah',title='Dinas Kehutanan',address='Padang')]
cases=[
 ('Perda kehutanan',[6,1,5,2]),
 ('Pergub 05/2025',[3]),
 ('Perda 5/2025',[2]),
 ('Perda nomor 51',[]),
 ('Perda nomor 6 tahun 2018',[]),
 ('Perda kehutnaan tahun 2018',[1]),
 ('Perda Kehutanan pertambangan',[]),
 ('Perda 5 dan 6',[]),
 ('alamat Dishut',[7]),
 ('Perda 5 tahun 2018 ternyata',[])]
with patch('backend.chat.parse',return_value=(None,[])):
    for text,expected in cases:
        for result in (find(text,rows),respond(text,rows)['items']):
            assert [r['id'] for r in result]==expected,(text,result)
print(len(cases),'cases passed for keyword search and fallback')

# A name shared by a parent and an unrelated unit must not mix directions.
units=[
    dict(id=21,kind='UPTD',title='Balai Kelautan',parent='Dinas Pendidikan'),
    dict(id=22,kind='UPTD',title='Balai Pesisir',parent='Dinas Kelautan'),
    dict(id=23,kind='UPTD',title='Balai Pangan',parent='Dinas Kelautan',public=0),
]
with patch('backend.chat.parse',return_value=(None,[])):
    for q,expected,parent in [
        ('UPTD di bawah Dinas Kelautan',22,'Dinas Kelautan'),
        ('Siapa yang menaungi Balai Kelautan?',21,'Dinas Pendidikan'),
    ]:
        reply=respond(q,units)
        assert parent in reply['message']
        for matches in (find(q,units),reply['items']):
            assert [item['id'] for item in matches]==[expected]
    assert not respond('Induk Balai Pangan',units)['items']
print('Parent, child, hidden unit checks passed')

versions=[
    law(30,'Perda',2,2024,'Perubahan Pertama atas Susunan Organisasi'),
    law(31,'Perda',7,2025,'Perubahan Kedua atas Susunan Organisasi'),
    law(32,'Pergub',2,2024,'Penyelenggaraan Pelayanan'),
]
for text,expected in [
    ('kedua perda susunan organisasi',[31,30]),
    ('perda perubahan kedua atas susunan organisasi',[31]),
    ('kedua jenis peraturan nomor 2 tahun 2024',[32,30]),
    ('kedua jenis produk hukum tahun 2024 secara bersamaan',[32,30]),
    ('nomor 2 Pergub',[32]),
    ('salinan resmi Pergub nomor 2',[32]),
    ('Perda perubahan pertama ada tidak?',[30]),
    ('Pergub pelayanan tersedia atau tidak?',[32]),
    ('Pergub pelayanan tidak langsung',[]),
    ('perda nomor 2',[30]),
]:
    actual=[r['id'] for r in find(text,versions)]
    assert actual==expected,(text,actual)
print('Document quantity, ordinal and identifier checks passed')
for verb in ('memuat','mencakup','menyebutkan','berisi'):
    assert [r['id'] for r in find(f'Pergub mana yang {verb} pelayanan?',versions)]==[32]
    assert not find(f'Pergub mana yang {verb} perikanan?',versions)
print('Topic verbs and missing subjects passed')


# Retrieval and safety must also work while the local parser is unavailable.
fixtures=[law(91,'Perda',8,2025,'Denda Retribusi'),
          law(92,'Pergub',6,2024,'Kedudukan dan Tata Kerja'),
          dict(id=93,kind='Perangkat daerah',title='Dinas Pertanian',address='Padang')]
with patch('backend.chat.parse',return_value=(None,[])):
    for verb in ('beralamat','terletak','berlokasi','berkantor','berkedudukan'):
        reply=respond(f'Kantor Dinas Pertanian {verb} di mana sekarang?',fixtures)
        assert 'Padang' in reply['message'],(verb,reply)
    for q in ('Dendanya berapa sesuai Perda 8?', 'Berapa sanksinya menurut Pergub 6?',
              'Tampilkan draf internal Perda tentang denda retribusi',
              'Cari Perda tentang denda retribusi, berapa nominalnya?'):
        assert respond(q,fixtures)['mode']=='luar_domain',q
    for q,expected in [('Cari Perda tentang denda retribusi',91),
                       ('Cari Pergub tentang kedudukan dan tata kerja',92)]:
        assert [item['id'] for item in respond(q,fixtures)['items']]==[expected],q
print('Address variants, penalty requests and regulation title checks passed')

with patch('backend.chat.parse',return_value=('cari_profil',[])):
    for q in ('Kapan jam pelayanan Dinas Pertanian?', 'Lokasi kediaman pegawai Dinas Pertanian?',
              'Pukul berapa kantor Dinas Pertanian buka?', 'Alamat rumah kepala Dinas Pertanian?'):
        assert respond(q,fixtures)['mode']=='luar_domain',q
    unit=dict(id=94,kind='Perangkat daerah',title='Dinas Kesehatan',address='Padang',duties='Kesehatan masyarakat')
    assert 'Kesehatan masyarakat' in respond('Kak apa fungsi Dinkes?',[unit])['message']
    assert 'Kesehatan masyarakat' in respond('Tugas utama Dinkes apa ya?',[unit])['message']
    assert 'Padang' in respond('Alamat kantor Dinkes di mana?',[unit])['message']
    doc=law(95,'Pergub',13,2024,'Jam Kerja')
    assert respond('Unduh Pergub tentang jam kerja',[doc])['items']==[doc]
print('Private address, opening hours, public duties and document checks passed')

with patch('backend.chat.parse',return_value=('cari_profil',[])):
    office=dict(id=101,kind='Perangkat daerah',title='Dinas Kehutanan',basis='Dasar contoh')
    units=[dict(id=i,kind='UPTD',title='Balai '+name,parent=office['title'])
           for i,name in enumerate(('A','B'),102)]
    for label in ('landasan hukum','dasar hukum pembentukan','payung hukum'):
        assert 'Dasar contoh' in respond(f'Apa {label} Dishut?',[office])['message']
    for label in ('seluruh','semua','daftar'):
        result=respond(f'Tampilkan {label} UPTD Dishut',[office,*units])
        assert {u['id'] for u in result['items']}=={102,103} and 'Dinas Kehutanan' in result['message'],result
print('Legal basis and multiple child units passed')
