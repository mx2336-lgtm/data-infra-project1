"""Read the actual published tables; never print an authentication credential."""
import json
import os
import hashlib
import tomllib
from datetime import datetime, timezone
from pathlib import Path

import duckdb

if os.environ.get("MOTHERDUCK_TOKEN") and not os.environ.get("motherduck_token"):
    os.environ["motherduck_token"] = os.environ["MOTHERDUCK_TOKEN"]
if not os.environ.get("motherduck_token"):
    raise RuntimeError("MotherDuck authentication is unavailable; cloud publication is not verified.")

con = duckdb.connect("md:")

def rows(sql):
    result = con.execute(sql)
    names = [d[0] for d in result.description]
    return [dict(zip(names, row)) for row in result.fetchall()]

tables = [t["name"] for t in tomllib.loads(Path("project.toml").read_text())["tables"]]

def fingerprint(table):
    # Stable table hashes let the red run prove that the previous snapshot survived.
    encoded = sorted(json.dumps(row, sort_keys=True, default=str) for row in rows(f"SELECT * FROM course.main.{table}"))
    return hashlib.sha256("\n".join(encoded).encode()).hexdigest()

evidence = {
    "verified_at_utc": datetime.now(timezone.utc).isoformat(),
    "actions_run_url": (
        f"https://github.com/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
        if os.environ.get("GITHUB_REPOSITORY") and os.environ.get("GITHUB_RUN_ID") else None
    ),
    "requested_deliberate_failure": os.environ.get("BREAK_IT", "").lower() == "true",
    "rows_by_table": {
        name: con.sql(f"SELECT count(*) FROM course.main.{name}").fetchone()[0]
        for name in tables
    },
    "pipeline_last_success": rows("SELECT project, CAST(last_success AS VARCHAR) AS last_success FROM course.main.pipeline_runs"),
    "table_sha256": {table: fingerprint(table) for table in tables},
    "key_and_time_coverage": rows(
        "SELECT count(*) AS records, count(DISTINCT request_id) AS distinct_request_ids, "
        "min(created_date) AS first_created, max(created_date) AS last_created "
        "FROM course.main.nyc_noise_requests"
    ),
    "boroughs": rows("SELECT * FROM course.main.noise_borough_summary ORDER BY total_requests DESC, borough"),
    "top_zips": rows("SELECT * FROM course.main.noise_top_zips ORDER BY request_count DESC, zip_code, borough"),
    "zip_closure_comparison": rows("SELECT * FROM course.main.noise_zip_summary ORDER BY pct_without_closed_date DESC, total_requests DESC, zip_code"),
    "borough_population": rows("SELECT * FROM course.main.borough_population ORDER BY borough"),
    "borough_rates": rows("SELECT * FROM course.main.noise_borough_rates ORDER BY requests_per_1000_residents DESC, borough"),
    "requests_without_valid_zip": con.sql("SELECT count(*) FROM course.main.nyc_noise_requests WHERE zip_code IS NULL").fetchone()[0],
    "weekday_hour_rows": con.sql("SELECT count(*) FROM course.main.noise_by_weekday_hour").fetchone()[0],
    "weekday_hour_request_total": con.sql("SELECT sum(request_count) FROM course.main.noise_by_weekday_hour").fetchone()[0],
    "weekend_night_zips": rows("SELECT * FROM course.main.noise_weekend_night_zips ORDER BY request_count DESC, zip_code, borough LIMIT 10"),
    "weekend_night_valid_zip_requests": con.sql("SELECT count(*) FROM course.main.nyc_noise_requests WHERE is_weekend_late_night AND zip_code IS NOT NULL").fetchone()[0],
    "weekend_night_summary_total": con.sql("SELECT coalesce(sum(request_count),0) FROM course.main.noise_weekend_night_zips").fetchone()[0],
    "days": rows(
        "SELECT created_day, sum(request_count)::BIGINT AS request_count "
        "FROM course.main.noise_by_borough_day GROUP BY created_day ORDER BY request_count DESC, created_day"
    ),
}
coverage = evidence["key_and_time_coverage"][0]
assert coverage["records"] == coverage["distinct_request_ids"], "Published request IDs are not unique"
assert coverage["records"] > 0, "The published clean table is empty"
assert sum(x["total_requests"] for x in evidence["boroughs"]) == coverage["records"], "Borough totals do not reconcile"
assert sum(x["request_count"] for x in evidence["days"]) == coverage["records"], "Daily totals do not reconcile"
zips = evidence["zip_closure_comparison"]
assert len(zips) == len({x["zip_code"] for x in zips}), "ZIP summary is not unique"
assert sum(x["total_requests"] for x in zips) + evidence["requests_without_valid_zip"] == coverage["records"], "ZIP totals do not reconcile"
for z in zips:
    assert abs(z["pct_without_closed_date"] - 100 * z["requests_without_closed_date"] / z["total_requests"]) <= 0.0051, "ZIP percentage is wrong"
population = evidence["borough_population"]
assert len(population) == len({x["borough"] for x in population}) == 5, "Population lookup is not five unique boroughs"
assert sum(x["population"] for x in population) == 8584629, "Population reference differs from the cited source"
assert sum(x["total_requests"] for x in evidence["borough_rates"]) == coverage["records"], "Population join dropped requests"
for b in evidence["borough_rates"]:
    assert b["population"] > 0, "Population denominator must be positive"
    reference_date = b["population_reference_date"]
    # The pandas publication bridge may turn DATE into a midnight TIMESTAMP.
    if isinstance(reference_date, datetime):
        assert reference_date.time().isoformat() == "00:00:00", "Population reference must be a calendar date"
        reference_date = reference_date.date()
    assert str(reference_date) == "2025-07-01", "Unexpected population reference date"
    assert abs(b["requests_per_1000_residents"] - 1000 * b["total_requests"] / b["population"]) <= 0.00051, "Normalized ratio is wrong"
assert evidence["weekday_hour_request_total"] == coverage["records"], "Weekday/hour totals do not reconcile"
assert evidence["weekend_night_summary_total"] == evidence["weekend_night_valid_zip_requests"], "Weekend night totals do not reconcile"
con.close()
text = json.dumps(evidence, indent=2, default=str)
Path("cloud_evidence.json").write_text(text + "\n")
print(text)

