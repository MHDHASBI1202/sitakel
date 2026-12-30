-- Rancangan opsional PostgreSQL. Belum dimuat oleh backend/api.py.
-- Prasyarat: 001.sql, model Profile, relasi parent_id dan 002.sql.
-- Satu baris penugasan untuk satu pemeriksa dan satu penilaian tahunan.
CREATE TABLE team_assignments (
    owner text NOT NULL,
    year integer NOT NULL,
    reviewer text NOT NULL REFERENCES users(login),
    assigned_by text NOT NULL REFERENCES users(login),
    assigned_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    ended_at timestamptz,
    PRIMARY KEY (owner, year, reviewer),
    FOREIGN KEY (owner, year) REFERENCES assessments(owner, year),
    CHECK (owner <> reviewer),
    CHECK (ended_at IS NULL OR ended_at >= assigned_at)
);

CREATE INDEX team_inbox ON team_assignments(reviewer, year) WHERE ended_at IS NULL;

-- Kejadian pemeriksaan disimpan berurutan. Revisi teknis asesmen bisa
-- bertambah berkali-kali dalam satu pengiriman. submission_id mengacu
-- ke baris decisions saat OPD mengirim atau mengirim ulang penilaian.
ALTER TABLE decisions ADD CONSTRAINT decisions_submission_key UNIQUE (id, owner, year);
CREATE TABLE variable_reviews (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    owner text NOT NULL,
    year integer NOT NULL,
    reviewer text NOT NULL,
    submission_id integer NOT NULL,
    variable_no smallint NOT NULL CHECK (variable_no BETWEEN 1 AND 11),
    assessment_rev integer NOT NULL CHECK (assessment_rev > 0),
    outcome text NOT NULL CHECK (outcome IN ('sesuai','perlu_perbaikan','dibatalkan')),
    note text,
    recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    FOREIGN KEY (owner, year, reviewer) REFERENCES team_assignments(owner, year, reviewer),
    FOREIGN KEY (submission_id, owner, year) REFERENCES decisions(id, owner, year),
    CHECK (outcome = 'sesuai' OR nullif(btrim(note),'') IS NOT NULL),
    UNIQUE (submission_id, reviewer, variable_no, assessment_rev)
);

CREATE INDEX variable_reviews_latest ON variable_reviews
    (submission_id, variable_no, reviewer, id DESC);

CREATE VIEW latest_variable_reviews AS
SELECT DISTINCT ON (submission_id, variable_no, reviewer)
    submission_id, owner, year, variable_no, reviewer, outcome, note, recorded_at, assessment_rev
FROM variable_reviews
ORDER BY submission_id, variable_no, reviewer, id DESC;
