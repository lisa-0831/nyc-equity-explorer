# Team 10 — NYC Equity Explorer

An educational dashboard for NYC property tax relief equity. The verified historical EquityNYC CSV (dataset 8ek7-jxw6) has 24,325 source rows; 40 selected observations cover SCHE/DHE applications and published approval percentages (IDs 172–175, five income quintiles, 2020–2021). No geographic comparison is supported by this snapshot. Findings are descriptive, not causal. See `about.html`, `research_evidence.csv`, and the executive summary slides.

**Status:** Real-data analysis and local core data lifecycle verified; six integration tests passed on November 28, 2026. Course-host deployment and Team 9 independent testing are pending.

## Local setup

Python 3.10+ (local tests reported on 3.12). From the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:8000/. A new empty database initializes from the 40 bundled historical records; existing snapshots and notes are preserved. The source timestamp is the original CSV import time, not the latest startup time. Set `EQUITY_DB` to an absolute writable database path if needed. No admin token is needed for reading the snapshot or submitting evidence notes. Keep record edit tokens private.

For curator refresh/import only, generate a secret in the same shell before starting Flask: `export EQUITY_ADMIN_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"`. Never commit secrets. Copy to the browser only when necessary. On macOS, `printf '%s' "$EQUITY_ADMIN_TOKEN" | pbcopy` copies it without printing it; copying another command afterward overwrites the clipboard. The optional official API refresh returned HTTP 502 locally because Python could not verify the HTTPS certificate chain. The macOS system certificate installer failed for lack of write permission; the SSL issue has not been fixed. Browser curator CSV import returned HTTP 403 (cause not confirmed), while authorized direct Python test-client CSV import succeeded. The bundled historical data allows the dashboard to run without these optional curator actions. The new backend logs refresh exceptions server-side. If needed, export official CSV from https://data.cityofnewyork.us/d/8ek7-jxw6. The frozen dataset is not refreshed automatically.

## Testing

Run `EQUITY_BOOTSTRAP=0 python -m unittest -v test_app test_bootstrap`. All six integration tests passed locally; the logged simulated upstream OSError was expected. The legacy synthetic tests expect an empty database; the new tests explicitly enable bootstrap in an isolated temporary database. Neither should use the real local database. Check `TEST_STATUS.txt` for the distinction between previously verified tests and pending deployment checks.

## Course deployment

Portal: https://aiforurbandata.com/final/submission/ — Team 10. Upload `index.html`, `about.html`, `app.py` only. Slides are separate. Before replacing existing uploads, save the previous versions. Confirm staff host's WSGI entry point (`app:app` if supported), actual API prefix, Flask availability, HTTPS, persistent writable database path, and public-write rate limits. The frontend defaults to `/api` and accepts a configurable API base; do not assume the professor's host uses `/api` for Team 10. Set a private `EQUITY_ADMIN_TOKEN` on the server only if curator actions are needed. Do not use Flask's development server in production. Do not upload or commit the local database, raw export, virtual environment or secrets. The bundled historical snapshot is sufficient for initial data display if routing and storage are correct. Verify the public app and restart persistence; obtain independent Team 9 testing and confirm the two live presenters. Course deployment is not yet verified.

The evidence assistant is deterministic, not an LLM agent. Confirm the team's Analysis/Agentic designation and any model requirement with course staff. If the source snapshot changes, revise static findings and slides accordingly.
