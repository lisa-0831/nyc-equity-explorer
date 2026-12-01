# NYCequity — NYC Equity Explorer | Team 10

AI for Urban Data · Fairness · Cornell Tech, Fall 2026. An independent academic project on who receives NYC property tax relief through two homeowner exemptions: the Senior Citizen Homeowners’ Exemption (SCHE) and the Disabled Homeowners’ Exemption (DHE). Not an official NYC service or eligibility tool.

![Explore page: borough map of senior homeowner exemptions, FY 2025, with Brooklyn selected](docs/screenshots/explore.png)

The site uses two separate official datasets and never merges them:

- **DOF Annual Property Tax Report, Table 3 (FY 2016–2025).** 120 rows: exemption counts and nominal tax dollar values by borough and citywide, 10 fiscal years × 6 areas × 2 programs. Each row links to its report page. Stored in `dof_exemptions_2016_2025.csv`.
- **EquityNYC (NYC Open Data `8ek7-jxw6`, CY 2020–2021).** The supplied CSV had 24,325 rows. 40 verified observations are retained: indicators 172–175, five income quintiles, two calendar years. Stored in `research_evidence.csv`. These indicators have no geographic breakdown.

Borough exemption counts are not approval rates. The income indicators support description, not geographic or causal claims. The raw CSV export is not committed.

## Site structure

The front end is plain HTML, CSS and JavaScript in two files. There is no framework, build step or CDN script. Both datasets are embedded in `index.html`, so the site renders without a server.

| Page | Route | What it shows |
| --- | --- | --- |
| **Explore** (default) | `#/explore` | Borough map of exemptions or tax dollar value, with Senior / Disabled homeowner toggles. The side panel shows the selected area’s value, change from the previous year, report page link and “Draft an evidence note”. Below it, a FY 2016–2025 chart that also works as the year timeline, with playback. “View source data” opens the table and CSV export. |
| **Income & Equity** | `#/income` | Four tabs: *Who applies?*, *Approval by income*, *What changed?* and *All observations*. The last tab has the program-by-quintile grid, an observation inspector, the evidence assistant and source data with CSV export. |
| **Evidence Notes** | `#/evidence` | Submit, retrieve and revise source-linked notes, with revision history. Requires the Team 10 backend. |
| **About** | `about.html` | Team 10 introduction, research question, findings, both datasets, methods and limits, data processing, infrastructure, evidence assistant specification, validation. |
| Data settings | `#/settings` (footer and About) | Source provenance, backend connection and optional curator actions. |

<table>
<tr>
<td width="50%"><img src="docs/screenshots/explore-trend.png" alt="Ten-year chart for the selected borough, which also works as the year timeline"><br><sub><b>Explore</b> · ten-year chart and timeline for the selected area</sub></td>
<td width="50%"><img src="docs/screenshots/income-approval.png" alt="Reported approval percentage by income quintile for SCHE and DHE, 2020"><br><sub><b>Income &amp; Equity</b> · reported approval by income group</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/screenshots/evidence.png" alt="Evidence Notes page connected to the Team 10 server, with note form and retrieve panel"><br><sub><b>Evidence Notes</b> · submit, retrieve and revise source-linked notes</sub></td>
<td width="50%"><img src="docs/screenshots/about.png" alt="About page: Team 10 introduction with the Analysis Team and Agentic Team"><br><sub><b>About</b> · Analysis Team and Agentic Team, research, methods and infrastructure spec</sub></td>
</tr>
</table>

<p align="center"><img src="docs/screenshots/mobile-explore.png" alt="Explore page on a phone" width="260"><br><sub>Explore on a 390 px phone screen</sub></p>

Old links still work: `#/history` and `#/overview` open Explore, and `#/compare` opens the approval tab of Income & Equity. Before this redesign, `#/explore` opened the income analysis; it now opens the map.

### Design

The design follows NYC transit signage. It uses flat surfaces with no cards, shadows or gradients.

- **Colors.** Paper `#F5F5F0`, ink `#151515`, transit blue `#1746A2`, signal yellow `#F4C430`, pale blue `#C4D6EC`, muted gray `#62676C`, divider `#D1D3D0`.
  - Map scale: `#E8EFF8` → `#1746A2`.
  - Programs: SCHE blue `#1746A2`, DHE orange `#C15D24`.
  - Change charts: negative `#A63B29`, neutral `#E8E8E4`, positive `#1746A2`.
- **Fonts.** Newsreader for headlines, IBM Plex Sans for body text and controls, IBM Plex Mono for numbers. They load from Google Fonts, with system fallbacks.
- **Accessibility.** Text contrast is at least 5.2:1. The controls use native radio buttons and ARIA tabs, and the map, chart timeline and tabs all work from the keyboard.

### Research safeguards

- Charts are descriptive. Nothing claims that a difference has a cause.
- Q4 and Q5 report zero applications and 0% approval in both programs and years. These rows are kept but marked as having an unknown denominator, and they are excluded from gaps and change charts.
- Approval percentages are shown as published and are never recalculated.
- Playback steps only through years that were actually reported.

### Offline and connected modes

On startup the page checks same-origin candidate API paths, starting with `/10/api` (the course host's per-team pattern, e.g. `/09/api`, `/11/api`). It connects only to an endpoint whose health and data responses identify Team 10 (`team: "10"`, `app: "nyc-equity-explorer"`), and it sends no credentials during discovery.

Without a server, the site runs in read-only mode. Exploring the data, playback and CSV export still work. Note saving and curator actions are disabled, and nothing is shown as saved when it wasn’t.

## Local setup

Python 3.10+ and Flask.

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python app.py
```

Open http://127.0.0.1:8000/ (or run `source .venv/bin/activate` and then `python app.py`). If you see `ModuleNotFoundError: No module named 'flask'`, the Python you ran isn’t the project environment.

The first start creates `equity10.sqlite3` and loads it with the 40 bundled income observations. Existing snapshots, notes and revision history are preserved on later starts. Set `EQUITY_DB` to use a different writable database path. The source timestamp is the original CSV import, not the startup time.

Reading data and posting public evidence notes need no admin token. Keep edit tokens private, and never put secrets or personal data in notes.

Optional curator actions (live refresh, CSV import) use a secret configured on the server as `EQUITY_ADMIN_TOKEN`. Do not disable TLS verification or hardcode tokens. Two problems from an earlier release remain unresolved:

- Live NYC Open Data refresh failed Python SSL certificate verification.
- Browser CSV import returned 403, although direct authorized Python import worked.

Neither action is needed to use the historical data.

## Tests

```sh
EQUITY_BOOTSTRAP=0 .venv/bin/python -m unittest -v test_app test_bootstrap test_history
```

`EQUITY_BOOTSTRAP=0` is required: without it, the lifecycle test sees the bundled observations and fails. See `TEST_STATUS.txt` for current and past results.

## Course submission

Upload **all three** files to https://aiforurbandata.com/final/submission/ (Team 10): `index.html`, `about.html`, `app.py`. Do not upload or commit the raw export, the local SQLite database, the virtual environment or secrets. `Team10_Executive_Summary.pptx` is a separate deliverable. It still shows the previous interface and needs updated screenshots before final delivery.

As of December 1, 2026, the course host serves the **previous** version of `index.html` and `about.html`, and `https://aiforurbandata.com/10/api/health` returns **502 Bad Gateway** (the proxy route exists but the Team 10 Flask process isn’t answering). Other teams’ servers answer at `/09/api/health` and `/11/api/health`; Team 09 reports running on port 8089, so ask course staff which port and start command Team 10’s app should use (`PORT` env var; default 8000).

After uploading, hard-refresh https://aiforurbandata.com/final/10/ and https://aiforurbandata.com/final/10/index.html.

- **If the HTML is served,** the map renders immediately, even without the backend.
- **If the page is empty or returns 404,** course staff need to fix hosting.
- **If the footer shows the server as unavailable,** ask staff for the Team 10 API prefix and restart status. Then enter the confirmed same-origin path under Data settings.

The course host must run the Flask app (for example WSGI `app:app`), with writable persistent SQLite storage, HTTPS and rate limits on public note writes. Don’t use the Flask development server in production.

The redesigned site has not yet been uploaded to or verified on the course host. Before final acceptance:

1. Verify connected note creation, retrieval, update, history and persistence on the course host.
2. Get independent testing from Team 9.
3. Confirm the presenters.

The evidence assistant is deterministic, not a generative model; confirm whether the team’s role requires one.

## Optional static demo (GitHub Pages)

Settings → Pages → Deploy from a branch → `main` → `/ (root)`. The expected URL is https://lisa-0831.github.io/nyc-equity-explorer/; verify it after updating. The demo shows the embedded data, charts, playback and CSV downloads. It cannot run Flask or save notes. Use the course host for the full lifecycle, and don’t replace the course submission with the demo without instructor approval.
