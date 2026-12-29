-- The exercise of post 2.1: an index that has both columns of the question, so PostgreSQL
-- doesn't need to open the table.
CREATE INDEX IF NOT EXISTS readings_km_split ON readings (km) INCLUDE (split_seconds);
VACUUM readings;

EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, BUFFERS OFF)
SELECT km, round(avg(split_seconds), 1) AS seconds FROM readings GROUP BY km ORDER BY km;

SELECT pg_size_pretty(pg_relation_size('readings_km_split')) AS size_of_the_index;
