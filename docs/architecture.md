# Architecture note

**Project:** NYC residential-noise requests · **Author:** Mengjing Xu · **Updated:** December 7, 2026  
**App:** [nyc-noise-mx2336.streamlit.app](https://nyc-noise-mx2336.streamlit.app/) · **Repo:** [data-infra-project1](https://github.com/mx2336-lgtm/data-infra-project1)

**Audience and question.** Community boards, planners and residents can explore where and when residential-noise requests were recorded, including weekend late nights, and inspect the calculation behind an answer.

## The system

NYC 311 API plus a versioned borough-population file → daily GitHub Actions download → ten custom validation checks and the course engine's nonempty check → nine published MotherDuck tables → Streamlit app, with Gemini proposing SQL from the documented schema → answer, chart, SQL, supporting rows and actual snapshot coverage.

The source is filtered to the exact category “Noise - Residential.” Requests are fetched in pages of 1,000. A clean row is one request ID. The pipeline retains a seven-day rolling snapshot and replaces prior tables after validation. The app caps result rows at 200 and exposes the SQL and returned rows.

## Three decisions and tradeoffs

1. **A seven-day rolling window, with explicit night boundaries.** It keeps downloads small and makes recent questions practical. Friday and Saturday nights begin at 22:00 and run through 05:59 the next morning in New York local time. The window does not preserve history and can include partial days or nights, so it cannot establish long-term trends or a typical weekend.
2. **A defensible “ready to publish” rule.** Eleven checks cover nonempty data, IDs, dates, category, freshness, plausible volume and reference joins. Failures stop publication before tables are replaced; a successful workflow also reads tables back. These thresholds catch common source and pipeline failures, but can reject an unusual valid extract and cannot prove a complaint is true. Table writes are sequential, so a network failure mid-publication can leave mixed versions.
3. **Summaries plus traceable AI queries.** Nine documented tables support common questions; borough rates use July 2025 population estimates. SQL, rows and coverage are visible, with a 200-row cap. This improves answer checking and prevents using borough population as a ZIP denominator, but summaries require maintenance and query guardrails are not a complete security boundary.

## Known limits and data flow

Counts measure requests, not sound levels, unique callers, verified violations or causal effects. A missing closure date is not proof that a case remains open. Borough rates are observed-window request counts per 1,000 July 2025 reference residents, not annual rates; ZIP population rates are unsupported. Source lag and partial latest dates remain possible. The project uses public data, omits names, street addresses, coordinates and narratives, and keeps credentials in service secrets. Gemini receives questions, schema/dictionary context and SQL errors; the explanation step may receive up to 50 result rows. The UI discloses this. Private data would require a separate approved privacy and access design.

**AI use:** Codex assisted with implementation extensions, checks and drafting. The course engines supplied the scaffold. The author should review the repository and be ready to explain these decisions.
