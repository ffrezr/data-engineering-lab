"""What the checks of every stage share.

A check runs the commands of the posts in a separate database and a temporary folder, so it
never touches your own work.
"""

import os
import shutil
import subprocess
from pathlib import Path

import psycopg
import pytest

ROOT = Path(__file__).parent
CREATED_BY_THE_SCRIPTS = shutil.ignore_patterns("*.duckdb*", "*.csv", "__pycache__")


@pytest.fixture(scope="module")
def database():
    with psycopg.connect(dbname="postgres", autocommit=True) as server:
        server.execute("DROP DATABASE IF EXISTS checks WITH (FORCE)")
        server.execute("CREATE DATABASE checks")
        yield "checks"
        server.execute("DROP DATABASE checks WITH (FORCE)")


@pytest.fixture
def post(database, tmp_path):
    """post("stage-1/1.2-one-row") gives a function that runs commands in a copy of that folder."""

    def open_folder(name):
        folder = shutil.copytree(ROOT / name, tmp_path / Path(name).name, ignore=CREATED_BY_THE_SCRIPTS)
        environment = os.environ | {"PGDATABASE": database}

        def run(command, fails=False):
            result = subprocess.run(
                command, shell=True, cwd=folder, env=environment, text=True, encoding="utf-8",
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            )
            assert (result.returncode != 0) == fails, result.stdout
            return result.stdout

        return run

    return open_folder
