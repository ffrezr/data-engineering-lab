-- Post 2.1. Every reading of the last 250 races: 4,000 runners and 10 mats, one for each kilometer.
-- Nothing here is random, so the ten million rows are the same on every computer.
CREATE OR REPLACE TABLE readings AS
WITH crossings AS (
    SELECT
        n,
        n // 40000 + 1 AS race_id,
        n // 10 % 4000 AS start_place,
        n % 10 + 1 AS km,
        (race_id * 7919 + start_place * 31) % 200000 + 1 AS runner_id,
        240 + runner_id * 7907 % 181 AS pace,  -- seconds for each kilometer
        n * 48271 % 101 / 10 - 5 AS luck
    FROM range(10_000_000) AS numbers(n)
),
timed AS (
    SELECT
        *,
        -- Races start on Sundays at 08:00, and it takes six minutes until everyone crosses the line.
        -- Nobody keeps their pace: every kilometer takes two seconds more than the one before
        TIMESTAMPTZ '2022-01-02 08:00:00+00'
            + to_days(7 * (race_id - 1)::integer)
            + to_milliseconds((1000 * (start_place * 0.09 + km * pace + km * (km + 1) + luck))::bigint) AS read_at
    FROM crossings
)
SELECT
    row_number() OVER (ORDER BY read_at, runner_id) AS reading_id,
    race_id::integer AS race_id,
    runner_id::integer AS runner_id,
    'E2801160' || lpad(to_hex(runner_id * 2654435761 % 4294967296), 16, '0') AS chip,
    km::smallint AS km,
    read_at,
    (pace + 2 * km + luck)::decimal(6, 1) AS split_seconds,
    (-45 - n * 7 % 30)::smallint AS signal
FROM timed
ORDER BY reading_id;
