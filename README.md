# Public Yahoo Finance Research Dataset Builder

Modular Python pipeline for collecting public Yahoo Finance market data, generating synthetic security-research entities, classifying PII/PSI, masking sensitive fields, and exporting CSV/JSON outputs.

```text
data/exports/financial_data.csv
```

The market crawler is intentionally public-only. It does not log in, access private accounts, read trading history, use private credentials, or scrape account-specific data.

## Features

- Public Yahoo Finance HTML and public market-list collection.
- Public sector, movers, and crypto listing HTML parsing as the real market-data source.
- Synthetic users, wallets, portfolios, and transactions generated with Faker and eth-account.
- PII and PSI classifiers plus masking for research datasets.
- Requests sessions with headers, retry, rate limiting, and random 1-3 second delays.
- Optional Playwright fallback for JavaScript-rendered pages.
- Raw JSON/HTML snapshots in `data/raw/` for debugging.
- Final masked dataset is exported to `data/exports/financial_data.csv` and `data/exports/financial_data.json`.
- Raw combined dataset is saved to `data/processed/financial_data_unmasked.csv` and `.json`.
- Split exports are written to `data/exports/split/{market,user,wallet,portfolio,transaction}.{csv,json}`.
- Market-source exports are written to `data/exports/by_source/`.
- Masked copies are saved in `data/masked/`.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

If you want Playwright fallback support:

```bash
playwright install chromium
```

Supplemental quote endpoint/yfinance collection is disabled by default because Yahoo may return `401` or `429` for unauthenticated JSON endpoints. To try it, set:

```text
ENABLE_SUPPLEMENTAL_QUOTES=true
```

## Run

```bash
python -m app.main
```

## Tests

```bash
pytest
```

## Docker

```bash
docker compose up --build
```
