# Final presentation guide · 4 minutes + 2 minutes Q&A

**Project:** NYC residential-noise requests  
**App:** [nyc-noise-mx2336.streamlit.app](https://nyc-noise-mx2336.streamlit.app/) · **Repo:** [data-infra-project1](https://github.com/mx2336-lgtm/data-infra-project1)

The official course structure is 30 seconds on the user question, 90 seconds of live demo, 45 seconds on architecture, 45 seconds on decisions and 30 seconds on limits. Keep the app open before class; wake it on presentation day and check the latest scheduled Actions run is green. Because this is a rolling dataset, check the app's current coverage before repeating any numbers below.

## Speaking script

### 0:00–0:30 · The question

“I built this for residents, community boards and planners who want to explore where NYC 311 recorded residential-noise requests. The app compares recorded counts, borough-level population ratios, closure-date completeness and the times represented in the current snapshot. These are reports, not sound measurements or confirmed violations.”

### 0:30–2:00 · Live demo

1. Open the app and read the current record count and earliest/latest creation timestamps.
2. Ask: “Compare boroughs by residential-noise requests per 1,000 residents in this snapshot. Show counts, population and the population reference date.”
3. Open “How this answer was made.” Point to the SQL table, the five returned rows and the population reference date. Explain that July 2025 is a reference denominator and the ratio is not annualized.
4. Ask: “Compare ZIP code by the percentage of requests without a recorded closure date. Show each missing count, total count and percentage.” Point to the numerator and denominator; say a missing date does not prove a case remains open.

If the app is slow, use one question and spend the remaining time on the already visible SQL and rows; do not invent a result from memory.

### 2:00–2:45 · How the system works

“The pipeline downloads the public NYC 311 data daily, cleans and checks it, then publishes nine tables to MotherDuck. The Streamlit app reads the documented tables. Gemini proposes SQL; the query is constrained, and the page shows the SQL and rows so a person can inspect the answer. If data checks fail, the workflow stops before publication.”

### 2:45–3:30 · Three decisions

“I kept a seven-day rolling snapshot to keep the data current and the download manageable, but that means no long-term trend. I define a weekend night as Friday or Saturday at 10 PM through 5:59 AM the next morning, so a night crossing midnight stays together. I added population-based borough rates after peer feedback, but not ZIP rates because the data lacks a compatible ZIP denominator. I also added a closure-date summary at ZIP level and visible date coverage.”

### 3:30–4:00 · Limits

“The app counts requests, not measured noise, unique people or violations. The latest date or night may be partial. A missing closure timestamp does not show whether the underlying case is still open. ZIPs are not assumed to match Census ZCTAs, and population rates are borough-level only.”

## Likely audience questions to try through the app

- Which ZIP/borough combinations had the most weekend late-night requests in the current snapshot? Show observed nights and time coverage.
- Which creation day had the most requests, and can we tell whether the latest day is complete?
- Which ZIP has the most requests per 1,000 residents? The app should explain why ZIP-level rates cannot be calculated from the current tables.
- Why does the Bronx lead the normalized comparison while Brooklyn has the higher raw count?
- What happens if the latest source data is empty or stale? Point to the validation checks and deliberate-failure Actions run.

## Do before class

- Open the public app once to wake it.
- Check the latest scheduled Actions run; the last verified successful run is linked from final_readiness.md.
- Ask the two demo questions above and check that answers, SQL, rows and coverage display.
- Keep this guide, the architecture note, and the GitHub Actions page ready in browser tabs.
- Rehearse with a timer. Use current on-screen results because daily data changes.
