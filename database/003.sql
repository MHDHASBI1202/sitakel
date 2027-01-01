-- Additive migration. NULL instrument_id preserves unversioned legacy records.
CREATE TABLE IF NOT EXISTS profile_laws (
    profile_id integer NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    law_id integer NOT NULL REFERENCES laws(id) ON DELETE RESTRICT,
    PRIMARY KEY (profile_id, law_id)
);
CREATE INDEX IF NOT EXISTS law_profiles ON profile_laws(law_id);
CREATE TABLE IF NOT EXISTS instruments (
    id text PRIMARY KEY,
    created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS variables (
    instrument_id text REFERENCES instruments(id),
    variable_no smallint CHECK (variable_no BETWEEN 1 AND 11),
    name text NOT NULL,
    PRIMARY KEY (instrument_id, variable_no)
);
CREATE TABLE IF NOT EXISTS indicators (
    instrument_id text,
    variable_no smallint,
    level smallint CHECK (level BETWEEN 1 AND 5),
    criterion text NOT NULL,
    evidence text NOT NULL,
    requires_link boolean NOT NULL,
    PRIMARY KEY (instrument_id, variable_no, level),
    FOREIGN KEY (instrument_id, variable_no) REFERENCES variables
);
ALTER TABLE assessments ADD COLUMN IF NOT EXISTS instrument_id text REFERENCES instruments(id);
CREATE UNIQUE INDEX IF NOT EXISTS assessment_version ON assessments(owner,year,instrument_id);
CREATE TABLE IF NOT EXISTS assessment_items (
    owner text NOT NULL,
    year integer NOT NULL,
    instrument_id text NOT NULL,
    variable_no smallint NOT NULL,
    level smallint,
    link text NOT NULL DEFAULT '',
    note text NOT NULL DEFAULT '',
    checked text NOT NULL DEFAULT '' CHECK (checked IN ('','yes','no')),
    correction text NOT NULL DEFAULT '',
    PRIMARY KEY (owner,year,variable_no),
    FOREIGN KEY (owner,year,instrument_id) REFERENCES assessments(owner,year,instrument_id) ON DELETE CASCADE,
    FOREIGN KEY (instrument_id,variable_no) REFERENCES variables,
    FOREIGN KEY (instrument_id,variable_no,level) REFERENCES indicators
);
