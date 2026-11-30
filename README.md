# NYCequity — NYC Equity Explorer | Team 10

AI for Urban Data · Fairness. An interactive, independent academic product investigating historical NYC property tax relief application and approval patterns for SCHE and DHE. The supplied official EquityNYC CSV (NYC Open Data 8ek7-jxw6) contained 24,325 rows; 40 verified observations cover indicators 172–175, five income quintiles, and calendar years 2020–2021. No geographic comparison or causal inference is supported by that EquityNYC series. A separate DOF fiscal-year series supports borough-level exemption comparisons. The original CSV export is excluded from Git; `research_evidence.csv` contains the 40 selected public aggregate rows.


## Visual edition — November 30, 2026

The Explore page now opens with a clickable **income evidence atlas** (two programs × five quintiles). Change the measure or calendar year, play/pause the two observed annual snapshots, select a cell to inspect the underlying program/group, and draft a source-linked evidence note directly from the chart. The Compare page adds a zero-centered, shared-scale percentage-point change chart for Q1–Q3. The Overview and About pages provide guided navigation. All visuals are native HTML/CSS/SVG, with no CDN or extra dependencies; no geographic observations or intermediate dates are invented.

The previous Visual Edition changed only `index.html`, `about.html`, `README.md`, and `TEST_STATUS.txt` relative to the previous complete ZIP. The bundled source observations, Flask backend, database schema, tests, research findings, and presentation are unchanged. For the current decade edition, use the seven-file update archive instead. The course portal still receives `index.html`, `about.html`, `app.py`. Keep `.git`, `.venv`, the local SQLite database, and the raw CSV outside the update operation.

The user reports that course staff fixed the upload-stream issue and the course HTML now displays. The November 30 visual edition has not yet been uploaded or verified on the course host; verify both data exploration and the connected note lifecycle after upload. GitHub Pages remains a read-only static fallback.

## Explore the product

- **Explore** (income series): program, measure, year and income highlight controls; fixed 0–100% approval scale, animated bars, two-year playback, evidence table and CSV export. Two actual annual snapshots only; animations do not create new data points.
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

Optional curator actions use a secret configured on the server (`EQUITY_ADMIN_TOKEN`). Local API refresh previously failed with Python SSL certificate verification; the macOS certificate installer lacked permission. Browser CSV import previously returned 403 while direct authorized Python import succeeded. These optional actions are not required to use the verified historical snapshot. Do not disable TLS verification or hardcode tokens. The earlier browser implementation and the new visual edition were checked with mocked API responses. Live curator authentication remains unverified.

## Verification

```sh
EQUITY_BOOTSTRAP=0 python -m unittest -v test_app test_bootstrap test_history
```

The previous backend passed all six tests on the user's Mac on November 28, 2026; the expected simulated upstream OSError was logged. The revised backend adds a route identity and `/index.html` alias only, leaving data and note storage logic unchanged. `test_bootstrap.py` now asserts the identity response as well. Rerun the six existing tests plus two new history tests locally before committing. See `TEST_STATUS.txt` for the distinction between prior real backend tests and this release's browser tests with mocked responses.

## Course submission

Upload **all three** updated files to https://aiforurbandata.com/final/submission/ (Team 10): `index.html`, `about.html`, `app.py`. Preserve previous uploads. `Team10_Executive_Summary.pptx` is a separate deliverable; existing income findings remain valid, but add the decade series and updated UI to the presentation before final delivery. Do not upload or commit the original raw export, local SQLite DB, virtual environment, or secrets.

Check https://aiforurbandata.com/final/10/ and https://aiforurbandata.com/final/10/index.html after upload. Hard refresh. If HTML is actually served, the historical dashboard renders immediately even when the backend is unavailable. If the server returns an empty response or 404, course staff must resolve hosting/upload routing. If the dashboard shows "Saved snapshot · server unavailable", ask staff for the Team 10 API prefix and restart status, then enter the confirmed same-origin path under Data settings. Candidate paths are not verified hosting contracts. Course host must run the Flask application (e.g. WSGI `app:app` if supported), provide writable persistent SQLite storage and HTTPS, and apply public-write rate limits. A private server token is only needed for optional curator actions. Do not use Flask development server as a production service.

Before final acceptance, verify connected server note creation/retrieval/update/history and persistence, obtain Team 9 independent testing, and confirm the two presenters. The evidence assistant is deterministic, not a generative agent; confirm the team's Analysis/Agentic designation and any model requirement. Public deployment has not been verified. If the dataset changes, reconcile the fixed historical scope and presentation findings with the revised source.

## Optional public static demo (GitHub Pages)

Enable Settings → Pages → Deploy from a branch → `main` → `/ (root)`. The expected URL is https://lisa-0831.github.io/nyc-equity-explorer/ (previous deployment confirmed; verify after updating). The `.nojekyll` file lets Pages serve the static files directly. This demo displays the bundled historical data, charts, animation and downloads; it does not execute Flask or persist evidence notes. Use the course-host application for the full data lifecycle. Do not replace the course submission with the demo without instructor approval.

## Decade edition — additional official series
The default route `#/history` explores FY 2016–2025 DOF exemption counts and nominal tax dollar values by borough and citywide. `#/explore` retains the original CY 2020–2021 income-specific EquityNYC analysis. The 120 report rows in `dof_exemptions_2016_2025.csv` include direct report-page URLs and are embedded in both HTML and Python. The new `/api/exemptions` endpoint is read-only; source-linked notes use the existing SQLite lifecycle. No database migration is required. GitHub Pages remains read-only. The course portal still needs only `index.html`, `about.html`, `app.py`. The decade chart is a separate series, not a ten-year approval-rate analysis. Design uses the reference site's Inter, off-white, ink and purple/lavender palette, with fallback fonts.
