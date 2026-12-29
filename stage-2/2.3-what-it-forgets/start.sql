-- Post 2.3. The entries of the race company's app, before anyone signs up. The runners are invented.
\set QUIET on
SET client_min_messages = warning;

-- Start over: a slot that nobody reads makes PostgreSQL keep its log forever
DO $$ BEGIN
    PERFORM pg_drop_replication_slot(slot_name) FROM pg_replication_slots WHERE slot_name = 'lab';
END $$;

DROP TABLE IF EXISTS entries, entry_events;

CREATE TABLE entries (
    entry_id    int PRIMARY KEY,
    runner      text NOT NULL,
    distance    text NOT NULL,
    status      text NOT NULL,
    updated_at  timestamptz NOT NULL
);

\echo Ready: the table of entries is empty
