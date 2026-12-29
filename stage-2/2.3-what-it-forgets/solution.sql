-- The exercise of post 2.3: the table of entries as it was at the end of August 5, in UTC
SELECT DISTINCT ON (entry_id) entry_id, runner, distance, status, happened_at AS updated_at
FROM entry_events
WHERE happened_at < '2026-08-06 00:00:00+00'
ORDER BY entry_id, event_id DESC;
