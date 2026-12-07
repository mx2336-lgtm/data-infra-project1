# Data dictionary · filled example

This short example shows how to describe representative tables in the NYC residential-noise project. It is illustrative; the complete [data dictionary](data_dictionary.md) covers every published table.

## About this project

**Project:** NYC residential-noise requests.  
**Source:** NYC Open Data, 311 Service Requests from 2020 to Present; selected category: Noise - Residential.  
**Refresh:** A daily workflow replaces the current seven-day rolling request snapshot. The borough population reference is versioned separately and is not refreshed daily.  
**Removed or changed:** Requests with unknown boroughs are excluded from this clean product. Blank or malformed ZIP codes become null; the request remains in borough counts. A closure timestamp before creation is flagged and excluded from duration calculations.

## Table 1 · course.main.nyc_noise_requests

**What it is:** Clean, request-level records.  
**One row:** One NYC 311 request ID. It is not one caller, verified incident or violation.  
**Built from:** The NYC 311 API response.

| Column | Type | Meaning | Units or allowed values | Example |
|---|---|---|---|---|
| request_id | Text | Source unique key | Nonblank, unique identifier | 71210420 |
| created_date | Timestamp | Time request was created | New York local wall time | 2026-11-30 00:00:33 |
| borough | Text | Borough label | BRONX, BROOKLYN, MANHATTAN, QUEENS, STATEN ISLAND | BROOKLYN |
| zip_code | Text, nullable | Incident ZIP | Five digits when valid; keep as text | 11214 |
| closed_date | Timestamp, nullable | Recorded administrative closure time | Null does not prove the case remains open | blank |
| is_weekend_late_night | Boolean | Whether the request falls in the selected weekend-night hours | Friday/Saturday 22:00 through next morning 05:59 | true |

## Table 2 · course.main.noise_borough_rates

**What it is:** A population-adjusted borough comparison.  
**One row:** One borough in the current request snapshot.  
**Built from:** Borough summary joined to a one-row-per-borough population reference.

| Column | Type | Meaning | Units or allowed values | Example |
|---|---|---|---|---|
| borough | Text | NYC borough join key | Five uppercase borough names | BRONX |
| total_requests | Integer | Requests retained for that borough | Count within current window | 1239 |
| population | Integer | July 1, 2025 resident estimate | Residents; PEP Vintage 2025 | 1406332 |
| requests_per_1000_residents | Number | 1000 × total requests ÷ population | Requests per 1,000 reference residents, not annualized | 0.881 |
| population_reference_date | Date | Date attached to the denominator | 2025-07-01 | 2025-07-01 |

## Table 3 · course.main.noise_weekend_night_zips

**What it is:** A ranking of observed requests during weekend late nights.  
**One row:** One valid ZIP and borough combination with at least one observed request in the selected hours.  
**Built from:** Clean request rows. Null ZIPs are excluded.

| Column | Type | Meaning | Units or allowed values | Example |
|---|---|---|---|---|
| zip_code | Text | Incident ZIP | Five-digit text, not necessarily a Census ZCTA | 10460 |
| borough | Text | NYC borough | Uppercase borough label | BRONX |
| request_count | Integer | Qualifying requests in the retained snapshot | Count; no claim that night was fully observed | 29 |
| observed_weekend_nights | Integer | Distinct night-start dates with observed requests | Does not certify complete nights | 1 |
| coverage_note | Text | Night definition and coverage caveat | A night can be partial | Observed requests only; nights may be partial |

## What the example cannot establish

The December 7 verified snapshot ended at 01:49:50 on December 5, so the last observed weekend night was partial. A high request count is not a noise measurement. A rate using borough population cannot be interpreted as a ZIP-level rate. See the complete dictionary for all nine project tables, their columns, caveats and sample queries.
