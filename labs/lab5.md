# Lab 5 · An AI app for residential-noise request data

**Name:** Mengjing Xu  
**App URL:** https://nyc-noise-mx2336.streamlit.app/  
**Repository:** https://github.com/mx2336-lgtm/data-infra-project1

The public Streamlit app uses the course-provided `app.py` engine, Python 3.12, four published residential-noise tables from `project.toml`, and the completed [data dictionary](../docs/data_dictionary.md). `app.toml` supplies the title, description, four example questions and query instructions. Credentials are configured in Streamlit Secrets and are not included in the repository.

The [evaluation](../docs/app_evaluation.md) records five actual live tests on November 29, 2026, including a correct refusal of a population-adjusted ranking that the available tables cannot answer. The weakest answer initially missed the latest-day part of a date question; changing only `extra_instructions` and retesting the identical question produced separate peak/latest counts and an explicit unknown completeness status. The intermediate overstatement and final refinement are both documented.

The app's sharing dialog was checked and showed **Make this app public** enabled. Results describe the current rolling snapshot and may change after the next successful daily pipeline run. The earlier Lab 4 findings remain dated historical observations.

**AI assistance:** Codex assisted with configuration, testing, SQL review and documentation. Actual responses, inspected result rows and reference snapshot values are distinguished in the evaluation.
