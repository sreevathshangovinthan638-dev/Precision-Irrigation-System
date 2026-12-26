# Irrigation planner hosting

**26 December 2026 · Public runtime** — The public [browser app](pages/index.html) runs on GitHub Pages without Render calls. History stays in the tab. The Python implementation remains available locally for comparison. Render instructions below refer to the previous deployment. Local browser outputs matched Python for 288 cases. Local MQTT stays in the Python implementation.

[GitHub Pages](https://sreevathshangovinthan638-dev.github.io/Precision-Irrigation-System/) · Runs directly on GitHub Pages. Pages publishes on pushes to main.

[Live demo](https://sv638-irrigation.onrender.com) · [GitHub](https://github.com/sreevathshangovinthan638-dev/Precision-Irrigation-System) · Verified on 25 December 2026 at 390 px. Use fictional data only. Allow time for a cold start.

Render Free runs Streamlit in Docker on CPU. Use app as the root directory, PUBLIC_DEMO=1 and /_stcore/health for checks. History is session-only.

PUBLIC_DEMO=1 enables fictional input and keeps only the latest 100 events in the current session. No operator password is required in this mode. Private local mode uses DASH_PASSWORD. Public MQTT and training-set uploads are disabled. Restarting clears session data.

## Data relationships

Session history contains timestamped event dictionaries. In private local mode SQLite stores events(t, data).


## Verification

3 local tests passed. Recorded a simulated reading and verified the JSON export. [Mobile preview](app/mobile.png).
