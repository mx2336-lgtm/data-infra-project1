# NYC residential-noise requests

A public data app for community boards, planners and residents to explore recent NYC 311 residential-noise requests and check the calculation behind each answer.

**[Open the live app](https://nyc-noise-mx2336.streamlit.app/)** · **[Open the public repository](https://github.com/mx2336-lgtm/data-infra-project1)**

## Start here

- [One-page architecture note](docs/architecture.md) — system, three design choices and tradeoffs, limits, data flow and AI use.
- [Final project report](docs/final_project_report.md) — concise project overview and evidence; supplementary, not a separate required submission in the course brief.
- [Presentation guide](docs/presentation_guide.md) — four-minute talk, live demo steps and likely audience questions.
- [Final readiness checklist](docs/final_readiness.md) — the rubric items and where their evidence lives.
- [Data dictionary](docs/data_dictionary.md) — all published tables, grain, columns and caveats.
- [Filled dictionary example](docs/data_dictionary_example.md) — a short example of how to read representative tables.
- [Current findings](docs/findings.md) — dated results from the latest verified snapshot.
- [App evaluation](docs/app_evaluation.md) — five-question Lab 5 evaluation and tested improvement.
- [Peer feedback response](docs/peer_review_response.md) — what changed after feedback and what was retested.

## What it answers

The app explores where and when recorded residential-noise requests appear in the retained snapshot. It supports counts by borough, ZIP and date; weekend late-night ZIP/borough rankings; borough comparisons per 1,000 reference residents; and missing-closure-date percentages by ZIP. It shows generated SQL and supporting rows, and should decline questions without the required denominator.

One row represents one 311 service request, not one person or confirmed noise event. The live source is NYC Open Data's 311 Service Requests dataset, filtered to the exact category “Noise - Residential.” A versioned July 1, 2025 borough population estimate supports borough-level normalization only. No ZIP-level population rate is published.

## How the data moves

NYC 311 API and a versioned borough population file → daily GitHub Actions download and validation → MotherDuck tables → Streamlit app, with Gemini generating a SQL plan from the documented schema → answer with SQL, rows, chart and observed time coverage.

The pipeline replaces a seven-day rolling snapshot and runs ten custom checks plus the course engine's nonempty check before publishing. On validation failure it stops before publication. Publication replaces tables sequentially, so a network interruption during that stage could leave mixed table versions. The SQL layer limits returned rows and uses the course-provided query checks; these are safeguards, not a complete security boundary.

## Latest verified snapshot

On December 7, 2026, a successful workflow run read back nine tables containing 4,300 clean requests created from November 30 at 00:00:33 through December 5 at 01:49:50 New York time. The data is a moving snapshot, so current results may differ. See [the successful run](https://github.com/mx2336-lgtm/data-infra-project1/actions/runs/47934221833) and [current findings](docs/findings.md).

## Reproduce and interpret

Use Python 3.12 and the packages in requirements.txt. Run python pipeline.py for a local pipeline run; MotherDuck publication requires a secret token. Start the app with streamlit run app.py. Never place API keys or database tokens in tracked files.

Counts measure recorded reporting activity, not sound levels, unique affected people, violations or causes. Missing closure dates do not prove a request remains open. Recent days and weekend nights may be partial, and earlier windows are not retained. Read the data dictionary and architecture note before comparing results.

**AI use and authorship:** The course engines provided the project scaffold. Codex assisted with code extensions, checks, live-browser evaluation and documentation. The author should review the repository, understand the decisions, and confirm the final CourseWorks submission and presentation materials.
