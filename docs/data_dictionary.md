# Data dictionary · NYC residential-noise requests

**For an AI interface:** Example values below are illustrative. Query the live tables for current answers and date coverage. These tables contain no population denominator; a per-capita ranking is unsupported.


**Source:** [NYC311 official dataset](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2020-to-Present/erm2-nwe9) and [Socrata API documentation](https://dev.socrata.com/foundry/data.cityofnewyork.us/erm2-nwe9). The selected category is exactly `Noise - Residential`.

**Refresh:** GitHub Actions at 11:17 UTC daily (06:17 New York standard time / 07:17 daylight time), plus manual runs. The official metadata lists daily updates. Every run replaces a rolling snapshot beginning at the UTC-derived date seven days earlier; it does not append or maintain an all-time history. Created/closed timestamps are NYC-local wall times without timezone information.

**Validation:** Eight documented custom checks in `project.toml`, plus the supplied nonempty check. All checks count problem rows; zero means pass. Publication is not reached after a validation failure. API requests are retried on temporary failures and stop at a short final page. Reaching the 30,000-row safety limit is itself a failure.

## `course.main.nyc_noise_requests`

**One row:** One service request identified by `request_id`. Not one person, verified incident or violation.

**Removed on purpose:** Records with `UNSPECIFIED` borough. Blank or non-five-digit ZIPs become null rather than causing the whole request to disappear. Closure timestamps before creation are retained as a quality flag but excluded from duration statistics.

| Column | Type | Meaning and units / allowed values | Example |
|---|---|---|---|
| request_id | VARCHAR | Source `unique_key`, nonblank and unique; an identifier, not a measurement |71210420|
| created_date | TIMESTAMP | NYC-local time the request was created |2026-11-22 02:06:16|
| created_day | DATE | Calendar date derived from created_date |2026-11-22|
| closed_date | TIMESTAMP, nullable | Recorded administrative closure time; null is not proof of an open case |null|
| borough | VARCHAR | BRONX, BROOKLYN, MANHATTAN, QUEENS or STATEN ISLAND |MANHATTAN|
| zip_code | VARCHAR, nullable | Five-digit source incident ZIP; keep as text; not a Census ZCTA guarantee |10031|
| agency | VARCHAR, nullable | Responsible agency acronym from the source |NYPD|
| status | VARCHAR, nullable | Administrative status from the live source; categories may change |In Progress|
| closure_before_creation | BOOLEAN | True when the recorded closure precedes creation |false|
| recorded_closure_hours | DOUBLE, nullable | Hours between valid creation and closure; excludes missing or reversed timestamps |1.25|

## `course.main.noise_by_borough_day`

**One row:** One observed borough–creation-day combination. An absent combination does not automatically mean a measured zero. Includes every valid-borough clean request, even with a null ZIP.

| Column | Type | Meaning and units | Example |
|---|---|---|---|
| borough | VARCHAR | One of the five NYC boroughs |BROOKLYN|
| created_day | DATE | Local creation calendar day |2026-11-21|
| request_count | BIGINT | Count of service-request records for that borough/day |100|

## `course.main.noise_borough_summary`

**One row:** One borough observed in the snapshot. Percentages use all retained, known-borough clean requests as denominator; rounding can keep percentages from summing to exactly 100.

| Column | Type | Meaning and units | Example |
|---|---|---|---|
| borough | VARCHAR | NYC borough |BROOKLYN|
| total_requests | BIGINT | All retained requests in this borough |1680|
| pct_of_locatable_requests | DOUBLE | Percent of the clean, known-borough citywide total |30.06|
| distinct_zip_codes | BIGINT | Distinct nonnull valid ZIP codes in this borough |38|
| requests_without_valid_zip | BIGINT | Requests whose ZIP is missing/blank/malformed |0|
| requests_without_closed_date | BIGINT | Records with no usable closed timestamp |56|
| invalid_closure_order | BIGINT | Records with closure before creation |0|
| median_recorded_closure_hours | DOUBLE, nullable | Median over nonnull valid durations only; not all requests, not verified resolution time |1.08|

## `course.main.noise_top_zips`

**One row:** One ZIP–borough combination among the 20 largest counts. Rows with null ZIP are excluded. A ZIP appearing with different boroughs is kept as separate combinations. Ties are ordered by ZIP then borough; the table stores 20 rows rather than all tied ranks.

| Column | Type | Meaning and units | Example |
|---|---|---|---|
| zip_code | VARCHAR | Source five-digit ZIP |11226|
| borough | VARCHAR | NYC borough |BROOKLYN|
| request_count | BIGINT | Number of retained requests for this ZIP/borough |263|

## `course.main.pipeline_runs` (supplied engine audit table)

**One row:** The most recent successful publication by this course pipeline. This is replaced, not a historical run log. A validation failure does not update it. The supplied engine does not make all table replacements one cross-table transaction; a network failure during publication could leave mixed snapshots and should be checked before serving an app.

| Column | Type | Meaning | Example |
|---|---|---|---|
| project | VARCHAR | Configured project name |nyc_residential_noise|
| last_success | TIMESTAMP WITH TIME ZONE | Timestamp recorded after the publication loop completes |A real run timestamp|

## What these tables cannot tell us

They cannot identify unique callers, prove a violation, measure actual noise exposure, estimate population-adjusted rates, or establish a decline from an incomplete latest day. They do not preserve older historical windows or guarantee NYC ZIPs align with Census ZCTAs.

## Example questions

1. Which borough has the most recorded residential-noise requests and what is its share of the retained total?
2. Which ZIP/borough combinations rank highest by total requests, without adjusting for population?
3. What is the daily creation-date trend, and might the latest day be incomplete?

**AI use and privacy:** These descriptions can be supplied to an AI app; the pipeline intentionally omits names, addresses, coordinates and free-text narratives. Request IDs and timestamps should still be minimized when sending examples. A future app should warn users not to enter private complaint details, contact information, credentials or other sensitive information into a free AI service.
