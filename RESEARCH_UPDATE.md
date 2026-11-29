# Team 10 evidence update

Replace only `index.html`, `about.html`, and `Team10_Executive_Summary.pptx` in the existing project. Keep your current `app.py`, `test_app.py`, `.gitignore`, `requirements.txt`, and local database. `research_evidence.csv` contains the 40 selected public aggregate rows and can be kept in `docs/` if desired.

Verified from supplied CSV: 24,325 input rows; IDs 172–175, Income, 2020–2021, 40 observations. SHA-256 of supplied CSV: d3c2f0019f3c0466bcf247bcee407661524941f473bed93c172af44331b75d00

Local evidence reported by user: 3/3 integration tests passed after closing static responses; direct authorized CSV import returned HTTP 200; restart displayed 40 rows. Browser import returned 403 previously; cause not confirmed. Official API refresh returned 502. No full browser regression or course deployment completed.

The new frontend fixes approval chart scale at 0–100, keeps reported zeros in the evidence table, and excludes zero approval rows matched to zero submitted counts from the descriptive gap. It does not modify the stored snapshot. The data and scope in the revised slides/About page are based on this specific CSV. If the snapshot changes, update those static findings as well.

Before submission: test new charts and evidence note lifecycle, including restart; check actual browser import/auth and API logging; verify staff host routing, writable persistent DB, data initialization, private secrets, HTTPS and public write rate limits. Team 9 test signoff is pending.
