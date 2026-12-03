"""Load the verified dataset into Neon Postgres, then prove in SQL that the totals survived the trip.

    uv run --env-file .env publish_db.py

The schema `ministry` is replaced whole in one transaction. Each collection of `ministry_data.json` becomes a
table: scalar fields become typed columns and lists or objects become jsonb. `events` flattens the Scripture
references of every stop. `build` holds one row with the version, the source hash and the totals.

This uses psycopg and plain SQL. The pipeline is Python by specification, and an ORM written for TypeScript
would add a second toolchain for one loader.
"""

import json
import os
import sys
from pathlib import Path

import psycopg
from psycopg import sql
from psycopg.types.json import Jsonb

ROOT = Path(__file__).parent
SCHEMA = "ministry"
TABLES = ("phases", "places", "stops", "legs", "festivals", "differences", "assumptions", "calibration", "method",
          "kpis", "citations", "territories")
PG_TYPE = {bool: "boolean", int: "integer", float: "double precision", str: "text"}


def columns(rows: list[dict]) -> dict[str, str]:
    """Column name to Postgres type, from the values the rows hold."""
    out: dict[str, str] = {}
    for row in rows:
        for key, value in row.items():
            if value is None:
                out.setdefault(key, "text")
            elif isinstance(value, (list, dict)):
                out[key] = "jsonb"
            elif out.get(key) == "double precision" and isinstance(value, int):
                pass  # a column that holds 2 and 2.75 stays a float
            else:
                out[key] = PG_TYPE[type(value)]
    return out


def load(cur, name: str, rows: list[dict], key: tuple[str, ...] = ("id",)) -> None:
    cols = columns(rows)
    table = sql.Identifier(SCHEMA, name)
    cur.execute(sql.SQL("CREATE TABLE {} ({}, PRIMARY KEY ({}))").format(
        table,
        sql.SQL(", ").join(sql.SQL("{} {}").format(sql.Identifier(c), sql.SQL(t)) for c, t in cols.items()),
        sql.SQL(", ").join(map(sql.Identifier, key))))
    insert = sql.SQL("INSERT INTO {} ({}) VALUES ({})").format(
        table, sql.SQL(", ").join(map(sql.Identifier, cols)), sql.SQL(", ").join(sql.Placeholder() * len(cols)))
    cur.executemany(insert, [[Jsonb(r.get(c)) if cols[c] == "jsonb" else r.get(c) for c in cols] for r in rows])


def main() -> None:
    url = os.environ.get("DATABASE_URL")
    if not url:
        sys.exit("DATABASE_URL is not set. Put it in .env and run: uv run --env-file .env publish_db.py")
    data = json.loads((ROOT / "ministry_data.json").read_text())
    report = json.loads((ROOT / "verification_report.json").read_text())
    if not report["summary"]["passed"] or report["inputs"]["source_sha256"] != data["meta"]["source_sha256"]:
        sys.exit("verification_report.json does not verify this dataset. Run build_data.py first.")

    events = [dict(stop_id=s["id"], seq=i, title=e["title"], kind=e["kind"], **{g: e["refs"].get(g) for g in
                                                                                 ("matthew", "mark", "luke", "john")})
              for s in data["stops"] for i, e in enumerate(s["events"], 1)]
    build = [dict(version=data["meta"]["version"], source_sha256=data["meta"]["source_sha256"], meta=data["meta"],
                  totals=data["totals"])]

    with psycopg.connect(url) as conn, conn.cursor() as cur:
        cur.execute("SELECT to_regnamespace(%s) IS NOT NULL, to_regclass(%s) IS NOT NULL", (SCHEMA, f"{SCHEMA}.build"))
        schema_exists, ours = cur.fetchone()
        if schema_exists and not ours:
            sys.exit(f"A schema named {SCHEMA} exists and this script did not make it. Nothing was changed.")
        cur.execute(sql.SQL("DROP SCHEMA IF EXISTS {} CASCADE").format(sql.Identifier(SCHEMA)))
        cur.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(SCHEMA)))
        for name in TABLES:
            load(cur, name, data[name])
        load(cur, "events", events, key=("stop_id", "seq"))
        load(cur, "build", build, key=("version",))

        # The check: Postgres must count the same rows and add the legs up to the same totals as the build.
        failures = []
        for name, rows in [*((t, data[t]) for t in TABLES), ("events", events)]:
            cur.execute(sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier(SCHEMA, name)))
            if (n := cur.fetchone()[0]) != len(rows):
                failures.append(f"{name}: {n} rows in Postgres, {len(rows)} in the dataset")
        cur.execute(sql.SQL(
            "SELECT round(sum(route_miles) FILTER (WHERE mode = 'Walking')::numeric, 1)::float8,"
            " round(sum(route_miles) FILTER (WHERE mode = 'Boat')::numeric, 1)::float8,"
            " round(sum(hours)::numeric, 2)::float8, sum(gain_ft)::int FROM {}").format(sql.Identifier(SCHEMA, "legs")))
        got = dict(zip(("walk_miles", "boat_miles", "total_hours", "gain_ft"), cur.fetchone()))
        for key, value in got.items():
            if value != data["totals"][key]:
                failures.append(f"{key}: {value} in Postgres, {data['totals'][key]} in the dataset")
        if failures:
            conn.rollback()
            sys.exit("Nothing was published:\n  " + "\n  ".join(failures))
        conn.commit()

    print(f"published version {data['meta']['version']} to schema {SCHEMA}: " +
          ", ".join(f"{len(data[t])} {t}" for t in TABLES) + f", {len(events)} events")
    print(f"SQL totals match the build: {got['walk_miles']} mi walked, {got['boat_miles']} mi sailed, "
          f"{got['total_hours']} h, {got['gain_ft']} ft climbed")


if __name__ == "__main__":
    main()
