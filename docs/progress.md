# Development progress

Last updated: 2026-12-16

## Implemented for v1.1

- Treasury comparison controls support overview, latest versus selected, and sampled daily views for 1/5/10/30/90 sessions. Per-page settings and hidden curves are saved locally; dated labels and legend toggles are provided.
- Dependency-free SVG inspection cursors support hover, tap/drag selection, keyboard navigation, and visible value readouts across time series. Yield changes and heatmap cells include dated source observations and units.
- Line-chart fills are explicitly disabled for metals, crypto, and relative performance series. Time-series cursors retain original timestamps and format date ticks for long and short periods.
- Homepage gold/silver ratio sparkline and historical 1D/5D changes use synchronized daily observations. Metals page ratio and relative-performance charts use standard history-window controls; live bid ratios are labeled separately.
- TradingView SPY mini and advanced charts are embedded with attribution, lazy loading, and no data extraction or caching. The SPX widget rendered a provider message that the symbol was unavailable, so SPY is clearly identified as a tracking ETF. FearGreedChart's documented public API supplies its independent score, component readings, and history; CNN remains separately identified.
- Federal Reserve target history is backfilled from the Board's annual tables. Calendar includes official decision dates and expected minutes dates. The BLS iCalendar parser is implemented and fixture-tested, but the live feed returned 403 and is not bypassed.
- Service worker shell cache version is incremented for the new chart script/styles and updated app shell.

## Previously implemented and published

- Eight-page responsive dashboard with compact mobile navigation, saved light/dark preference, source freshness labels, and chart tooltips.
- Three years of official Treasury curve data; latest/prior-session overlays, benchmark yields, 1D/5D/10D/30D/90D/1Y basis-point bar comparisons, per-maturity trend table, 5/10/30-session movement heatmap, selected-maturity trends, and 10Y–2Y / 10Y–3M spreads.
- Live Standard Bullion gold/silver bid quotes and daily charts, synchronized ratio series, and normalized relative performance. Source attribution is linked wherever those data appear.
- Live CoinGecko Bitcoin/Ethereum histories with 1D/5D changes and normalized comparison, attributed and fetched directly in the browser.
- Latest Federal Reserve target range parsed from the official FOMC decision statement.
- Official BEA GDP/PCE release dates and FOMC decision dates. Event times are identified as New York time.
- PWA manifest, icons, service worker, app-shell/data caching, and local last-known metals/crypto data for offline use.
- GitHub Actions workflow for test, source refresh, changed-data commit, and Pages deployment.
- Public GitHub Pages deployment at https://hodgkinr.github.io/macro-monitor/.

## Verification completed

- Live source probes: Treasury XML 200; Standard Bullion spot/history 200; CoinGecko price/history 200; Federal Reserve calendar/statement 200; BEA schedule 200; CNN endpoint 418; BLS schedule 403; FRED observations without a key 400.
- Latest Treasury dataset contains 738 rows (2024-01-02 through 2026-12-15), 14 current maturities.
- Current target range parsed from the official 2026-12-09 statement as 4.00–4.25%.
- 17 deterministic unit tests pass (calculations, missing data, duplicate dates, BLS iCalendar fixtures, policy history parsing, and target-range parsing).
- JavaScript syntax check and Python compilation pass.
- Browser rendering inspected at 375, 390, 430, 768, and 1440 pixels. No page-wide horizontal overflow was measured. Bonds filters and mobile heatmap behavior work; live metals and crypto data loaded in-browser.
- GitHub Actions run 3 completed successfully after enabling Pages with GitHub Actions as the repository source; the public site returns HTTP 200 and loads the dashboard and Treasury observations.
- Local `git status` is clean and `main` tracks `origin/main`.

## External limitations

- The repository was initialized with the Macro Monitor implementation and the first successful public deployment is verified.
- The workflow refreshes Treasury, calendar, and policy data successfully; weekday scheduled refreshes will continue.
- CPI/PPI/employment calendar dates are omitted because BLS iCalendar requests returned HTTP 403; parser fixtures remain tested.
- TradingView and FearGreedChart are third-party sources and can be unavailable offline. TradingView controls delayed quote coverage; FearGreedChart is explicitly not CNN's index. Its documented iframe URL currently redirects to an `X-Frame-Options: SAMEORIGIN` response, so the app uses the provider's documented, free, CORS-enabled API instead.
- Atlanta Fed expectation distributions are not extracted because terms do not clearly authorize redistribution of estimates and underlying CME data; the official tracker is linked.

## Current state

M0 source feasibility and calculations: complete for permitted endpoints. M1 Treasury dashboard: v1.1 controls and cursors implemented. M2 metals: synchronized ratio and consistent history comparisons implemented. M3 crypto: timestamped cursors and no-fill line rendering implemented. M4 Federal Reserve history and minutes schedule implemented; BLS feed is unavailable. M5 independent API-backed sentiment score, components, and history implemented. M6 workflow/PWA: push-triggered deployment succeeded; shell cache bumped to v3 to refresh deployed assets. M7 acceptance: automated checks, local browser interactions, and production data/deployment verified; the final cache-refresh deployment is pending.
