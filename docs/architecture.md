# Architecture

Macro Monitor is a static single-page application with eight hash-routed views. It uses plain HTML, CSS, and JavaScript, with small in-house SVG charts and no frontend build dependencies. Relative URLs keep it compatible with GitHub Pages project hosting under `/macro-monitor/`.

## Data flow

```text
Official Treasury XML ──> Python parser/validator ──> data/treasury.json ──┐
Federal Reserve pages ──> policy/calendar parser ──> data/*.json ──────────┼─> GitHub Pages static site
Standard Bullion + CoinGecko ──> browser requests with source attribution ─┘
```

`src/macromonitor/` contains calculations and source-specific parsing. `scripts/update_data.py` refreshes Treasury history and official calendar/policy data. A failing request preserves the last valid file; changed data is atomically written. The workflow commits only changed JSON, then stages the app shell and data into `_site/` for Pages deployment. It does not expose the repository's tests, scripts, or docs as deployed site files.

Treasury and official Fed/BEA data are checked into the public repository. CoinGecko and Standard Bullion data are requested by the browser under the providers' display/attribution terms; the raw provider payloads are not committed. The last live metals/crypto values and histories may be retained only in that browser's local storage for offline use. They are labeled stale when restored after a failed request. The service worker caches the app shell and same-origin published JSON, with network-first refresh and cache replacement on app version changes.

## Calculations and conventions

- Yield changes use percentage-point differences multiplied by 100 to get basis points.
- Treasury windows count available trading observations: 1, 5, 10, 30, 90 or 252 sessions.
- Crypto windows use daily observations; 1Y charts show up to 365 daily points.
- Metals comparisons use daily provider observations; gold/silver ratios and relative performance use timestamps present in both metals series.
- Numeric increases are green, decreases red, and unchanged values neutral, independent of economic interpretation.
- Missing values are omitted or shown as unavailable; series are not interpolated.

No server, database, paid API, or commercial service is required. GitHub Actions uses the repository-scoped `GITHUB_TOKEN` for data commits and Pages deployment.
