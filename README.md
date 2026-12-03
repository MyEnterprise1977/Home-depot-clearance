# Home Depot Clearance Command Center — Store #0568

Live dashboard: https://myenterprise1977.github.io/Home-depot-clearance/

## Product-level research
- GitHub Actions checks Home Depot's public Clearance category page daily at 14:00 UTC.
- The collector accepts only structured product records with an individual Home Depot product-page URL (/p/...).
- News headlines and general articles are not product sightings and are excluded.
- Product price and original price are populated only when present in structured product data. No prices, discounts, SKUs, UPCs, or inventory are invented.
- The collector removes legacy news-article records from the shared feed.
- The dashboard loads shared deals.json when it opens.

## Important accuracy limits
This is a public-page product lead finder, not a Home Depot inventory API. Home Depot may block automated requests or change its page markup; if that happens, the run records a warning and adds zero products rather than fabricating results. A product in the online Clearance category does not prove it is discounted or in stock at Store #0568. Store-specific shelf markdowns and penny prices require store-specific evidence and must be manually verified.

## Free hosting
GitHub Pages hosts the static dashboard. GitHub Actions runs the scheduled workflow using the repository's included free allowance, subject to GitHub plan limits and current terms. The repository must remain public for free GitHub Pages on a GitHub Free account.

## Files
- index.html: dashboard interface.
- deals.json: shared product leads and run history.
- scripts/daily_research.py: product-only collector for the Home Depot Clearance category.
- .github/workflows/daily-research.yml: scheduled, push-triggered, and manual workflow.

## Schedule and manual run
Daily at 14:00 UTC (8:00 AM Central Standard Time; 9:00 AM during daylight time). The workflow also runs after changes to the collector or workflow file. You can manually run it from Actions → Daily Home Depot clearance research → Run workflow.
