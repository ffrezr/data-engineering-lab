-- The same week in a table that only gets new rows
CREATE TABLE entry_events (
    event_id     int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    entry_id     int NOT NULL,
    runner       text NOT NULL,
    distance     text NOT NULL,
    status       text NOT NULL,
    happened_at  timestamptz NOT NULL
);

INSERT INTO entry_events (entry_id, runner, distance, status, happened_at) VALUES
    (1, 'Hana Silva', '10K',  'pending', '2026-08-03 14:05:00+00'),
    (1, 'Hana Silva', '10K',  'paid',    '2026-08-04 09:12:00+00'),
    (1, 'Hana Silva', 'Half', 'paid',    '2026-08-09 20:41:00+00');
