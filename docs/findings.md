# NYC residential-noise requests · Findings

**Snapshot verified in MotherDuck:** 2026-11-29T01:47:11.666350+00:00 (UTC), through the [successful Actions run](https://github.com/mx2336-lgtm/data-infra-project1/actions/runs/46212698512). These are dated measurements of a rolling dataset; later daily runs replace the snapshot.

**Coverage:** 5,589 clean requests with 5,589 distinct IDs, 2026-11-22 00:00:06 through 2026-11-27 02:06:22. The run loaded 5,589 raw records, passed the supplied nonempty check and all eight custom checks, and published four tables. All raw records had a known borough in this extract. [Saved cloud readback](../review/labs34_cloud_success.json) retains the figures behind these findings.

## Finding 1 · Brooklyn has the largest recorded borough total

**What I found:** Brooklyn accounts for 1,680 requests, or 30.06% of requests with a known NYC borough. These are total recorded requests, without population adjustment.

**From table:** `course.main.noise_borough_summary`

```sql
SELECT borough, total_requests, pct_of_locatable_requests
FROM course.main.noise_borough_summary
ORDER BY total_requests DESC, borough;
```

**A user could ask:** Which borough has the most residential-noise requests in the current snapshot, and what share does it represent?

## Finding 2 · ZIP 11226 leads the ZIP/borough ranking

**What I found:** ZIP 11226 in Brooklyn has 263 requests, followed by 10456 in Bronx with 196. The ranking treats each ZIP/borough combination separately and excludes records without a valid five-digit ZIP.

**From table:** `course.main.noise_top_zips`

```sql
SELECT zip_code, borough, request_count
FROM course.main.noise_top_zips
ORDER BY request_count DESC, zip_code, borough
LIMIT 5;
```

**A user could ask:** Which five ZIP/borough combinations have the most recorded requests, without population adjustment?

## Finding 3 · 2026-11-22 is the peak observed creation day

**What I found:** 2026-11-22 has 1,594 recorded requests, the largest daily total in the observed extract. The latest observed date, 2026-11-27, has 313, but the last creation timestamp is only 2026-11-27 02:06:22. This cannot establish that a complete latest day was quieter.

**From table:** `course.main.noise_by_borough_day`

```sql
SELECT created_day, sum(request_count) AS citywide_requests
FROM course.main.noise_by_borough_day
GROUP BY created_day
ORDER BY citywide_requests DESC, created_day;
```

**A user could ask:** Which creation day has the most requests, and does the latest day have complete coverage?

## Limits before interpreting these findings

- Requests do not measure noise intensity, unique affected people, verified violations or population-adjusted burden.
- The seven-day cutoff is computed in UTC but NYC creation timestamps are local wall times; the range is not asserted to contain seven complete local calendar days. Publication can lag and the latest observed day is partial.
- Unspecified boroughs are excluded from geographic analysis. Invalid or blank ZIPs become null and remain in borough totals but are excluded from ZIP ranking.
- 313 requests (5.60%) lack a usable closure timestamp. This does not establish that those cases remain open, and administrative closure does not prove resolution. No addresses, coordinates, free text or caller details are published.

**Reproduction and failure protection:** `python pipeline.py` rebuilds the current snapshot. The [deliberate red run](https://github.com/mx2336-lgtm/data-infra-project1/actions/runs/46212781487) rejected empty input; the [verification](../review/labs34_cloud_verification.json) confirms that the last good cloud tables remained unchanged. The earlier local snapshot is retained separately in `review/labs34_local_validation.json`.
