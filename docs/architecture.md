# Architecture note

**Project:** NYC residential-noise requests  
**Author:** Mengjing Xu | Updated December 7, 2026  
**App:** https://nyc-noise-mx2336.streamlit.app/  
**Repo:** https://github.com/mx2336-lgtm/data-infra-project1

**Who it's for and what it answers:** Community boards and planners can locate recorded weekend late-night residential-noise requests and compare borough counts with population-adjusted ratios, inspecting each calculation.

## The system

```text
[NYC 311 API + versioned borough population CSV]
        | GitHub Actions daily, 11:17 UTC
        v
[Load and validate: 11 checks] -- fail --> stop; no publication
        | all pass
        v
[MotherDuck: 9 project tables + publication audit]
        |
[Streamlit] <--> [Gemini 3.5 Flash Lite: schema -> SELECT]
        |
[Answer + chart + SQL/rows + actual record/date coverage]
```

The pipeline requests `Noise - Residential` in 1,000-row pages. One clean row represents one request ID. Cleaning removes unknown boroughs, turns malformed ZIPs into nulls, and flags reversed closure dates. Summaries cover geography, weekday/hour, weekend nights, closure-date completeness and borough population ratios.

## Three decisions and their tradeoffs

| Decision | What I chose | What I didn't choose | The tradeoff: what I gained, what I gave up |
|---|---|---|---|
| 1. Observation window | Replace a recent snapshot beginning at the UTC-derived date seven days earlier. Weekend nights start Friday/Saturday at 22:00 and end at 05:59 the next morning. | 30-day history; calendar-only weekend filters. | Smaller downloads support recent questions; the night definition avoids midnight ambiguity. The system cannot establish typical weekend behavior or long-term trends. Partial nights remain possible. |
| 2. Definition of ready | Ten custom checks plus the engine nonempty check enforce IDs, dates, categories, freshness and population joins. Require at least 100 rows, fewer than 30,000, and a newest request within three days. | Publish every response, including near-empty or capped extracts. | Failed checks stop publication and preserve the previous snapshot. Thresholds allow source lag but may reject unusual valid data. Checks cannot verify that every complaint is true. |
| 3. Traceable AI queries | Publish nine documented tables, use matching borough populations, display supporting SQL/rows, limit results to 200 rows and roll back query transactions. | Rely only on raw rows or show an unsupported AI explanation. | Summaries corrected a peer-observed ZIP false refusal and simplify common questions. They add schema maintenance. SQL guards reduce risk but remain incomplete. |

## What it handles well, and what it can't do

**Handles well:** Comparing missing closure dates by ZIP with both numerator and denominator, and ranking observed borough requests per 1,000 July 2025 reference residents. Browser tests matched cloud results.

**Known limits:**

1. Counts describe reporting activity, not measured noise, unique people or proven violations. Missing closure dates do not prove unresolved cases. ZIP population rates remain unsupported.
2. Source updates can lag and the latest day/night may be partial. Historical windows are not retained. Sequential table publication can leave mixed snapshots after a network failure.

## What leaves my control

Gemini receives questions, schema/dictionary context and SQL errors; explanation requests also send up to 50 result rows. MotherDuck hosts published public data. Names, addresses, coordinates and narratives are omitted, and credentials remain in service secrets. Private data would require an approved privacy and access design.

## AI use

Codex assisted code, tests and documentation using course engines. Automated checks, cloud read-back and browser tests support the reported behavior. The student must understand and confirm this draft before submission.
