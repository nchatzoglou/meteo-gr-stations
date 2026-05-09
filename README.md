# Meteo.gr Station Collector

Collects meteorological data from configured station pages and stores one CSV/Excel file per station.

## How To Use It

### 1. First Time Setup (on a new computer)

If you have received the **MeteoCollector_v1.0.zip** archive, follow these steps to install:

1.  **Extract:** Unzip the archive into a folder on your computer (e.g., `Documents\MeteoCollector`).
2.  **Run Setup:** Double-click **`setup.bat`**. This will ensure Python is ready and install necessary libraries.
3.  **Start App:** Double-click **`MeteoCollector.exe`** to open the interface.

### 2. Windows Frontend App (MeteoCollector.exe)

The GUI allows you to manage everything visually:
*   **Collect Now**: Run collection manually to your local folder or OneDrive.
*   **Stations**: View, add, edit, or delete station URLs.
*   **Export Period**: Generate a consolidated Excel/CSV file for a specific date range.
*   **Windows Schedule**: Set a local time (e.g., 23:50) for your PC to collect data automatically every day.
*   **GitHub Cloud**: Link your account to save data in the cloud permanently.

### 3. Recommended: Automatic in GitHub (PC can stay off)

1.  **Initial Setup:** Run **`GITHUB_SETUP.cmd`** from the folder and follow the prompts to link your GitHub account.
2.  **Actions:** Go to your repository's **Actions** tab on GitHub.
3.  **Workflow:** Open the **Daily meteo collect** workflow and click **Run workflow** once to test.

Once set up, GitHub will collect data even if your computer is turned off.

## Common Tasks

### Add a new station
Use the **Stations** tab in the App, or the command line:
```powershell
python collect.py --add-station "https://penteli.meteo.gr/stations/STATION_ID/" --add-id station-id --add-name "Station Name"
```

## Storage Locations
*   **Cloud History:** In your GitHub repo under `data/`.
*   **Local Copy:** In your OneDrive under `OneDrive\MeteoData`.
*   **Local Repo:** In the `data/` folder inside the project directory.
