# Irrigation planner · verification

[Live demo](https://sv638-irrigation.onrender.com) · [GitHub](https://github.com/sreevathshangovinthan638-dev/Precision-Irrigation-System) · Verified on 25 December 2026 at 390 px. Use fictional data only. Allow time for a cold start.

Recorded a simulated reading and verified the JSON export. [Hosting guide](DEPLOYMENT.md)

The local AgriSenseAI code was a leaf disease classifier. Built a separate irrigation simulator.

## Evidence

3 automated test methods passed locally. Streamlit dashboard opened locally. [Browser capture](app/preview.png).

Field-data benchmark, rain suppression, crop target, manual overrides, mocked forecast response and sensor failure path and dashboard render. Edge recorded a reading and displayed the report control.

## Remaining verification and limitations

Physical sensor calibration, broker connectivity, actual flow, pump actuation and measured water savings. The forecast is trained on Belgian fields and the control rule is illustrative. Treat any feature outside the listed checks as unverified. GitHub Actions is configured separately from local validation.

## Resume description

Evaluated next-day moisture regression with held-out field experiments and built a simulated irrigation scheduler with water accounting.

## Follow-up verification

The dashboard labels manual decisions and automatic reasons, charts cumulative simulated litres and counts avoided cycles. JSON reports include the input source, alert and control mode.

