"""Version the local instrument and keep immutable decision snapshots separate."""
from hashlib import sha256
import json
from sqlalchemy import text


def register(db, items):
    if len(items) != 11 or any(len(v['levels']) != 5 for v in items):
        raise ValueError('Instrumen harus memiliki 11 variabel dengan 5 tingkat.')
    version = sha256(json.dumps(items, sort_keys=True).encode()).hexdigest()
    created = db.execute(text("""INSERT INTO instruments(id) VALUES (:id)
        ON CONFLICT DO NOTHING RETURNING id"""), {'id': version}).scalar()
    if created:
        db.execute(text("""INSERT INTO variables(instrument_id,variable_no,name)
            VALUES (:id,:n,:name)"""), [
                dict(id=version, n=n, name=v['name']) for n,v in enumerate(items,1)])
        db.execute(text("""INSERT INTO indicators
            (instrument_id,variable_no,level,criterion,evidence,requires_link)
            VALUES (:id,:n,:level,:indicator,:evidence,:requires_link)"""), [
                dict(id=version, n=n, level=k, **entry)
                for n,v in enumerate(items,1) for k,entry in enumerate(v['levels'],1)])
    # Refuse to silently use an edited or incomplete database catalog.
    if load_instrument(db, version) != items:
        raise ValueError('Isi instrumen PostgreSQL berbeda dari versi yang terdaftar.')
    return version


def load_instrument(db, version):
    rows = db.execute(text("""SELECT v.variable_no,v.name,i.criterion,i.evidence,i.requires_link
        FROM variables v JOIN indicators i USING(instrument_id,variable_no)
        WHERE v.instrument_id=:version ORDER BY v.variable_no,i.level"""), dict(version=version))
    items = {}
    for n,name,criterion,evidence,required in rows:
        item = items.setdefault(n, dict(name=name, levels=[]))
        item['levels'].append(dict(indicator=criterion,evidence=evidence,requires_link=required))
    return list(items.values())


def save_items(db, owner, year, version, answers):
    if len(answers) != 11:
        raise ValueError('Jumlah jawaban tidak sesuai instrumen.')
    db.execute(text("""INSERT INTO assessment_items
        (owner,year,instrument_id,variable_no,level,link,note,checked,correction)
        VALUES (:owner,:year,:version,:n,:level,:link,:note,:checked,:correction)
        ON CONFLICT(owner,year,variable_no) DO UPDATE SET
        level=excluded.level, link=excluded.link, note=excluded.note,
        checked=excluded.checked, correction=excluded.correction"""), [
        dict(owner=owner,year=year,version=version,n=n,level=int(a['level']) if a.get('level') else None,
             link=a.get('link',''),note=a.get('note',''),checked=a.get('checked',''),
             correction=a.get('correction','')) for n,a in enumerate(answers,1)])


def read_items(db, owner, year):
    return [dict(row) for row in db.execute(text("""SELECT coalesce(level::text,'') AS level,
        link,note,checked,correction FROM assessment_items
        WHERE owner=:owner AND year=:year ORDER BY variable_no"""),
        dict(owner=owner,year=year)).mappings()]
