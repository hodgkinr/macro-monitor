# Development progress

Last updated: 2026-12-16

## Implemented for v1.2

- Treasury curve charts keep compact interactive legends visible. Comparison labels include the relative trading session and actual date; each comparison has its own line color/style. Daily overlays use an oldest-to-newest color gradient and an expandable dated legend. The default is latest versus a five-session lookback, and the lookback control is hidden for overview mode.
- Multiseries charts have visible, interactive legends, with dedicated gold and silver colors. Inspection readouts are visually hidden from document flow until needed, so cursor movement does not move surrounding content. Pointer, touch, and keyboard inspection remain available.
- Metals gold, silver, relative-performance, and ratio histories all use the selected calendar window. Crypto and sentiment date windows use calendar cutoffs too; sentiment also shows 1D/5D/30D score-point changes.
- Removed the empty S&P 500 ETF snapshot row while retaining the functional, attributed TradingView SPY widget.
- Bumped the service-worker shell cache to v5 so updated app assets replace the prior cached shell.
- Floating chart tooltips show the observation date or maturity, each visible series, exact values, and units. Tooltips stay outside SVG/card clipping, remain within the viewport, and clear when their page is replaced.
- Axis gutters measure formatted tick labels and adapt to large values while preserving numeric precision.
- Treasury curve line styles now use long, distinct dash patterns with legend swatches generated from the same style settings; chronological daily colors remain intact.
- TradingView widgets initialize on the homepage and S&P 500 page after route/theme changes, and show a clear provider fallback if the embed fails.

## Previously implemented for v1.1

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

## v1.2 verification

- Passed: 17 Python unit tests, four Node chart/PWA tests, JavaScript syntax checks, manifest JSON validation, and `git diff --check`.
- Browser checks passed on all seven pages at 390 px with no horizontal overflow. All six history windows (1D/5D/10D/30D/90D/1Y) were exercised across Metals, Crypto, Sentiment, and Treasury controls; all three Treasury heatmap spans were checked. Metals chart series stayed synchronized (including the ratio). Mouse and keyboard cursor selection were checked without layout shifts; daily Treasury legends expand in chronological date order with a visible gradient. Dark theme and the TradingView SPY widget rendered.
- PWA manifest and 192/512 px icons validated. The live site serves the v4 service worker. The pushed workflow refreshed data and its Pages deployment step succeeded; the live overview, Treasury, Metals 5D, and Sentiment pages loaded with fresh source data.

## Corrective chart/widget verification

- Passed: 17 Python unit tests, seven Node chart/PWA tests, JavaScript syntax checks, manifest JSON validation, and `git diff --check`.
- Browser checks confirmed visible numeric tooltips for single and multiseries charts, keyboard navigation, mobile viewport placement, no axis-label overflow at desktop or mobile widths, and matching Treasury line and legend styles.
- The homepage mini widget and dedicated S&P 500 widget initialized on route navigation, theme changes, and reload. The embed includes a TradingView link fallback for provider failures.
- The corrective release bumps the app-shell cache to v5.

## External limitations

- The repository was initialized with the Macro Monitor implementation and the first successful public deployment is verified.
- The workflow refreshes Treasury, calendar, and policy data successfully; weekday scheduled refreshes will continue.
- CPI/PPI/employment calendar dates are omitted because BLS iCalendar requests returned HTTP 403; parser fixtures remain tested.
- TradingView and FearGreedChart are third-party sources and can be unavailable offline. TradingView controls delayed quote coverage; FearGreedChart is explicitly not CNN's index. Its documented iframe URL currently redirects to an `X-Frame-Options: SAMEORIGIN` response, so the app uses the provider's documented, free, CORS-enabled API instead.
- Atlanta Fed expectation distributions are not extracted because terms do not clearly authorize redistribution of estimates and underlying CME data; the official tracker is linked.

## Current state

M0 source feasibility and calculations: complete for permitted endpoints. M1 Treasury dashboard: v1.2 comparison controls, legends, and cursors implemented. M2 metals: synchronized ratio and date-filtered history windows implemented. M3 crypto: timestamped cursors and calendar-window comparisons implemented. M4 Federal Reserve history and minutes schedule implemented; BLS feed is unavailable. M5 independent API-backed sentiment score, components, history windows, and score changes implemented. M6 workflow/PWA: v4 shell-cache deployed. M7 acceptance: automated checks, local and live browser interactions, production data, deployed assets, and GitHub Pages workflow verified.
