"""Run against the active local SITAKEL parser. No database access."""
from pathlib import Path
import re,sys,hashlib,csv,collections,json
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]))
from backend.chat import parse,respond
from unittest.mock import patch
def norm(s):return ' '.join(re.findall(r'\w+',s.casefold()))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def law(i,k,n,y,t):return dict(id=i,kind=k,number=n,year=y,title=t,pdf=100+i)
rows=[law(1,'Perda',18,2021,'Pembentukan Perangkat Daerah'),law(2,'Perda',42,2023,'Kehutanan'),
 law(3,'Pergub',18,2021,'Susunan Organisasi Dinas Kehutanan'),law(4,'Pergub',42,2023,'UPTD Balai Pelatihan'),
 dict(id=5,kind='Perangkat daerah',title='Dinas Kehutanan',address='Padang',duties='Pengelolaan hutan',basis='Contoh dasar'),
 dict(id=6,kind='Perangkat daerah',title='Badan Kesatuan Bangsa dan Politik',address='Pariaman'),
 dict(id=7,kind='UPTD',title='Balai Pelatihan',parent='Dinas Kehutanan')]
source=here/'holdout.txt'
assert digest(source)=='387787f4b9bce3439dbd7a93f3dea16ff0dc163a25c0a48e8a734c2dfa734361'
training=[]
for file in (here.parent/'data').glob('*.yml'):
    for l in file.read_text(encoding='utf8').splitlines():
        if l.startswith('    - ') and '\\b' not in l:
            training.append(norm(re.sub(r'\[([^]]+)\]\(\w+\)',r'\1',l[6:])))
seen=set()
out=[]
if sys.argv[1]=='challenge':
    source=here/'challenge.txt'
for l in source.read_text(encoding='utf8').splitlines():
    if not l:continue
    if '|' not in l:
        label=l
        continue
    ids,q,slots,extra=(l.split('|')+['',''])[:4]
    assert norm(q) not in training and norm(q) not in seen,q
    seen.add(norm(q))
    name,entities=parse(q)
    if not name:raise SystemExit('Worker belum siap. Uji dibatalkan.')
    with patch('backend.chat.parse',return_value=(name,entities)):
        answer=respond(q,rows)
    got=','.join(str(x) for x in sorted(r['id'] for r in answer['items']))
    if not got:got='-' if answer['message'].startswith('Tidak ditemukan') else 'help'
    values=sorted(e['entity']+'='+e['value'].lower() for e in entities)
    out.append(dict(pertanyaan=q,target=label,prediksi=name,intent=int(name==label),entitas_target=slots,entitas_model=','.join(values),
        entitas=int(values==sorted(filter(None,slots.split(',')))) if label.startswith('cari_') else '',
        sumber_target=ids,sumber_model=got,detail_target=extra,jawaban=answer['message'],
        hasil=int(got==ids and extra in answer['message'])))
assert len(seen)==(30 if source.stem=='challenge' else 60)
tag=sys.argv[1]
with (here/(tag+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=out[0],delimiter=';')
    w.writeheader()
    w.writerows(out)
print(len(training),len(set(training)),len(seen))
for lab in list(dict.fromkeys(r['target'] for r in out))+['total']:
    data=[r for r in out if lab in ('total',r['target'])]
    print(lab,*(sum(r[k] or 0 for r in data) for k in ('intent','entitas','hasil')))

