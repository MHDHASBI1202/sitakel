-- Applied once under the startup advisory lock. Keep previous history and sessions.
ALTER TABLE users ADD COLUMN profile_id integer REFERENCES profiles(id),
 ADD COLUMN manage_accounts boolean NOT NULL DEFAULT false CHECK (NOT manage_accounts OR role='biro'),
 ADD COLUMN must_change boolean NOT NULL DEFAULT false,
 ADD COLUMN account_rev integer NOT NULL DEFAULT 0;

-- Never publish inferred profiles. Refuse ambiguous or conflicting legacy mappings.
INSERT INTO profiles(title,kind,public)
SELECT DISTINCT btrim(u.org),'Perangkat daerah',0 FROM users u
WHERE u.role='opd' AND NOT EXISTS (
 SELECT 1 FROM profiles p WHERE lower(btrim(p.title))=lower(btrim(u.org)));
UPDATE users u SET profile_id=(SELECT id FROM profiles p
 WHERE p.kind='Perangkat daerah' AND lower(btrim(p.title))=lower(btrim(u.org)))
 WHERE role='opd';
ALTER TABLE users ADD CONSTRAINT opd_identity CHECK ((role='opd')=(profile_id IS NOT NULL)),
 ADD CONSTRAINT account_profile_pair UNIQUE(login,profile_id);
CREATE UNIQUE INDEX one_operator_per_profile ON users(profile_id) WHERE role='opd';
CREATE UNIQUE INDEX unique_account_login ON users(lower(login));

ALTER TABLE cases ADD COLUMN created_by text REFERENCES users(login),
 ADD COLUMN applicant_profile_id integer REFERENCES profiles(id),
 ADD COLUMN profile_id integer REFERENCES profiles(id),
 ADD COLUMN subject_name text,
 ADD COLUMN source text;
UPDATE cases c SET created_by=(SELECT actor FROM events WHERE cid=c.id AND action='Draf awal' ORDER BY id LIMIT 1),
 subject_name=coalesce(nullif(btrim(c.title),''),'Usulan lama #'||c.id);
UPDATE cases c SET source=CASE WHEN u.role='opd' AND c.created_by=c.owner THEN 'OPD' ELSE 'BIRO' END,
 applicant_profile_id=CASE WHEN u.role='opd' AND c.created_by=c.owner THEN u.profile_id END,
 profile_id=CASE WHEN c.kind='Perangkat daerah' THEN (SELECT profile_id FROM users WHERE login=c.owner) END
 FROM users u WHERE u.login=c.created_by;
UPDATE cases SET owner=NULL WHERE source='BIRO';
ALTER TABLE cases ALTER COLUMN created_by SET NOT NULL, ALTER COLUMN source SET NOT NULL,
 ALTER COLUMN subject_name SET NOT NULL,
 ADD CONSTRAINT subject_present CHECK (btrim(subject_name)<>''),
 ADD CONSTRAINT case_origin CHECK (
   (source='OPD' AND owner IS NOT NULL AND owner=created_by AND applicant_profile_id IS NOT NULL)
   OR (source='BIRO' AND owner IS NULL AND applicant_profile_id IS NULL)),
 ADD CONSTRAINT case_applicant FOREIGN KEY(owner,applicant_profile_id) REFERENCES users(login,profile_id);
CREATE INDEX case_profile ON cases(profile_id);
CREATE INDEX case_owner ON cases(owner,id);

CREATE TABLE assessment_rules (
 instrument_id text REFERENCES instruments(id),
 version text NOT NULL,
 parameters jsonb NOT NULL,
 engine_version text NOT NULL,
 approval_ref text, approved_at timestamptz,
 PRIMARY KEY(instrument_id,version),
 CHECK (approved_at IS NULL OR nullif(btrim(approval_ref),'') IS NOT NULL)
);
ALTER TABLE assessments ADD COLUMN rule_version text,
 ADD CONSTRAINT assessment_rule FOREIGN KEY(instrument_id,rule_version) REFERENCES assessment_rules,
 ADD CONSTRAINT assessment_rule_identity UNIQUE(owner,year,instrument_id,rule_version),
 ADD CONSTRAINT rule_has_instrument CHECK(rule_version IS NULL OR instrument_id IS NOT NULL);
ALTER TABLE decisions ADD CONSTRAINT result_decision UNIQUE(id,owner,year,status);
CREATE TABLE assessment_results (
 decision_id integer PRIMARY KEY, owner text NOT NULL, year integer NOT NULL,
 status text NOT NULL DEFAULT 'Terverifikasi' CHECK(status='Terverifikasi'),
 instrument_id text NOT NULL, rule_version text NOT NULL,
 score smallint NOT NULL CHECK(score BETWEEN 11 AND 55),
 final_level smallint NOT NULL CHECK(final_level BETWEEN 1 AND 5),
 explanation jsonb NOT NULL, calculated_at timestamptz NOT NULL DEFAULT now(),
 FOREIGN KEY(decision_id,owner,year,status) REFERENCES decisions(id,owner,year,status),
 FOREIGN KEY(owner,year,instrument_id,rule_version) REFERENCES assessments(owner,year,instrument_id,rule_version)
);
CREATE INDEX result_period ON assessment_results(year,owner,decision_id);
