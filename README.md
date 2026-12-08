# TenantEase Sentinel 2.0
Independent Cynbit assessment prototype; not an official TenantEase product.

## Windows setup
Open this folder in VS Code. In PowerShell:
```
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python server.py
```
Open http://127.0.0.1:8501 and click Load demo. This replaces local data after confirmation. Or run START_WINDOWS.bat. Stop the server with Ctrl+C. SQLite data persists in sentinel.db.

## Gemini (optional)
Create your own API key at https://aistudio.google.com/apikey. Before starting the server, run `$env:GEMINI_API_KEY="YOUR_KEY"` in PowerShell. Optional `$env:GEMINI_MODEL="gemini-2.5-flash"`. Use only non-sensitive demo text/images. Never commit keys. External availability and billing depend on your account. No key means clearly labeled offline response, not generated AI.

## Demo walkthrough
Load demo; inspect overview and building map; submit a complaint; review incident queue and save a decision; inspect pair evidence and graph; view evaluation; try optional AI assistant. CSV import requires id,building,unit,timestamp,text (UTC). Export incident CSV from queue.

## Tests
`python -m pytest -q` (5 tests passed in development). `python evaluate.py` regenerates synthetic dataset and metrics. Browser navigation was blocked by environment policy; JS syntax checked separately. Live Gemini not tested. Optional browser_check.py requires playwright and Chromium; set CHROMIUM_PATH as needed.

## Limits
Local single-user prototype, not production-ready. No authentication, real asset map, real tenant data, or verified fault diagnosis. Emergency keyword list is incomplete. Latest decision only, not full audit history. Pairwise analysis capped at 500 reports. Evaluation uses synthetic scenarios, not production accuracy. Reports in docs are editable Markdown drafts. Review and personalize before submitting.

## Version 2.1 maintenance release
- Urgent incidents appear first; demo replacement is atomic; report input and timestamps are validated.
- Incident keys use actual ID arrays, not comma-delimited strings. Dashboard navigation and notification overlap corrected.
- Ten automated tests passed; JavaScript syntax checked. Browser automation was blocked by environment policy. Live Gemini remains unverified.
- Existing databases should be backed up before migration; demo load replaces all data. Local single-user use only.
