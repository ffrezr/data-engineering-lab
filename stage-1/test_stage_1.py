"""The check of stage 1: python -m pytest stage-1"""


def test_one_row_changes_the_winner(post):
    run = post("stage-1/1.2-one-row")
    ingest = (
        'psql -c "COPY (SELECT * FROM chip_readings JOIN bibs USING (bib) ORDER BY reading_id) TO STDOUT CSV HEADER"'
        " > readings.csv"
    )
    winner = 'duckdb -csv -noheader race.duckdb "SELECT full_name FROM results ORDER BY finished_at LIMIT 1"'
    run("psql -f start.sql")
    run(ingest)
    run("duckdb race.duckdb -f results.sql")
    assert "Amina Klein" in run(winner)

    run("""psql -c "INSERT INTO chip_readings (bib, checkpoint, read_at) VALUES (118, 'finish', '2026-10-04 09:12:58+00')" """)
    assert "Amina Klein" in run(winner), "The warehouse doesn't change until someone copies the row"

    run(ingest)
    run("duckdb race.duckdb -f solution.sql")
    assert "Kenji Morales" in run(winner)
    assert "Kenji Morales,1,1" in run(
        'duckdb -csv race.duckdb "SELECT full_name, place_at_10_km, final_place FROM results"'
    )


def test_the_script_loses_a_runner_and_the_solution_does_not(post):
    run = post("stage-1/1.3-review")
    run("psql -f start.sql")
    run("python solution.py")
    public_file = run('duckdb -csv ":memory:" "SELECT * FROM read_csv(\'results.csv\', all_varchar = true)"')
    assert "Lena Kato,not finished" in public_file
    assert "1:12:47,0:03:27" in public_file
    assert "555-" not in public_file


def test_the_race_company_is_starting(post):
    run = post("stage-1/1.4-maturity")
    assert "3 of 20 points. Stage: Starting" in run("python maturity.py race-company.toml")


def test_the_week_of_the_first_pipeline(post):
    run = post("stage-1/p1-first-pipeline")
    run("sed -i 's/ price,/ amount,/' pipeline.py")  # Whoever follows the post changes this word on Saturday
    run("python simulate.py reset")
    for day in range(1, 8):
        run(f"python simulate.py {day}")
        if day == 6:
            assert 'column "amount" does not exist' in run("python pipeline.py 2026-03-07", fails=True)
            run("sed -i 's/ amount,/ price,/' pipeline.py")
        output = run(f"python pipeline.py 2026-03-0{day + 1}", fails=day == 5)
        if day == 3:
            output = run("python pipeline.py 2026-03-04")
        if day == 5:
            assert "NOT NULL constraint failed: registrations.amount" in output

    assert "How many registrations are there?  100" in output
    comparison = run("python compare.py")
    assert "The app has 91 registrations, and the warehouse has 100 rows" in comparison
    assert [line.split()[-1] for line in comparison.splitlines()[1:]] == ["16", "8", "1", "4"]

    for _ in range(2):
        run("python solution.py")
        assert [line.split()[-1] for line in run("python compare.py").splitlines()[1:]] == ["0", "0", "0", "0"]
