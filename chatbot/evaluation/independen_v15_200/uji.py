from pathlib import Path
import sys, re, hashlib, csv, collections, json
from unittest.mock import patch
p=Path(__file__).resolve().parent
bot=p.parents[1]
sys.path.insert(0,str(bot.parent))
from backend import chat
norm=lambda s:' '.join(re.findall(r'\w+',s.casefold()))
train=[]
for f in (bot/'data').glob('*.yml'):
    active=False
    for s in f.read_text(encoding='utf-8-sig').splitlines():
        if s.startswith('- '):active=s.startswith('- intent:')
        if active and s.startswith('    - '): train.append(norm(re.sub(r'\[([^]]+)\]\(\w+\)',r'\1',s[6:])))
old={norm(l.split('|')[1]) for f in p.parent.glob('*.txt') for l in f.read_text(encoding='utf-8-sig').splitlines() if '|' in l}
labels=dict(D='cari_perda',G='cari_pergub',R='cari_regulasi',P='cari_profil',S='sapaan',O='luar_domain',A='tanpa_target_tunggal')
cases=[]
for l in (p/'soal.txt').read_text(encoding='utf-8-sig').splitlines():
    if l.startswith('#'): cat=l[1:];continue
    k,q=l.split('|')
    t,goal=k.split(' ',1)
    exp,_,detail=goal.partition('/')
    exp={'x':'luar_domain','s':'sapaan','?':'klarifikasi','-':'kosong'}.get(exp,exp.replace('?','klarifikasi'))
    cases.append(dict(id=len(cases)+1,kelompok=cat,pertanyaan=q,target=labels[t],harapan=exp,detail=detail))
keys=[norm(r['pertanyaan']) for r in cases]
print(len(train),len(set(train)),len(old),len(keys),len(set(keys)),collections.Counter(r['kelompok'] for r in cases))
print('Duplikat',set(keys)&(old|set(train)))
assert len(set(train))==849 and len(old)==1114 and len(keys)==len(set(keys))==200 and not set(keys)&(old|set(train))
assert all(n==40 for n in collections.Counter(r['kelompok'] for r in cases).values())
rows=[]
for i,(n,y,title) in enumerate([(14,2021,'Perlindungan Konsumen'),(56,2022,'Pasar Rakyat'),(36,2024,'Pengelolaan Sampah'),(75,2023,'Penyelenggaraan Perpustakaan Daerah'),(14,2021,'Organisasi Dinas Perdagangan'),(56,2022,'Perjalanan Dinas'),(38,2025,'Susunan Organisasi dan Tata Kerja Balai Kalibrasi'),(69,2024,'Pelayanan Informasi Publik')],1):
    rows.append(dict(id=i,kind='Perda' if i<5 else 'Pergub',number=str(n),year=y,title=title,pdf=100+i))
for i,(name,address,duty) in enumerate([('Perdagangan','Padang','Pembinaan perdagangan'),('Pendidikan','Padang','Pendidikan menengah'),('Kesehatan','Pariaman','Kesehatan masyarakat'),('Perhubungan','Solok','Transportasi')],11):
    rows.append(dict(id=i,title='Dinas '+name,address=address,duties=duty,basis='Dasar '+chr(i+54),kind='Perangkat daerah'))
for i,(name,address,parent) in enumerate([('Kalibrasi','Agam','Perdagangan'),('Pengawasan Mutu','Solok','Perdagangan'),('Bahasa','Padang','Pendidikan'),('Gizi','Padang','Kesehatan')],15):
    rows.append(dict(id=i,title='Balai '+name,address=address,parent='Dinas '+parent,kind='UPTD'))
files=[p/'soal.txt',p/'uji.py',bot/'models/sitakel.tar.gz',bot/'config.yml',*(bot/'data').glob('*.yml'),*(bot.parent/'backend'/s for s in ('chat.py','relevance.py','search.py'))]
hashes={f.relative_to(bot.parent).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
assert hashes['chatbot/models/sitakel.tar.gz']=='88f3a31933d5f9e85ddD08a985405af744cac631d0bceBce71d514fa28b537c7'.lower()
lock=p/'kunci.json'
if '--kunci' in sys.argv:
    with lock.open('x',encoding='utf8') as f:json.dump(dict(sha256=hashes,katalog=rows,soal=cases),f,ensure_ascii=False,indent=2)
    sys.exit()
assert json.loads(lock.read_text(encoding='utf8'))==dict(sha256=hashes,katalog=rows,soal=cases)
for r in cases:
    q=r['pertanyaan']
    intent,entities=chat.parse(q)
    if not intent:raise RuntimeError('Rasa tidak terhubung')
    with patch.object(chat,'parse',return_value=(intent,entities)):
        z=chat.respond(q,rows)
    got=','.join(map(str,sorted(i['id'] for i in z['items']))) or z['mode']
    ok=got in r['harapan'].split(';') and r['detail'] in z['message']
    r.update(prediksi=intent,benar_nlu=int(intent==r['target']) if r['target']!='tanpa_target_tunggal' else '',hasil=got,benar_respons=int(ok),jawaban=z['message'])
with (p/'hasil.csv').open('x',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=cases[0],delimiter=';')
    w.writeheader()
    w.writerows(cases)
print('selesai',len(cases))


