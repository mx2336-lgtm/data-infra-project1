# Response to peer review · residential-noise app

**Improvement date: December 7, 2026.** These changes were made after the December 6 final-project deadline; the original November 29 Lab 5 evaluation remains unchanged below its new update notice. This document records the actual improvement date and does not claim that the changes were submitted before the deadline.

App: https://nyc-noise-mx2336.streamlit.app/

## Feedback and changes

| Peer observation | Change | How it is checked |
|---|---|---|
| The app incorrectly refused to compare ZIP codes by missing closure dates. | Clarified the clean-table fields and aggregation rule in the dictionary and AI instructions; published `noise_zip_summary` for every valid observed ZIP. The example question uses the peer's wording. | Check missing count / same-ZIP total × 100; preserve ZIP text; reconcile ZIP totals plus requests without valid ZIP to the clean total. Repeat the exact question in the live app. |
| High borough counts may reflect population size. | Added a versioned official five-borough population reference and `noise_borough_rates`, including counts, population, reference date and requests per 1,000 residents. | Check unique borough keys, positive denominators and complete joins before publication; independently recalculate every ratio after publication. |
| The actual time period and number of reports are unclear. | Display the retained request count and earliest/latest creation timestamps on the page and attach snapshot context to each successful answer. | The count and timestamps come directly from the clean table. The caption distinguishes global snapshot coverage from any smaller filtered query. |

The existing bar charts and expanded SQL/results are preserved. Rate and percentage charts select the requested measure instead of plotting a population reference date as a trend.

## Population reference and interpretation

The denominator is the **July 1, 2025** resident estimate from U.S. Census PEP Vintage 2025, reproduced by NYC Planning in [Population Estimates and Trends, July 2026, page 26](https://s-media.nyc.gov/agencies/dcp/assets/files/pdf/data-tools/population/population-estimates/new-york-city-population-estimates-and-trends-july-2026.pdf). The five borough estimates total **8,584,629**. See [the versioned CSV](../data/nyc_borough_population_2025.csv) and [source provenance](../reference/population_provenance.json).

The new comparison is **requests in the observed window per 1,000 July 2025 reference residents**, not an annual rate. It does not measure noise exposure, unique people, proven violations, reporting propensity, residential building stock or causal effects. No ZIP population denominator has been added: incident ZIPs are not guaranteed to match Census ZCTAs. The original ZIP-per-capita refusal test therefore remains appropriate.

Missing closure dates describe administrative data completeness, not necessarily unresolved cases. ZIP percentages with small denominators should be interpreted cautiously; every result must show missing and total counts. A latest observed timestamp does not prove that a day is complete.

## Before: reproduced in the live app on December 7

Exact question:

> Compare zip code by the percentage of requests without a recorded closure date. Show each missing count, total count and percentage.

The live app refused, stating that the tables did not contain individual ZIP-level missing-closure breakdowns and that aggregated counts from `nyc_noise_requests` would be needed. This is a false refusal: `zip_code` and `closed_date` already existed in that clean table. A local capture preserves the observed refusal. The fix enables the existing calculation and adds an explicit summary; it does not invent missing source fields.

## Validation

Ten offline tests passed on December 7: ZIP numerator/denominator and leading-zero codes; population joins and ratios; rejection of duplicate/missing/zero population references; dictionary coverage of all published columns; choice of rate chart; coverage/guard behavior; page rendering with both new example buttons; and cloud-evidence verification after reproducing the pandas DATE-to-midnight-TIMESTAMP publication bridge; reading multiple visible Gemini text parts; and rejecting unfinished or empty candidates. The page test uses a local fixture database and mocked AI responses. **It is not a live Gemini evaluation.**

A real public API download on December 7 returned 4,301 raw requests. After excluding one UNSPECIFIED borough, the clean snapshot contained **4,300 requests**, created **November 30, 2026 00:00:33 through December 5, 2026 01:49:50 NYC local time**. All ten custom checks plus the engine nonempty check passed. The seven transformed tables included 170 ZIP summaries and five population-adjusted borough rows. See [the local API verification](../review/peer_local_api_verification.json). This test did not publish to MotherDuck or call Gemini. Temporary API 500/503 responses were retried successfully.

## Verified cloud publication

[Workflow run 47871173026](https://github.com/mx2336-lgtm/data-infra-project1/actions/runs/47871173026) completed successfully on December 7. All 11 validation checks passed, all seven tables were published, and a separate MotherDuck connection read them back and checked IDs, borough/day/ZIP reconciliation, population keys and every normalized ratio. The [actual cloud snapshot](../review/peer_cloud_snapshot.json) was captured at 16:50:49 UTC. It contains 4,300 retained requests, 170 ZIP summaries and five borough-rate rows.

The raw-count leader is Brooklyn with 1,425 requests. The population-adjusted leader is Bronx with 1,239 requests / 1,406,332 reference residents × 1,000 = **0.881**; Brooklyn's ratio is **0.537**. These are observed-window ratios, not annual rates. This illustrates why the peer's normalization suggestion changes the comparison.

ZIP 11378 has 2 missing closure dates among 4 requests = 50%; ZIP 11225 has 29 / 90 = 32.22%. The small denominator in the first row is explicitly cautioned against; a high percentage alone is not a reliable performance ranking.

## Live app verification

The app recovered and was tested directly in Chrome on December 7. The header correctly displayed **4,300** records, November 30, 2026 00:00 through December 5, 2026 01:49 in New York local time, and the July 1, 2025 population reference with its official source link.

### Exact ZIP question: successful live answer

The question was repeated using the unchanged peer wording. The app generated:

```sql
SELECT zip_code, boroughs, total_requests, requests_without_closed_date,
       pct_without_closed_date
FROM course.main.noise_zip_summary
ORDER BY pct_without_closed_date DESC, total_requests DESC, zip_code
LIMIT 200
```

It returned **170 rows**. Its explanation correctly reported ZIP 11378 as **2 / 4 = 50%** and ZIP 11225 as **29 / 90 = 32.22%**, matching the independently verified cloud snapshot. It displayed the snapshot count/time caption and cautioned that missing closure dates do not prove a case is open and that percentages with small denominators can be unstable. The original false refusal is therefore resolved in this live test.

### Population comparison: calculation and explanation checks

The first live query correctly selected borough, total_requests, population, requests_per_1000_residents, population_reference_date and interpretation_note from `noise_borough_rates`, ordered by the normalized measure. Its five result rows and rate-axis bar chart matched the cloud snapshot. However, the AI explanation displayed only an incomplete opening clause, so this initial run was graded **weak**, not good.

Inspection found that the original engine read only `parts[0].text`. Gemini's [official API reference](https://aistudio.google.com/api-reference/generate-content) defines message content as ordered parts. The parser now joins all visible text parts in order, excludes thought parts and rejects non-complete finish reasons rather than displaying partial output. The offline UI test now splits both JSON plans and prose across multiple parts, and tests also cover empty and unfinished responses. A fresh live test after this fix produced a complete three-sentence explanation with all five boroughs, counts, populations and normalized values. It matched the cloud snapshot: Bronx 0.881, Brooklyn 0.537, Manhattan 0.498, Queens 0.287 and Staten Island 0.259. Its SQL returned five rows and the bar chart used `requests_per_1000_residents` on the rate axis. This post-fix test is graded **good**. The initial incomplete answer remains documented rather than being overwritten as a success.

### Boundary question: correctly declined

The app was also asked which ZIP has the highest request rate per 1,000 residents. It correctly explained that ZIP-level population denominators are unavailable and that the new population tables operate at borough level. It did not execute SQL or substitute a borough denominator for a ZIP denominator.

The exact observed answers, SQL, result counts, test time and comparison status are preserved in [the live app verification](../review/peer_live_app_verification.json). The page's snapshot context, population source link, complete answer, five-row supporting table and normalized chart were visually checked in the deployed application. The implementation commit is `f35936950a98019a47edc8555f400031652eaf80`.

Earlier browser loading/connection failures and the successful HTTP health check are retained in the work history; they are not counted as successful Gemini evaluations.

The first deployment published all seven tables successfully, but its read-back verification falsely rejected the midnight timestamp representation of the population date. The verifier now normalizes midnight timestamps to their calendar date while rejecting non-midnight reference values; an offline regression test reproduces the publication bridge. The initial workflow failure is preserved in [run 47870443685](https://github.com/mx2336-lgtm/data-infra-project1/actions/runs/47870443685).
