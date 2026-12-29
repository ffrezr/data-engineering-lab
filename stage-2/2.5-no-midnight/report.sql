-- The same report in SQL. Put the instant in the time zone of the city, and only then take the date
SELECT
    city,
    count(*) FILTER (WHERE (created_at AT TIME ZONE time_zone)::date <= closes_on) AS until_it_closed,
    count(*) FILTER (WHERE (created_at AT TIME ZONE time_zone)::date > closes_on) AS after_it_closed,
    count(*) FILTER (WHERE (created_at AT TIME ZONE 'UTC')::date > closes_on) AS after_it_closed_in_utc
FROM sign_ups
JOIN cities USING (city)
GROUP BY city, closes_on
ORDER BY closes_on;
