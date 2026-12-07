# NYC residential-noise requests · findings

**Current evidence date:** December 7, 2026.  
**Successful cloud run:** [GitHub Actions run 47934221833](https://github.com/mx2336-lgtm/data-infra-project1/actions/runs/47934221833).  
**Snapshot:** 4,300 clean requests, all with distinct request IDs, created from November 30, 2026 00:00:33 through December 5, 2026 01:49:50 New York local time. The pipeline loaded nine project tables and verified them by reading the published MotherDuck tables back. These are dated results from a rolling snapshot, not permanent totals.

## Finding 1 · Brooklyn has the highest raw borough count

Brooklyn had 1,425 requests, 33.14% of the 4,300 retained requests. The next highest count was the Bronx with 1,239. The ranking is based on request totals, not population-adjusted rates.

    SELECT borough, total_requests, pct_of_locatable_requests
    FROM course.main.noise_borough_summary
    ORDER BY total_requests DESC, borough;

## Finding 2 · The population-adjusted ranking differs

The Bronx had the highest observed-window ratio: 1,239 requests per 1,406,332 July 2025 reference residents, or 0.881 requests per 1,000. Brooklyn had 1,425 requests and a ratio of 0.537 per 1,000. The raw-count leader and rate leader differ. These are not annual rates, measures of noise exposure, or estimates of unique people affected. The population reference is borough-level and dated July 1, 2025.

    SELECT borough, total_requests, population, requests_per_1000_residents,
           population_reference_date, interpretation_note
    FROM course.main.noise_borough_rates
    ORDER BY requests_per_1000_residents DESC, borough;

## Finding 3 · The top observed weekend-night ZIP row is based on a partial night

ZIP 10460 in the Bronx had 29 recorded requests in the weekend-night summary. The row represents one observed night, from Friday December 4 at 22:04:50 to Saturday December 5 at 01:03:02, New York time. The snapshot ended at 01:49:50, before the defined 05:59 end of the night. This supports a description of observed records only; it cannot establish a complete-night ranking or typical weekend pattern.

    SELECT zip_code, borough, request_count, observed_weekend_nights,
           first_observed_request, last_observed_request, coverage_note
    FROM course.main.noise_weekend_night_zips
    ORDER BY request_count DESC, zip_code, borough
    LIMIT 10;

## Finding 4 · ZIP closure completeness needs denominators

ZIP 11378 has 2 requests without a recorded closure date out of 4, or 50%. This is a very small denominator and should not be described as evidence that cases remain unresolved or as a stable ZIP ranking. The peer review also surfaced ZIP 11225 with 29 of 90 (32.22%). A missing administrative timestamp describes the data field, not the real-world case status.

## What the snapshot cannot establish

- 311 requests are reports, not sound levels, verified violations, unique callers or causal evidence.
- Source data may lag. The most recent day and night may be partial; the end timestamp is not a coverage guarantee.
- Seven-day snapshots replace one another, so these tables do not preserve a long-term time series.
- ZIP incident geographies are not guaranteed to match Census ZCTAs. Borough population cannot be used as a ZIP denominator.
- The latest pipeline verified 11 checks and nine data tables. The daily schedule is 11:17 UTC; the [latest scheduled successful run](https://github.com/mx2336-lgtm/data-infra-project1/actions/runs/47690882923) was Dec 6, followed by the successful Dec 7 push run above. A [deliberate validation-failure run](https://github.com/mx2336-lgtm/data-infra-project1/actions/runs/46212781487) shows that empty raw input stops the pipeline before publication.

The earlier Lab 3 snapshot from November 29 reported 5,589 requests and a different leading borough. That older analysis is retained in the Git history and in the November 29 Lab 5 evaluation; it is not the current snapshot described here.
