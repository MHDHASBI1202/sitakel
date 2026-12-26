"""Internal reproducibility snapshots. Public APIs always read the live tables."""
import hashlib
import json
from sqlalchemy import text

INDEX_VERSION = 'public-v22'
PROFILE_SELECT = """SELECT u.id,u.title,u.kind,u.address,u.duties,u.basis,u.public,
    p.title AS parent,p.id AS parent_id FROM profiles u
    LEFT JOIN profiles p ON p.id=u.parent_id AND p.kind='Perangkat daerah'
    WHERE u.public=1 AND (u.kind='Perangkat daerah' OR p.public=1)"""
LAW_SELECT = "SELECT id,title,kind,number,year,pdf FROM laws WHERE public=1"
# One database statement gives a consistent view even during a publication change.
CATALOG = text("""SELECT coalesce(jsonb_agg(to_jsonb(t) ORDER BY t.id),'[]') AS items
    FROM (""" + LAW_SELECT + """) t
    UNION ALL
    SELECT coalesce(jsonb_agg(to_jsonb(u) ORDER BY u.id DESC),'[]')
    FROM (""" + PROFILE_SELECT + """) u""")

def public_rows(db):
    return [row for group in db.execute(CATALOG).scalars() for row in group]

def snapshot(db, year):
    rows = public_rows(db)
    data = json.dumps(rows, sort_keys=True, ensure_ascii=False, separators=(',',':'))
    digest = hashlib.sha256(data.encode()).hexdigest()
    db.execute(text("""INSERT INTO catalog_history(period,version,digest,items)
        SELECT :year,:version,:digest,CAST(:data AS jsonb)
        WHERE NOT EXISTS (SELECT 1 FROM
          (SELECT digest,version FROM catalog_history WHERE period=:year ORDER BY id DESC LIMIT 1) last_state
          WHERE digest=:digest AND version=:version)"""),
        dict(year=year,version=INDEX_VERSION,digest=digest,data=data))
    return digest
