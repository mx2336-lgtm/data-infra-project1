"""Read the actual published tables; never print an authentication credential."""
import json
import os
import hashlib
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

tables = ["nyc_noise_requests", "noise_by_borough_day", "noise_borough_summary", "noise_top_zips"]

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
con.close()
text = json.dumps(evidence, indent=2, default=str)
Path("cloud_evidence.json").write_text(text + "\n")
print(text)
