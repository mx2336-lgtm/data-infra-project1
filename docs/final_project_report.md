# Final project report · NYC residential-noise requests

**Author:** Mengjing Xu  
**App:** [nyc-noise-mx2336.streamlit.app](https://nyc-noise-mx2336.streamlit.app/)  
**Repository:** [github.com/mx2336-lgtm/data-infra-project1](https://github.com/mx2336-lgtm/data-infra-project1)  
**Evidence current through:** December 7, 2026. This report is a supporting summary; the course brief identifies the one-page architecture note, not a separate long report, as the written final-project deliverable.

## Project question and audience

This project gives residents, community boards and planners a simple way to explore where and when NYC 311 recorded residential-noise requests in a recent snapshot. It focuses on descriptive questions: which boroughs and ZIP codes have the most recorded requests, how counts differ from borough population-adjusted ratios, where closure timestamps are missing, and which ZIP/borough combinations appear most often in the observed weekend late-night records. Each answer is paired with its SQL and returned rows so a reader can inspect how the answer was produced.

## Data and pipeline

The main source is the NYC Open Data 311 Service Requests dataset, filtered to the exact category “Noise - Residential.” The API is retrieved in pages of 1,000 rows. The pipeline creates one request-level clean table and eight summaries, including borough/day, borough rates, all-ZIP closure completeness, weekday/hour and weekend-night views. One clean row represents one request ID, not a person or verified event. Requests with an unspecified borough are excluded; invalid ZIPs are made null while the request remains in the clean table.

A daily GitHub Actions workflow runs at 11:17 UTC. Ten project checks plus the course engine's nonempty check cover completeness, identifier quality, date/category plausibility, freshness, volume and reference-data joins. A failure stops publication. Successful runs replace the rolling seven-day snapshot in MotherDuck and read the tables back. The workflow's most recent scheduled success was December 6; a December 7 code-push run also completed successfully and verified nine published tables. The [successful run evidence](https://github.com/mx2336-lgtm/data-infra-project1/actions/runs/47934221833) and [deliberate empty-input failure](https://github.com/mx2336-lgtm/data-infra-project1/actions/runs/46212781487) are preserved in Actions.

## Latest observed results

The verified December 7 snapshot held 4,300 clean requests created from November 30 at 00:00:33 through December 5 at 01:49:50 New York local time. Brooklyn was the raw-count leader with 1,425 requests (33.14%); the Bronx was the population-adjusted leader with 0.881 requests per 1,000 July 2025 reference residents, compared with Brooklyn at 0.537. The denominator changes the comparison, but these are observed-window ratios, not annualized rates or measures of noise exposure.

The highest observed weekend-night ZIP/borough row was ZIP 10460 in the Bronx with 29 requests. It represents one partial observed night ending before 05:59, so it cannot be called a complete-night or typical-weekend ranking. ZIP 11378 had 2 missing closure timestamps among 4 requests (50%); the low denominator makes that percentage unstable, and a missing date does not establish a case is unresolved. These findings are dated and can change with the next rolling snapshot.

## AI interface and peer feedback

The public Streamlit app uses Gemini to propose a SQL query from the published schema and data dictionary. The interface displays the answer, SQL, rows and snapshot context, and constrains outputs to 200 rows. It is expected to decline a ZIP-level per-capita question because no compatible ZIP denominator is present. The engine and SQL guards reduce risk but are not a substitute for database access controls.

Peer feedback highlighted a false refusal to compare ZIP-level closure-date completeness, raw borough counts without population context, and unclear coverage. The project added an all-ZIP summary and clearer query instructions, a versioned borough population reference and rate table, and visible snapshot count/time context. The exact before-and-after questions, live app checks, offline tests and caveats are recorded in [peer_review_response.md](peer_review_response.md). The historical five-question Lab 5 exercise remains in [app_evaluation.md](app_evaluation.md).

## Architecture choices and limits

The seven-day window keeps requests recent and downloads manageable but loses long-term history and can contain partial days. Weekend nights are explicitly defined as Friday/Saturday 22:00 through 05:59 the next morning, which resolves the midnight boundary but does not make observed nights complete. Eleven readiness checks stop publication on common data problems, but thresholds may reject valid unusual data and cannot verify reported complaints. Summary tables make common questions easier and help constrain the AI, but create maintenance work. Sequential table replacements can leave mixed versions after a network interruption.

The source data is public; published tables omit names, street addresses, coordinates and free-text narratives. Gemini receives the user's question, schema/dictionary context and SQL errors; the explanation step may receive up to 50 result rows. The app discloses this data flow. Private data would require approved retention and provider terms, access controls, and additional minimization.

**AI assistance:** Codex assisted with code extensions, test design and execution, live app review and documentation. This report summarizes verified project records and explicitly labels limitations. The author should review the code and be able to explain the design and evidence during the presentation.
