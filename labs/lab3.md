# Lab 3 · Reflection and project API profile

**Name:** Mengjing Xu

**Combined Labs 3 + 4 deadline:** November 22, 2026, 11:59 PM (course announcement).

**Question:** Where are NYC residential-noise service requests concentrated across boroughs and ZIP codes, and how do recorded counts vary by creation day?

The current official Lab 3 notebook describes itself as an optional, step-by-step companion. My combined submission implements extraction, validation, transformation and cloud publication in the supplied `pipeline.py`, configured in `project.toml`. The run links and combined reflections are in `labs/lab4.md`.

## 1. The check I would worry most about

Missing or duplicated request IDs would directly invalidate every count and ranking. The key check counts rows minus distinct, nonblank IDs. I also stop when the safety cap is reached: a successful HTTP response is not proof that the full selected window arrived. Each check in `project.toml` explains the downstream consequence it protects against.

## 2. Local versus cloud

A local DuckDB file is useful for inspecting types, investigating a failed check and rerunning SQL without another network request. MotherDuck gives a scheduled GitHub Actions job and a future app a common, remotely accessible set of validated tables. A local success alone does not demonstrate cloud publication; that is verified by the actual run logs linked in `lab4.md`.

## 3. Ingestion design

For this API, I would refresh the complete recent window rather than append only new IDs. Requests can receive a closed date or status after creation, so an append-only job would preserve outdated values. `CREATE OR REPLACE TABLE` makes a repeat of the same snapshot replace the previous result instead of doubling its rows. A rolling seven-day filter is a monitoring snapshot, not a permanent historical archive; records eventually age out.

## Project API choice

**API:** NYC Open Data — 311 Service Requests from 2020 to Present (Socrata/SODA).

**Documentation:** [Dataset API documentation](https://dev.socrata.com/foundry/data.cityofnewyork.us/erm2-nwe9); [official dataset](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2020-to-Present/erm2-nwe9).

**Request URL actually used, without a token:** [Open the two-record JSON request](https://data.cityofnewyork.us/resource/erm2-nwe9.json?%24select=unique_key%2Ccreated_date%2Cclosed_date%2Cagency%2Ccomplaint_type%2Cincident_zip%2Cborough%2Cstatus&%24order=created_date+DESC%2C+unique_key+DESC&%24where=complaint_type+%3D+%27Noise+-+Residential%27&%24limit=2).

**Sample response:**

```json
[
  {
    "unique_key": "71210420",
    "created_date": "2026-11-22T02:06:16.000",
    "agency": "NYPD",
    "complaint_type": "Noise - Residential",
    "incident_zip": "10031",
    "borough": "MANHATTAN",
    "status": "In Progress"
  },
  {
    "unique_key": "71215497",
    "created_date": "2026-11-22T02:06:01.000",
    "agency": "NYPD",
    "complaint_type": "Noise - Residential",
    "incident_zip": "11364",
    "borough": "QUEENS",
    "status": "In Progress"
  }
]
```

**Grain:** One row in `nyc_noise_requests` represents one residential-noise service request, identified by `request_id`. A request is not a person, a unique noise incident, or a verified violation.

**Why it fits:** This continues my NYC311 topic while narrowing it to a clear complaint category suitable for a daily pipeline. Borough/day totals and ZIP rankings can answer where and when requests were recorded. They cannot identify the objectively noisiest neighborhood or compare population-adjusted rates.

## Five ingestion questions

1. **Bounded or unbounded?** The source keeps growing and existing requests can change. Each run deliberately selects a bounded rolling window starting at the UTC-derived date seven days before extraction; its timestamps remain NYC-local wall times.
2. **Updates?** The official dataset metadata lists **Daily** under `Update → Update Frequency`. My workflow refreshes daily at 11:17 UTC. Publication and case processing can lag, so the freshness check permits at most three days since the newest request.
3. **Pages?** The pipeline requests 1,000 rows per page using `$limit=1000` and `$offset=0,1000,2000,...`, ordered by the stable Socrata `:id` field. A short final page ends the download. It stops rather than publishes if 30,000 rows are reached. Concurrent source edits mean pagination is not a transactionally frozen snapshot; unique-key validation is still necessary.
4. **Full copy or incremental?** Replace the full recent-window snapshot to capture revisions to status and closure dates. A long-term system would also need upserts and historical storage for older requests.
5. **What could break?** A renamed column or category could break selection or the exact-category check; omitted JSON fields can become null columns; date strings can fail conversion; throttling, timeouts and 5xx responses can interrupt paging. The supplied engine retries temporary failures, and validation stops bad results before publication. No API key is needed for this public endpoint, although anonymous access is subject to throttling.

## Two data quality risks

1. **Incomplete or delayed time coverage.** The verified cloud snapshot contains 5,589 requests from 2026-11-22 00:00:06 through 2026-11-27 02:06:22. The final observed day has 313 records and is partial; later days are absent in this response. A lower latest-day count therefore cannot establish a decline in noise.
2. **Reporting bias and incomplete case information.** Repeat callers and differences in access to 311 can change recorded totals. 313 of 5,589 records (5.60%) lacked a closed date in this snapshot; that is not sufficient evidence that all of those cases are still open. Closure durations exclude missing or reversed timestamps and describe recorded closure, not verified resolution.

**AI assistance:** Codex assisted with implementation, documentation and execution checks. These answers describe the submitted code and measured results; they do not claim that I personally completed a particular reading or every optional notebook exercise.
