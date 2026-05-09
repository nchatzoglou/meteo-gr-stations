# Meteo.gr Station Collector

Collects meteorological data from configured station pages and stores one CSV/Excel file per station.

## How To Use It

### 1. First Time Setup

1.  **Install Python:** Ensure you have Python 3.12+ installed.
2.  **Run Setup:** Double-click `setup.bat`. This will install all required libraries.

### 2. Windows Frontend App

You can use a desktop UI instead of commands.

1.  Double-click `start_frontend.bat`
2.  In the app:
    *   **Collect Now**: run collection manually to OneDrive or another folder
    *   **Stations**: view, add, edit, and delete station URLs
    *   **Export Period**: export historical rows for a date range
    *   **Windows Schedule**: set daily local task time and test run now
    *   **GitHub Cloud**: run setup script, push latest changes, open Actions page
3.  Watch the **Log** panel in the app for command output/errors

### 3. Recommended: Automatic in GitHub (PC can stay off)

1.  **Initial Setup:** Run `GITHUB_SETUP.cmd` and follow the prompts to link your GitHub account.
2.  **Actions:** Go to your repository's **Actions** tab on GitHub.
3.  **Workflow:** Open the **Daily meteo collect** workflow and click **Run workflow** once to test.

After that, it runs automatically every day at **23:50 Greece time**.

## Common Tasks

### Add a new station

You can use the **Stations** tab in the Frontend App, or use the command line:

```powershell
python collect.py --add-station "https://penteli.meteo.gr/stations/STATION_ID/" --add-id station-id --add-name "Station Name"
```

## Storage Locations

*   **Cloud History:** In your GitHub repo under `data/`
*   **Local Copy:** In your OneDrive under `OneDrive\MeteoData` (if running locally)
*   **Local Repo:** In the `data/` folder inside this project directory.
