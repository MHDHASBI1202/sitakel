CREATE TABLE IF NOT EXISTS sessions(sid TEXT PRIMARY KEY,login TEXT REFERENCES users,expires TIMESTAMPTZ NOT NULL);
CREATE TABLE IF NOT EXISTS audit(id BIGSERIAL PRIMARY KEY,at_time TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),actor TEXT NOT NULL,object_type TEXT NOT NULL,object_id TEXT NOT NULL,before_data JSONB,after_data JSONB);
CREATE INDEX IF NOT EXISTS audit_lookup ON audit(object_type,object_id,id);
CREATE TABLE IF NOT EXISTS hits(category TEXT,object_id INTEGER,total BIGINT NOT NULL,PRIMARY KEY(category,object_id));
CREATE TABLE IF NOT EXISTS announcements(year INTEGER PRIMARY KEY,opened BOOLEAN NOT NULL DEFAULT false,signature TEXT);
ALTER TABLE cases ADD COLUMN IF NOT EXISTS approved INTEGER REFERENCES files;
UPDATE cases SET approved=(SELECT pdf FROM events WHERE cid=cases.id AND action IN ('Draf awal','Kirim revisi') ORDER BY id DESC LIMIT 1) WHERE flow IS NOT NULL AND approved IS NULL;
CREATE INDEX IF NOT EXISTS events_case ON events(cid,id);
CREATE INDEX IF NOT EXISTS decisions_owner ON decisions(owner,year,id);

ALTER TABLE users ADD COLUMN IF NOT EXISTS active BOOLEAN NOT NULL DEFAULT true;
ALTER TABLE events ADD COLUMN IF NOT EXISTS recorded_at TIMESTAMPTZ;
ALTER TABLE events ALTER COLUMN recorded_at SET DEFAULT clock_timestamp();
CREATE TABLE IF NOT EXISTS review_notes(
 owner TEXT REFERENCES users(login), year INTEGER, rev INTEGER NOT NULL,
 notes JSONB NOT NULL, reviewer TEXT NOT NULL, PRIMARY KEY(owner,year));
CREATE TABLE IF NOT EXISTS ranking_snapshots(
 year INTEGER PRIMARY KEY, signature TEXT NOT NULL, report JSONB NOT NULL,
 approval JSONB NOT NULL, published_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp());

CREATE TABLE IF NOT EXISTS catalog_history(
 id BIGSERIAL PRIMARY KEY,period INTEGER NOT NULL,version TEXT NOT NULL,
 digest TEXT NOT NULL,items JSONB NOT NULL,
 recorded_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp());
CREATE INDEX IF NOT EXISTS catalog_period ON catalog_history(period,id DESC);
