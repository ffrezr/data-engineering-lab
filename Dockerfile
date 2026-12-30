FROM python:3.14-slim-trixie

# psql has to be as new as the server, and Debian's own package is older
RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl postgresql-common \
 && /usr/share/postgresql-common/pgdg/apt.postgresql.org.sh -y \
 && apt-get install -y --no-install-recommends postgresql-client-18 \
 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /tmp/
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# The scripts import the code in lab/ from any folder. With an empty PYTHONTZPATH, Python takes the
# time zones from the tzdata package, whose version is in requirements.txt
ENV PYTHONPATH=/lab PYTHONDONTWRITEBYTECODE=1 PYTHONTZPATH="" PAGER=cat PIP_DISABLE_PIP_VERSION_CHECK=1

# Work as a normal user, so that the files you create in the folder are yours. Linux compares the
# number of that user with yours, and .env can change it
ARG LAB_UID=1000
RUN useradd --create-home --uid "$LAB_UID" --non-unique lab && mkdir -p /lab/data && chown lab:lab /lab /lab/data
USER lab
