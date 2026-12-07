# Final project readiness · rubric evidence

**Reviewed against:** the six 5% criteria in the December 7 Canvas screenshot and the course repository's final-project brief.  
**Repo:** [data-infra-project1](https://github.com/mx2336-lgtm/data-infra-project1) · **App:** [nyc-noise-mx2336.streamlit.app](https://nyc-noise-mx2336.streamlit.app/).  
**Evidence date:** December 7, 2026. Updates dated December 7 were made after the December 6 final-project deadline; the commit history records their actual date.

| Criterion | Evidence | Status / remaining action |
|---|---|---|
| Reliable pipeline | Daily GitHub Actions at 11:17 UTC; [Dec 7 run 47934221833](https://github.com/mx2336-lgtm/data-infra-project1/actions/runs/47934221833) passed and read back the nine published tables. [Run 46212781487](https://github.com/mx2336-lgtm/data-infra-project1/actions/runs/46212781487) documents an intentional empty-input validation failure that stopped before publication. | Evidence present. Before presenting, open the Actions page and confirm the latest scheduled run remains green. |
| Validation and “ready” | Ten custom checks plus the supplied nonempty check; checks cover IDs, dates/category, freshness, volume and population/reference consistency. See project.toml and dated results in findings.md. | Evidence present. Explain that thresholds catch common source failures but do not validate whether a complaint is true. |
| Documented, guarded, traceable AI | data_dictionary.md covers all nine project tables; app.toml sets examples and query instructions; the app shows SQL and rows with a 200-row limit; app_evaluation.md and peer_review_response.md record evaluated answers and an improvement. | Evidence present. A prompt evaluation is evidence for tested cases, not a guarantee for every question. |
| Usable by a non-technical person | Public Streamlit app, plain-language title/description and five example questions; it displays coverage and is instructed to decline unsupported ZIP per-capita questions. Peer-review response documents live checks. | App URL is public. Wake it on presentation day and check the examples in the guide. |
| Architecture note | architecture.md describes the source-to-answer flow, three choices and tradeoffs, limits, data leaving the project and AI assistance. | One-page note is present with direct repo and app links. |
| Communication | README.md links all project materials; findings.md dates its results; final_project_report.md summarizes the work; presentation_guide.md prepares the talk and live Q&A. | Review and rehearse the explanation so you can defend the choices and limitations. |

## Submission and presentation

The repository's course brief says to submit the public repository URL, public app URL and one-page architecture note on CourseWorks. This document does not submit anything on CourseWorks. The presentation guide provides the four-minute walkthrough and two-minute live Q&A structure.

The Canvas screenshot labels the six items as a 30% final-presentation rubric, while the course repository brief lists a 40% final project and 20% presentation. The deliverables and criteria overlap, but the weights differ; confirm the grading weight with the instructor if needed.
