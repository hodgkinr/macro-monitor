# Data sources and usage

Live endpoint checks were performed on 2026-12-16. A successful HTTP response establishes availability and schema only; it does not by itself establish publication rights. Provider terms are reviewed separately below.

| Dashboard data | Source and tested shape | Refresh/display | Status and limits |
|---|---|---|---|
| U.S. Treasury yield curve | Treasury annual Atom/XML feed; entries contain `NEW_DATE` plus `BC_*` maturity values. | GitHub Action on weekdays; merged into `data/treasury.json`. | HTTP 200, 738 observations across 2024–2026, 14 maturities in the latest observation (as tested). Official public par-yield series. Missing tenor values remain missing. |
| Federal funds target range | Latest statement linked from the official Fed FOMC calendar; parse the stated lower and upper rates. | Updated with the daily data workflow; latest known statement stored in `data/policy.json`. | HTTP 200; latest statement tested was dated 2026-12-09 and stated 4.00–4.25%. History accumulates as future decisions are published. |
| FOMC decision dates | Federal Reserve calendar markup, meeting rows with month and date range. | Updated daily, stored in `data/events.json`; second meeting day shown as decision day at 2 p.m. New York time. | HTTP 200. The site labels times as New York time. |
| BEA GDP / PCE releases | BEA schedule table rows and release titles. | Parsed daily into `data/events.json`; schedule time is New York time. | HTTP 200. Only GDP and Personal Income and Outlays (PCE) are selected. Previous reported values are not included. |
| CPI, PPI and Employment Situation dates | BLS release schedule. | Not ingested. | Automated request returned HTTP 403. No access restrictions are bypassed; these events remain absent until a supported public format is verified. |
| Gold and silver | Standard Bullion `/spot-prices.json` and `/api/v1/market/history?metal=XAU|XAG&range=1y`. | Requested directly by the browser; current bid quote and daily series. | HTTP 200. Current quote includes `updated`, source, unit and attribution; history contains dated daily points. Prices are indicative dealer bid quotes, USD/troy oz. The site links “Data by Standard Bullion” anywhere these data appear. Its terms prohibit bulk redistribution of the raw feed. The app displays charts and values; it does not export the raw series or commit provider data. |
| Bitcoin and Ethereum | CoinGecko `/coins/{id}/market_chart?vs_currency=usd&days=365`. | Requested directly by the browser; history used for 1D/5D comparisons and charts. | HTTP 200 for both assets in the live probe. The site credits and links CoinGecko. The free API has rate limits; the two history calls happen once per page load. No API key is embedded in the public app. |
| S&P 500 | Candidate FRED `SP500` series. | Disabled. | FRED Terms prohibit storing, caching, archiving, or redistributing FRED content. FRED's series notes also identify third-party index rights; a public-display license for the actual index was not found. The site does not use an ETF as a substitute. |
| CNN Fear & Greed | Candidate undocumented CNN JSON endpoint. | Disabled. | Live probe returned HTTP 418. Access and redistribution permission are unverified. No alternate index is mislabeled as CNN data. |
| Market-implied Fed expectations | Atlanta Fed Market Probability Tracker. | Not ingested. | The tracker describes probabilities for quarterly-average three-month SOFR ranges derived from options on SOFR futures. Historical download permissions for independent public redistribution have not been confirmed, so no data or meeting-specific probabilities are shown. |

## Provider references

- [Treasury daily interest rate XML feed](https://home.treasury.gov/treasury-daily-interest-rate-xml-feed)
- [Standard Bullion market data, endpoints, attribution, and terms](https://standardbullion.com/market-data)
- [CoinGecko API](https://www.coingecko.com/en/api) and [website display guidance](https://support.coingecko.com/articles/4315804955-can-i-use-coingecko-data-and-screenshots-for-my-website-book-etc)
- [FRED Terms of Use](https://fred.stlouisfed.org/legal/terms/)
- [Atlanta Fed Market Probability Tracker guide](https://www.atlantafed.org/research-and-data/data/market-probability-tracker/what-to-know)
- [BLS release schedule](https://www.bls.gov/schedule/), [BEA schedule](https://www.bea.gov/news/schedule), and [Fed FOMC calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm)

## Data quality

The collector rejects malformed Treasury XML, missing dates, duplicate observation dates, and nonnumeric or implausible yields. Each annual response is parsed before merge. A provider failure leaves the last valid file untouched; records are written atomically. Treasury and policy observations preserve source and observation dates. No illustrative or fallback market values are part of production data.

Treasury and equity lookbacks are trading-session observations. Crypto windows use daily calendar-time points. Metals comparisons use provider daily observations and the latest live bid against the matching prior daily observations. A ratio is calculated only when gold and silver observations share an identical timestamp.
