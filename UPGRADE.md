# FlipFlow 2.1 upgrade

Stop the server with Control+C. In your existing flipflow Terminal folder, run `pwd` and `git status` to confirm the location and a clean working tree. Back up the database (with the server stopped): `cp flipflow.db ../flipflow-before-2.1.db` if that file exists. If you use FLIPFLOW_DB, back up that file instead. Keep backups outside the repository.

Extract the upgrade ZIP in Downloads. It contains a folder named `flipflow-2.1-update`. From your existing project folder run:

```bash
cp -R ~/Downloads/flipflow-2.1-update/app/. app/
cp ~/Downloads/flipflow-2.1-update/tests/test_app.py tests/test_app.py
cp ~/Downloads/flipflow-2.1-update/UPGRADE.md .
python -m pytest -q
python -m uvicorn app.main:app --reload
```

If the extracted folder has a different name/location, adjust the paths. No new dependencies. Activate your existing environment first if needed: `source .venv/bin/activate`. Open http://127.0.0.1:8000 and refresh. The new photos table is created automatically; original items are unchanged. Photos are stored in the local database, JPEG/PNG up to 2 MB each. Do not expose the server publicly; no authentication. Image validation checks type signature and size, not full decoding.

Manual checks: verify existing inventory; upload two photos and refresh; drag a card and try its stage menu; compare analytics to sold items; download CSV; generate and edit a listing. Listing generation is template-based. Analytics are all-time, since legacy records have no sale dates. CSV opens in spreadsheet apps. No live marketplace data.

Stop server. Run `git status` and `git diff --stat`. Stage only intended source files:

```bash
git add app tests/test_app.py UPGRADE.md
git diff --cached --stat
git commit -m "Add transformation studio, workflow and analytics"
git -c credential.helper= push origin main
```

Use your GitHub username and existing token at the password prompt. Never commit your token, database or backup. If tests fail, stop before committing. To roll back source before committing, use `git restore app tests/test_app.py` (only if no other edits need saving); the added photos table is harmless to 2.0. Restoring a database backup discards changes since backup, so do not do that unless necessary.
