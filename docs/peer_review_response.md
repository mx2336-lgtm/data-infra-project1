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

Eight offline tests passed on December 7: ZIP numerator/denominator and leading-zero codes; population joins and ratios; rejection of duplicate/missing/zero population references; dictionary coverage of all published columns; choice of rate chart; coverage/guard behavior; page rendering with both new example buttons; and cloud-evidence verification after reproducing the pandas DATE-to-midnight-TIMESTAMP publication bridge. The page test uses a local fixture database and mocked AI responses. **It is not a live Gemini evaluation.**

A real public API download on December 7 returned 4,301 raw requests. After excluding one UNSPECIFIED borough, the clean snapshot contained **4,300 requests**, created **November 30, 2026 00:00:33 through December 5, 2026 01:49:50 NYC local time**. All ten custom checks plus the engine nonempty check passed. The seven transformed tables included 170 ZIP summaries and five population-adjusted borough rows. See [the local API verification](../review/peer_local_api_verification.json). This test did not publish to MotherDuck or call Gemini. Temporary API 500/503 responses were retried successfully.

Cloud publication and live before/after outcomes are recorded below after they are observed.

The first deployment published all seven tables successfully, but its read-back verification falsely rejected the midnight timestamp representation of the population date. The verifier now normalizes midnight timestamps to their calendar date while rejecting non-midnight reference values; an offline regression test reproduces the publication bridge. The initial workflow failure is preserved in [run 47870443685](https://github.com/mx2336-lgtm/data-infra-project1/actions/runs/47870443685).
