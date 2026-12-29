-- One row per runner. The mat can read a chip more than once, so only the first reading counts.
CREATE OR REPLACE TABLE results AS
SELECT
    bib,
    full_name,
    min(read_at) FILTER (checkpoint = 'finish') AS finished_at,
    finished_at - min(read_at) FILTER (checkpoint = 'start') AS net_time
FROM 'readings.csv'
GROUP BY bib, full_name
HAVING finished_at IS NOT NULL;
