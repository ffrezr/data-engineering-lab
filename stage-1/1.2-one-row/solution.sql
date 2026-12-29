-- The exercise of post 1.2: who was ahead at 10 km? The answer was already in the readings,
-- so the source doesn't have to send anything again.
CREATE OR REPLACE TABLE results AS
SELECT
    bib,
    full_name,
    min(read_at) FILTER (checkpoint = '10 km') AS at_10_km,
    min(read_at) FILTER (checkpoint = 'finish') AS finished_at,
    finished_at - min(read_at) FILTER (checkpoint = 'start') AS net_time,
    rank() OVER (ORDER BY at_10_km) AS place_at_10_km,
    rank() OVER (ORDER BY finished_at) AS final_place
FROM 'readings.csv'
GROUP BY bib, full_name
HAVING finished_at IS NOT NULL;
