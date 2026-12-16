# Development progress

Last updated: 2026-12-16

## Implemented and published

- Eight-page responsive dashboard with compact mobile navigation, saved light/dark preference, source freshness labels, and chart tooltips.
- Three years of official Treasury curve data; latest/prior-session overlays, benchmark yields, 1D/5D/10D/30D/90D/1Y basis-point bar comparisons, per-maturity trend table, 5/10/30-session movement heatmap, selected-maturity trends, and 10Y–2Y / 10Y–3M spreads.
- Live Standard Bullion gold/silver bid quotes and daily charts, synchronized ratio series, and normalized relative performance. Source attribution is linked wherever those data appear.
- Live CoinGecko Bitcoin/Ethereum histories with 1D/5D changes and normalized comparison, attributed and fetched directly in the browser.
- Latest Federal Reserve target range parsed from the official FOMC decision statement; policy history will accumulate on subsequent FOMC decisions.
- Official BEA GDP/PCE release dates and FOMC decision dates. Event times are identified as New York time.
- PWA manifest, icons, service worker, app-shell/data caching, and local last-known metals/crypto data for offline use.
- GitHub Actions workflow for test, source refresh, changed-data commit, and Pages deployment.
- Public GitHub Pages deployment at https://hodgkinr.github.io/macro-monitor/.

## Verification completed

- Live source probes: Treasury XML 200; Standard Bullion spot/history 200; CoinGecko price/history 200; Federal Reserve calendar/statement 200; BEA schedule 200; CNN endpoint 418; BLS schedule 403; FRED observations without a key 400.
- Latest Treasury dataset contains 738 rows (2024-01-02 through 2026-12-15), 14 current maturities.
- Current target range parsed from the official 2026-12-09 statement as 4.00–4.25%.
- 14 deterministic unit tests pass (calculations, missing data, duplicate dates, source parsing, and target-range parsing).
- JavaScript syntax check and Python compilation pass.
- Browser rendering inspected at 375, 390, 430, 768, and 1440 pixels. No page-wide horizontal overflow was measured. Bonds filters and mobile heatmap behavior work; live metals and crypto data loaded in-browser.
- GitHub Actions run 3 completed successfully after enabling Pages with GitHub Actions as the repository source; the public site returns HTTP 200 and loads the dashboard and Treasury observations.
- Local `git status` is clean and `main` tracks `origin/main`.

## External limitations

- The repository was initialized with the Macro Monitor implementation and the first successful public deployment is verified.
- The workflow refreshes Treasury, calendar, and policy data successfully; weekday scheduled refreshes will continue.
- CPI/PPI/employment calendar dates are omitted because BLS automated requests returned 403.
- S&P 500 remains blocked: FRED forbids caching/public redistribution and S&P index redistribution rights were not established.
- CNN Fear & Greed remains blocked: its undocumented endpoint returned HTTP 418 and redistribution permission is unknown.
- Atlanta Fed expectations are labeled correctly as quarterly-average SOFR distributions, but independent public redistribution rights are not yet confirmed.
- The target-rate history starts with this initial automated capture; it will grow with published future Fed decisions.

## Current state

M0 source feasibility and calculations: complete for permitted endpoints. M1 Treasury dashboard: complete. M2 metals: implemented and browser-verified. M3 crypto: implemented; S&P 500 blocked by rights. M4 official target range and partial calendar: implemented; market-implied expectations await rights confirmation. M5 sentiment: blocked at the source. M6 workflow/PWA: deployed and verified. M7 acceptance: implementation, tests, public deployment, and live page verified; source-limited sections remain documented.
