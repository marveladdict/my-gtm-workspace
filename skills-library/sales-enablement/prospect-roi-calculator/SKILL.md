---
name: prospect-roi-calculator
description: Create, save, deploy, and verify a prospect-specific cold outbound ROI calculator using an existing Next.js calculator template.
---

# Prospect ROI Calculator

Create a company-specific ROI calculator using an existing `/roi_calculator` page as the template. Preserve its branding, fonts, colors, and interactive calculator UI.

## Required inputs

At the start of every calculator run, ask all five questions together, even if answers appear in earlier context. Never infer, prefill, or reuse an earlier answer:

- Company name
- ACV (average contract value)
- Cold Outbound Investment
- Close Rate (%)
- How many meetings are you getting per month?

Wait for all five fresh answers before editing the website. Confirm that the user has authorized publishing these business figures to their chosen website before deployment. The figures become public page defaults.

## Setup

Use the user's own website repository and deployment account. Do not assume a local filesystem path, GitHub account, production branch, or hosting project.

The helper requires Python 3 and a Next.js App Router site with:

- `src/app/roi_calculator/ROICalculator.tsx` containing string-valued `useState` defaults named `acv`, `closeRate`, `serviceCost`, and `meetings`.
- `src/app/sitemap.ts` with a `/roi_calculator` entry using `BASE_URL`, monthly change frequency, and priority `0.8`.
- The existing calculator's styling and dependencies.

If the site differs, adapt the helper to its actual structure before running it. This package does not include a complete website or the calculator template.

Install these companion files alongside this document, preserving their relative paths:

- [scripts/create_prospect_roi_page.py](https://michaelsaruggia.com/skills/prospect-roi-calculator/scripts/create_prospect_roi_page.py)
- [agents/openai.yaml](https://michaelsaruggia.com/skills/prospect-roi-calculator/agents/openai.yaml)

## Page rules

- Route: `roi_calculator_<company_slug>`.
- Build the slug with lowercase letters, digits, and underscores.
- Title and H1: `Cold Outbound ROI For Company Name?`.
- Prefill ACV, investment, close rate, and monthly meetings with the current answers.
- Preserve all four output cards: Expected revenue, Investment in Cold Outbound, Net return, and Cost per meeting.
- Add the route to `src/app/sitemap.ts` if absent.
- Check for an existing company route before running; the helper overwrites files at that route.

## Workflow

1. Collect all five fresh answers and identify the user's website repository.
2. Inspect repository instructions and Git status. Preserve unrelated changes.
3. Set `ROI_SKILL_ROOT` to this installed skill directory and `ROI_SITE_ROOT` to the user's site repository. Set `ROI_COMPANY_NAME`, `ROI_ACV`, `ROI_INVESTMENT`, `ROI_CLOSE_RATE`, and `ROI_MEETINGS` from the current answers. Run:

```bash
python3 "$ROI_SKILL_ROOT/scripts/create_prospect_roi_page.py" \
  --site-root "$ROI_SITE_ROOT" \
  --company-name "$ROI_COMPANY_NAME" \
  --acv "$ROI_ACV" \
  --investment "$ROI_INVESTMENT" \
  --close-rate "$ROI_CLOSE_RATE" \
  --meetings "$ROI_MEETINGS"
```

4. From the site repository, inspect `git diff` and both generated files. Confirm the title, all four defaults, output cards, and sitemap entry. Set `ROI_ROUTE` to the helper's reported route.
5. Run focused lint:

```bash
npx eslint "src/app/$ROI_ROUTE/ROICalculator.tsx" "src/app/$ROI_ROUTE/page.tsx"
```

6. Commit only the generated page and the intended sitemap change:

```bash
git add "src/app/$ROI_ROUTE" src/app/sitemap.ts
git commit -m "Add $ROI_COMPANY_NAME ROI calculator"
```

If the sitemap contains unrelated changes, stage only the relevant hunk instead.

7. When publishing is authorized, push to the verified remote and branch and deploy using the site's existing hosting workflow. Do not assume `origin/main` or any specific account. For a site already linked to the intended Railway project:

```bash
railway status
railway up --detach
railway deployment list
```

Confirm the linked project and environment before uploading. Deploy only reviewed files; exclude credentials, local configuration, and unrelated work. Poll the new deployment until `SUCCESS`, or investigate a failure.

8. Set `ROI_SITE_URL` to the user's verified public website origin and verify the live route:

```bash
curl --fail --head "$ROI_SITE_URL/$ROI_ROUTE"
curl --fail --silent --show-error "$ROI_SITE_URL/$ROI_ROUTE"
```

Check the returned HTML for the exact company title, all four input defaults, and all four output cards. Verify the deployed sitemap and test that editing an input recalculates the output.

## Privacy

Keep credentials, tokens, private URLs, internal account identifiers, machine-specific paths, and real customer examples out of public skill files. Obtain authorization before publishing prospect names or commercial inputs. Do not include `.env` files or local deployment configuration in a distributable package.

## Output

Return the live calculator URL, commit hash, and deployment status. If verification fails, report the failing command and relevant output with secrets redacted, and continue troubleshooting when possible. Never claim that a page is live without checking it.
