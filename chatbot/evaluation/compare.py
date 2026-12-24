"""Compare an active local Rasa model and its matching retrieval code on fixed synthetic data."""
import sys, csv, re, collections, hashlib
from unittest.mock import patch
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]))
from backend import chat
tag=sys.argv[1]
suites=[
    ('baru-v3.txt',80,('v2','v3','regresi')),
    ('akhir.txt',48,('akhir','ulang48')),
    ('validasi.txt',36,('validasi','ulang36')),
    ('relasi.txt',50,('relasi','ulang50')),
    ('cek_baru.txt',32,('cek_baru','ulang32')),
    ('konteks.txt',48,('konteks','regresi_konteks')),
    ('bahasa.txt',36,('bahasa','ulang_bahasa')),
    ('maksud.txt',60,('maksud_lama','maksud_baru','ulang_maksud')),
    ('validasi_nlu.txt',36,('validasi_nlu','ulang_validasi_nlu','regresi_v5')),
    ('cakupan.txt',72,('cakupan_v4','cakupan_v5','ulang_cakupan')),
    ('uji_akhir.txt',40,('uji_akhir','ulang_uji_akhir','regresi_v6')),
    ('maksud_v6.txt',60,('pasangan_v5','pasangan_v6','ulang_pasangan_v6')),
    ('konfirmasi_v6.txt',36,('konfirmasi_v6','regresi_v7')),
    ('generalisasi.txt',72,('general_v6','general_v7','ulang_general_v7','regresi_general_v8','regresi_general_v9','regresi_general_v10','regresi_general_v11','regresi_general_v12','regresi_general_v13','regresi_general_v14','regresi_general_v15')),
    ('kontras_v8.txt',70,('kontras_v7','kontras_v8','kontras_v9','kontras_v10','kontras_v11','kontras_v12','kontras_v13','kontras_v14','kontras_v15')),
    ('final_v9.txt',40,('final_v8','final_v9','ulang_final_v10','ulang_final_v11','ulang_final_v12','ulang_final_v13','ulang_final_v14','ulang_final_v15')),
    ('uji_v10.txt',30,('uji_v10','ulang_uji_v11','ulang_uji_v12','ulang_uji_v13','ulang_uji_v14','ulang_uji_v15')),
    ('lokasi_v11.txt',40,('lokasi_v10','lokasi_v11','lokasi_v12','lokasi_v13','lokasi_v14','lokasi_v15')),
    ('layanan_v12.txt',48,('layanan_v11','layanan_v12','layanan_v13','layanan_v14','layanan_v15')),
    ('cek_v13.txt',30,('cek_v13','cek_v14','cek_v15')),
    ('batas_v14.txt',60,('batas_v13','batas_v14','batas_v15')),
]
if tag=='v2':
    sys.path.insert(0,str(here.parent/'models'))
    import chat_v2 as chat

def law(i,k,n,y,t):
    return dict(id=i,kind=k,number=str(n),year=y,title=t,pdf=100+i)
rows=[
 law(1,'Perda',27,2022,'Pembentukan Perangkat Daerah'),
 law(2,'Perda',27,2024,'Perubahan Pembentukan Perangkat Daerah'),
 law(3,'Perda',3,2023,'Pengelolaan Perikanan'),
 law(4,'Perda',9,2025,'Pelayanan Publik'),
 law(5,'Pergub',27,2022,'Susunan Organisasi Dinas Kehutanan'),
 law(6,'Pergub',27,2024,'Susunan Organisasi Dinas Kesehatan'),
 law(7,'Pergub',3,2023,'UPTD Balai Pengujian'),
 law(8,'Pergub',9,2025,'Evaluasi Kelembagaan'),
 dict(id=9,kind='Perangkat daerah',title='Dinas Kehutanan',address='Padang',duties='Pelestarian hutan',basis='Dasar A'),
 dict(id=10,kind='Perangkat daerah',title='Dinas Kesehatan',address='Pariaman',duties='Kesehatan masyarakat'),
 dict(id=11,kind='UPTD',title='Balai Pengujian',parent='Dinas Kesehatan'),
 dict(id=12,kind='Perangkat daerah',title='Biro Hukum',address='Solok')]
def norm(s):
    return ' '.join(re.findall(r'\w+',s.casefold()))
train=[]
for f in (here.parent/'data').glob('*.yml'):
    for line in f.read_text(encoding='utf8').splitlines():
        if line.startswith('    - ') and '\\b' not in line:
            train.append(norm(re.sub(r'\[([^]]+)\]\(\w+\)',r'\1',line[6:])))
old={norm(l.split('|')[1]) for f in ('holdout.txt','challenge.txt') for l in (here/f).read_text(encoding='utf8').splitlines() if '|' in l}
seen=set()
results=[]
for filename,size,tags in suites:
    source=here/filename
    if tag in tags:
        break
    old.update(norm(l.split('|')[1]) for l in source.read_text(encoding='utf8').splitlines() if '|' in l)
else:
    raise SystemExit('Paket tidak dikenal')
if filename not in ('baru-v3.txt','akhir.txt','validasi.txt'):
    rows.extend([
        dict(id=13,kind='UPTD',title='Balai Konservasi',parent='Dinas Kehutanan'),
        dict(id=14,kind='UPTD',title='Balai Laboratorium',parent='Dinas Kesehatan'),
        dict(id=15,kind='UPTD',title='Pusat Pelatihan',parent='Dinas Kehutanan'),
    ])
if filename not in ('baru-v3.txt','akhir.txt','validasi.txt','relasi.txt','cek_baru.txt'):
    rows.extend([
        law(16,'Perda',2,2020,'Perubahan Pertama atas Tata Kerja'),
        law(17,'Perda',11,2021,'Perubahan Kedua atas Tata Kerja'),
        law(18,'Pergub',2,2020,'Tata Kerja'),
        dict(id=19,kind='UPTD',title='Balai Organisasi',parent='Biro Hukum'),
    ])
if filename=='generalisasi.txt':
    unseen={'pesisir','metrologi','kearsipan','perpustakaan','energi','geologi','irigasi','sanitasi','veteriner'}
    assert unseen.isdisjoint(set(' '.join(train).split()))
    rows.extend([
        law(20,'Perda',41,2022,'Pengelolaan Pesisir'),
        law(21,'Pergub',41,2022,'Tata Kerja Balai Metrologi'),
        law(22,'Perda',8,2026,'Kearsipan'),
        law(23,'Pergub',8,2026,'Pengelolaan Perpustakaan'),
        law(24,'Pergub',63,2019,'Susunan Organisasi Dinas Energi'),
        law(25,'Perda',39,2018,'Irigasi dan Sanitasi'),
        dict(id=26,kind='Perangkat daerah',title='Dinas Energi',address='Sijunjung'),
        dict(id=27,kind='UPTD',title='Balai Geologi',parent='Dinas Energi',address='Sawahlunto'),
        dict(id=28,kind='UPTD',title='Balai Veteriner',parent='Dinas Peternakan',address='Agam'),
        dict(id=29,kind='Perangkat daerah',title='Dinas Peternakan',address='Payakumbuh')])
if filename in ('kontras_v8.txt','final_v9.txt','uji_v10.txt','lokasi_v11.txt','layanan_v12.txt','cek_v13.txt','batas_v14.txt'):
    unseen={'tekstil','keramik','perumahan','konstruksi','permukiman','limbah'}
    assert unseen.isdisjoint(set(' '.join(train).split()))
    rows.extend([
        law(30,'Perda',58,2021,'Pengelolaan Limbah'),
        law(31,'Pergub',58,2021,'Tata Kerja Balai Tekstil'),
        law(32,'Perda',32,2026,'Perumahan dan Permukiman'),
        law(33,'Pergub',32,2026,'Tunjangan Pegawai'),
        law(34,'Pergub',45,2020,'Tata Naskah Dinas'),
        law(35,'Perda',38,2019,'Bantuan Konstruksi'),
        dict(id=36,kind='Perangkat daerah',title='Dinas Perumahan',address='Solok'),
        dict(id=37,kind='UPTD',title='Balai Tekstil',parent='Dinas Perindustrian',address='Agam'),
        dict(id=38,kind='UPTD',title='Balai Keramik',parent='Dinas Perindustrian',address='Padang'),
        dict(id=39,kind='Perangkat daerah',title='Dinas Perindustrian',address='Pariaman')])
if filename in ('lokasi_v11.txt','layanan_v12.txt','cek_v13.txt','batas_v14.txt'):
    rows.extend([
        law(40,'Perda',76,2022,'Denda Parkir'),
        law(41,'Pergub',79,2020,'Sanksi Administratif'),
        dict(id=42,kind='Perangkat daerah',title='Dinas Pariwisata',address='Bukittinggi'),
        dict(id=43,kind='UPTD',title='Balai Hortikultura',parent='Dinas Pertanian',address='Solok')])
if filename in ('layanan_v12.txt','cek_v13.txt','batas_v14.txt'):
    rows.extend([
        law(44,'Pergub',61,2024,'Jam Kerja'),
        law(45,'Perda',62,2025,'Jam Operasional'),
        law(46,'Pergub',65,2023,'Tugas dan Fungsi Dinas Kesehatan'),
        dict(id=47,kind='Perangkat daerah',title='Dinas Pendidikan',address='Padang',duties='Pendidikan menengah'),
        dict(id=48,kind='Perangkat daerah',title='Dinas Perhubungan',address='Solok',duties='Transportasi')])
if filename=='batas_v14.txt':
    for row in rows:
        if row['id'] in (10,12,47,48):
            row['basis']='Dasar '+str(row['id'])
    rows.extend([law(49,'Pergub',73,2023,'Harga Pangan'),
                 law(50,'Perda',88,2020,'Transportasi Laut')])
print('training, unique, previous, fresh SHA256',len(train),len(set(train)),len(old),hashlib.sha256(source.read_bytes()).hexdigest())
for line in source.read_text(encoding='utf8').splitlines():
    if not line:continue
    if '|' not in line:
        target=line
        continue
    expected,q,detail=(line.split('|')+[''])[:3]
    assert norm(q) not in seen|old|set(train),q
    seen.add(norm(q))
    name,entities=chat.parse(q)
    if not name:raise SystemExit('Rasa belum siap')
    with patch.object(chat,'parse',return_value=(name,entities)):
        r=chat.respond(q,rows)
    ids=[x['id'] for x in r['items']]
    if ids: got=','.join(map(str,sorted(ids)))
    elif r['message'].startswith('Tidak ditemukan'):got='-'
    elif 'mode' in r:got=r['mode']
    elif r['message']==chat.HELP:got='sapaan'
    elif r['message'].startswith('Saya hanya'):got='luar_domain'
    else:got='klarifikasi'
    results.append(dict(pertanyaan=q,target=target,prediksi=name,intent=int(name==target),harapan=expected,
        hasil=got,urutan=' '.join(map(str,ids)),detail=detail,jawaban=r['message'],
        tepat=int(expected==got and detail in r['message'])))
assert len(results)==size
with (here/('baru-'+tag+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=results[0],delimiter=';')
    w.writeheader()
    w.writerows(results)
for lab in list(dict.fromkeys(r['target'] for r in results))+['total']:
    data=[r for r in results if lab in ('total',r['target'])]
    print(lab,len(data),*(sum(r[k] for r in data) for k in ('intent','tepat')))








