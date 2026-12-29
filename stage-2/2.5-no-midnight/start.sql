-- Post 2.5. Two invented night races and the registrations of the six races.
\set QUIET on
SET client_min_messages = warning;
SET TIME ZONE 'UTC';
DROP TABLE IF EXISTS night_race, sign_ups, cities;

-- The mats of this race write the time that the clock on the wall shows, with no time zone
CREATE TABLE night_race (
    city      text NOT NULL,
    bib       int NOT NULL,
    started   timestamp NOT NULL,
    finished  timestamp NOT NULL
);

-- Santiago, September 5, 2026. At midnight the clocks jump from 24:00 to 01:00
INSERT INTO night_race VALUES
    ('Santiago', 31, '2026-09-05 23:00:01', '2026-09-05 23:34:13'),
    ('Santiago', 14, '2026-09-05 23:00:02', '2026-09-05 23:41:07'),
    ('Santiago', 77, '2026-09-05 23:00:05', '2026-09-05 23:52:53'),
    ('Santiago', 52, '2026-09-05 23:00:09', '2026-09-05 23:58:40'),
    ('Santiago', 20, '2026-09-05 23:00:14', '2026-09-06 01:01:40'),
    ('Santiago', 88, '2026-09-05 23:00:20', '2026-09-06 01:07:29'),
    ('Santiago', 65, '2026-09-05 23:00:31', '2026-09-06 01:16:11');

-- Berlin, October 25, 2026. At 03:00 the clocks go back to 02:00, so that hour happens twice
INSERT INTO night_race VALUES
    ('Berlin', 5,  '2026-10-25 00:30:00', '2026-10-25 01:42:10'),
    ('Berlin', 9,  '2026-10-25 00:30:00', '2026-10-25 02:15:00'),
    ('Berlin', 12, '2026-10-25 00:30:00', '2026-10-25 02:15:00');

CREATE TABLE cities (
    city       text PRIMARY KEY,
    time_zone  text NOT NULL,
    closes_on  date NOT NULL  -- the last day to sign up, until midnight in that city
);

INSERT INTO cities VALUES
    ('Santiago',   'America/Santiago',  '2026-09-03'),
    ('Casablanca', 'Africa/Casablanca', '2026-10-01'),
    ('Chicago',    'America/Chicago',   '2026-10-15'),
    ('Berlin',     'Europe/Berlin',     '2026-10-22'),
    ('Mumbai',     'Asia/Kolkata',      '2026-11-12'),
    ('Tokyo',      'Asia/Tokyo',        '2026-11-26');

CREATE TABLE sign_ups (
    city        text NOT NULL REFERENCES cities,
    created_at  timestamptz NOT NULL
);

-- On the last day, two people sign up every hour, and forty in the last one. Nobody can after midnight.
-- These are the instants in UTC when midnight arrived in each city
INSERT INTO sign_ups
SELECT city, midnight - minutes * interval '1 minute'
FROM (VALUES
    ('Santiago',   timestamptz '2026-09-04 04:00:00+00'),
    ('Casablanca', timestamptz '2026-10-02 00:00:00+00'),
    ('Chicago',    timestamptz '2026-10-16 05:00:00+00'),
    ('Berlin',     timestamptz '2026-10-22 22:00:00+00'),
    ('Mumbai',     timestamptz '2026-11-12 18:30:00+00'),
    ('Tokyo',      timestamptz '2026-11-26 15:00:00+00')
) AS closing(city, midnight)
CROSS JOIN LATERAL (
    SELECT generate_series(1, 40) AS minutes
    UNION ALL
    SELECT generate_series(75, 1425, 30)
) AS every_so_often;

\echo Ready: two night races and the last day of sign-ups in six cities
