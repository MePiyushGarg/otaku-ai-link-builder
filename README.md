# OtakuOriginals AI Backlink Builder

A GitHub Actions SEO prospecting and backlink-monitoring assistant for **https://otakuoriginals.shop**. Uses Google Gemini to draft useful, product-specific outreach and content. It discovers prospects, scores them, checks existing backlinks, and creates a GitHub Actions summary plus CSV/JSON reports.

## Important operating model

`AUTO_SUBMIT` is intentionally limited to explicitly configured, approved directory API endpoints. This project does **not** automate arbitrary website forms, comments, forums, social posts, CAPTCHA solving, login flows, or email sending. Those methods can create spam and violate site rules. Outreach is drafted for a human to send. A prospect is never treated as a backlink until the checker verifies a live link.

## What it does

- Reads the public sitemap and product pages on your site.
- Extracts product names, descriptions, URLs, and schema.org product data where available.
- Uses Gemini to generate product-specific search queries, helpful content angles, and outreach drafts.
- Finds candidate pages using DuckDuckGo search (best-effort; provider limits may apply).
- Scores relevance and basic site quality signals; does not claim to know Google PageRank or Domain Authority.
- Checks discovered and previously recorded URLs for live links to your domain.
- Optionally posts a product listing to a directory API only when its endpoint is explicitly allowlisted in `config/directories.json` and `AUTO_SUBMIT=true`.
- Produces `reports/prospects.csv`, `reports/backlinks.csv`, `reports/outreach.csv`, `reports/run.json`, and a GitHub Actions summary.

## 1. Create the GitHub repository

1. Create a new GitHub repository named `otaku-ai-link-builder` (private is recommended).
2. Upload this project, preserving the `.github/workflows` directory.
3. In **Settings → Secrets and variables → Actions**, add repository secret `GEMINI_API_KEY` from Google AI Studio.
4. In **Settings → Actions → General → Workflow permissions**, allow read/write only if you want the workflow to commit report updates. The supplied workflow uses artifacts and summaries and does not need write permissions.
5. In **Actions**, enable workflows.

Gemini API key: https://aistudio.google.com/app/apikey

## 2. Configure the project

Edit `config/settings.json`:

- `site_url`: your canonical website URL.
- `brand_name`: OtakuOriginals.
- `niche_terms`: anime figures, manga, collectibles, anime merchandise.
- `max_products`: max product pages read per run.
- `max_search_queries`: search volume per run (keep conservative).
- `max_prospects_per_query`: results per query.
- `auto_submit`: keep `false` until you have configured and tested approved directory APIs.

Add your product pages manually in `config/product_urls.txt` if they are not discoverable from your sitemap. One URL per line.

## 3. Run it

- Automatic: the workflow runs daily at 04:30 UTC (10:00 AM India time).
- Manual: **Actions → OtakuOriginals Backlink Builder → Run workflow**.
- Download the run artifact from the workflow summary.

The first run is research-only. The tool generates prospects and outreach drafts, not guaranteed backlinks.

## 4. Optional directory API auto-submission

Only use a directory that explicitly allows automated submissions and provides an API endpoint for this purpose. Add a record to `config/directories.json` using the documented JSON shape in that file. Add any required token as a GitHub secret and reference it by secret name. Never add passwords or API keys to committed files.

The submitter only sends JSON to configured HTTPS endpoints. It does not discover or submit to arbitrary forms. Start with `auto_submit: false`; after reviewing a directory's rules, change it to `true` and set the GitHub variable `ENABLE_APPROVED_DIRECTORY_SUBMISSIONS=true`.

## 5. Local run (optional)

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
export GEMINI_API_KEY="your-key"
python -m src.main
```

On PowerShell:
```powershell
$env:GEMINI_API_KEY="your-key"
python -m src.main
```

## 6. Reports

- `prospects.csv`: candidate websites/pages and relevance score.
- `outreach.csv`: personalized outreach drafts (not sent).
- `backlinks.csv`: links verified to contain a link to your site.
- `run.json`: machine-readable run details.

A link being live does not mean it passes SEO value. Review relevance, editorial context, `rel=nofollow` / `sponsored` / `ugc`, indexing, and site quality manually. Avoid paid link schemes, link exchanges at scale, spun content, and irrelevant directories.

## 7. GitHub Actions schedule

GitHub scheduled workflows use UTC and may be delayed during busy periods. They run on the default branch. If GitHub disables scheduled workflows after prolonged repository inactivity, re-enable them in Actions.

## Troubleshooting

- `GEMINI_API_KEY missing`: add it under repository Actions secrets.
- Gemini quota/rate errors: lower `max_search_queries`, rerun later, or check AI Studio usage.
- Search returns few prospects: DuckDuckGo is best-effort; use fewer/broader queries and respect rate limits.
- Sitemap unavailable: add URLs to `config/product_urls.txt`.
- No auto submissions: expected unless you configure approved directory API endpoints and enable both switches.

## Open-source project reference

You can inspect [backlink-pilot](https://github.com/s87343472/backlink-pilot) and [backlink-agent](https://github.com/wilgott/backlink-agent) for ideas. This project does not vendor their code; review their licences and code independently before borrowing anything.
