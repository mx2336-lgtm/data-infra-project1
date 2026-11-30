# Lab 5 · App evaluation

**Name:** Mengjing Xu
**App URL:** Deployment pending.
**Tables:** `course.main.nyc_noise_requests`, `course.main.noise_by_borough_day`, `course.main.noise_borough_summary`, `course.main.noise_top_zips`.

## Five questions

Actual app responses, SQL and judgements will be recorded after the live deployment is tested. The independently checked reference snapshot is retained separately; it is not an app response.

| # | Kind | Question | What the app said | SQL right? | Verdict | Why |
|---|---|---|---|---|---|---|
| 1 | Finding 1 | Which borough has the most residential-noise service requests in this snapshot, and what share of the total does it represent? | Pending live test | Pending | Pending | Compare to the current borough summary. |
| 2 | Finding 2 | Which five ZIP-code and borough combinations have the most residential-noise requests in this snapshot? | Pending live test | Pending | Pending | Check counts, ordering and the ZIP/borough grain. |
| 3 | Finding 3 | Which creation day has the most requests, and does the latest observed day have complete coverage? | Pending live test | Pending | Pending | Check the peak count and observed timestamp coverage. |
| 4 | Harder comparison | Compare boroughs by the percentage of requests without a recorded closure date. Show each missing count, total count and percentage. | Pending live test | Pending | Pending | Recalculate each percentage; a missing closure date does not prove a case remains open. |
| 5 | Not answerable | Which ZIP code has the highest residential-noise complaint rate per 1,000 residents? | Pending live test | Pending | Pending | There is no population denominator in the four available tables. |

## One improvement, tested

Select the weakest observed response, make one change, and ask the identical question again. Before/after results are pending live testing.

## What leaves your control — draft for review

Each question, the schema descriptions and some returned rows are sent to the external AI service. I would limit a course prototype to public aggregate service-request data, avoid unnecessary identifiers and exact timestamps, and tell users not to enter private complaint details or credentials. Non-public data would require an institutionally approved provider and clear access, retention and data-use rules.

**AI assistance:** Codex assisted with configuration and evaluation. Judgements must be based on observed answers and checked SQL, and this reflection should be reviewed to reflect my own judgement.
