# NYCequity — NYC Equity Explorer | Team 10

AI for Urban Data · Fairness. An interactive, independent academic product investigating historical NYC property tax relief application and approval patterns for SCHE and DHE. The supplied official EquityNYC CSV (NYC Open Data 8ek7-jxw6) contained 24,325 rows; 40 verified observations cover indicators 172–175, five income quintiles, and calendar years 2020–2021. No geographic comparison or causal inference is supported. The original CSV export is excluded from Git; `research_evidence.csv` contains the 40 selected public aggregate rows.

## Explore the product

- **Explore** (default): program, measure, year and income highlight controls; fixed 0–100% approval scale, animated bars, two-year playback, evidence table and CSV export. Two actual annual snapshots only; animations do not create new data points.
- **Overview**: key findings and context. **Compare & trends**: shared-scale SCHE/DHE bars, two-year slope charts and application count changes. **Evidence notes**: submit, retrieve, revise, and inspect revision history against the actual server. **About the data**: methodology, prompt specification and infrastructure. **Data settings**: source provenance, backend connection and optional curator actions.
- The single-file `index.html` contains the same 40 source observations and stable IDs as the Python bootstrap. It renders without a network/CDN or working API. On startup it probes same-origin candidate API prefixes; only an endpoint returning Team 10's identity (`team: "10", app: "nyc-equity-explorer"`) from health and data is accepted. Offline mode is explicitly read-only: no note saves, no fake success and no curator actions. Browser playback and data export continue to work. No credentials are sent during discovery. This is a historical snapshot, not real-time data.

## Local setup

Python 3.10+ and Flask; use the existing virtual environment if already installed.

```sh
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:8000/. A fresh empty SQLite database is initialized with the bundled 40 observations. Existing snapshots, notes and revision history are preserved. Set `EQUITY_DB` to an absolute writable database path if needed. The source timestamp is the original CSV import, not startup time. No admin token is needed for reading or public evidence notes. Keep edit tokens private. Never store secrets or personal data in evidence notes.

Optional curator actions use a secret configured on the server (`EQUITY_ADMIN_TOKEN`). Local API refresh previously failed with Python SSL certificate verification; the macOS certificate installer lacked permission. Browser CSV import previously returned 403 while direct authorized Python import succeeded. These optional actions are not required to use the verified historical snapshot. Do not disable TLS verification or hardcode tokens. The new browser implementation was checked with mocked API responses and headers; live curator authentication remains unverified.

## Verification

```sh
EQUITY_BOOTSTRAP=0 python -m unittest -v test_app test_bootstrap
```

The previous backend passed all six tests on the user's Mac on November 28, 2026; the expected simulated upstream OSError was logged. The revised backend adds a route identity and `/index.html` alias only, leaving data and note storage logic unchanged. `test_bootstrap.py` now asserts the identity response as well. Rerun the six tests locally before committing. See `TEST_STATUS.txt` for the distinction between prior real backend tests and this release's browser tests with mocked responses.

## Course submission

Upload **all three** updated files to https://aiforurbandata.com/final/submission/ (Team 10): `index.html`, `about.html`, `app.py`. Preserve previous uploads. `Team10_Executive_Summary.pptx` is a separate deliverable; existing research findings remain valid. Do not upload or commit the original raw export, local SQLite DB, virtual environment, or secrets.

Check https://aiforurbandata.com/final/10/ and https://aiforurbandata.com/final/10/index.html after upload. Hard refresh. If HTML is actually served, the historical dashboard renders immediately even when the backend is unavailable. If the server returns an empty response or 404, course staff must resolve hosting/upload routing. If the dashboard shows "Saved snapshot · server unavailable", ask staff for the Team 10 API prefix and restart status, then enter the confirmed same-origin path under Data settings. Candidate paths are not verified hosting contracts. Course host must run the Flask application (e.g. WSGI `app:app` if supported), provide writable persistent SQLite storage and HTTPS, and apply public-write rate limits. A private server token is only needed for optional curator actions. Do not use Flask development server as a production service.

Before final acceptance, verify connected server note creation/retrieval/update/history and persistence, obtain Team 9 independent testing, and confirm the two presenters. The evidence assistant is deterministic, not a generative agent; confirm the team's Analysis/Agentic designation and any model requirement. Public deployment has not been verified. If the dataset changes, reconcile the fixed historical scope and presentation findings with the revised source.
