# FlipFlow 2.1 · by KillaCode

A local-first furniture restoration business dashboard. Track inventory, costs, sales and evaluate potential deals. No API keys, subscriptions or hosting required.

## Mac quick start

1. Unzip the archive. Open Terminal and type `cd ` (including the space), drag the extracted `flipflow` folder into Terminal, then press Return.
2. Check `python3 --version` (Python 3.10+; 3.11 recommended). If missing, install a compatible Python from https://www.python.org/downloads/macos/.
3. Run these commands, one at a time:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

4. Open http://127.0.0.1:8000 in your browser. Click Load sample inventory to add fictional examples, or New flip to enter your own. API documentation: http://127.0.0.1:8000/docs.
5. Stop the server with Control-C. To restart later, return to the folder, activate the virtual environment and repeat the uvicorn command.

## Tests

With the environment activated, run `python -m pytest -q`. If Node.js is installed, run `node --check app/static/app.js` and `node --check app/static/studio.js`. Tests use a temporary database, not your real inventory.

## Architecture

- `app/main.py`: FastAPI routes, validation, profit engine, SQLite persistence.
- `app/static/`: responsive HTML, CSS and JavaScript interface; fetch connects it to the API.
- `tests/`: automated API and calculation tests.
- `.github/workflows/tests.yml`: automated checks on pushes and pull requests.

Money is stored in integer cents. Hours are numeric. Cash profit = sale minus purchase, materials and other expenses. Margin = cash profit / sale; hourly earnings = cash profit / hours. Undefined ratios display a dash. After-labor profit subtracts hours times target wage. Dashboard realized totals include sold items only. Unsold sale prices are estimates. Taxes are not modeled. Database `flipflow.db` is created automatically; stop the server before copying it for backup. Sample loading adds three new rows each time.

## Publish to GitHub

Create an empty public repository named `flipflow` at https://github.com/new (do not initialize with README). In the extracted folder run:

```bash
git init
git add .
git commit -m "Build FlipFlow inventory and profitability MVP"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/flipflow.git
git push -u origin main
```

Replace YOUR-USERNAME. Authenticate using GitHub's supported HTTPS credential flow or SSH; account passwords do not work for Git pushes. If Git asks for your identity, configure `git config user.name "Your name"` and `git config user.email "Your GitHub email"`. The database and virtual environment are ignored by Git. Do not commit personal customer data or secrets.

## Deployment and security

Local deployment is free and complete using the command above. This version has no login or multi-user isolation; do not expose it to the public internet. GitHub Pages cannot run a Python server. For a public demo, first add authentication or build a read-only demo with fictional data. A later server deployment needs a persistent database, HTTPS and access control. Free hosting availability and storage limits vary; no paid service is required for this starter.

## Your next engineering challenges

1. Add a category field, database migration and tests.
2. Add CSV export and a monthly profit chart.
3. Add a React/TypeScript frontend using the existing API.
4. Add authentication, photo storage and a production database.
5. Add a template-based listing generator, then optional AI integration. ChatGPT Plus is not API credit.

## Verification

Run the current tests using the commands above. See UPGRADE.md for version 2.1 features. This is an MVP, not a production SaaS.

## Transformation Studio

Select an inventory piece and upload a before and after JPEG or PNG (up to 2,000,000 bytes each). For HEIC photos, open in macOS Preview and export as JPEG; reduce image size if needed. The picker resets after each attempt so the same file can be selected again. Check the saved-photo message and preview rather than the picker filename. The slider is enabled only when both photos exist. Different aspect ratios are letterboxed on opaque backgrounds to preserve the entire image; aligned photos taken from the same angle work best. Refresh and reselect the piece to verify persistence. Image validation checks signatures and size, not full decoding. No automatic resizing or HEIC conversion is included.
