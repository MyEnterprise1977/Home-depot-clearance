# Home Depot Clearance Command Center — Store #0568

This is the static-site starter package for the clearance dashboard.

## Files
- `index.html` — dashboard interface.
- `deals.json` — structured data file. It is intentionally empty; no prices or inventory have been fabricated.

## Free hosting target
GitHub Pages can host this static site at no charge for a public repository, subject to GitHub's current free-plan limits and terms.

## Publish with GitHub Pages
1. Sign in to GitHub and create a new **public** repository, for example `home-depot-clearance-dashboard`.
2. Upload `index.html`, `deals.json`, and this README to the repository's root.
3. In the repository, open **Settings → Pages**.
4. Under **Build and deployment**, choose **Deploy from a branch**, select `main` and `/ (root)`, then save.
5. GitHub will provide the public website URL after deployment.

## Important current limitations
The supplied dashboard is a front-end prototype. It currently stores imported records in that browser's local storage; it does not yet read `deals.json`, synchronize across devices, crawl Home Depot, verify store inventory, or run a daily data-ingestion job. The JSON file is the intended shared data format for the next integration step.

A scheduled workflow alone cannot reliably discover Home Depot's hidden clearance inventory. A daily research process needs suitable public sources and must label each record as locally confirmed, regional/national lead, or unverified. Store-level availability should only be marked confirmed when supported by current store-specific evidence.
