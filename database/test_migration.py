"""Exercise the 004 -> 005 transition without touching public data."""
import json
import secrets
from pathlib import Path

import psycopg
from database.local import local_url


def check():
    schema='migration_test_'+secrets.token_hex(8)
    with psycopg.connect(local_url().replace('+psycopg','')) as db:
        db.execute('CREATE SCHEMA '+schema)
        db.execute('SET LOCAL search_path TO '+schema)
        def apply(n):
            for stmt in Path(__file__).with_name(f'{n:03d}.sql').read_text(encoding='utf-8-sig').split(';'):
                if stmt.strip():
                    db.execute(stmt)
        apply(1)
        db.execute("CREATE TABLE profiles(id serial PRIMARY KEY,title text,kind text,public int,parent_id int REFERENCES profiles)")
        db.execute("INSERT INTO users VALUES ('test','-','Dinas','opd'),('biro','-','Biro','biro')")
        for n in (2,3,4):
            apply(n)
        db.execute("INSERT INTO instruments(id) VALUES('v1')")
        db.execute("INSERT INTO variables VALUES ('v1',1,'Var')")
        db.execute("INSERT INTO assessment_rules VALUES('v1','r1','{}','v1')")
        db.execute("INSERT INTO assessments VALUES('test',2025,'Menunggu verifikasi','[]',3,'v1','r1')")
        db.execute("INSERT INTO assessment_items(owner,year,instrument_id,variable_no) VALUES ('test',2025,'v1',1)")
        db.execute("INSERT INTO review_notes VALUES ('test',2025,3,%s,'biro')",
                   (json.dumps([dict(checked='no',correction='revisi')]),))
        db.execute("INSERT INTO assessments VALUES('test',2024,'Terverifikasi','[]',4,'v1','r1')")
        db.execute("INSERT INTO decisions(owner,year,actor,status,answers) VALUES ('test',2024,'biro','Terverifikasi','[]')")
        db.execute("INSERT INTO assessment_results(decision_id,owner,year,instrument_id,rule_version,score,final_level,explanation) VALUES(1,'test',2024,'v1','r1',30,2,'{}')")
        db.execute("INSERT INTO cases(owner,created_by,source,applicant_profile_id,subject_name) VALUES ('test','test','OPD',1,'Unit lama')")
        apply(5)
        assert db.execute("SELECT count(*),count(distinct profile_id) FROM assessments").fetchone()==(2,1)
        assert db.execute("SELECT correction,reviewer FROM review_notes").fetchone()==('revisi',None)
        assert db.execute("SELECT actor FROM audit WHERE object_type='legacy_review'").fetchone()==('biro',)
        assert db.execute("SELECT a.year,d.actor,r.score FROM assessment_results r JOIN decisions d ON r.decision_id=d.id JOIN assessments a ON d.assessment_id=a.id").fetchone()==(2024,'biro',30)
        assert db.execute("SELECT created_by,applicant_profile_id,subject_name FROM cases").fetchone()==('test',1,'Unit lama')
        db.rollback()
        print('OK migration 004 to 005, review package, historical result, case, rollback')


if __name__=='__main__':
    check()
