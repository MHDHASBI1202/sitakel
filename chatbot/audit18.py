"""Reproducible offline comparison: no database or running worker needed."""
import sys,re,csv,json,hashlib
from pathlib import Path
from unittest.mock import patch
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
if '--baseline' in sys.argv:
    import backend
    backend.__path__=[str(root/'evaluation/audit18/baseline'),*backend.__path__]
from backend import chat
from regression import rows
out=root/'evaluation/audit18'
norm=lambda s:' '.join(re.findall(r'\w+',s.casefold()))
train=set()
for f in (root/'data').glob('*.yml'):
    active=False
    for l in f.read_text('utf-8-sig').splitlines():
        if l.startswith('- '): active=l.startswith('- intent:')
        if active and l.startswith(' ') and l.strip().startswith('- '):
            train.add(norm(re.sub(r'\[([^]]+)\]\([^)]*\)',r'\1',l.strip()[2:])))
hist=set()
for f in (root/'evaluation').rglob('*.txt'):
    if out in f.parents:continue
    for l in f.read_text('utf-8-sig',errors='replace').splitlines():
        hist.update(norm(x) for x in l.split('|'))
for f in (root/'evaluation').rglob('*.csv'):
    if out in f.parents:continue
    with f.open(encoding='utf-8-sig',errors='replace') as stream:
        sep=';' if ';' in stream.readline() else ','
        stream.seek(0)
        for row in csv.reader(stream,delimiter=sep):
            hist.update(norm(x) for x in row)
labels=dict(D='cari_perda',G='cari_pergub',R='cari_regulasi',P='cari_profil',S='sapaan',O='luar_domain',A='tanpa_target_tunggal')
tests=[]
with (out/'awal.csv').open(encoding='utf-8-sig') as f:
    tests=list(csv.DictReader(f,delimiter=';'))
old=len(tests)
for line in (out/'baru.txt').read_text('utf8').splitlines():
    key,q=line.split('|')
    t,goal=key.split(' ',1)
    exp,_,detail=goal.partition('/')
    assert norm(q) not in hist|train,q
    hist.add(norm(q))
    tests.append(dict(pertanyaan=q,target=labels[t],harapan={'?':'klarifikasi','x':'luar_domain','s':'sapaan','-':'kosong'}.get(exp,exp),detail=detail))
assert len(tests)==old+200
print('Unique test questions',len(tests)-old,'training',len(train),flush=True)
if '--check' in sys.argv:quit()
path=root/'models'/sys.argv[1]
digest=hashlib.sha256(path.read_bytes()).hexdigest()
cache=out/(digest+'.json')
qs=[t['pertanyaan'] for t in tests]
if cache.exists():
    intents=json.loads(cache.read_text('utf8'))
    assert set(intents)==set(qs), 'Question set changed, regenerate the prediction cache'
else:
    import worker
    agent=worker.agent if path.name=='sitakel.tar.gz' else worker.Agent.load(str(path))
    intents={q:worker.loop.run_until_complete(agent.parse_message(q))['intent']['name'] for q in qs}
    cache.write_text(json.dumps(intents),'utf8')
for name,group in [('lama',tests[:old]),('baru',tests[old:])]:
    if name=='baru' and '--dev' in sys.argv:break
    result=[]
    for t in group:
        q=t['pertanyaan']
        with patch.object(chat,'parse',return_value=(intents[q],[])):
            z=chat.respond(q,rows)
        got=','.join(map(str,sorted(i['id'] for i in z['items']))) or z['mode']
        ok=got in t['harapan'].split(';') and t['detail'] in z['message']
        result.append(dict(pertanyaan=q,target=t['target'],prediksi=intents[q],nlu=int(t['target']==intents[q]) if t['target']!='tanpa_target_tunggal' else '',harapan=t['harapan'],detail=t['detail'],hasil=got,benar=int(ok),mundur=int(t.get('benar')=='1' and not ok),jawaban=z['message']))
    print(name,len(group),'NLU',sum(t['nlu'] or 0 for t in result),sum(t['nlu']!='' for t in result),'response',sum(t['benar'] for t in result),'drop',sum(t['mundur'] for t in result))
    if '--verify' in sys.argv:
        with (out/(sys.argv[2]+'-'+name+'.csv')).open(encoding='utf-8-sig') as f:
            assert list(csv.DictReader(f,delimiter=';'))==[{k:str(v) for k,v in row.items()} for row in result]
        continue
    with (out/(sys.argv[2]+'-'+name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=result[0],delimiter=';')
        w.writeheader();w.writerows(result)
