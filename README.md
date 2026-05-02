# Meteo.gr Station Collector

Collects meteorological data from configured station pages and stores one CSV/Excel file per station.

Configured stations:
- `https://penteli.meteo.gr/stations/serres/`
- `https://penteli.meteo.gr/stations/kimisi/`
- `https://penteli.meteo.gr/stations/serres-therma/`

## How To Use It

You have two ways to use it.

### Windows Frontend App (new)

You can use a desktop UI instead of commands.

1. Double-click `start_frontend.bat`
2. In the app:
   - **Collect Now**: run collection manually to OneDrive or another folder
   - **Stations**: view, add, edit, and delete station URLs
   - **Export Period**: export historical rows for a date range
   - **Windows Schedule**: set daily local task time and test run now
   - **GitHub Cloud**: run setup script, push latest changes, open Actions page
3. Watch the **Log** panel in the app for command output/errors

### A) Recommended: Automatic in GitHub (PC can stay off)

1. Open your repo: [https://github.com/nchatzoglou/meteo-gr-stations](https://github.com/nchatzoglou/meteo-gr-stations)
2. Go to **Actions** tab.
3. Open workflow **Daily meteo collect**.
4. Click **Run workflow** once (manual test).
5. Wait for green success.
6. Check files in repo folder `data/`:
   - `serres.csv`, `kimisi.csv`, `serres-therma.csv`
   - matching `.xlsx` files too

After that, it runs automatically every day at **23:50 Greece time** (year-round handling already set).

### B) Run from your own computer (optional)

From PowerShell:

```powershell
cd "d:\CURSOR AI\METEOROLOGICAL DATA"
cmd /c run_meteo_collect.bat
```

This writes output to your OneDrive local folder:
`C:\Users\nchat\OneDrive\MeteoData`

## Common Tasks

### 1) Add a new station URL

```powershell
cd "d:\CURSOR AI\METEOROLOGICAL DATA"
python collect.py --add-station "https://penteli.meteo.gr/stations/NEW-STATION/" --add-id new-station --add-name "New Station"
```

Then push to GitHub so automatic runs include it:

```powershell
git add stations.json
git commit -m "Add new station"
git push
```

### 2) Download/export a date range from saved history

(Uses previously collected rows)

```powershell
cd "d:\CURSOR AI\METEOROLOGICAL DATA"
python export_period.py --from 2026-05-01 --to 2026-05-31 --out exports\may.csv --excel
```

## Where your data is stored

- Cloud automatic history: in GitHub repo `data/`
- Local synced copy (if you run locally): `OneDrive\MeteoData`

## If a daily run fails

1. GitHub repo -> **Actions** -> open latest failed run.
2. Read the failed step log.
3. Share the error text and fix the issue.
