# FileSure company story | Python edition

[Open the live report](https://tarangini-python-54.leapingmaple64.chatgpt.site/)

This interactive report turns 19 fictional filings from Tarangini Packaging Private Limited into a nine-year timeline, financial charts and six data notes.

Use Python 3.10 or newer. No pip installs, API keys or external services are needed.

1. Extract the ZIP and open the extracted folder in VS Code.
2. In Terminal, run python app.py (Windows also supports py app.py).
3. Open http://127.0.0.1:8000 and press Ctrl+C in Terminal when finished.

Run python -m unittest -v for tests. Run python app.py --build to generate dist without starting the local server. Static hosts can serve dist directly.

Python reads src/filings.json, normalises the records in model.py, then generates HTML tables, timeline entries, two SVG charts and the archive in app.py. The browser uses CSS and a small ui.js file for controls. The deployed edition serves prebuilt files. No Python process needs to stay running on the host.

The editorial text, flag for S1239 and chart ranges are specific to Tarangini. Review them when changing the dataset. Events use April–March years. We normalise both date formats before checking duplicate IDs, keep both versions of revised accounts in history, and never infer a missing year, loan balance or corrected unit.
