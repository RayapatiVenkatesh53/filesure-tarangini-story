# Report inputs

`filings.json` preserves all 19 original fictional entries. `content.json` holds the company narrative, notes and icon paths. The Python builder uses `index.html` as a template and copies `style.css`, `ui.js` and `parcels.svg` into the generated site.

Run `python app.py --build` from the repository root to regenerate the report.
