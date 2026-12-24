"""Uji lokal terhadap worker aktif, tanpa menulis ke database."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.chat import parse,respond

rows=[
    dict(id=1,kind='Pergub',number='37',year=2025,title='Organisasi',pdf=101),
    dict(id=2,kind='Perda',number='37',year=2025,title='Organisasi',pdf=102),
    dict(id=3,kind='Perangkat daerah',title='Dinas Kehutanan',address='Padang'),
    dict(id=4,kind='UPTD',title='Balai Hutan',parent='Dinas Kehutanan'),
]
cases=[
    ('Tolong cari Pergub 37 tahun 2025','cari_pergub',{'jenis','nomor','tahun'},[1]),
    ('Peraturan daerah nomor 37 tahun 2025','cari_perda',{'jenis','nomor','tahun'},[2]),
    ('Di mana alamat Dinas Kehutanan?','cari_profil',{'instansi'},[3]),
    ('Siapa induk UPTD Balai Hutan?','cari_profil',{'instansi'},[4]),
    ('Tampilkan UPTD Dinas Kehutanan','cari_profil',{'instansi'},[4]),
    ('Cari Pergub nomor 99 tahun 2025','cari_pergub',{'jenis','nomor','tahun'},[]),
    ('Halo, selamat pagi','sapaan',set(),[]),
    ('Saya mau menggugat keputusan','luar_domain',set(),[]),
]
failed=0
for q,expected,keys,ids in cases:
    name,entities=parse(q)
    answer=respond(q,rows)
    actual=[r['id'] for r in answer['items']]
    fields={e['entity'] for e in entities}
    ok=name==expected and keys<=fields and actual==ids and answer['engine']=='Rasa NLU'
    if q.startswith('Siapa'): ok=ok and 'Dinas Kehutanan' in answer['message']
    if q.startswith('Di mana'): ok=ok and 'Padang' in answer['message']
    print('OK' if ok else 'CEK',q,name,sorted(fields),actual)
    failed+=int(not ok)
sys.exit(int(failed>0))
