# Home Depot Clearance Command Center — Store #0568

Live dashboard: https://myenterprise1977.github.io/Home-depot-clearance/

## What is automated
- GitHub Actions runs a public-source research scan daily at 14:00 UTC (8:00 AM Central Standard Time; 9:00 AM during daylight time).
- It searches public Google News RSS results for Home Depot clearance, penny-item, Texas/Houston, and Store #0568 mentions.
- New headlines are added to `deals.json`, with source links and a research-only warning.
- The dashboard fetches `deals.json` when it loads, so visitors see the shared feed rather than only browser-local imports.
- The workflow can also be run manually from the repository's **Actions** tab.

## Important accuracy limits
This is a public-web lead finder, not a Home Depot inventory API. Public sources do not reliably expose every store markdown, live price, SKU/UPC, or on-hand quantity. Automated entries are research leads only. No price, discount, or local availability is inferred. Store #0568 is marked locally confirmed only after credible store-specific evidence is manually obtained and checked.

Penny sightings are kept in their own tab and are not represented as guaranteed register prices. Verify all offers and inventory with the store before traveling.

## Free hosting
GitHub Pages hosts the static dashboard. GitHub Actions runs the scheduled workflow using the repository's included free allowance, subject to GitHub plan limits and current terms. The repository must remain public for free GitHub Pages on a GitHub Free account.

## Files
- `index.html`: dashboard interface, loads shared `deals.json` feed.
- `deals.json`: shared deal/research-lead data and run history.
- `scripts/daily_research.py`: public RSS research and JSON updater.
- `.github/workflows/daily-research.yml`: scheduled and manual workflow.

## Manual run
Open **Actions → Daily Home Depot clearance research → Run workflow**.
