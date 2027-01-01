import json
import time
import hashlib
from backend.results import calculate, calculation_reference, individual, VERSION, PARAMETERS, digest
import re
from backend.search import find
from backend.chat import respond
from backend.catalog_history import public_rows, snapshot
import secrets
import os
from sqlalchemy import create_engine, text, Column, Integer, String, select
from sqlalchemy.orm import Session, DeclarativeBase
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from database.local import local_url
from database.assessment import register, read_items, save_items, load_instrument
from datetime import date
from io import BytesIO
from pathlib import Path
from urllib.parse import urlsplit

from flask import (Flask, abort, jsonify, g, send_from_directory, request,
                   send_file, session)
from werkzeug.security import generate_password_hash, check_password_hash

ROOT = Path(__file__).resolve().parents[1]
app = Flask(__name__, static_folder=None)
base = ROOT / 'instance'
base.mkdir(exist_ok=True)
key = base / 'secret'
if not key.exists():
    key.write_bytes(secrets.token_bytes(32))
app.config.update(SECRET_KEY=key.read_bytes(), MAX_CONTENT_LENGTH=22*1024**2,
                  SESSION_COOKIE_SAMESITE='Lax', SESSION_COOKIE_HTTPONLY=True)
instrument = json.loads((ROOT/'instrument.json').read_text(encoding='utf8'))
for variable in instrument:
    for entry in variable['levels']:
        entry['requires_link'] = not entry['evidence'].strip().casefold().startswith((
            'belum ada', 'tanpa dokumen yang dipersyaratkan', 'tanpa dukungan data / dokumen'
        ))

route = ['Biro Hukum · penyusunan rancangan', 'Kemenkumham · harmonisasi',
         'Kemendagri · fasilitasi', 'Penandatanganan Gubernur', 'Produk hukum ditetapkan']
flows = {
    'Perangkat daerah': {'Penyusunan Perda/Pergub': route,
        'Rekomendasi dan penyusunan Perda/Pergub': ['Rekomendasi Mendagri'] + route},
    'UPTD': {'Persetujuan Mendagri': ['Persetujuan Mendagri','Persetujuan diterima'],
        'Persetujuan dan penyusunan Perda/Pergub': ['Persetujuan Mendagri'] + route}}
pending, fix, ready, printed, active, done = ('Menunggu pemeriksaan','Perlu perbaikan',
    'Draf disetujui','Siap diteruskan','Dalam proses','Selesai')
draft, review, verified = 'Draf','Menunggu verifikasi','Terverifikasi'


engine=create_engine(os.getenv('DATABASE_URL') or local_url(),pool_pre_ping=True)

class Base(DeclarativeBase):
    pass

class Profile(Base):
    __tablename__='profiles'
    id=Column(Integer,primary_key=True)
    title=Column(String,nullable=False,unique=True)
    kind=Column(String,nullable=False)
    parent=Column(String)
    parent_id=Column(Integer)
    address=Column(String)
    duties=Column(String)
    basis=Column(String)
    public=Column(Integer,nullable=False)

with engine.begin() as conn:
    conn.execute(text("SET LOCAL lock_timeout = '5s'"))
    conn.execute(text('SELECT pg_advisory_xact_lock(7241)'))
    for statement in (ROOT/'database/001.sql').read_text().split(';'):
        if statement.strip():
            conn.execute(text(statement))
    Base.metadata.create_all(conn)
    conn.execute(text('ALTER TABLE profiles ADD COLUMN IF NOT EXISTS parent_id INTEGER'))
    conn.execute(text("""DO $$ BEGIN
        IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname='profile_parent_fk' AND conrelid='profiles'::regclass) THEN
        ALTER TABLE profiles ADD CONSTRAINT profile_parent_fk FOREIGN KEY(parent_id) REFERENCES profiles(id) ON DELETE RESTRICT;
        UPDATE profiles u SET parent_id=p.id FROM profiles p WHERE u.kind='UPTD' AND p.kind='Perangkat daerah' AND u.parent=p.title;
        END IF;
        END $$"""))
    migrated=conn.execute(text("""SELECT EXISTS(SELECT 1 FROM pg_attribute
        WHERE attrelid=to_regclass('assessments') AND attname='profile_id' AND NOT attisdropped)""")).scalar()
    if not migrated:
        for filename in ['002.sql','003.sql']:
            for statement in (ROOT/'database'/filename).read_text(encoding='utf-8-sig').split(';'):
                if statement.strip():
                    conn.execute(text(statement))
    instrument_id = register(conn, instrument)
    snapshot(conn,date.today().year)
    if not conn.execute(text("SELECT to_regclass('assessment_rules')")).scalar():
        if not os.getenv('DATABASE_URL'):
            for login, org in [('biro','Biro Organisasi'),('opd','Dinas Kehutanan'),
                               ('opd2','Badan Kesatuan Bangsa dan Politik')]:
                conn.execute(text("""INSERT INTO users(login,password,org,role)
                     VALUES (:login,:pwd,:org,:role) ON CONFLICT DO NOTHING"""),
                    dict(login=login,pwd=generate_password_hash(login+'-lokal26'),org=org,
                         role='biro' if login=='biro' else 'opd'))
        for statement in (ROOT/'database/004.sql').read_text(encoding='utf8').split(';'):
            if statement.strip():
                conn.execute(text(statement))
        if not os.getenv('DATABASE_URL'):
            conn.execute(text("UPDATE users SET manage_accounts=true WHERE login='biro' AND role='biro'"))
    if not migrated:
        for statement in (ROOT/'database/005.sql').read_text(encoding='utf-8-sig').split(';'):
            if statement.strip():
                conn.execute(text(statement))
    rule_version=digest([VERSION,PARAMETERS])
    conn.execute(text("""INSERT INTO assessment_rules(instrument_id,version,parameters,engine_version)
        VALUES(:i,:v,CAST(:p AS jsonb),:e) ON CONFLICT DO NOTHING"""),
        dict(i=instrument_id,v=rule_version,p=json.dumps(PARAMETERS),e=VERSION))


def sql(query,*args):
    for i in range(len(args)):
        query=query.replace('?',f':v{i}',1)
    return g.db.execute(text(query),{f'v{i}':v for i,v in enumerate(args)}).mappings()


def one(query,*args):
    row=sql(query,*args).first()
    return dict(row) if row else None


def audit(kind, key, old, new):
    sql('INSERT INTO audit(actor,object_type,object_id,before_data,after_data) VALUES(?,?,?,CAST(? AS jsonb),CAST(? AS jsonb))',
        g.login,kind,str(key),json.dumps(old),json.dumps(new))


@app.get('/api/popular')
def popular():
    return jsonify([dict(r) for r in sql("""SELECT l.title,l.kind,l.number,l.year,l.pdf,h.total
        FROM hits h JOIN laws l ON h.object_id=l.id
        WHERE h.category='search_unique_v1' AND l.public=1 ORDER BY h.total DESC,l.id DESC LIMIT 5""")])


@app.post('/api/chat')
@app.post('/api/search')
def search():
    rows=public_rows(g.db)
    q=field('q')
    require(len(q)<=350,400,'Gunakan pertanyaan maksimal 350 karakter.')
    chat=request.path=='/api/chat'
    payload=respond(q,rows) if chat else find(q,rows)
    matches=payload['items'] if chat else payload
    # One unambiguous public search, never a click or a stored query.
    # The former 'law' category contains historical PDF clicks only.
    if not g.user and len(matches)==1 and matches[0].get('pdf'):
        sql("""INSERT INTO hits(category,object_id,total)
            SELECT 'search_unique_v1',id,1 FROM laws WHERE public=1 AND id=?
            ON CONFLICT(category,object_id) DO UPDATE SET total=hits.total+1""",
            matches[0]['id'])
    return jsonify(payload)


def record_result(aid,decision,year,ref):
    row=one("""SELECT p.title AS org,d.status,d.answers,r.parameters,r.engine_version
        FROM decisions d JOIN assessments a ON a.id=d.assessment_id
        JOIN profiles p ON p.id=a.profile_id
        JOIN assessment_rules r ON r.instrument_id=a.instrument_id AND r.version=a.rule_version
        WHERE a.id=? AND d.id=? AND a.year=? AND a.status=? AND d.status=?
        AND a.instrument_id=? AND a.rule_version=?""",aid,decision,year,verified,verified,instrument_id,rule_version)
    require(row and row['engine_version']==VERSION and digest([VERSION,row['parameters']])==rule_version,
            409,'Versi aturan tidak sesuai.')
    result=individual(row,instrument,row['parameters'])
    require(result is not None,409,'Keputusan belum memenuhi persyaratan instrumen.')
    explanation=dict(result=result,engine=VERSION,calculation_ref=ref,
        variables=[dict(number=i+1,name=instrument[i]['name'],level=int(a['level']),
                        checked=a['checked'],evidence=bool(a['link'])) for i,a in enumerate(json.loads(row['answers']))],
        recommendation=[instrument[n-1]['name'] for n in result['lowest'] if result['stage']<5])
    sql("""UPDATE assessment_rules SET approval_ref=?,approved_at=now()
        WHERE instrument_id=? AND version=? AND approved_at IS NULL""",ref,instrument_id,rule_version)
    sql("""INSERT INTO assessment_results(decision_id,assessment_id,instrument_id,rule_version,
        score,final_level,explanation,finalized_at) VALUES(?,?,?,?,?,?,CAST(? AS jsonb),now())
        ON CONFLICT(decision_id) DO UPDATE SET score=excluded.score,final_level=excluded.final_level,
        explanation=excluded.explanation,finalized_at=excluded.finalized_at
        WHERE assessment_results.finalized_at IS NULL""",
        decision,aid,instrument_id,rule_version,result['score'],result['stage'],json.dumps(explanation))
    audit('maturity',aid,None,dict(version=VERSION,decision=decision,reference=ref,result=result))


@app.route('/api/results',methods=['GET','POST'])
def results():
    require(g.user)
    periods=[g.today.year]+[r['year'] for r in sql('SELECT year FROM ranking_snapshots WHERE year<? ORDER BY year DESC',g.today.year)]
    year=request.args.get('year',str(g.today.year))
    require(year in map(str,periods),400,'Pilih periode yang tersedia.')
    year=int(year)
    if year!=g.today.year:
        past=one("""SELECT r.report, a.opened AND r.signature=a.signature AS opened
                    FROM ranking_snapshots r JOIN announcements a USING(year) WHERE r.year=?""",year)
        require(past,404,'Rekap tidak tersedia.')
        if request.method=='POST':
            require(g.biro and field('action')=='close')
            sql('UPDATE announcements SET opened=false WHERE year=?',year)
            audit('ranking',year,dict(opened=past['opened']),dict(opened=False))
            past['opened']=False
        archived=past['report']
        if not g.biro:
            archived=dict(scores=archived['scores'] if past['opened'] else [])
        return jsonify(year=year,periods=periods,opened=past['opened'],**archived)
    ref=calculation_reference(year,instrument_id,rule_version)
    if request.method=='POST' and field('action')=='calculate':
        require(g.biro)
        require(ref,409,'Aturan hitung belum disahkan untuk periode ini.')
        pending_results=sql("""SELECT a.id,d.id AS decision FROM assessments a
            JOIN LATERAL (SELECT id,status FROM decisions WHERE assessment_id=a.id ORDER BY id DESC LIMIT 1) d ON true
            LEFT JOIN assessment_results ar ON ar.decision_id=d.id
            WHERE a.year=? AND a.status=? AND d.status=? AND a.instrument_id=? AND a.rule_version=?
            AND ar.finalized_at IS NULL""",year,verified,verified,instrument_id,rule_version).all()
        require(pending_results,409,'Tidak ada hasil baru untuk dihitung.')
        for item in pending_results:
            record_result(item['id'],item['decision'],year,ref)
        return jsonify(count=len(pending_results))
    rows=[dict(r) for r in sql("""SELECT 'opd-'||p.id AS login,p.title AS org,
        COALESCE(a.status,'Belum mengirim') AS status,a.rev,a.answers,a.rule_version,
        ar.explanation AS detail,ar.decision_id
        FROM profiles p LEFT JOIN assessments a ON a.profile_id=p.id AND a.year=?
        LEFT JOIN LATERAL (SELECT explanation,decision_id FROM assessment_results
            WHERE assessment_id=a.id AND finalized_at IS NOT NULL ORDER BY decision_id DESC LIMIT 1) ar ON true
        WHERE p.kind='Perangkat daerah' AND (a.id IS NOT NULL OR EXISTS
            (SELECT 1 FROM users u WHERE u.profile_id=p.id AND u.active)) ORDER BY p.id""",year)]
    require(not one('SELECT 1 FROM assessments WHERE year=? AND instrument_id<>? LIMIT 1',
                    year,instrument_id),409,'Periode ini memakai instrumen berbeda. Periksa versi sebelum rekap.')
    for r in rows:
        detail=r.pop('detail')
        if not r['rule_version']:
            r['saved_result']=None
            continue
        r['saved_result']=None
        if detail and r['status']==verified:
            r['saved_result']=dict(detail['result'],org=r['org'],engine=detail['engine'],
                                   decision_id=r['decision_id'],recommendation=detail['recommendation'])
    report=calculate(rows,year,instrument)
    if any(r['status']==verified and r['rule_version']!=rule_version for r in rows):
        report.update(signature=None,scores=[],reason='Versi aturan berbeda atau hasil lama belum divalidasi.')
    approval=report.pop('approval',None)
    if not ref or (approval and (approval.get('calculation_ref')!=ref or approval.get('rule_version')!=rule_version)):
        report.update(signature=None,scores=[],reason='Aturan perhitungan belum disahkan untuk periode dan instrumen ini.')
    report['can_calculate']=bool(ref and any(r['status']==verified and r['rule_version']==rule_version and not r['saved_result'] for r in rows))
    report['pending_rules']=not bool(ref)
    scores,reason,signature=report['scores'],report['reason'],report['signature']
    policy=one('SELECT * FROM announcements WHERE year=?',year)
    opened=bool(signature and policy and policy['opened'] and policy['signature']==signature)
    if request.method=='POST':
        require(g.biro)
        action=field('action')
        require(action in ('open','close'))
        opened=action=='open'
        require(not opened or signature,409,reason)
        sql("""INSERT INTO announcements VALUES(?,?,?) ON CONFLICT(year)
            DO UPDATE SET opened=excluded.opened,signature=excluded.signature""",year,opened,signature)
        if opened:
            sql("""INSERT INTO ranking_snapshots(year,signature,report,approval)
                VALUES(?,?,CAST(? AS jsonb),CAST(? AS jsonb)) ON CONFLICT(year) DO UPDATE
                SET signature=excluded.signature,report=excluded.report,approval=excluded.approval,
                published_at=clock_timestamp()""",year,signature,
                json.dumps({k:v for k,v in report.items() if k!='signature'}),json.dumps(approval))
        audit('ranking',year,policy,dict(opened=opened,signature=signature,reason=reason,scores=scores,approval=approval))
    if not g.biro and not opened:
        return jsonify(opened=False,scores=[],year=year,periods=periods)
    if not g.biro:
        return jsonify(opened=True,year=year,scores=scores,periods=periods)
    report.pop('signature')
    return jsonify(opened=opened,year=year,periods=periods,**report)


@app.get('/')
def index():
    return send_from_directory(ROOT/'frontend/dist','index.html')


@app.get('/assets/<path:name>')
def assets(name):
    return send_from_directory(ROOT/'frontend/dist/assets',name)


@app.get('/api/session')
def identity():
    return jsonify(user=g.user,csrf=g.token,today=g.today.isoformat())


def profile_rows(public):
    return [dict(r) for r in sql("""SELECT u.id,u.title,u.kind,u.address,u.duties,u.basis,u.public,
          p.title AS parent,p.id AS parent_id,
          ARRAY(SELECT pl.law_id FROM profile_laws pl JOIN laws l ON l.id=pl.law_id
                WHERE pl.profile_id=u.id AND (NOT ? OR l.public=1) ORDER BY pl.law_id) AS law_ids
          FROM profiles u
          LEFT JOIN profiles p ON p.id=u.parent_id AND p.kind='Perangkat daerah'
          WHERE NOT ? OR (u.public=1 AND (u.kind='Perangkat daerah' OR p.public=1))
          ORDER BY u.id DESC""",bool(public),bool(public))]


@app.route('/api/profiles',methods=['GET','POST'])
def profiles():
    if request.method=='GET':
        return jsonify(profile_rows(not g.biro or request.args.get('public')))
    require(g.biro)
    obj=g.db.get(Profile,int(field('id'))) if request.form.get('id') else Profile()
    require(obj)
    before={c.name:getattr(obj,c.name) for c in Profile.__table__.columns}
    before['law_ids']=[r['law_id'] for r in sql(
        'SELECT law_id FROM profile_laws WHERE profile_id=? ORDER BY law_id',obj.id)]
    law_ids=before['law_ids']
    if request.form.get('sync_laws')=='1':
        raw_ids=request.form.getlist('law_ids')
        require(all(x.isascii() and x.isdigit() and len(x)<=10 and 0<int(x)<=2147483647
                    for x in raw_ids),400,'Pilihan regulasi tidak valid.')
        law_ids=sorted(set(map(int,raw_ids)))
        if law_ids:
            require(one('SELECT count(*) AS n FROM laws WHERE id=ANY(?)',law_ids)['n']==len(law_ids),
                    400,'Regulasi tidak ditemukan. Muat ulang daftar.')
    obj.kind=field('kind')
    require(obj.kind in flows)
    obj.title=field('title')
    obj.parent=None
    obj.parent_id=None
    obj.address=field('address')
    obj.basis=field('basis',False)
    if obj.id and before['title']!=obj.title:
        require(obj.basis or law_ids,400,'Lengkapi dasar Perda atau Pergub untuk perubahan nama.')
    with g.db.no_autoflush:
        duplicate=one("SELECT id FROM profiles WHERE lower(trim(title))=lower(?) AND id<>?",obj.title,obj.id or 0)
    require(not duplicate,409,'Profil dengan nama ini sudah tersedia.')
    obj.duties=field('duties',False)
    require(field('visibility') in ('Draf','Terbit'),400,'Pilih Draf atau Terbit.')
    obj.public=int(field('visibility')=='Terbit')
    if obj.id:
        with g.db.no_autoflush:
            children=one('SELECT count(*) AS n,max(public) AS published FROM profiles WHERE parent_id=?',obj.id)
        require(not children['n'] or obj.kind=='Perangkat daerah',409,'Pindahkan seluruh UPTD ke induk lain dahulu.')
        require(not children['published'] or obj.public,409,'Ubah UPTD yang masih terbit menjadi draf atau pindahkan ke induk lain dahulu.')
    if obj.kind=='UPTD':
        raw=field('parent_id',False)
        require(raw.isascii() and raw.isdigit() and len(raw)<=9,400,'Pilih perangkat daerah induk.')
        with g.db.no_autoflush:
            parent=one("SELECT id,public FROM profiles WHERE kind='Perangkat daerah' AND id=?",int(raw))
        require(parent and parent['id']!=obj.id,400,'Induk harus berupa perangkat daerah lain.')
        require(not obj.public or parent['public'],409,'Terbitkan perangkat daerah induk terlebih dahulu.')
        if obj.id and obj.parent_id!=parent['id']:
            with g.db.no_autoflush:
                require(not one('SELECT 1 FROM cases WHERE profile_id=? AND applicant_profile_id<>?',obj.id,parent['id']),
                        409,'Induk berbeda dari pengajuan yang tertaut.')
        obj.parent_id=parent['id']
    if obj.id and before['kind']!=obj.kind:
        with g.db.no_autoflush:
            require(not one('SELECT 1 FROM cases WHERE profile_id=?',obj.id),409,
                    'Jenis objek yang sudah dirujuk pengajuan tidak dapat diganti.')
    if obj.id and obj.kind!='Perangkat daerah':
        with g.db.no_autoflush:
            require(not one('SELECT 1 FROM users WHERE profile_id=?',obj.id),409,
                    'Profil yang terhubung ke akun OPD tidak dapat menjadi UPTD.')
    g.db.add(obj)
    try:
        g.db.flush()
    except IntegrityError:
        abort(409,'Profil dengan nama ini sudah tersedia.')
    if law_ids!=before['law_ids']:
        sql('DELETE FROM profile_laws WHERE profile_id=?',obj.id)
        sql('INSERT INTO profile_laws(profile_id,law_id) SELECT ?,unnest(CAST(? AS integer[]))',obj.id,law_ids)
    sql('UPDATE users SET org=? WHERE profile_id=?',obj.title,obj.id)
    after={c.name:getattr(obj,c.name) for c in Profile.__table__.columns}
    after['law_ids']=law_ids
    audit('profile',obj.id,before,after)
    snapshot(g.db,g.today.year)
    return jsonify(id=obj.id)


@app.before_request
def start():
    g.started=time.perf_counter()
    if request.endpoint in (None,'index','assets'):
        return
    g.db = Session(engine)
    g.today = date.today()
    g.token = session.setdefault('csrf',secrets.token_urlsafe())
    if request.method == 'POST':
        if request.form.get('csrf') != g.token:
            abort(400,'Sesi berubah. Muat ulang halaman.')
        if request.endpoint != 'search':
            g.db.execute(text('SELECT pg_advisory_xact_lock(7241)'))
    g.sid=hashlib.sha256(session.get('sid','').encode()).hexdigest()
    g.user=one('SELECT login,org,role,profile_id,manage_accounts,must_change FROM users JOIN sessions USING(login) WHERE sid=? AND expires>now() AND users.active',g.sid)
    g.login=g.user['login'] if g.user else None
    g.biro=bool(g.user and g.user['role']=='biro')
    if g.user and g.user['must_change'] and request.endpoint not in ('identity','change_password','logout','login'):
        abort(403,'Ganti kata sandi sementara terlebih dahulu.')


@app.after_request
def finish(response):
    if 'db' in g and response.status_code < 400:
        try:
            g.db.commit()
        except SQLAlchemyError:
            g.db.rollback()
            response=jsonify(error='Transaksi belum terkonfirmasi. Periksa data terakhir sebelum mencoba lagi.')
            response.status_code=503
    response.headers['Server-Timing']=f"app;dur={(time.perf_counter()-g.started)*1000:.2f}"
    response.headers['Cache-Control']='no-store'
    response.headers['X-Content-Type-Options']='nosniff'
    response.headers['X-Frame-Options']='SAMEORIGIN'
    return response


@app.teardown_request
def close(error):
    if 'db' in g:
        g.db.close()


@app.errorhandler(400)
@app.errorhandler(403)
@app.errorhandler(404)
@app.errorhandler(409)
@app.errorhandler(413)
def error(e):
    return jsonify(error=e.description),e.code


def require(ok,code=403,msg='Akses tidak tersedia untuk akun ini.'):
    if not ok:
        abort(code,msg)


def field(name,required=True):
    value=request.form.get(name,'').strip()
    require((value or not required) and len(value)<=3000,400,'Lengkapi isian dengan maksimal 3.000 karakter.')
    return value


def upload(name='pdf',required=True):
    f=request.files.get(name)
    if not f:
        require(not required,400,'Pilih dokumen PDF.')
        return None
    data=f.read()
    require(f.filename.lower().endswith('.pdf') and data.startswith(b'%PDF-')
            and b'%%EOF' in data[-2048:] and len(data)<=10*1024**2,400,'Gunakan PDF valid maksimal 10 MB.')
    return one('INSERT INTO files(content) VALUES (?) RETURNING id',data)['id']


def check_rev(row):
    require(str(row['rev'])==field('rev'),409,'Data sudah berubah. Buka ulang halaman sebelum menyimpan.')


@app.post('/api/masuk')
def login():
    user=one('SELECT * FROM users WHERE login=? AND active',field('login'))
    if not user or not check_password_hash(user['password'],request.form.get('password','')):
        abort(400,'Nama akun atau kata sandi salah.')
    sql('DELETE FROM sessions WHERE sid=? OR expires<=now()',g.sid)
    session.clear()
    session['sid']=secrets.token_urlsafe(32)
    session['csrf']=secrets.token_urlsafe(32)
    sql("INSERT INTO sessions VALUES(?,?,now()+interval '8 hours')",hashlib.sha256(session['sid'].encode()).hexdigest(),user['login'])
    return jsonify(ok=True)


@app.post('/api/keluar')
def logout():
    sql('DELETE FROM sessions WHERE sid=?',g.sid)
    session.clear()
    return jsonify(ok=True)


@app.route('/api/arsip',methods=['GET','POST'])
def laws():
    if request.method=='GET':
        internal=g.biro and not request.args.get('public')
        rows=sql('SELECT * FROM laws WHERE public=1 OR ? ORDER BY id DESC',internal)
        return jsonify([dict(r) if internal else {k:v for k,v in r.items() if k!='cid'} for r in rows])
    require(g.biro)
    require(field('visibility') in ('Draf','Terbit'),400,'Pilih Draf atau Terbit.')
    public=int(field('visibility')=='Terbit')
    old=one('SELECT * FROM laws WHERE id=?',field('id')) if request.form.get('id') else None
    require(old or not request.form.get('id'),404,'Dokumen tidak ditemukan. Muat ulang daftar.')
    cid=old['cid'] if old else field('cid',False) or None
    if cid:
        row=case_for(cid)
        require(row['status']==done and row['flow']!='Persetujuan Mendagri')
        pdf=row['result']
    else:
        pdf=upload(required=not old) or old['pdf']
    kind,year,num=field('kind'),field('year'),field('number')
    require(kind in ['Perda','Pergub'] and year.isascii() and year.isdigit() and len(year)==4
            and 1900<=int(year)<=g.today.year,400,'Jenis atau tahun tidak sesuai.')
    values=(kind,num,int(year),field('title'),pdf,public)
    try:
        if old:
            sql('UPDATE laws SET kind=?,number=?,year=?,title=?,pdf=?,public=? WHERE id=?',*values,old['id'])
            lid=old['id']
        else:
            lid=one('INSERT INTO laws(cid,kind,number,year,title,pdf,public) VALUES(?,?,?,?,?,?,?) RETURNING id',cid,*values)['id']
        audit('law',lid,old,one('SELECT * FROM laws WHERE id=?',lid))
        snapshot(g.db,g.today.year)
        return jsonify(id=lid)
    except IntegrityError:
        abort(409,'Nomor peraturan atau pengajuan ini sudah diarsipkan.')


# An internal register belongs to the Biro, even if it references an OPD.
case_query="""SELECT cases.*, CASE WHEN cases.source='BIRO' THEN 'Register internal Biro'
        ELSE users.org END AS org, cases.source='BIRO' AS internal,
        (SELECT min(day) FROM events WHERE cid=cases.id) AS created
        FROM cases LEFT JOIN users ON cases.created_by=users.login"""
stopped='Tidak dilanjutkan'


def case_for(cid):
    require(g.user)
    row=one(case_query+' WHERE cases.id=?',cid)
    require(row,404,'Pengajuan tidak ditemukan.')
    require(g.biro or (row['applicant_profile_id']==g.user['profile_id'] and not row['internal']))
    return row


@app.get('/pdf/<int:fid>')
def pdf(fid):
    if not one('SELECT 1 FROM laws WHERE pdf=? AND public=1',fid) and not g.biro:
        require(g.user and one("SELECT 1 FROM events JOIN cases ON cid=cases.id WHERE source='OPD' AND applicant_profile_id=? AND actor IN (SELECT login FROM users WHERE profile_id=cases.applicant_profile_id) AND action IN ('Draf awal','Kirim revisi') AND (pdf=? OR extra=?)",g.user["profile_id"],fid,fid))
    row=one('SELECT content FROM files WHERE id=?',fid)
    require(row,404,'Dokumen tidak ditemukan.')
    return send_file(BytesIO(row['content']),mimetype='application/pdf',download_name=f'SITAKEL-{fid}.pdf')


@app.route('/api/penataan',methods=['GET','POST'])
def cases():
    require(g.user)
    if request.method=='POST':
        kind=field('kind')
        require(kind in flows,400,'Jenis objek tidak valid.')
        title=field('title')
        applicant=None if g.biro else g.user['profile_id']
        raw=field('profile_id',False)
        target=None
        if raw:
            require(raw.isascii() and raw.isdigit() and len(raw)<=9,400,'Objek tidak valid.')
            target=one('SELECT id,title,kind,parent_id,public FROM profiles WHERE id=?',int(raw))
            require(target and target['kind']==kind,400,'Pilih profil sesuai jenis objek.')
            require(g.biro or target['id']==applicant or target['parent_id']==applicant)
        subject=target['title'] if target else field('subject_name',False)
        if not subject and not g.biro and kind=='Perangkat daerah':
            target={'id':applicant}
            subject=g.user['org']
        require(subject,400,'Isi nama objek penataan atau pilih profil yang sudah ada.')
        cid=one("""INSERT INTO cases(kind,title,summary,status,source,created_by,
                applicant_profile_id,profile_id,subject_name)
                VALUES(?,?,?,?,?,?,?,?,?) RETURNING id""",
                kind,title,field('summary'),pending,
                'BIRO' if g.biro else 'OPD',g.login,applicant,target and target['id'],subject)['id']
        sql('INSERT INTO events(cid,actor,day,action,pdf,extra) VALUES(?,?,?,?,?,?)',
            cid,g.login,g.today.isoformat(),'Draf awal',upload(),upload('extra',False))
        audit('case',cid,None,case_for(cid))
        return jsonify(id=cid)
    rows=sql('SELECT * FROM ('+case_query+') q WHERE ? OR (applicant_profile_id=? AND NOT internal) ORDER BY id DESC',g.biro,g.user['profile_id'])
    targets=sql('SELECT id,title,kind FROM profiles WHERE ? OR id=? OR parent_id=? ORDER BY title',
                g.biro,g.user['profile_id'],g.user['profile_id'])
    def visible(r):
        if g.biro:
            return dict(r)
        return dict(r,status=ready if r['approved'] else r['status'],step=0,flow=None,result=None)
    return jsonify(rows=[visible(r) for r in rows],targets=[dict(r) for r in targets],flows=flows if g.biro else {k:{} for k in flows})

@app.route('/api/penataan/<int:cid>',methods=['GET','POST'])
def detail(cid):
    row=case_for(cid)
    status,flow,step,result=[row[k] for k in ('status','flow','step','result')]
    choices=flows[row['kind']]
    stages=choices.get(flow,[])
    events=sql("""SELECT e.id,e.action,e.day,e.pdf,e.note,e.extra,e.actor,u.org AS sender,
        to_char(e.recorded_at AT TIME ZONE 'Asia/Jakarta','DD/MM/YYYY HH24:MI') AS recorded
        FROM events e JOIN users u ON u.login=e.actor WHERE cid=? ORDER BY e.id DESC""",cid).fetchall()
    if request.method=='GET':
        row['created']=min(e['day'] for e in events)
        if not g.biro:
            row.update(status=ready if row['approved'] else status,flow=None,step=0,result=None)
            events=[dict(e,note=e['note'].partition(' · ')[2] if e['action']=='Setujui draf' else e['note'])
                    for e in events if e['action'] in ('Draf awal','Kirim revisi','Minta perbaikan','Setujui draf') or (not row['approved'] and e['action']==stopped)]
            stages,choices=[],{}
        links=[]
        if g.biro and status==done and row['kind']=='UPTD' and not row['profile_id']:
            links=[dict(x) for x in sql("""SELECT u.id,u.title,p.title AS parent FROM profiles u
                JOIN profiles p ON u.parent_id=p.id WHERE u.kind='UPTD' AND p.kind='Perangkat daerah'
                AND (? OR u.parent_id=?) ORDER BY u.title""",row['internal'],row['applicant_profile_id'] or -1)]
        linked=one("SELECT title FROM profiles WHERE id=?",row['profile_id']) if g.biro and row['profile_id'] else None
        return jsonify(links=links,linked=linked and linked['title'],c=row,choices=choices,stages=stages,events=[dict(e) for e in events],
                       law=one('SELECT id FROM laws WHERE cid=?',cid) if g.biro else None)

    check_rev(row)
    action=field('action')
    note=field('note',False)
    day=g.today.isoformat()
    file=None
    if action=='Tautkan UPTD':
        require(g.biro)
        require(row['kind']=='UPTD' and status==done and not row['profile_id'],409,'Usulan belum selesai atau sudah ditautkan.')
        raw=field('profile_id')
        require(re.fullmatch('[0-9]{1,9}',raw),400,'Pilih profil UPTD.')
        target=one("""SELECT u.id,u.title,u.parent_id FROM profiles u JOIN profiles p ON p.id=u.parent_id
            WHERE u.kind='UPTD' AND p.kind='Perangkat daerah' AND u.id=?""",int(raw))
        require(target and (row['internal'] or target['parent_id']==row['applicant_profile_id']),400,'Profil atau induk UPTD tidak sesuai.')
        sql('UPDATE cases SET profile_id=?,rev=rev+1 WHERE id=?',target['id'],cid)
        sql('INSERT INTO events(cid,actor,day,action,note) VALUES(?,?,?,?,?)',cid,g.login,day,action,target['title'])
        audit('link_uptd',cid,row,case_for(cid))
        return jsonify(id=cid)
    if g.biro and action==stopped and status in (pending,fix,ready,printed,active):
        require(field('confirmed',False)=='yes',400,'Konfirmasikan penghentian usulan.')
        note=field('note')
        status=stopped
    elif status==fix and g.biro==row['internal'] and action=='Kirim revisi':
        file=upload()
        status=pending
    elif g.biro and status==pending and action=='Minta perbaikan':
        note=field('note')
        status=fix
    elif g.biro and status==pending and action=='Setujui draf':
        require(field('confirmed',False)=='yes',400,'Konfirmasikan persetujuan draf final terlebih dahulu.')
        flow=field('flow')
        require(flow in choices)
        status=ready
        sql('UPDATE cases SET approved=? WHERE id=?',next(e['pdf'] for e in events if e['action'] in ('Draf awal','Kirim revisi')),cid)
        note=flow+' · '+note
    elif g.biro and status in [ready,printed,active]:
        day=field('day')
        try:
            parsed=date.fromisoformat(day)
        except ValueError:
            abort(400,'Tanggal tidak valid.')
        require(events[0]['day']<=day<=g.today.isoformat() and parsed.isoformat()==day,400,'Periksa urutan tanggal.')
        if status==ready:
            require(action=='Catat pencetakan')
            status=printed
        else:
            require(action in ('Simpan catatan tahap','Simpan perkembangan'))
            require(step < len(stages) and field('stage') == stages[step], 409,
                    'Tahap tidak sesuai urutan. Muat ulang pengajuan untuk melihat tahap aktif.')
            note=field('note')
            complete=action=='Simpan perkembangan'
            file=upload(required=complete and step+1==len(stages))
            status=active
            if complete:
                action=stages[step]
                step+=1
                if step==len(stages):
                    status,result=done,file
            else:
                action='Proses · '+stages[step]
    else:
        abort(403)
    sql('UPDATE cases SET status=?,flow=?,step=?,result=?,rev=rev+1 WHERE id=?',status,flow,step,result,cid)
    sql('INSERT INTO events(cid,actor,day,action,note,pdf) VALUES(?,?,?,?,?,?)',cid,g.login,day,action,note,file)
    audit('case',cid,row,case_for(cid))
    return jsonify(id=cid)


@app.get('/api/evaluasi')
def evaluations():
    require(g.user)
    rows=sql("""SELECT '@'||p.id AS owner,p.title AS org,a.status,a.year,a.answers,
                (SELECT jsonb_agg(jsonb_build_object('checked',r.checked,'correction',r.correction))
                 FROM review_notes r WHERE r.assessment_id=a.id AND r.rev=a.rev) AS notes
                FROM assessments a JOIN profiles p ON p.id=a.profile_id
                WHERE ((? AND a.status!=?) OR a.profile_id=?) AND a.year=? ORDER BY p.title""",
             g.biro,draft,g.user['profile_id'],g.today.year)
    result=[]
    for row in rows:
        entry={k: row[k] for k in ('owner','org','status','year')}
        if g.biro and row['status']==review:
            answers=row['notes'] or json.loads(row['answers'])
            entry['progress']=dict(
                accepted=sum(x.get('checked')=='yes' and not x.get('correction') for x in answers),
                flagged=sum(bool(x.get('correction')) for x in answers),
                total=len(instrument))
        result.append(entry)
    return jsonify(result)

@app.route('/api/evaluasi/<owner>',methods=['GET','POST'])
def assessment(owner):
    require(g.user)
    if re.fullmatch('@[0-9]{1,9}',owner):
        pid=int(owner[1:])
    else:
        operator=one("SELECT profile_id FROM users WHERE login=? AND role='opd'",owner)
        require(operator and (g.biro or owner==g.login))
        pid=operator['profile_id']
    require(g.biro or pid==g.user['profile_id'])
    user=one("SELECT title AS org FROM profiles WHERE id=? AND kind='Perangkat daerah'",pid)
    require(user)
    year=g.today.year
    row=one('SELECT * FROM assessments WHERE profile_id=? AND year=? FOR SHARE',pid,year)
    aid=row and row['id']
    status=row['status'] if row else draft
    require(not g.biro or status!=draft)
    current_items=instrument
    if row and row['instrument_id']:
        if row['instrument_id']!=instrument_id:
            require(request.method=='GET',409,'Versi instrumen berubah. Hubungi Biro sebelum melanjutkan.')
            current_items=load_instrument(g.db,row['instrument_id'])
        answers=read_items(g.db,aid)
        require(len(answers)==len(current_items)==11,409,'Detail penilaian belum lengkap. Hubungi Biro.')
    elif row:
        answers=json.loads(row['answers'])
        require(len(answers)==11,409,'Format penilaian lama perlu ditinjau.')
    else:
        answers=[dict(level='',link='',note='',correction='') for _ in instrument]
    rev=row['rev'] if row else 0
    checks={}
    if aid and g.biro:
        checks={r['variable_no']:dict(r) for r in sql("""SELECT variable_no,checked,correction,reviewer,
                to_char(reviewed_at AT TIME ZONE 'Asia/Jakarta','DD/MM/YYYY HH24:MI') AS reviewed_at
                FROM review_notes WHERE assessment_id=? AND rev=?""",aid,rev)}
        for i,a in enumerate(answers,1):
            if i in checks:
                a.update({k:v for k,v in checks[i].items() if k!='variable_no' and v is not None})
    if request.method=='GET':
        history=sql('SELECT day,status,actor,answers FROM decisions WHERE assessment_id=? ORDER BY id DESC',aid).fetchall()
        records=[]
        for h in history:
            corrections=[dict(index=i,note=a['correction']) for i,a in enumerate(json.loads(h['answers']))
                         if a.get('correction')] if h['status']==fix else []
            records.append(dict(day=h['day'],status=h['status'],actor=h['actor'],corrections=corrections))
        return jsonify(org=user['org'],answers=answers,items=current_items,status=status,rev=rev,
                       history=records,reviewSaved=bool(checks))

    check_rev({'rev':rev})
    action=field('action')
    if g.biro:
        require(status==review and action in ('Minta perbaikan','Verifikasi','Simpan pemeriksaan'))
        for i,a in enumerate(answers):
            if f'checked{i}' in request.form or f'correction{i}' in request.form:
                a['correction']=field(f'correction{i}',False)
                a['checked']='no' if a['correction'] else field(f'checked{i}',False)
            require(a.get('checked','') in ('yes','no',''),400,'Status pemeriksaan tidak valid.')
        # Old unversioned records acquire item rows only after an explicit review.
        if not row['instrument_id']:
            sql('UPDATE assessments SET instrument_id=? WHERE id=?',instrument_id,aid)
            save_items(g.db,aid,instrument_id,json.loads(row['answers']))
        for n,a in enumerate(answers,1):
            old=checks.get(n,{})
            value=(a.get('checked',''),a['correction'])
            if value!=(old.get('checked',''),old.get('correction','')):
                old_state=dict(checked=old.get('checked',''),correction=old.get('correction',''),reviewer=old.get('reviewer'))
                sql("""INSERT INTO review_notes(assessment_id,variable_no,checked,correction,reviewer,reviewed_at,rev)
                    VALUES(?,?,?,?,?,clock_timestamp(),?) ON CONFLICT(assessment_id,variable_no) DO UPDATE
                    SET checked=excluded.checked,correction=excluded.correction,reviewer=excluded.reviewer,
                        reviewed_at=excluded.reviewed_at,rev=excluded.rev""",aid,n,*value,g.login,rev+1)
                audit('review_item',f'{aid}/{n}',old_state,dict(checked=value[0],correction=value[1],reviewer=g.login,rev=rev+1))
                a['reviewer']=g.login
            a.pop('reviewed_at',None)
        sql('UPDATE review_notes SET rev=? WHERE assessment_id=?',rev+1,aid)
        if action=='Simpan pemeriksaan':
            sql('UPDATE assessments SET rev=rev+1 WHERE id=?',aid)
            audit('review',aid,dict(rev=rev),dict(rev=rev+1,status=status))
            for item in sql("""SELECT variable_no,reviewer,
                    to_char(reviewed_at AT TIME ZONE 'Asia/Jakarta','DD/MM/YYYY HH24:MI') AS stamp
                    FROM review_notes WHERE assessment_id=? AND reviewer IS NOT NULL""",aid):
                answers[item['variable_no']-1].update(reviewer=item['reviewer'],reviewed_at=item['stamp'])
            return jsonify(status=status,rev=rev+1,answers=answers)
        if action=='Verifikasi':
            require(all(a.get('checked')=='yes' for a in answers),400,'Periksa dan tandai semua variabel sebelum verifikasi.')
        marked=any(a['correction'] for a in answers)
        require(marked==(action=='Minta perbaikan'),400,'Isi catatan pada variabel yang perlu diperbaiki. Kosongkan semua catatan untuk verifikasi.')
        status=fix if marked else verified
    else:
        require(status in (draft,fix) and action in ('Simpan draf','Kirim ulang' if status==fix else 'Kirim penilaian'))
        for i,a in enumerate(answers):
            if status==fix and not a['correction']:
                continue
            level=field(f'level{i}',False)
            link=field(f'link{i}',False)
            require(level in ('','1','2','3','4','5'))
            if link:
                try:
                    url=urlsplit(link)
                    valid=(url.scheme in ('http','https') and url.hostname and not any(ch.isspace() for ch in link)
                           and (url.port is None or 0 < url.port <= 65535))
                except ValueError:
                    valid=False
                require(valid,400,f'Tautan variabel {i+1} tidak valid.')
            a.update(level=level,link=link,note=field(f'note{i}',False),checked='')
            if action!='Simpan draf':
                require(level and (link or not instrument[i]['levels'][int(level)-1]['requires_link']),
                        400,f'Lengkapi tingkat dan bukti variabel {i+1}. Kembali untuk melengkapi isian.')
                if status==fix:
                    sql('DELETE FROM review_notes WHERE assessment_id=? AND variable_no=?',aid,i+1)
                a['correction']=''
        if aid:
            sql('UPDATE review_notes SET rev=? WHERE assessment_id=?',rev+1,aid)
        if action!='Simpan draf':
            status=review
    selected_rule=(row or {}).get('rule_version') or rule_version
    rule=one('SELECT * FROM assessment_rules WHERE instrument_id=? AND version=?',instrument_id,selected_rule)
    require(rule and rule['engine_version']==VERSION and selected_rule==rule_version and digest([VERSION,rule['parameters']])==selected_rule,
            409,'Versi aturan berubah atau tidak tersedia. Hubungi Biro.')
    data=json.dumps(answers,ensure_ascii=False)
    # Preserve the JSON compatibility snapshot used by reports and legacy exports.
    aid=one("""INSERT INTO assessments(profile_id,year,status,answers,rev,instrument_id,rule_version)
        VALUES(?,?,?,?,?,?,?) ON CONFLICT(profile_id,year) DO UPDATE SET status=excluded.status,
        answers=excluded.answers,rev=excluded.rev,instrument_id=excluded.instrument_id,rule_version=excluded.rule_version
        RETURNING id""",pid,year,status,data,rev+1,instrument_id,selected_rule)['id']
    save_items(g.db,aid,instrument_id,answers)
    if action!='Simpan draf':
        decision=one('INSERT INTO decisions(assessment_id,day,actor,status,answers) VALUES(?,?,?,?,?) RETURNING id',
            aid,g.today.isoformat(),g.login,status,data)['id']
    audit('assessment',f'{year}/opd-{pid}',dict(status=row['status'] if row else None,rev=rev),
          dict(status=status,rev=rev+1,action=action))
    if status==verified:
        ref=calculation_reference(year,instrument_id,selected_rule)
        if ref:
            record_result(aid,decision,year,ref)
    return jsonify(status=status,rev=rev+1)

def new_password():
    value=request.form.get('new_password','')
    require(12<=len(value)<=128 and value==value.strip(),400,
            'Gunakan 12–128 karakter tanpa spasi di awal atau akhir.')
    require(value==request.form.get('confirm_password'),400,'Konfirmasi kata sandi berbeda.')
    return value


@app.post('/api/password')
def change_password():
    require(g.user)
    old=one('SELECT password FROM users WHERE login=?',g.login)['password']
    require(check_password_hash(old,request.form.get('current_password','')),400,'Kata sandi saat ini salah.')
    password=new_password()
    require(not check_password_hash(old,password),400,'Pilih kata sandi baru.')
    sql('UPDATE users SET password=?,must_change=false,account_rev=account_rev+1 WHERE login=?',
        generate_password_hash(password),g.login)
    sql('DELETE FROM sessions WHERE login=?',g.login)
    audit('account',g.login,None,dict(action='change_password'))
    session.clear()
    return jsonify(ok=True)


@app.route('/api/accounts',methods=['GET','POST'])
def accounts():
    require(g.biro and g.user['manage_accounts'])
    admin=one('SELECT password FROM users WHERE login=?',g.login)
    if not os.getenv('DATABASE_URL'):
        require(not check_password_hash(admin['password'],'biro-lokal26'),403,
                'Ganti kata sandi bawaan melalui menu Akun sebelum mengelola pengguna.')
    columns='login,org,role,active,profile_id,manage_accounts,must_change,account_rev'
    if request.method=='GET':
        rows=sql('SELECT '+columns+' FROM users ORDER BY role,org,login')
        free=sql("""SELECT id,title FROM profiles p WHERE kind='Perangkat daerah'
            AND NOT EXISTS(SELECT 1 FROM users WHERE profile_id=p.id AND active) ORDER BY title""")
        return jsonify(rows=[dict(x) for x in rows],profiles=[dict(x) for x in free])
    action=field('action')
    login=field('login')
    before=one('SELECT '+columns+' FROM users WHERE login=?',login)
    if action=='create':
        role=field('role')
        require(re.fullmatch(r'[a-z][a-z0-9._-]{2,39}',login) and role in ('opd','biro'),
                400,'Nama akun harus 3–40 karakter, diawali huruf kecil dan tanpa spasi.')
        require(not one('SELECT 1 FROM users WHERE lower(login)=lower(?)',login),409,'Nama akun sudah dipakai.')
        org='Biro Organisasi'
        pid=None
        if role=='opd':
            raw=field('profile_id')
            require(raw.isascii() and raw.isdigit() and len(raw)<=9,400,'Pilih OPD.')
            pid=int(raw)
            profile=one("SELECT title FROM profiles WHERE id=? AND kind='Perangkat daerah'",pid)
            require(profile,400,'Profil OPD tidak tersedia.')
            require(not one('SELECT 1 FROM users WHERE profile_id=? AND active',pid),409,
                    'OPD sudah memiliki akun. Aktifkan kembali atau atur ulang aksesnya.')
            org=profile['title']
        sql("""INSERT INTO users(login,password,org,role,profile_id,must_change)
            VALUES(?,?,?,?,?,true)""",login,generate_password_hash(new_password()),org,role,pid)
    else:
        require(before and login!=g.login and not before['manage_accounts'])
        require(field('rev')==str(before['account_rev']),409,'Data akun berubah. Buka ulang menu Akun.')
        if action=='reset':
            sql('UPDATE users SET password=?,must_change=true,account_rev=account_rev+1 WHERE login=?',
                generate_password_hash(new_password()),login)
        else:
            require(action in ('activate','deactivate'),400,'Tindakan tidak valid.')
            if action=='activate' and before['role']=='opd':
                require(not one('SELECT 1 FROM users WHERE profile_id=? AND active AND login<>?',before['profile_id'],login),
                        409,'OPD ini sudah memiliki operator aktif.')
            sql('UPDATE users SET active=?,account_rev=account_rev+1 WHERE login=?',action=='activate',login)
        sql('DELETE FROM sessions WHERE login=?',login)
    audit('account',login,before,one('SELECT '+columns+' FROM users WHERE login=?',login))
    return jsonify(ok=True)
