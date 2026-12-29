-- Post 1.3. The results of two invented races, as the race company's app keeps them.
\set QUIET on
SET client_min_messages = warning;
DROP TABLE IF EXISTS finishers;

CREATE TABLE finishers (
    race             text NOT NULL,
    bib              int NOT NULL,
    full_name        text NOT NULL,
    emergency_phone  text NOT NULL,
    seconds          int,             -- empty until the finish mat sends the reading
    PRIMARY KEY (race, bib)
);

INSERT INTO finishers VALUES
    ('Mumbai First Light 10K',      11, 'Priya Weber',    '555-0111', 2352),
    ('Mumbai First Light 10K',      23, 'Tomas Shah',     '555-0123', 2418),
    ('Mumbai First Light 10K',      35, 'Lena Kato',      '555-0135', NULL),
    ('Mumbai First Light 10K',      48, 'Omar Rojas',     '555-0148', 2967),
    ('Casablanca Lighthouse Half',   7, 'Hugo Tazi',      '555-0107', 4465),
    ('Casablanca Lighthouse Half',  42, 'Amina Klein',    '555-0142', 4418),
    ('Casablanca Lighthouse Half', 118, 'Kenji Morales',  '555-0118', 4367);

\echo Ready: 7 finishers in 2 races
