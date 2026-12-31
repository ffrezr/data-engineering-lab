-- Post 1.2. Three invented runners in the Berlin Linden Half, on October 4, 2026.
-- The race started at 08:00 UTC, 10:00 in Berlin. Bibs 7 and 42 already finished, and the mat
-- read bib 7 twice.
\set QUIET on
SET client_min_messages = warning;
DROP TABLE IF EXISTS chip_readings, bibs;

CREATE TABLE bibs (
    bib        int PRIMARY KEY,
    full_name  text NOT NULL
);

INSERT INTO bibs VALUES (7, 'Hugo Tazi'), (42, 'Amina Klein'), (118, 'Kenji Morales');

CREATE TABLE chip_readings (
    reading_id  int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    bib         int NOT NULL REFERENCES bibs,
    checkpoint  text NOT NULL,
    read_at     timestamptz NOT NULL
);

INSERT INTO chip_readings (bib, checkpoint, read_at) VALUES
    (7,   'start',  '2026-10-04 08:00:02+00'),
    (42,  'start',  '2026-10-04 08:00:03+00'),
    (118, 'start',  '2026-10-04 08:00:11+00'),
    (118, '10 km',  '2026-10-04 08:34:02+00'),
    (42,  '10 km',  '2026-10-04 08:34:10+00'),
    (7,   '10 km',  '2026-10-04 08:35:20+00'),
    (42,  'finish', '2026-10-04 09:13:41+00'),
    (7,   'finish', '2026-10-04 09:14:27+00'),
    (7,   'finish', '2026-10-04 09:14:28+00');

\echo Ready: 9 readings, 3 runners
