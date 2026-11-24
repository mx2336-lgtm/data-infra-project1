# NYC residential-noise requests · Findings

**Snapshot captured:** 2026-11-24T04:04:15.526741+00:00 (UTC). These figures are a dated audit of a rolling dataset, not predictions or permanent totals. The published tables refresh independently on later pipeline runs.

**Coverage:** 5,463 raw requests, 2026-11-17 00:00:09 to 2026-11-22 02:06:16; 0 records removed for an unspecified borough in this measured snapshot. Eight custom checks and the supplied nonempty check passed. Cloud evidence is linked from `labs/lab4.md`.

## Finding 1 · Brooklyn has the largest recorded borough total

**What I found:** Brooklyn accounts for 1,866 requests, or 34.16% of requests with a known NYC borough in this snapshot. This is a total request count, not a per-capita comparison.

**From table:** `course.main.noise_borough_summary`

```sql
SELECT borough, total_requests, pct_of_locatable_requests
FROM course.main.noise_borough_summary
ORDER BY total_requests DESC, borough;
```

**A user could ask:** Which borough has the most residential-noise requests in the current snapshot, and what share does it represent?

## Finding 2 · ZIP 11226 leads the ZIP/borough ranking

**What I found:** ZIP 11226 in Brooklyn has 256 requests, followed by 11214 in Brooklyn with 169. The ranking combines ZIP and borough, and excludes records without a valid five-digit ZIP.

**From table:** `course.main.noise_top_zips`

```sql
SELECT zip_code, borough, request_count
FROM course.main.noise_top_zips
ORDER BY request_count DESC, zip_code, borough
LIMIT 5;
```

**A user could ask:** Which five ZIP/borough combinations have the most recorded requests, without population adjustment?

## Finding 3 · November 21 is the peak observed creation day

**What I found:** 2026-11-21 has 1,609 recorded requests, the largest daily total in the observed extract. November 22 has 359 records, but the latest creation timestamp is only 02:06:16 on that date. This comparison cannot establish that a complete November 22 was quieter.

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
- The seven-day cutoff is computed in UTC but NYC creation timestamps are local wall times; the range is not asserted to contain seven complete local calendar days.
- The latest days can be incomplete and cases can change after extraction. Rows with unspecified boroughs are deliberately excluded from geographic analysis. Invalid or blank ZIPs become null and are retained in borough totals, but excluded from ZIP ranking.
- Missing closure dates are not proof of unresolved cases; closure time is an administrative field. No address, coordinates, free text or caller details are published by this pipeline.

**Reproduction:** `python pipeline.py` rebuilds the current snapshot. `review/labs34_local_validation.json` and its run log retain the measured counts reported above.
