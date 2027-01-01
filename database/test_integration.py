"""Run as python -m database.test_integration in a separate process."""
import os
import secrets
import sys
from pathlib import Path
from urllib.parse import urlencode
from io import BytesIO

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'.packages'))
import psycopg
from werkzeug.security import generate_password_hash
from database.local import local_url


def run_api_checks(c):
    from backend.api import app, engine, instrument, instrument_id, register
    app.testing=True
    with engine.begin() as db:
        assert db.exec_driver_sql('select current_schema()').scalar()==c.execute('select current_schema()').fetchone()[0]
        assert register(db,instrument)==instrument_id
    assert c.execute('select count(*) from indicators').fetchone()==(55,)
    assert c.execute("select count(*) from pg_tables where schemaname=current_schema()").fetchone()==(22,)
    assert c.execute("select count(*) from pg_constraint where connamespace=current_schema()::regnamespace and contype='f'").fetchone()==(31,)
    print('OK R03 tables and foreign keys')
    password=secrets.token_urlsafe()
    for username in ['opd','other','biro']:
        pid=None if username=='biro' else c.execute("insert into profiles(title,kind,public) values(%s,'Perangkat daerah',0) returning id",(username,)).fetchone()[0]
        c.execute('insert into users(login,password,org,role,profile_id,manage_accounts) values(%s,%s,%s,%s,%s,%s)',
            (username,generate_password_hash(password),username,'biro' if username=='biro' else 'opd',pid,username=='biro'))
    def post(client, path, status=200, **data):
        data['csrf']=client.get('/api/session').json['csrf']
        r=client.post('/api/'+path,data=data)
        assert r.status_code==status,(path,r.status_code,r.json)
        return r.json
    def login(name):
        client=app.test_client()
        post(client,'masuk',login=name,password=password)
        return client
    b=login('biro')
    p=login('opd')
    guest=app.test_client()
    ids=[]
    for v,num in [('Terbit','81'),('Draf','82')]:
        post(b,'arsip',kind='Pergub',number=num,title='Uji '+num,year='2025',visibility=v,
             pdf=(BytesIO(b'%PDF-1.4\n%%EOF'),'uji.pdf'))
        ids.append(b.get('/api/arsip').json[0]['id'])
    fields=dict(kind='Perangkat daerah',title='OPD Test',address='Padang',visibility='Terbit',sync_laws='1')
    post(p,'profiles',403,**fields)
    post(b,'profiles',400,law_ids=['999'],**fields)
    pid=post(b,'profiles',law_ids=ids,**fields)['id']
    assert guest.get('/api/profiles').json[0]['law_ids']==ids[:1]
    assert b.get('/api/profiles').json[0]['law_ids']==ids
    post(b,'profiles',id=pid,law_ids=ids+ids,**fields)
    post(b,'profiles',kind='UPTD',title='Unit',address='Padang',parent_id=pid,visibility='Terbit',
         sync_laws='1',law_ids=ids[:1])
    assert c.execute('select count(*) from profile_laws').fetchone()==(3,)
    post(b,'profiles',id=pid,**fields)
    assert c.execute('select count(*) from profile_laws').fetchone()==(1,)
    print('OK profiles / UPTD / multiple laws / private drafts / unlink')
    path='evaluasi/opd'
    assert login('other').get('/api/'+path).status_code==403
    post(p,path,rev=0,action='Simpan draf',level0='2',note0='uji')
    assert login('opd').get('/api/'+path).json['answers'][0]['note']=='uji'
    assert c.execute('select count(*),count(level) from assessment_items').fetchone()==(11,1)
    post(p,path,409,rev=0,action='Simpan draf')
    post(p,path,400,rev=1,action='Kirim penilaian')
    assert b.get('/api/'+path).status_code==403
    data={f'level{i}':'3' for i in range(11)}
    data.update({f'link{i}':'https://example.org/bukti' for i in range(11)})
    post(p,path,rev=1,action='Kirim penilaian',**data)
    c.execute("insert into users(login,password,org,role) values('checker',%s,'Biro','biro')",(generate_password_hash(password),))
    checker=login('checker')
    post(checker,path,rev=2,action='Simpan pemeriksaan',correction0='revisi',checked1='yes',reviewer1='biro')
    post(b,path,409,rev=2,action='Simpan pemeriksaan',checked2='yes')
    assert 'reviewer' not in p.get('/api/'+path).json['answers'][1]
    assert b.get('/api/evaluasi').json[0]['progress']['flagged']==1
    post(b,path,rev=3,action='Minta perbaikan',correction0='revisi',checked1='yes',checked2='yes')
    assert p.get('/api/'+path).json['answers'][0]['correction']=='revisi'
    post(p,path,rev=4,action='Kirim ulang',level0='4',level1='5',link0='https://example.org/revisi')
    answers=b.get('/api/'+path).json['answers']
    assert 'reviewer' not in answers[0] and answers[1]['reviewer']=='checker' and answers[2]['reviewer']=='biro'
    assert answers[0]['level']=='4' and answers[1]['level']=='3'
    post(b,path,rev=5,action='Verifikasi',**{f'checked{i}':'yes' for i in range(11)})
    assert c.execute("select count(*) from assessment_items where checked='yes'").fetchone()==(11,)
    assert c.execute("select reviewer from review_notes where variable_no=2").fetchone()==('checker',)
    assert c.execute("select count(*) from review_notes").fetchone()==(11,)
    assert not c.execute("select * from assessment_results").fetchone()
    print('OK item reviewers, stale save, correction, approval pending')
    assert len(p.get('/api/'+path).json['history'])==4
    assert b.get('/api/results').status_code==200
    print('OK draft / login again / access / stale revision / correction / resubmit / verification / results')
    from backend import results
    from backend.api import rule_version
    from unittest.mock import patch
    import json,datetime
    post(b,'results',409,action='calculate')
    post(p,'results',403,action='calculate')
    assert b.get('/api/results').json['pending_rules']
    calc=dict(version=results.VERSION,year=datetime.date.today().year,instrument=instrument_id,
              calculation_ref='CALC TEST',rule_version=rule_version)
    with patch.object(results,'RULES') as rules:
        rules.read_text.return_value=json.dumps(dict(calc,rule_version='invalid'))
        post(b,'results',409,action='calculate')
        rules.read_text.return_value=json.dumps(calc)
        assert b.get('/api/results').json['can_calculate']
        assert post(b,'results',action='calculate')['count']==1
        post(b,'results',409,action='calculate')
        post(b,'results',409,action='open')
    result=c.execute('select score,final_level,explanation from assessment_results').fetchone()
    assert result[:2]==(34,3) and len(result[2]['variables'])==11
    assert any(r['result'] for r in b.get('/api/results').json['progress'])
    assert not p.get('/api/results').json['scores']
    assert c.execute("select count(*) from assessment_rules").fetchone()==(1,)
    print("OK persisted result and publication gate")
    assert guest.get('/api/accounts').status_code==p.get('/api/accounts').status_code==403
    secret=secrets.token_urlsafe()
    temp=dict(new_password=secret,confirm_password=secret)
    post(b,'accounts',action='create',login='trial',role='opd',profile_id=pid,**temp)
    post(b,'accounts',409,action='create',login='double',role='opd',profile_id=pid,**temp)
    trial=app.test_client()
    post(trial,'masuk',login='trial',password=secret)
    assert trial.get('/api/penataan').status_code==403
    post(trial,'password',current_password=secret,new_password=password,confirm_password=password)
    trial=login('trial')
    assert trial.get('/api/penataan').status_code==200
    post(b,'accounts',action='deactivate',login='trial',rev=1)
    assert trial.get('/api/penataan').status_code==403
    post(trial,'masuk',400,login='trial',password=password)
    post(b,'accounts',409,action='activate',login='trial',rev=1)
    post(b,'accounts',action='activate',login='trial',rev=2)
    trial=login('trial')
    post(b,'accounts',action='reset',login='trial',rev=3,**temp)
    assert trial.get('/api/session').json['user'] is None
    post(b,'accounts',403,action='deactivate',login='biro',rev=0)
    post(b,'accounts',action='create',login='staff',role='biro',**temp)
    print("OK account creation, permissions, password change, disable, revocation, reset")
    def create(client,code=200,**fields):
        return post(client,'penataan',code,title='Penataan unit',summary='Uji',
            pdf=(BytesIO(b'%PDF-1.4\\n%%EOF'),'uji.pdf'),**fields)
    create(p,403,kind='Perangkat daerah',profile_id=pid)
    cid=create(p,kind='UPTD',subject_name='Calon UPTD X',created_by='other',source='BIRO')['id']
    case=b.get('/api/penataan/'+str(cid)).json['c']
    assert case['source']=='OPD' and case['created_by']=='opd' and case['applicant_profile_id'] and not case['profile_id']
    assert guest.get('/api/penataan/'+str(cid)).status_code==403
    assert login('other').get('/api/penataan/'+str(cid)).status_code==403
    internal=create(b,kind='Perangkat daerah',profile_id=case['applicant_profile_id'])['id']
    info=b.get('/api/penataan/'+str(internal)).json
    assert info['c']['internal'] and not info['c']['applicant_profile_id'] and info['c']['created_by']=='biro'
    assert p.get('/api/penataan/'+str(internal)).status_code==403
    assert len(p.get('/api/penataan').json['rows'])==1
    assert p.get('/pdf/'+str(info['events'][0]['pdf'])).status_code==403
    print("OK OPD/candidate UPTD and Biro register isolation")
    import datetime
    def pdf():
        return BytesIO(b'%PDF-1.4\\n%%EOF'),'x.pdf'
    case_path='penataan/'+str(cid)
    post(b,case_path,action='Minta perbaikan',note='revisi',rev=0)
    post(p,case_path,action='Kirim revisi',pdf=pdf(),rev=1)
    flow='Persetujuan dan penyusunan Perda/Pergub'
    post(b,case_path,action='Setujui draf',confirmed='yes',note='oke',flow=flow,rev=2)
    day=datetime.date.today().isoformat()
    post(b,case_path,action='Catat pencetakan',day=day,rev=3)
    stages=b.get('/api/'+case_path).json['stages']
    assert len(stages)==6
    for i,stage in enumerate(stages):
        post(b,case_path,action='Simpan perkembangan',day=day,note='selesai',stage=stage,rev=i+4,
             **({'pdf':pdf()} if i+1==len(stages) else {}))
    assert b.get('/api/'+case_path).json['c']['status']=='Selesai'
    assert p.get('/api/'+case_path).json['c']['result'] is None
    data=dict(kind='Pergub',year='2025',number='123',title='Contoh',cid=cid)
    lid=post(b,'arsip',visibility='Draf',**data)['id']
    assert lid not in [x['id'] for x in guest.get('/api/arsip').json]
    post(b,'arsip',id=lid,visibility='Terbit',**data)
    assert lid in [x['id'] for x in guest.get('/api/arsip').json]
    parent=case['applicant_profile_id']
    wrong=c.execute("select id from profiles where title='Unit'").fetchone()[0]
    correct=post(b,'profiles',kind='UPTD',title='Unit X',parent_id=parent,address='Test',visibility='Draf')['id']
    link=dict(action='Tautkan UPTD',profile_id=correct,rev=10)
    assert b.get('/api/'+case_path).json['links']==[dict(id=correct,title='Unit X',parent='opd')]
    post(p,case_path,403,**link)
    post(b,case_path,400,**dict(link,profile_id=wrong))
    post(b,case_path,**link)
    post(b,case_path,409,**dict(link,rev=11))
    linked=b.get('/api/'+case_path).json
    assert linked['linked']=='Unit X' and linked['c']['subject_name']=='Calon UPTD X'
    assert linked['c']['status']=='Selesai' and linked['law']['id']==lid
    post(b,'profiles',409,id=correct,kind='UPTD',title='Unit X',parent_id=pid,address='Test',visibility='Draf')
    print('OK UPTD link, wrong parent, relink, preserve original and archive')
    print('OK UPTD correction, approval, print, 6 stages, archive and publication')
    from backend import results
    from unittest.mock import patch
    import json
    c.execute("UPDATE users SET active=false WHERE role='opd' AND login<>'opd'")
    post(b,'results',409,action='open')
    policy=dict(calc,approval='TEST ONLY',
                ranking='score_desc',ties='dense',participants=['opd-'+str(case['applicant_profile_id'])])
    with patch.object(results,'RULES') as rules:
        rules.read_text.return_value=json.dumps(policy)
        post(b,'results',action='open')
        assert p.get('/api/results').json['scores'][0]['score']==34
        post(b,'results',action='close')
        assert not p.get('/api/results').json['scores']
        assert c.execute('select approval_ref from assessment_rules').fetchone()==('CALC TEST',)
    assert c.execute('select finalized_at is not null from assessment_results').fetchone()==(True,)
    print('OK approval required / open / close')
    from backend.api import flows
    for kind, routes in flows.items():
        for route, stages in routes.items():
            url='penataan/'+str(create(p,kind=kind,subject_name='Calon UI')['id'])
            post(b,url,action='Setujui draf',confirmed='yes',flow=route,rev=0)
            post(b,url,action='Catat pencetakan',day=day,rev=1)
            post(b,url,409,action='Simpan perkembangan',day=day,stage=stages[1],rev=2)
            post(b,url,action='Simpan catatan tahap',day=day,stage=stages[0],note='catatan',rev=2)
            for i,stage in enumerate(stages):
                post(b,url,action='Simpan perkembangan',day=day,note='ok',stage=stage,rev=i+3,
                     **({'pdf':pdf()} if i+1==len(stages) else {}))
            assert b.get('/api/'+url).json['c']['status']=='Selesai'
            assert p.get('/api/'+url).json['stages']==[]
    post(b,'penataan/'+str(internal),action='Tidak dilanjutkan',note='dihentikan',confirmed='yes',rev=0)
    print('OK all four routes, sequence, stop and notes')
    if '--browser' in sys.argv:
        run_browser(app,password)
    post(b,'accounts',action='deactivate',login='opd',rev=0)
    post(b,'accounts',action='create',login='next.opd',role='opd',profile_id=parent,**temp)
    post(b,'accounts',409,action='activate',login='opd',rev=1)
    replacement=app.test_client()
    post(replacement,'masuk',login='next.opd',password=temp['new_password'])
    new=secrets.token_urlsafe()
    post(replacement,'password',current_password=temp['new_password'],new_password=new,confirm_password=new)
    post(replacement,'masuk',login='next.opd',password=new)
    view=replacement.get('/api/evaluasi/next.opd').json
    assert view['status']=='Terverifikasi' and len(view['history'])==4
    assert replacement.get('/api/evaluasi/@'+str(parent)).json==view
    assert replacement.get('/api/evaluasi/@'+str(pid)).status_code==403
    assert replacement.get('/api/'+case_path).json['c']['created_by']=='opd'
    assert c.execute('select count(*) from assessments where profile_id=%s',(parent,)).fetchone()==(1,)
    print('OK replacement operator preserves OPD assessment and cases')
    post(b,'accounts',action='activate',login='other',rev=0)
    other=login('other')
    other_path='evaluasi/other'
    levels={f'level{i}':'3' for i in range(11)}
    levels.update({f'link{i}':'https://example.org/verified' for i in range(11)})
    post(other,other_path,rev=0,action='Kirim penilaian',**levels)
    with patch.object(results,'RULES') as rules:
        rules.read_text.return_value=json.dumps(calc)
        post(checker,other_path,rev=1,action='Verifikasi',**{f'checked{i}':'yes' for i in range(11)})
        assert c.execute('select score from assessment_results order by decision_id desc limit 1').fetchone()==(33,)
        assert not other.get('/api/results').json['opened']
        assert not b.get('/api/results').json['can_calculate']
    print('OK automatic calculation with approved rule and no publication')
    engine.dispose()


def run_browser(app,password):
    from werkzeug.serving import make_server
    import threading,subprocess,logging
    logging.getLogger('werkzeug').setLevel(logging.ERROR)
    svr=make_server('127.0.0.1',0,app,threaded=True)
    threading.Thread(target=svr.serve_forever,daemon=True).start()
    try:
        subprocess.run(['node','database/browser-check.cjs'],check=True,cwd=Path(__file__).resolve().parents[1],env=dict(os.environ,SITE='http://127.0.0.1:%d/'%svr.server_port,TESTPASS=password))
    finally:
        svr.shutdown()


if __name__=='__main__':
    url=local_url()
    schema='test_sitakel_'+secrets.token_hex(8)
    os.environ['DATABASE_URL']=url+'?'+urlencode({'options':'-csearch_path='+schema})
    with psycopg.connect(url.replace('postgresql+psycopg','postgresql'),autocommit=True) as c:
        c.execute('CREATE SCHEMA '+schema)
        try:
            c.execute('SET search_path TO '+schema)
            run_api_checks(c)
        finally:
            c.execute('DROP SCHEMA '+schema+' CASCADE')
