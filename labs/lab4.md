# Labs 3 + 4 · Pipeline submission

**Name:** Mengjing Xu
**Due:** Sunday, November 22,2026 at 11:59 PM (course timezone).

## Question and submission

Where are NYC residential-noise service requests concentrated across boroughs and ZIP codes, and how do recorded counts vary by creation day?

The supplied course engine is unchanged. `project.toml` configures my API, eight checks with reasons, one clean table and three analysis tables. `docs/findings.md` reports three numerical findings; `docs/data_dictionary.md` describes every published table. The official notebook is optional in the current template; the implemented and tested pipeline is this combined submission.

## Run evidence

Run links and final cloud verification are added after actual execution, before this submission is finalized.

**Tables:** `course.main.nyc_noise_requests`, `course.main.noise_by_borough_day`, `course.main.noise_borough_summary`, `course.main.noise_top_zips`.

## Reflections

**1. My checks.** Missing or duplicated request IDs would most directly compromise every request count and ranking. A user could misidentify a ZIP as a priority area because the same request appeared twice. The completeness cap and freshness check also prevent a truncated or stale extract from looking like a real fall in requests. A deliberately empty extract is used to demonstrate that validation stops the run before publication.

**2. Run it twice.** Each run loads a fresh `raw` table, rebuilds derived tables with `CREATE OR REPLACE`, and replaces the MotherDuck tables rather than appending. Replaying the same measured input locally preserved the row counts of all four tables (5463,30,5,20). With new source updates a second live run can legitimately change the counts, but should not double them. Cloud verification is tied to the real run links above, not inferred from local testing alone.

**3. Schedule.** The official source metadata lists daily updates. A daily run at 11:17 UTC is appropriate for a monitoring app, but is not a promise of real-time case status. I replace the full recent window so that changes to existing requests, such as closure dates, are included. Requests older than the moving cutoff age out. A historical app would require a separate upsert/history design; the newest day may be incomplete and should not be compared with a full day as if coverage were equal.

**4. What leaves my control.** This project uses public administrative data and intentionally excludes addresses, exact coordinates, caller information and free text. That reduces exposure but does not make every possible example harmless: fine-grained timestamps and identifiers should be minimized in prompts. Users could type private complaint details or credentials, so the app should provide a clear privacy notice and avoid forwarding unnecessary sensitive text to a free AI service. Aggregate counts also reflect reporting behavior and should not be described as unbiased measures of neighborhood noise or resident need.

## Reproduce

`python pipeline.py` runs the entire configured pipeline. The Actions workflow uses the existing `MOTHERDUCK_TOKEN` secret without printing or committing it. Its manual `break_it` input deliberately empties `raw` before validation. No token is present in the submitted configuration or examples.

**AI assistance:** Codex assisted with code configuration, documentation and execution. All numerical findings are backed by measured tables. No claim is made that every optional exercise or a personal reading was completed.
