-- Run inside the startup transaction, after 004. Fail closed on orphan rows.
ALTER TABLE assessments ADD COLUMN id bigserial, ADD COLUMN profile_id integer REFERENCES profiles(id);
UPDATE assessments a SET profile_id=u.profile_id FROM users u WHERE a.owner=u.login AND u.role='opd';
ALTER TABLE assessments ALTER COLUMN profile_id SET NOT NULL,
 ADD UNIQUE(profile_id,year), ADD UNIQUE(id,instrument_id), ADD UNIQUE(id,instrument_id,rule_version);

ALTER TABLE decisions ADD COLUMN assessment_id bigint, ADD COLUMN recorded_at timestamptz;
ALTER TABLE decisions ALTER COLUMN recorded_at SET DEFAULT clock_timestamp();
UPDATE decisions d SET assessment_id=a.id FROM assessments a WHERE (d.owner,d.year)=(a.owner,a.year);
ALTER TABLE decisions ALTER COLUMN assessment_id SET NOT NULL,
 ADD UNIQUE(id,assessment_id,status), ADD FOREIGN KEY(actor) REFERENCES users(login);

INSERT INTO audit(actor,object_type,object_id,after_data)
 SELECT 'migration-005','legacy_result',decision_id::text,to_jsonb(r) FROM assessment_results r;
ALTER TABLE assessment_results ADD COLUMN assessment_id bigint, ADD COLUMN finalized_at timestamptz;
UPDATE assessment_results r SET assessment_id=a.id FROM assessments a WHERE (r.owner,r.year)=(a.owner,a.year);
ALTER TABLE assessment_results ALTER COLUMN assessment_id SET NOT NULL,
 DROP COLUMN owner, DROP COLUMN year,
 ADD FOREIGN KEY(decision_id,assessment_id,status) REFERENCES decisions(id,assessment_id,status),
 ADD FOREIGN KEY(assessment_id,instrument_id,rule_version) REFERENCES assessments(id,instrument_id,rule_version);
CREATE INDEX result_by_assessment ON assessment_results(assessment_id,decision_id);

ALTER TABLE assessment_items ADD COLUMN assessment_id bigint;
UPDATE assessment_items i SET assessment_id=a.id FROM assessments a WHERE (i.owner,i.year)=(a.owner,a.year);
ALTER TABLE assessment_items ALTER COLUMN assessment_id SET NOT NULL,
 DROP COLUMN owner, DROP COLUMN year,
 ADD FOREIGN KEY(assessment_id,instrument_id) REFERENCES assessments(id,instrument_id) ON DELETE CASCADE;
ALTER TABLE assessment_items ADD PRIMARY KEY(assessment_id,variable_no);

-- Preserve the old package and its last saver separately from item attribution.
INSERT INTO audit(actor,object_type,object_id,after_data)
 SELECT reviewer,'legacy_review',owner||'/'||year,to_jsonb(r) FROM review_notes r;
ALTER TABLE review_notes RENAME TO review_packages_004;
CREATE TABLE review_notes (
 assessment_id bigint NOT NULL, variable_no smallint NOT NULL,
 checked text NOT NULL CHECK(checked IN ('','yes','no')), correction text NOT NULL,
 reviewer text REFERENCES users(login), reviewed_at timestamptz,
 rev integer NOT NULL, PRIMARY KEY(assessment_id,variable_no),
 FOREIGN KEY(assessment_id,variable_no) REFERENCES assessment_items(assessment_id,variable_no)
);
INSERT INTO review_notes(assessment_id,variable_no,checked,correction,rev)
 SELECT a.id,n.pos,coalesce(n.val->>'checked',''),coalesce(n.val->>'correction',''),r.rev
 FROM review_packages_004 r JOIN assessments a USING(owner,year)
 CROSS JOIN LATERAL jsonb_array_elements(r.notes) WITH ORDINALITY n(val,pos)
 WHERE r.rev=a.rev AND a.instrument_id IS NOT NULL;
UPDATE assessments a SET answers=(SELECT jsonb_agg(x.v || (r.notes->(x.i::integer-1)) ORDER BY x.i)::text
 FROM jsonb_array_elements(a.answers::jsonb) WITH ORDINALITY x(v,i))
 FROM review_packages_004 r WHERE a.owner=r.owner AND a.year=r.year AND a.rev=r.rev AND a.instrument_id IS NULL;
DROP TABLE review_packages_004;

ALTER TABLE decisions DROP COLUMN owner, DROP COLUMN year;
CREATE INDEX decision_history ON decisions(assessment_id,id);
ALTER TABLE assessments RENAME COLUMN owner TO original_login;
ALTER TABLE assessments DROP CONSTRAINT assessments_pkey, DROP CONSTRAINT assessments_owner_fkey,
 DROP CONSTRAINT assessment_rule_identity, ALTER COLUMN original_login DROP NOT NULL;
DROP INDEX assessment_version;
ALTER TABLE assessments ADD PRIMARY KEY(id);
ALTER TABLE decisions ADD FOREIGN KEY(assessment_id) REFERENCES assessments(id);

ALTER TABLE cases DROP COLUMN owner;
ALTER TABLE cases ADD CONSTRAINT case_source_profile CHECK(
 (source='OPD' AND applicant_profile_id IS NOT NULL) OR (source='BIRO' AND applicant_profile_id IS NULL));
CREATE INDEX cases_by_opd ON cases(applicant_profile_id,id);
DROP INDEX one_operator_per_profile;
CREATE UNIQUE INDEX one_active_operator_per_profile ON users(profile_id) WHERE role='opd' AND active;
