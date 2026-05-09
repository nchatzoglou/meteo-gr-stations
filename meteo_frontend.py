import json
import os
import subprocess
import sys
import threading
import webbrowser
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk

# Internal imports for direct logic calls
import collect
import export_period

ROOT = Path(__file__).resolve().parent

# Support for PyInstaller temp folder
if hasattr(sys, '_MEIPASS'):
    ASSETS_DIR = Path(sys._MEIPASS) / "assets"
else:
    ASSETS_DIR = ROOT / "assets"

STATIONS_JSON = ROOT / "stations.json"
DEFAULT_DATA_DIR = ROOT / "data"


def default_onedrive_meteodata() -> Path:
    one = os.environ.get("OneDrive")
    if one:
        return Path(one) / "MeteoData"
    return Path.home() / "OneDrive" / "MeteoData"


class MeteoApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Meteo Collector")
        self.geometry("980x700")
        self.minsize(900, 620)

        # Set icon if exists
        icon_path = ASSETS_DIR / "weather-cloud-sun.ico"
        if icon_path.exists():
            try:
                self.iconbitmap(str(icon_path))
            except:
                pass

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self._build_collect_tab()
        self._build_stations_tab()
        self._build_export_tab()
        self._build_schedule_tab()
        self._build_cloud_tab()
        self._build_log_area()

        self.refresh_station_list()
        self.log("Application ready.")
        self.selected_station_index: int | None = None

    def _build_collect_tab(self) -> None:
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Collect Now")

        frm = ttk.Frame(tab, padding=10)
        frm.pack(fill="x")

        ttk.Label(frm, text="Output folder:").grid(row=0, column=0, sticky="w")
        self.collect_out_var = tk.StringVar(value=str(default_onedrive_meteodata()))
        ttk.Entry(frm, textvariable=self.collect_out_var, width=80).grid(
            row=0, column=1, sticky="we", padx=8
        )
        frm.columnconfigure(1, weight=1)

        self.collect_excel_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            frm, text="Also generate Excel (.xlsx)", variable=self.collect_excel_var
        ).grid(row=1, column=1, sticky="w", pady=8)

        ttk.Button(
            frm,
            text="Run Collect (all stations)",
            command=self.run_collect_now,
        ).grid(row=2, column=1, sticky="w")

    def _build_stations_tab(self) -> None:
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Stations")

        main = ttk.Frame(tab, padding=10)
        main.pack(fill="both", expand=True)

        left = ttk.Frame(main)
        left.pack(side="left", fill="both", expand=True)

        ttk.Label(left, text="Configured stations").pack(anchor="w")
        self.station_list = tk.Listbox(left, height=14)
        self.station_list.pack(fill="both", expand=True, pady=(6, 0))
        self.station_list.bind("<<ListboxSelect>>", self.on_station_select)

        right = ttk.Frame(main, padding=(14, 0, 0, 0))
        right.pack(side="right", fill="y")

        self.add_id_var = tk.StringVar()
        self.add_name_var = tk.StringVar()
        self.add_url_var = tk.StringVar()

        ttk.Label(right, text="Station ID").grid(row=0, column=0, sticky="w")
        ttk.Entry(right, textvariable=self.add_id_var, width=35).grid(
            row=1, column=0, sticky="we", pady=(2, 8)
        )
        ttk.Label(right, text="Station Name").grid(row=2, column=0, sticky="w")
        ttk.Entry(right, textvariable=self.add_name_var, width=35).grid(
            row=3, column=0, sticky="we", pady=(2, 8)
        )
        ttk.Label(right, text="Station URL").grid(row=4, column=0, sticky="w")
        ttk.Entry(right, textvariable=self.add_url_var, width=35).grid(
            row=5, column=0, sticky="we", pady=(2, 10)
        )

        ttk.Button(right, text="Add station", command=self.add_station).grid(
            row=6, column=0, sticky="we", pady=(0, 6)
        )
        ttk.Button(right, text="Update selected", command=self.update_station).grid(
            row=7, column=0, sticky="we", pady=(0, 6)
        )
        ttk.Button(right, text="Delete selected", command=self.delete_station).grid(
            row=8, column=0, sticky="we", pady=(0, 6)
        )
        ttk.Button(right, text="Clear form", command=self.clear_station_form).grid(
            row=9, column=0, sticky="we", pady=(0, 6)
        )
        ttk.Button(right, text="Refresh list", command=self.refresh_station_list).grid(
            row=10, column=0, sticky="we"
        )

    def _build_export_tab(self) -> None:
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Export Period")

        frm = ttk.Frame(tab, padding=10)
        frm.pack(fill="x")

        self.exp_data_var = tk.StringVar(value=str(DEFAULT_DATA_DIR))
        self.exp_from_var = tk.StringVar(value="2026-05-01")
        self.exp_to_var = tk.StringVar(value="2026-05-31")
        self.exp_out_var = tk.StringVar(value=str(ROOT / "exports" / "period.csv"))
        self.exp_excel_var = tk.BooleanVar(value=True)

        ttk.Label(frm, text="Data folder").grid(row=0, column=0, sticky="w")
        ttk.Entry(frm, textvariable=self.exp_data_var, width=80).grid(
            row=0, column=1, sticky="we", padx=8, pady=2
        )
        ttk.Label(frm, text="From date").grid(row=1, column=0, sticky="w")
        ttk.Entry(frm, textvariable=self.exp_from_var, width=25).grid(
            row=1, column=1, sticky="w", padx=8, pady=2
        )
        ttk.Label(frm, text="To date").grid(row=2, column=0, sticky="w")
        ttk.Entry(frm, textvariable=self.exp_to_var, width=25).grid(
            row=2, column=1, sticky="w", padx=8, pady=2
        )
        ttk.Label(frm, text="Output CSV").grid(row=3, column=0, sticky="w")
        ttk.Entry(frm, textvariable=self.exp_out_var, width=80).grid(
            row=3, column=1, sticky="we", padx=8, pady=2
        )
        ttk.Checkbutton(
            frm, text="Also export Excel", variable=self.exp_excel_var
        ).grid(row=4, column=1, sticky="w", padx=8, pady=8)
        ttk.Button(frm, text="Export period", command=self.run_export_period).grid(
            row=5, column=1, sticky="w", padx=8
        )
        frm.columnconfigure(1, weight=1)

    def _build_schedule_tab(self) -> None:
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Windows Schedule")

        frm = ttk.Frame(tab, padding=10)
        frm.pack(fill="x")

        self.daily_time_var = tk.StringVar(value="23:50")
        ttk.Label(frm, text="Daily time (HH:MM, local)").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Entry(frm, textvariable=self.daily_time_var, width=15).grid(
            row=0, column=1, sticky="w", padx=8
        )
        ttk.Button(
            frm,
            text="Register/Update Windows task",
            command=self.register_task,
        ).grid(row=1, column=1, sticky="w", padx=8, pady=(8, 4))
        ttk.Button(frm, text="Run scheduled task now", command=self.run_task_now).grid(
            row=2, column=1, sticky="w", padx=8
        )

    def _build_cloud_tab(self) -> None:
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="GitHub Cloud")

        frm = ttk.Frame(tab, padding=10)
        frm.pack(fill="x")

        ttk.Button(
            frm, text="Complete GitHub setup script", command=self.run_github_setup
        ).grid(row=0, column=0, sticky="w", pady=(0, 6))
        ttk.Button(frm, text="Push latest changes", command=self.push_changes).grid(
            row=1, column=0, sticky="w", pady=(0, 6)
        )
        ttk.Button(
            frm,
            text="Open GitHub Actions page",
            command=lambda: webbrowser.open(
                "https://github.com/nchatzoglou/meteo-gr-stations/actions"
            ),
        ).grid(row=2, column=0, sticky="w", pady=(0, 6))

    def _build_log_area(self) -> None:
        box = ttk.LabelFrame(self, text="Log", padding=6)
        box.pack(fill="both", expand=False, padx=10, pady=(0, 10))
        self.log_text = tk.Text(box, height=14, wrap="word")
        self.log_text.pack(fill="both", expand=True)
        self.log_text.configure(state="disabled")

    def log(self, msg: str) -> None:
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.log_text.configure(state="normal")
        self.log_text.insert("end", f"[{ts}] {msg}\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def run_command_bg(self, cmd: list[str], ok_msg: str | None = None) -> None:
        def worker() -> None:
            self.log("Running: " + " ".join(cmd))
            try:
                proc = subprocess.run(
                    cmd,
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                if proc.stdout.strip():
                    self.log(proc.stdout.strip())
                if proc.stderr.strip():
                    self.log("STDERR: " + proc.stderr.strip())
                if proc.returncode == 0:
                    if ok_msg:
                        self.log(ok_msg)
                else:
                    self.log(f"Command failed with exit code {proc.returncode}.")
            except Exception as exc:
                self.log(f"Error: {exc}")

        threading.Thread(target=worker, daemon=True).start()

    def run_collect_now(self) -> None:
        out_dir = Path(self.collect_out_var.get().strip() or str(DEFAULT_DATA_DIR))
        out_dir.mkdir(parents=True, exist_ok=True)
        excel = self.collect_excel_var.get()

        def task():
            self.log(f"Starting collection to: {out_dir}")
            try:
                import io
                from contextlib import redirect_stdout, redirect_stderr
                
                f = io.StringIO()
                with redirect_stdout(f), redirect_stderr(f):
                    args = ["--out", str(out_dir), "--config", str(STATIONS_JSON)]
                    if excel:
                        args.append("--excel")
                    
                    old_argv = sys.argv
                    sys.argv = ["collect.py"] + args
                    try:
                        collect.main()
                    finally:
                        sys.argv = old_argv
                
                output = f.getvalue().strip()
                if output:
                    self.log(output)
                self.log("Collect completed.")
            except Exception as exc:
                self.log(f"Error during collect: {exc}")

        threading.Thread(target=task, daemon=True).start()

    def load_stations(self) -> list[dict]:
        if not STATIONS_JSON.exists():
            return []
        with open(STATIONS_JSON, encoding="utf-8") as f:
            return json.load(f)

    def save_stations(self, stations: list[dict]) -> None:
        with open(STATIONS_JSON, "w", encoding="utf-8") as f:
            json.dump(stations, f, ensure_ascii=False, indent=2)
            f.write("\n")

    def refresh_station_list(self) -> None:
        self.station_list.delete(0, "end")
        for st in self.load_stations():
            self.station_list.insert(
                "end", f"{st.get('id', '-')}: {st.get('name', '-')} | {st.get('url', '-')}"
            )
        self.selected_station_index = None
        self.log("Stations list refreshed.")

    def on_station_select(self, _event=None) -> None:
        selected = self.station_list.curselection()
        if not selected:
            self.selected_station_index = None
            return
        idx = int(selected[0])
        stations = self.load_stations()
        if idx < 0 or idx >= len(stations):
            self.selected_station_index = None
            return
        st = stations[idx]
        self.selected_station_index = idx
        self.add_id_var.set(st.get("id", ""))
        self.add_name_var.set(st.get("name", ""))
        self.add_url_var.set(st.get("url", ""))
        self.log(f"Selected station: {st.get('id', '-')}")

    def clear_station_form(self) -> None:
        self.selected_station_index = None
        self.station_list.selection_clear(0, "end")
        self.add_id_var.set("")
        self.add_name_var.set("")
        self.add_url_var.set("")

    def add_station(self) -> None:
        sid = self.add_id_var.get().strip()
        name = self.add_name_var.get().strip()
        url = self.add_url_var.get().strip()
        if not url.startswith("http"):
            messagebox.showerror("Invalid URL", "Please enter a valid station URL.")
            return
        if not sid:
            sid = url.rstrip("/").split("/")[-1] or "station"
        if not name:
            name = sid

        stations = self.load_stations()
        if any(str(s.get("url", "")).rstrip("/") == url.rstrip("/") for s in stations):
            messagebox.showwarning("Exists", "This station URL already exists.")
            return

        stations.append({"id": sid, "name": name, "url": url})
        self.save_stations(stations)
        self.refresh_station_list()
        self.log(f"Added station: {sid} ({url})")
        self.clear_station_form()

    def update_station(self) -> None:
        if self.selected_station_index is None:
            messagebox.showinfo("Select station", "Please select a station from the list.")
            return
        sid = self.add_id_var.get().strip()
        name = self.add_name_var.get().strip()
        url = self.add_url_var.get().strip()
        if not sid:
            messagebox.showerror("Invalid ID", "Station ID cannot be empty.")
            return
        if not url.startswith("http"):
            messagebox.showerror("Invalid URL", "Please enter a valid station URL.")
            return
        if not name:
            name = sid

        stations = self.load_stations()
        idx = self.selected_station_index
        if idx < 0 or idx >= len(stations):
            messagebox.showerror("Error", "Selected station was not found. Refresh and retry.")
            return

        for i, s in enumerate(stations):
            if i == idx:
                continue
            if str(s.get("id", "")).strip() == sid:
                messagebox.showerror("Duplicate ID", "Another station already uses this ID.")
                return
            if str(s.get("url", "")).rstrip("/") == url.rstrip("/"):
                messagebox.showerror("Duplicate URL", "Another station already uses this URL.")
                return

        stations[idx] = {"id": sid, "name": name, "url": url}
        self.save_stations(stations)
        self.refresh_station_list()
        self.log(f"Updated station: {sid} ({url})")
        self.clear_station_form()

    def delete_station(self) -> None:
        if self.selected_station_index is None:
            messagebox.showinfo("Select station", "Please select a station from the list.")
            return
        stations = self.load_stations()
        idx = self.selected_station_index
        if idx < 0 or idx >= len(stations):
            messagebox.showerror("Error", "Selected station was not found. Refresh and retry.")
            return
        st = stations[idx]
        ok = messagebox.askyesno(
            "Delete station",
            f"Delete station '{st.get('id', '-')}'?\n\n{st.get('url', '')}",
        )
        if not ok:
            return
        del stations[idx]
        self.save_stations(stations)
        self.refresh_station_list()
        self.log(f"Deleted station: {st.get('id', '-')}")
        self.clear_station_form()

    def run_export_period(self) -> None:
        data_dir = self.exp_data_var.get().strip()
        date_from = self.exp_from_var.get().strip()
        date_to = self.exp_to_var.get().strip()
        out_csv = self.exp_out_var.get().strip()
        excel = self.exp_excel_var.get()

        def task():
            self.log(f"Starting export from {date_from} to {date_to}...")
            try:
                import io
                from contextlib import redirect_stdout, redirect_stderr
                
                f = io.StringIO()
                with redirect_stdout(f), redirect_stderr(f):
                    args = ["--data", data_dir, "--from", date_from, "--to", date_to, "--out", out_csv]
                    if excel:
                        args.append("--excel")
                    
                    old_argv = sys.argv
                    sys.argv = ["export_period.py"] + args
                    try:
                        export_period.main()
                    finally:
                        sys.argv = old_argv
                
                output = f.getvalue().strip()
                if output:
                    self.log(output)
                self.log("Export period completed.")
            except Exception as exc:
                self.log(f"Error during export: {exc}")

        threading.Thread(target=task, daemon=True).start()

    def register_task(self) -> None:
        hhmm = self.daily_time_var.get().strip()
        if len(hhmm) != 5 or hhmm[2] != ":":
            messagebox.showerror("Invalid time", "Use HH:MM format (example: 23:50).")
            return
        cmd = [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(ROOT / "Register-MeteoScheduledTask.ps1"),
            "-DailyAt",
            hhmm,
        ]
        self.run_command_bg(cmd, ok_msg=f"Scheduled task set for {hhmm}.")

    def run_task_now(self) -> None:
        cmd = ["schtasks", "/Run", "/TN", "MeteoGrCollector"]
        self.run_command_bg(cmd, ok_msg="Scheduled task run requested.")

    def run_github_setup(self) -> None:
        script = ROOT / "Complete-GitHubSetup.ps1"
        cmd = [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(script),
        ]
        self.run_command_bg(cmd, ok_msg="GitHub setup script completed.")

    def push_changes(self) -> None:
        cmd = [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-Command",
            (
                "git add -A; "
                "if ((git status --porcelain)) { "
                "git commit -m 'Update from Meteo frontend'; "
                "} "
                "git push origin main"
            ),
        ]
        self.run_command_bg(cmd, ok_msg="Push completed.")


if __name__ == "__main__":
    app = MeteoApp()
    app.mainloop()
