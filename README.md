# Irrigation planner

[GitHub Pages](https://sreevathshangovinthan638-dev.github.io/Precision-Irrigation-System/) · Redirects to the Python dashboard on Render. Pages publishes on pushes to main.

[Live demo](https://sv638-irrigation.onrender.com) · [GitHub](https://github.com/sreevathshangovinthan638-dev/Precision-Irrigation-System) · Verified on 25 December 2026 at 390 px. Use fictional data only. Allow time for a cold start. [Verification](PROJECT_STATUS.md)

Estimate next-day soil moisture and simulate scheduled watering with rain and crop conditions.

![Verified local screen](app/preview.png)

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
  Operator --> Streamlit --> Evaluation --> SQLite
  SQLite --> Report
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
