-- What the app does with Hana's entry in one week. Every statement is one transaction.
INSERT INTO entries
VALUES (1, 'Hana Silva', '10K', 'pending', '2026-08-03 14:05:00+00');

UPDATE entries SET status = 'paid', updated_at = '2026-08-04 09:12:00+00'
WHERE entry_id = 1;

UPDATE entries SET distance = 'Half', updated_at = '2026-08-09 20:41:00+00'
WHERE entry_id = 1;
