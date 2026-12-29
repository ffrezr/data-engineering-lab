-- The exercise of post 2.1: an index that has both columns of the question, so PostgreSQL
-- doesn't need to open the table.
CREATE INDEX IF NOT EXISTS readings_km_split ON readings (km) INCLUDE (split_seconds);
VACUUM readings;
SELECT pg_size_pretty(pg_relation_size('readings_km_split')) AS size_of_the_index;

-- With the normal settings, PostgreSQL still prefers to read the whole table
EXPLAIN (COSTS OFF)
SELECT km, round(avg(split_seconds), 1) AS seconds FROM readings GROUP BY km ORDER BY km;
\timing on
SELECT km, round(avg(split_seconds), 1) AS seconds FROM readings GROUP BY km ORDER BY km;
\timing off

-- By default it supposes that a page out of order costs four times as much as the next one.
-- This table fits in memory, where they cost almost the same. It only changes for this session
SET random_page_cost = 1.1;
EXPLAIN (COSTS OFF)
SELECT km, round(avg(split_seconds), 1) AS seconds FROM readings GROUP BY km ORDER BY km;
\timing on
SELECT km, round(avg(split_seconds), 1) AS seconds FROM readings GROUP BY km ORDER BY km;
\timing off
