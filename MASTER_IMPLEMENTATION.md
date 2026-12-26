# Irrigation planner · master implementation guide

**26 December 2026 · Public runtime** — The public [browser app](pages/index.html) runs on GitHub Pages without Render calls. History stays in the tab. The Python implementation remains available locally for comparison. Render instructions below refer to the previous deployment. Local browser outputs matched Python for 288 cases. Local MQTT stays in the Python implementation.

[Overview](README.md) · [Architecture](#architecture) · [Setup](#local-setup) · [Checks](#checks) · [Release](#release) · [Source map](#source-map)

Estimate next-day soil moisture and simulate scheduled watering with rain and crop conditions.

**Reference revision** [747789db](https://github.com/sreevathshangovinthan638-dev/Precision-Irrigation-System/tree/747789dbc8a92f81d6d3a4ca7c4effcd4b3f4d3d) · GitHub Pages · JavaScript · Ridge · Open-Meteo

## Reproduce the reference

Use Git and PowerShell in a new directory. The optional detached checkout reproduces the source before this manual was added. Keep the guide open on main. For active development skip the checkout and create a branch.

```powershell
git clone https://github.com/sreevathshangovinthan638-dev/Precision-Irrigation-System.git
cd Precision-Irrigation-System
git checkout --detach 747789dbc8a92f81d6d3a4ca7c4effcd4b3f4d3d
```

Use an isolated environment. Python requirements are not a full dependency lock. Record working versions with `python -m pip freeze`. 

## Implementation order

1. Pair consecutive days and split by experiment. Compare Ridge with persistence and forest baselines.
2. Test a below-target Auto reading just below 3 mm rain and again at 3 mm.
3. Compare manual pump settings and sensor failures. Check cumulative litres and avoided cycles against exported readings.

Start in [app.py](app/app.py) for evaluation. [dashboard.py](app/dashboard.py) handles access, history and JSON reports. Keep local MQTT ingestion isolated from the public simulator. Test faults before interpreting output.

## Local setup

Use Python 3.14 and an isolated environment. From the repository root run the following in PowerShell.

```powershell
cd app
python -m venv .venv
.venv/Scripts/Activate.ps1
python -m pip install -r requirements.txt
python -m unittest
$env:DASH_PASSWORD = [guid]::NewGuid().ToString('N')
Write-Host $env:DASH_PASSWORD
python -m streamlit run app.py --server.address=127.0.0.1 --server.port=8507
```

Keep the single-operator dashboard on localhost. The password is checked in memory. events.sqlite3 is a local, unencrypted log. The JSON report includes up to 1,000 recent events. Do not load sensitive customer or operational records.

## Walkthrough

Choose a crop, change moisture and rainfall, compare Auto and Off, then record readings. Toggle sensor failure. The demo assumes 5 litres per simulated cycle. The Open-Meteo button requests daily rainfall for Coimbatore.

## Architecture

```mermaid
flowchart LR
  Operator --> Streamlit --> Evaluation
  Evaluation --> SessionHistory --> Report
  Evaluation --> LocalSQLite --> Report
```

## Workflow

```mermaid
flowchart TD
  N0["Sensors"] --> N1["Forecast"] --> N2["Crop rule"] --> N3["Simulated pump"] --> N4["Ledger"]
```

## Design and data

Willem Coudron (2022), [Irrigatie2.0](https://zenodo.org/records/7307969), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original IRRIGATION2.0.csv MD5 matched 1dd16bc2616c19d21478893d958f8438. The subset retains six fields for WC10 measurements. Invalid dates and missing values are omitted. Same-day measurements are averaged by experiment, sublocation and crop. Only consecutive days are paired.

On 1,096 pairs, the grouped 25% experiment holdout with seed 9 yielded mean absolute errors of 0.625 for persistence, 0.616 for Ridge and 0.651 for Random Forest in source measurement units. Ridge drives the display. This measures moisture forecasting, not irrigation need or water savings. [Open-Meteo](https://open-meteo.com/) supplies optional daily rain. The endpoint returned a valid response in the local environment.

Optional simulation input uses a trusted, isolated localhost MQTT broker on port 1883. Publish non-retained JSON to demo/irrigation every five seconds. Example payload `{"temperature": 26, "moisture": 20, "humidity": 51}`. A reading expires after 15 seconds. The dashboard never publishes actuator commands. There is no physical hardware interface.

See [project status](PROJECT_STATUS.md) for verification boundaries and remaining work.

## Follow-up verification

The dashboard labels manual decisions and automatic reasons, charts cumulative simulated litres and counts avoided cycles. JSON reports include the input source, alert and control mode.

## Checks

- [test_sensor_fault_overrides_manual_on](app/test_dashboard.py)
- [test_crop_and_rain_scheduling](app/test_dashboard.py)
- [test_forecast_response](app/test_dashboard.py)

**Recorded checks** — Field-data benchmark, sensor failure path and dashboard render. Edge recorded a reading and displayed the report control.

**Public smoke test** — Recorded a simulated reading and verified the JSON export. Repeat at 390 px and compare [desktop](app/preview.png) and [mobile](app/mobile.png) previews. Record the commit, inputs, expected output and actual result.

**Limitations and open checks** — Physical sensor calibration, broker connectivity, live weather response, actual flow, pump actuation and measured water savings. The forecast is trained on Belgian fields and the control rule is illustrative.

## Release

1. Run the local tests above. [Application CI](.github/workflows/verify-app.yml) and [Pages](.github/workflows/pages.yml) run independently. A successful static deployment alone cannot verify the backend.
2. The [Pages entry](pages/index.html) runs directly in the browser. The following Streamlit steps apply only to the legacy fallback. Build the CPU image from app/Dockerfile. Check /_stcore/health, submit an event and parse its download. Update the redirect after verifying the destination.
3. Follow [deployment settings](DEPLOYMENT.md). Replace original account names and service addresses in a fork. Keep secrets outside Git and use fictional inputs only.
4. Open [the demo](https://sreevathshangovinthan638-dev.github.io/Precision-Irrigation-System/) and repeat the walkthrough. If a release fails, redeploy the last passing revision and compatible configuration. Back up data before migrations. Code rollback alone cannot undo database changes.

## Storage and migration

Cloudflare D1 `sv638-irrigation` contains a 25 December 2026 snapshot of 5 rows from local SQLite history. It does not receive live writes. Recreate locally without production data or cloud credentials.

Public sessions hold the latest 100 events. Private mode uses events.sqlite3. Compare simulator or model outputs and exported fields before replacing the public runtime.

## Troubleshooting

Check service health, package installation and public mode. Use the operator password only locally. Empty history after a new public session is expected.

## Source map

Keep the following tracked files in their relative locations.

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/verify-app.yml](.github/workflows/verify-app.yml)
- [app/.dockerignore](app/.dockerignore)
- [app/.gitignore](app/.gitignore)
- [app/Dockerfile](app/Dockerfile)
- [app/SPACE.md](app/SPACE.md)
- [app/app.py](app/app.py)
- [app/dashboard.py](app/dashboard.py)
- [app/forecast.py](app/forecast.py)
- [app/moisture.csv](app/moisture.csv)
- [app/requirements.txt](app/requirements.txt)
- [app/test_dashboard.py](app/test_dashboard.py)
- [pages/index.html](pages/index.html)
