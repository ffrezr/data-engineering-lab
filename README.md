# Data engineering lab

The code of the [Data Engineering Path](https://franciscofrez.com/data-engineering), a series of
posts about data engineering that you follow by doing. Every post has a folder here, with what it
runs, its exercise, and the solution.

All of it works for the same company, which organizes and times running races in six cities around the
world. The company, its races, its runners, and their results are invented.

## Start

You need [Docker](https://docs.docker.com/get-docker/) and Git. The first start downloads
about 300 MB.

```bash
git clone https://github.com/ffrezr/data-engineering-lab
cd data-engineering-lab
cp .env.example .env
docker compose up -d --wait
docker compose exec lab bash
```

On Linux, run `id -u` before the fourth line. If it doesn't say 1000, write its number in `.env`, in
`LAB_UID`, so that the lab can write in the folder.

The last command opens a terminal inside the lab, with Python, DuckDB, and `psql`. Its prompt starts
with `lab@`. Every other command of the series runs in there, so it is the same on Windows, macOS, and
Linux. If `psql` asks for a password, you are still outside of it: run the last command again.

New posts bring new folders. `git pull` downloads them.

## Posts

| Post | Folder |
|---|---|
| 1.1 What Does a Data Engineer Actually Do? | [`stage-1/1.1-job-map`](stage-1/1.1-job-map) |
| 1.2 The Data Engineering Lifecycle, One Row at a Time | [`stage-1/1.2-one-row`](stage-1/1.2-one-row) |
| 1.3 The Six Undercurrents of a Data Pipeline | [`stage-1/1.3-review`](stage-1/1.3-review) |
| 1.4 Data Maturity: What to Build First | [`stage-1/1.4-maturity`](stage-1/1.4-maturity) |
| Practical 1. Build Your First Data Pipeline, Then Break It | [`stage-1/p1-first-pipeline`](stage-1/p1-first-pipeline) |
| 2.1 OLTP vs. OLAP: The Same Query on Two Databases | [`stage-2/2.1-two-databases`](stage-2/2.1-two-databases) |
| 2.2 Which NoSQL Database? Start From the Query | [`stage-2/2.2-four-shapes`](stage-2/2.2-four-shapes) |
| 2.3 What a Database Forgets: CRUD, Logs, and the WAL | [`stage-2/2.3-what-it-forgets`](stage-2/2.3-what-it-forgets) |
| 2.4 How to Read an API Without Losing Rows | [`stage-2/2.4-read-an-api`](stage-2/2.4-read-an-api) |
| 2.5 The Day Without Midnight: Time Zones in Data | [`stage-2/2.5-no-midnight`](stage-2/2.5-no-midnight) |

## Check

```bash
python -m pytest stage-1
```

It runs the commands of the posts of that stage and compares what comes out. It uses a separate
database and a temporary folder, so it doesn't touch your work.

The check of stage 2 also covers post 2.2 if you start its two databases first, with
`docker compose --profile nosql up -d --wait`.

## Stop

Leave the lab with `exit`. Then `docker compose down` stops it and keeps your data, and
`docker compose down --volumes` deletes it all.

## License

The code and the invented data are under the [MIT license](LICENSE), so you can use them in your own
projects.
