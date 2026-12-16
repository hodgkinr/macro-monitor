# Macro Monitor

**Understand the markets beyond equities.**

Macro Monitor is a mobile-first dashboard for Treasury yields, precious metals, Federal Reserve policy, selected economic events, Bitcoin, and Ethereum. It has eight focused pages, light/dark themes, small interactive charts, and an installable offline shell.

## What is live

- Treasury par-yield curves, daily changes, maturity history, curve spreads, and a movement heatmap. The published dataset contains three years of official daily observations and refreshes on weekdays.
- Current federal funds target range, read from the latest Federal Reserve decision statement.
- Upcoming BEA GDP and PCE releases and FOMC decision dates from official schedules.
- Live gold and silver indicative dealer bid quotes and daily history from Standard Bullion.
- Live Bitcoin and Ethereum prices and history from CoinGecko.
- An S&P 500 page that identifies the licensing barrier rather than showing cached FRED data or an ETF proxy.
- A sentiment page that identifies CNN's unavailable feed rather than inventing a value or substituting another index.

Source availability and current limitations are documented in [`docs/data-sources.md`](docs/data-sources.md).

## Local development

Requires Python 3.12+ for data refreshes and Python 3 for the local static server. The site has no frontend package dependencies.

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
python3 scripts/update_data.py
python3 -m http.server 8000
```

Open `http://localhost:8000/`. The live metals and crypto sections call their public provider endpoints directly and show provider attribution. They need an internet connection. Treasury, policy, and event data are served from local JSON files.

## Deployment and scheduled updates

The `Refresh data and publish` GitHub Actions workflow runs after pushes to `main`, on weekdays, and through manual workflow dispatch. It validates the project, refreshes permitted public data, preserves last-good data on source errors, and deploys only the static site files to GitHub Pages. The intended URL is <https://hodgkinr.github.io/macro-monitor/>.

GitHub Pages is enabled with GitHub Actions as the publishing source, and the repository's default branch is `main`. The workflow uses the built-in `GITHUB_TOKEN`; no application secrets are currently required. FRED is excluded because its API terms prohibit caching and redistribution. CoinGecko and Standard Bullion data are requested in the browser with attribution, not committed to the repository.

## PWA installation on iPhone

Open the deployed site in Safari, tap **Share**, choose **Add to Home Screen**, then tap **Add**. The app shell and the latest permitted first-party static data remain available offline. The banner labels offline use; live provider data may be unavailable or stale.

## Maintenance

See [`docs/maintenance.md`](docs/maintenance.md) for workflow operation, data refresh troubleshooting, sources, and installation details. Architecture is in [`docs/architecture.md`](docs/architecture.md).
