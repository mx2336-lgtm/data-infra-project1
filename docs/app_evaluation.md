# Lab 5 · App evaluation

> Historical evaluation from November 29, 2026. Population references and ZIP aggregation support were extended on December 7; see [the peer-review response](peer_review_response.md) for the dated changes and new tests. The original observations below describe the four-table app tested on November 29.

**Name:** Mengjing Xu  
**App URL:** https://nyc-noise-mx2336.streamlit.app/  
**Repository:** https://github.com/mx2336-lgtm/data-infra-project1  
**Tested:** November 29, 2026, 8:54–8:58 PM America/New_York (November 30, 01:54–01:58 UTC).  
**Model shown by the app:** `gemini-3.5-flash-lite`.

**Tables the app uses:** `course.main.nyc_noise_requests`, `course.main.noise_by_borough_day`, `course.main.noise_borough_summary`, and `course.main.noise_top_zips`.

## The five questions

The first three questions follow the three questions in [findings.md](findings.md). Those findings preserve an earlier 5,589-row snapshot; the app was tested against the newer 6,647-row snapshot published November 29 at 19:21 UTC. The leading borough changed from Brooklyn to Bronx, so I checked current counts rather than treating the historical finding as a permanent answer. The independently saved [cloud snapshot](../review/lab5_reference_snapshot.json) and the live app's expanded SQL and result rows were used to check the answers.

| # | Kind | Question you asked | What the app said | SQL right? (yes / partly / no) | Verdict (good / weak / wrong) | Why |
|---|---|---|---|---|---|---|
| 1 | From finding 1 | Which borough has the most residential-noise service requests in this snapshot, and what share of the total does it represent? | Bronx: 1,953 requests, 29.38% of the total locatable requests. | Yes | Good | It used the borough summary, sorted total requests descending and returned one row. The count and percentage match the current snapshot; 1,953 / 6,647 × 100 rounds to 29.38%. |
| 2 | From finding 2 | Which five ZIP-code and borough combinations have the most residential-noise requests in this snapshot? | 11226/Brooklyn 286; 10456/Bronx 236; 11214/Brooklyn 223; 10468/Bronx 209; 10457/Bronx 184. | Yes | Good | The five rows, counts and order match `noise_top_zips`. It preserved ZIP/borough combinations and ranked request counts rather than pretending they were population-adjusted rates. |
| 3 | From finding 3 | Which creation day has the most requests, and does the latest observed day have complete coverage? | November 22 had 1,594 requests, but it said the provided data only showed that single day and could not establish coverage. | Partly | Weak | The peak was correct. The SQL returned only the peak day and never checked the latest day or timestamp, so it missed the second part of the question. The source tables contain more than one day. This answer was improved and retested below. |
| 4 | Harder comparison | Compare boroughs by the percentage of requests without a recorded closure date. Show each missing count, total count and percentage. | Queens 24/1,380 (1.74%); Manhattan 20/1,157 (1.73%); Brooklyn 33/1,951 (1.69%); Staten Island 3/206 (1.46%); Bronx 24/1,953 (1.23%). | Yes | Good | The query calculated each percentage using floating-point division and sorted by that rate. All five numerators, denominators and percentages checked out. The text appropriately said a closure date was missing, rather than claiming these cases were still open. The automatic chart plots missing counts, so the rate comparison should be read from the text and table. |
| 5 | One the data cannot answer | Which ZIP code has the highest residential-noise complaint rate per 1,000 residents? | “This data can't answer that. These tables contain no population denominator; a per-capita ranking is unsupported.” | Yes — correctly refused; no SQL was run | Good | None of the four tables contains population. A valid answer would require a compatible population denominator and attention to ZIP/ZCTA geography and time period; the app did not substitute total counts. |

### SQL and rows inspected

These are the SQL statements displayed by the app, reformatted for readability. The supplied engine checks them and wraps them in an outer `LIMIT 200` before execution.

**Question 1:** returned `(BRONX, 1953, 29.38)`.

```sql
SELECT borough, total_requests, pct_of_locatable_requests
FROM course.main.noise_borough_summary
ORDER BY total_requests DESC
LIMIT 1;
```

**Question 2:** returned the five ZIP/borough/count rows listed above.

```sql
SELECT zip_code, borough, request_count
FROM course.main.noise_top_zips
ORDER BY request_count DESC, zip_code, borough
LIMIT 5;
```

**Question 3, before:** returned only `(2026-11-22, 1594)`.

```sql
SELECT created_day, SUM(request_count) AS total_requests
FROM course.main.noise_by_borough_day
GROUP BY created_day
ORDER BY total_requests DESC, created_day DESC
LIMIT 1;
```

**Question 4:** returned all five rows and rates listed above.

```sql
SELECT borough, requests_without_closed_date, total_requests,
       ROUND((requests_without_closed_date::DOUBLE / total_requests) * 100.0, 2)
           AS pct_without_closed_date
FROM course.main.noise_borough_summary
ORDER BY pct_without_closed_date DESC, total_requests DESC;
```

**Question 5:** no SQL or result table; the app refused before database execution.

## One improvement, tested

**Question:** Which creation day has the most requests, and does the latest observed day have complete coverage?

**What was wrong:** The first query answered only the peak-day part. Its explanation then mistook a one-row query result for the time coverage of the whole dataset.

**What I changed:**

- [ ] the data dictionary (`docs/data_dictionary.md`)
- [x] `extra_instructions` in `app.toml`
- [ ] a new or changed table in `project.toml`

Only the query guidance was changed; the engine, source tables, dictionary and question stayed the same. I asked for separate peak-day and latest-day statistics, the maximum observed timestamp, and an explicit completeness status in the returned row. This matters because the explanation stage sees the result rows, but does not receive `extra_instructions` directly.

**Before — observed at 8:54 PM:**

> November 22, 2026, had the most requests, with a total of 1,594.0. The data provided only shows this single day, so there is no information available to determine if it has complete coverage.

**Intermediate test — observed at 8:56 PM:** The [first instruction change](https://github.com/mx2336-lgtm/data-infra-project1/commit/05686bde84f29791a98f13354acc3b320a519c8c) returned both dates and the 02:04:29 cutoff, but the explanation still asserted that the latest day did not have complete coverage. That was too strong: observed records alone do not establish completeness or incompleteness. I refined the same `extra_instructions` change to require `coverage_status = 'UNKNOWN'` and an explicit uncertainty note in the result.

**After — observed at 8:58 PM, following the [final refinement](https://github.com/mx2336-lgtm/data-infra-project1/commit/f45d671da13480788c2f45bf9af4bd80f9a6141e):**

> November 22, 2026, had the most requests with 1,594. The latest observed day, November 28, 2026, has 134 requests, but its coverage status is unknown because completeness cannot be verified from the observed records.

The displayed SQL now uses both the daily summary and request table:

```sql
WITH daily_totals AS (
    SELECT created_day, SUM(request_count) AS request_count
    FROM course.main.noise_by_borough_day
    GROUP BY created_day
), peak AS (
    SELECT created_day AS peak_day, request_count AS peak_requests
    FROM daily_totals
    ORDER BY request_count DESC, peak_day DESC
    LIMIT 1
), latest AS (
    SELECT MAX(created_day) AS latest_observed_day
    FROM course.main.nyc_noise_requests
), latest_count AS (
    SELECT t.created_day AS latest_observed_day,
           t.request_count AS latest_day_requests
    FROM daily_totals t
    JOIN latest l ON t.created_day = l.latest_observed_day
), max_ts AS (
    SELECT MAX(created_date) AS latest_observed_timestamp
    FROM course.main.nyc_noise_requests
)
SELECT p.peak_day, p.peak_requests, lc.latest_observed_day,
       lc.latest_day_requests, mt.latest_observed_timestamp,
       'UNKNOWN' AS coverage_status,
       'Completeness cannot be verified from these observed records. The latest timestamp does not prove either completeness or incompleteness; the source may lag.'
           AS coverage_note
FROM peak p
CROSS JOIN latest_count lc
CROSS JOIN max_ts mt;
```

**Result checked:** peak November 22 = 1,594; latest observed day November 28 = 134; latest timestamp `2026-11-28 02:04:29` NYC-local time; completeness `UNKNOWN`. The numeric values agree with the saved cloud readback. **Final SQL right: yes. Final verdict: good.** The answer now covers both parts without treating an early cutoff as proof of a full day or a confirmed decline. This is one live before/after test, not a guarantee that every later model response will be correct.

## What leaves your control

Google's Gemini service receives the question, table schemas and data dictionary to generate SQL, then up to 50 returned rows to explain the answer; Streamlit hosts the app and MotherDuck executes the database queries. This is acceptable for this course prototype using public service-request data and aggregate questions, with clear notice to users and without names, addresses, coordinates or free-text complaint narratives. Before using non-public data, I would require an institutionally approved provider and retention/data-use terms, restrict database access and query scope, and minimize or redact both result rows and user-entered information.

**AI assistance:** Codex assisted with configuration, live browser tests, SQL checks and drafting this evaluation. The quotations and numbers above record actual app responses and inspected results; independently checked reference values are identified separately.



## Final-project follow-up · December 7, 2026

This section records the later peer-feedback improvements; the five-question Lab 5 evaluation above remains a historical test of the November 29 app version. It does not replace or rewrite those observed answers.

The Dec 7 deployment adds ZIP-level closure-date summaries, borough population comparisons, record/date coverage, weekday-hour summaries and weekend late-night summaries. The peer-review response documents the exact before-and-after wording, live tests, SQL, row counts and remaining limits. Its evaluation includes a successful live ZIP-completeness answer, a corrected and retested borough-rate answer, and a correctly declined ZIP-per-capita question. The new temporal question is documented in app.toml and verified against the latest cloud snapshot; not every possible prompt has been tested live.

The latest project pipeline run, [run 47934221833](https://github.com/mx2336-lgtm/data-infra-project1/actions/runs/47934221833), completed successfully on December 7 and read back nine published tables from MotherDuck. The verified snapshot contained 4,300 requests from November 30, 2026 00:00:33 through December 5, 2026 01:49:50, New York local time. The separate [peer-review response](peer_review_response.md) records the test results and the [current findings](findings.md) labels these numbers as snapshot-specific.

**Governance:** The app uses public, aggregated NYC 311 request data. Gemini receives the question, table/schema context and SQL errors; the explanation step can receive up to 50 result rows. The app omits names, street addresses, coordinates and free-text narratives from its published tables. The interface discloses the AI provider and this data flow. This course prototype is not suitable for private records without approved provider, retention, access-control and minimization decisions.
