# Data dictionary · NYC residential-noise requests

**For an AI interface:** Example values below are illustrative. Query the live tables for current answers and date coverage. The clean request table contains `zip_code` and `closed_date`, so missing-closure percentages CAN be computed by ZIP even without a precomputed summary. Prefer `noise_zip_summary` for that question. Borough population denominators are available in `borough_population` and `noise_borough_rates`; ZIP-level population denominators are NOT available.

**Choose the correct grain:** `noise_zip_summary` is one row per ZIP across all retained boroughs. `noise_top_zips` is only the top 20 ZIP–borough combinations by count and must not stand in for all ZIPs. `noise_borough_rates` is one row per observed borough and compares requests per 1,000 July 2025 reference residents. Missing summary statistics alone are not grounds to refuse: aggregate the clean rows when the necessary fields exist.


**Source:** [NYC311 official dataset](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2020-to-Present/erm2-nwe9) and [Socrata API documentation](https://dev.socrata.com/foundry/data.cityofnewyork.us/erm2-nwe9). The selected category is exactly `Noise - Residential`.

**Published types:** The pandas bridge can represent a DATE column as a midnight TIMESTAMP on MotherDuck; its calendar date and reference year remain the same. The app reads the current column types from the database.

**Refresh:** GitHub Actions at 11:17 UTC daily (06:17 New York standard time / 07:17 daylight time), plus manual runs. The official metadata lists daily updates. Every run replaces a rolling snapshot beginning at the UTC-derived date seven days earlier; it does not append or maintain an all-time history. Created/closed timestamps are NYC-local wall times without timezone information.

**Validation:** Ten documented custom checks in `project.toml`, plus the supplied nonempty check. All checks count problem rows; zero means pass. Publication is not reached after a validation failure. API requests are retried on temporary failures and stop at a short final page. Reaching the 30,000-row safety limit is itself a failure.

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
| created_hour | INTEGER | Hour of request creation, 0-23, New York local wall time |23|
| created_isodow | INTEGER | ISO weekday of creation, Monday=1 through Sunday=7 |5|
| night_start_date | DATE, nullable | Evening's date for hours 22-23 or previous date for hours 00-05; null for daytime |2026-12-04|
| is_weekend_late_night | BOOLEAN | True for Friday/Saturday 22:00-23:59 and Saturday/Sunday 00:00-05:59, so the night starts Friday or Saturday |true|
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

## `course.main.noise_zip_summary`

**One row:** One valid five-digit ZIP across all retained boroughs in this snapshot. Includes every observed valid ZIP, not just the top 20. A ZIP associated with more than one borough is counted once here; `boroughs` lists those borough labels. Null ZIPs are excluded, and the page's citywide record count can therefore exceed the sum of ZIP totals.

| Column | Type | Meaning and units |
|---|---|---|
| zip_code | VARCHAR | Five-digit incident ZIP, stored as text; not a guaranteed Census ZCTA |
| boroughs | VARCHAR | Sorted, comma-separated distinct borough labels observed for that ZIP |
| total_requests | BIGINT | All retained requests with this ZIP; the denominator for this ZIP |
| requests_without_closed_date | BIGINT | Requests in this ZIP with `closed_date IS NULL`; the numerator |
| pct_without_closed_date | DOUBLE | `100.0 * requests_without_closed_date / total_requests`, rounded to two decimals |

A missing closure timestamp is a missing administrative field, not proof that a complaint is still open or that noise continues. Percentages for ZIPs with few requests can be unstable; always show numerator and denominator and flag small counts instead of treating them as strong evidence of poor performance.

This question is answerable directly from the clean table as well:

```sql
SELECT zip_code, count(*) AS total_requests,
       count(*) FILTER (WHERE closed_date IS NULL) AS requests_without_closed_date,
       round(100.0 * count(*) FILTER (WHERE closed_date IS NULL) / count(*), 2)
           AS pct_without_closed_date
FROM course.main.nyc_noise_requests
WHERE zip_code IS NOT NULL
GROUP BY zip_code
ORDER BY pct_without_closed_date DESC, total_requests DESC, zip_code
LIMIT 200
```

## `course.main.borough_population`

**One row:** One of the five NYC boroughs. A static, versioned reference with five rows, joined by the exact uppercase borough label. Population is a July 1, 2025 estimate, NOT a 2026 count. Update it deliberately when a new annual reference is selected; it is not refreshed by the daily request download.

**Source:** NYC Department of City Planning, [New York City Population Estimates and Trends, July 2026](https://s-media.nyc.gov/agencies/dcp/assets/files/pdf/data-tools/population/population-estimates/new-york-city-population-estimates-and-trends-july-2026.pdf), printed page 26, July 2025 column. Estimates originate from the U.S. Census Bureau Population Estimates Program, Vintage 2025. Five boroughs sum to 8,584,629 residents. The repository CSV records the source and reference date.

| Column | Type | Meaning and units |
|---|---|---|
| borough | VARCHAR | BRONX, BROOKLYN, MANHATTAN, QUEENS or STATEN ISLAND; unique join key |
| population | BIGINT | Estimated resident population on July 1, 2025; strictly positive |
| population_reference_date | DATE | 2025-07-01 for this reference |
| population_vintage | INTEGER | Census PEP estimate vintage, 2025 |
| source_url | VARCHAR | Official NYC Planning report URL |
| source_page | INTEGER | Printed PDF page 26 |

## `course.main.noise_borough_rates`

**One row:** One borough observed in the retained request snapshot, joined one-to-one to its reference population. Compare this table's rate with the raw count; a count ranking and a population-adjusted ranking answer different questions.

| Column | Type | Meaning and units |
|---|---|---|
| borough | VARCHAR | Observed NYC borough |
| total_requests | BIGINT | Retained residential-noise request count for this borough in the current window |
| population | BIGINT | July 1, 2025 estimated residents for the same borough |
| requests_per_1000_residents | DOUBLE | `1000.0 * total_requests / population`, rounded to three decimals; observed-window requests per 1,000 reference residents |
| population_reference_date | DATE | Reference population date, 2025-07-01 |
| population_vintage | INTEGER | Census PEP Vintage 2025 |
| snapshot_first_created | TIMESTAMP | First retained creation timestamp, NYC local time; citywide window metadata |
| snapshot_last_created | TIMESTAMP | Latest retained creation timestamp, NYC local time; does not prove the last day is complete |
| interpretation_note | VARCHAR | Explicit reminder that this is an observed-window ratio, not an annual rate or noise exposure |

Include `population_reference_date` and `interpretation_note` in normalized query results so the answer can explain the denominator and limits. These ratios are NOT annualized, do not count unique complainants or people affected, and do not correct for reporting behavior, building stock, daytime visitors or noise exposure. The population reference is older than the request window. No ZIP population or building-count reference is provided: do not divide a ZIP count by a borough population, and do not treat Census ZCTAs as identical to incident ZIPs.

## `course.main.noise_by_weekday_hour`

**One row:** One observed ISO weekday/hour combination across the retained snapshot. This supports a description of when recorded requests occur, not a claim about typical weekly patterns. A missing combination means no retained row for that bin, not confirmed full observation with zero noise.

| Column | Type | Meaning and units |
|---|---|---|
| created_isodow | INTEGER | ISO weekday, Monday=1 through Sunday=7 |
| weekday_name | VARCHAR | English creation-day name, e.g. Friday |
| created_hour | INTEGER | Local wall-clock hour 0-23 |
| request_count | BIGINT | Recorded requests within that weekday/hour combination |
| observed_dates | BIGINT | Distinct creation dates contributing records; does not certify complete days |

## `course.main.noise_weekend_night_zips`

**One row:** One valid ZIP/borough combination with at least one recorded request during a weekend late night. A weekend night begins Friday or Saturday at 22:00 and ends the following morning at 05:59. Thus early Saturday is part of Friday night, and early Sunday is part of Saturday night. This differs from a calendar-day Saturday/Sunday filter. Daytime is excluded; null ZIPs are excluded. The same ZIP in different boroughs remains separate.

| Column | Type | Meaning and units |
|---|---|---|
| zip_code | VARCHAR | Five-digit incident ZIP stored as text |
| borough | VARCHAR | Known NYC borough |
| request_count | BIGINT | Requests satisfying the weekend-night definition for this ZIP/borough |
| observed_weekend_nights | BIGINT | Distinct night-start dates represented, not the number of completely observed nights |
| first_observed_request | TIMESTAMP | First qualifying creation timestamp for this ZIP/borough, NYC local time |
| last_observed_request | TIMESTAMP | Last qualifying creation timestamp for this ZIP/borough, NYC local time |
| coverage_note | VARCHAR | Explicit night definition and warning about partial coverage |

Return the observation dates and `coverage_note` with a ranking. The recent source window may contain only part of one weekend night. Do not interpret this table as a typical-weekend, annual, exposure or population-adjusted ranking. For a calendar-weekend question, use `created_isodow IN (6,7)` on the clean table and explain the different definition.

## `course.main.pipeline_runs` (supplied engine audit table)

**One row:** The most recent successful publication by this course pipeline. This is replaced, not a historical run log. A validation failure does not update it. The supplied engine does not make all table replacements one cross-table transaction; a network failure during publication could leave mixed snapshots and should be checked before serving an app.

| Column | Type | Meaning | Example |
|---|---|---|---|
| project | VARCHAR | Configured project name |nyc_residential_noise|
| last_success | TIMESTAMP WITH TIME ZONE | Timestamp recorded after the publication loop completes |A real run timestamp|

## What these tables cannot tell us

They cannot identify unique callers, prove a violation, measure actual noise exposure, estimate ZIP-level population-adjusted rates, or establish a decline from an incomplete latest day. They do not preserve older historical windows or guarantee NYC ZIPs align with Census ZCTAs.

## Example questions

1. Which borough has the most recorded residential-noise requests and what is its share of the retained total?
2. Which ZIP/borough combinations rank highest by total requests, without adjusting for population?
3. What is the daily creation-date trend, and might the latest day be incomplete?
4. Compare ZIPs by the percentage of requests without a recorded closure date, showing missing count, total count and percentage.
5. Compare borough counts and observed-window requests per 1,000 July 2025 reference residents.

**AI use and privacy:** These descriptions can be supplied to an AI app; the pipeline intentionally omits names, addresses, coordinates and free-text narratives. Request IDs and timestamps should still be minimized when sending examples. A future app should warn users not to enter private complaint details, contact information, credentials or other sensitive information into a free AI service.



**Cloud verification note (December 7, 2026):** The latest successful pipeline read-back confirmed nine project tables: 4,300 clean requests, 30 borough-day rows, five borough summaries, 20 top ZIP/borough rows, 170 all-ZIP summaries, five population rows, five borough-rate rows, 122 weekday/hour rows, and 113 weekend-night ZIP/borough rows. These are one rolling snapshot, not permanent totals. See [the run evidence](https://github.com/mx2336-lgtm/data-infra-project1/actions/runs/47934221833) and [dated findings](findings.md).
