"""Live Rasa worker, isolated test port and public synthetic corpus."""
import csv,hashlib,json,os,re,socket,subprocess,sys,time
from pathlib import Path
from regression import chat,rows
root=Path(__file__).resolve().parent
out=root/'evaluation/audit19'
out.mkdir(exist_ok=True)
def read(f):
    with f.open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream,delimiter=';'))
def norm(s):
    return ' '.join(re.findall(r'\w+',s.casefold()))
def validate():
    train=set()
    for f in (root/'data').glob('*.yml'):
        on=False
        for line in f.read_text('utf-8-sig').splitlines():
            if line.startswith('- '):on=line.startswith('- intent:')
            if on and line.startswith(' ') and line.strip().startswith('- '):
                train.add(norm(re.sub(r'\[([^]]+)\]\([^)]+\)',r'\1',line.strip()[2:])))
    prev=set()
    for f in out.parent.rglob('*'):
        if out in f.parents or f.suffix not in ('.csv','.txt'):continue
        with f.open(encoding='utf-8-sig',errors='replace') as stream:
            first=stream.readline()
            stream.seek(0)
            sep=';' if ';' in first else ','
            for line in csv.reader(stream,delimiter=sep):
                for v in line:prev.update(norm(x) for x in v.split('|'))
    cases=read(out/'soal.csv')
    seen=set()
    for t in cases:
        q=norm(t['pertanyaan'])
        if q in train|prev|seen:print('Overlap',t)
        seen.add(q)
    print('training unique',len(train),'questions',len(cases),'unique',len(seen),'train overlaps',len(train&seen),'prior overlaps',len(prev&seen),flush=True)
    assert len(seen)==len(cases)==200 and not seen & (train|prev)
    return cases
def run(cases,name):
    results=[]
    original=chat.parse
    def observed(text):
        nonlocal prediction
        prediction,entities=original(text)
        return prediction,entities
    chat.parse=observed
    try:
        for t in cases:
            prediction=None
            z=chat.respond(t['pertanyaan'],rows)
            if not prediction or z['engine']!='Rasa NLU':raise RuntimeError('Rasa unavailable')
            got=','.join(map(str,sorted(i['id'] for i in z['items']))) or z['mode']
            ok=got in t['harapan'].split(';') and t['detail'] in z['message']
            nlu=int(prediction==t['target']) if t['target']!='tanpa_target_tunggal' else ''
            results.append({**{k:t[k] for k in ('pertanyaan','target','harapan','detail')},'prediksi':prediction,'nlu':nlu,'hasil':got,'benar':int(ok),'jawaban':z['message'],'engine':z['engine']})
    finally:chat.parse=original
    with (out/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=results[0].keys(),delimiter=';')
        w.writeheader()
        w.writerows(results)
    print(name,'NLU',sum(t['nlu'] or 0 for t in results),'/',sum(t['nlu']!='' for t in results),'response',sum(t['benar'] for t in results),'/',len(results),flush=True)
if __name__=='__main__':
    dev='--dev' in sys.argv
    if not dev:
        rows=json.loads((out/'katalog.json').read_text('utf8'))
    cases=read(out.parent/'audit18/final-baru.csv') if dev else validate()
    if '--validate' in sys.argv:sys.exit()
    if not dev and (out/'hasil.csv').exists() and '--replay' not in sys.argv:
        raise SystemExit('Original scores preserved. Use --replay for regression.')
    candidate='--candidate' in sys.argv
    model=root/'models'/('kandidat-v19.tar.gz' if candidate else 'sitakel.tar.gz')
    print(model.name,hashlib.sha256(model.read_bytes()).hexdigest(),flush=True)
    with socket.socket() as s:
        s.bind(('127.0.0.1',0))
        os.environ['SITAKEL_TEST_PORT']=str(s.getsockname()[1])
    os.environ['SITAKEL_CANDIDATE']='v19' if candidate else ''
    with (root/'worker-test19.log').open('w') as log:
        worker=subprocess.Popen([root/'.venv/Scripts/python.exe','worker.py'],cwd=root,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),stdout=log,stderr=subprocess.STDOUT)
        try:
            for _ in range(180):
                if worker.poll()!=None:raise RuntimeError('See worker-test19.log')
                with socket.socket() as probe:
                    probe.settimeout(.2)
                    if probe.connect_ex(('127.0.0.1',int(os.environ['SITAKEL_TEST_PORT'])))==0:break
                time.sleep(1)
            else:raise RuntimeError('Timeout')
            subprocess.run([sys.executable,'-X','utf8',root/'check.py'],check=True)
            run(cases,'dev19' if dev else 'replay' if '--replay' in sys.argv else 'hasil')
            if '--replay' in sys.argv:
                run(read(out.parent/'audit18/final-baru.csv'),'dev19')
                run(read(out.parent/'audit18/final-lama.csv'),'regression19')
            elif dev:run(read(out.parent/'audit18/final-lama.csv'),'regression19')
        finally:
            worker.terminate()
            worker.wait()
