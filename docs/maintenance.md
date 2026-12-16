# Maintenance

## Local checks and refresh

From the repository root:

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
python3 scripts/update_data.py
python3 -m http.server 8000
```

Open `http://localhost:8000/`. The source refresh requires outbound access to the Treasury, Federal Reserve, BEA, and their official pages. If a source fails and an existing data file is available, the last-good file remains in place. Check the workflow logs for source name and error; keys are not printed.

## Automated workflow

GitHub Actions workflow **Refresh data and publish** runs on pushes to `main`, weekdays at 23:30 UTC, or via **Actions → Refresh data and publish → Run workflow**. It runs unit tests and JavaScript syntax validation before refresh/deployment. If there is no changed data, it does not create a data commit. Workflow concurrency prevents overlapping deployments.

The repository must allow GitHub Actions to publish Pages and use a `github-pages` environment. The workflow uses the built-in scoped token and does not need any FRED or CoinGecko key for its current data paths. FRED is intentionally not called because its public API terms disallow caching and serving stored content from the static site. CoinGecko is requested directly from the visitor's browser with attribution and conservative request volume.

## Data issues

- Treasury is expected on business days. A Friday observation is normal over a weekend. The UI labels data older than four calendar days as stale.
- Standard Bullion current prices refresh in the browser. A 429 or CORS/provider failure leaves this device's saved last-known value available and marks the offline banner; reopen online to refresh.
- CoinGecko has a shared free API rate limit. The app makes two 365-day chart calls on load. A failed request uses this device's saved chart and marks it stale.
- The Calendar currently includes BEA GDP/PCE and FOMC dates. BLS automated access returned 403, so CPI, PPI, and employment release dates are not shown.
- CNN Fear & Greed returned 418; S&P 500 data rights and Atlanta Fed historical probability redistribution are unresolved. Pages identify these gaps rather than showing approximate values.

## PWA installation

On iPhone, open the deployed GitHub Pages URL in Safari, tap **Share**, choose **Add to Home Screen**, then tap **Add**. The app shell and same-origin data work offline. Provider data is a last-known local copy and can be stale; the app indicates offline state.

## Secrets and key rotation

No provider secret is used by the current deployed workflow. Never add API keys to source files or client-side JavaScript. If an approved server-side source is introduced later, configure its key in GitHub Actions Secrets and local environment variables only. `.env` files are ignored by Git.
