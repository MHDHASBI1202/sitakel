from pathlib import Path
import os,sys,socket,time,subprocess
root=Path(__file__).resolve().parent
with socket.socket() as s:
    s.bind(('127.0.0.1',0))
    os.environ['SITAKEL_TEST_PORT']=str(s.getsockname()[1])
worker=subprocess.Popen([root/'.venv/Scripts/python.exe','worker.py'],cwd=root,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
try:
    for i in range(150):
        if worker.poll()!=None: raise RuntimeError('Rasa berhenti')
        with socket.socket() as probe:
            probe.settimeout(.2)
            if probe.connect_ex(('127.0.0.1',int(os.environ['SITAKEL_TEST_PORT'])))==0:break
        time.sleep(1)
    else: raise RuntimeError('Timeout')
    for script in ('check.py','regression.py'):
        subprocess.run([sys.executable,'-X','utf8',root/script],check=True)
    import csv
    sys.path.insert(0,str(root.parent))
    from regression import rows
    from backend import chat
    with (root/'evaluation/audit18/final-baru.csv').open(encoding='utf-8-sig') as f:
        cases=list(csv.DictReader(f,delimiter=';'))
    for t in cases:
        z=chat.respond(t['pertanyaan'],rows)
        assert z['engine']=='Rasa NLU'
        got=','.join(map(str,sorted(i['id'] for i in z['items']))) or z['mode']
        assert got==t['hasil'] and z['message']==t['jawaban'],t['pertanyaan']
    print('Live HTTP responses match',len(cases))
finally:
    worker.terminate()
    worker.wait()
