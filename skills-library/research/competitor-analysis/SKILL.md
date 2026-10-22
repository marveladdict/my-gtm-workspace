---
name: competitor-analysis
description: Research a competitor from its website URL and map its go-to-market motion, active acquisition channels, recurring marketing activities, lead-generation tactics, conversion funnels, offers, pricing, and internal conversion pages. Use when a user asks to analyze a competitor, reverse-engineer its GTM or funnels, find pricing or application pages, identify how it generates leads, or explain why its marketing appears to work.
---

# Competitor Analysis

Produce an evidence-backed teardown of a competitor's commercial system, including discoverable pages outside its main navigation.

## Input

Require one valid competitor website URL.

If the user invokes this skill without a URL, ask only:

> What competitor URL would you like me to analyze?

Do not begin research until the URL is provided. Accept `example.com` and canonicalize it to `https://example.com`.

## Workflow

1. Identify the company, products, audiences, offers, business model, and primary commercial motion.
2. Inspect the homepage and relevant product, solution, use-case, customer, case-study, resource, community, partner, about, pricing, contact, demo, application, booking, login, and course pages.
3. Search the open web for the company and founder across:
   - LinkedIn
   - YouTube
   - X
   - Reddit and relevant communities
   - Podcasts, newsletters, webinars, events, and partner directories
   - Review sites, marketplaces, and public customer discussions
4. Find conversion and internal pages using:
   - Site navigation and CTA destinations
   - `site:domain` searches with terms such as `pricing`, `plans`, `buy`, `checkout`, `apply`, `application`, `book`, `demo`, `meeting`, `contact`, `signup`, `register`, `enroll`, `course`, `webinar`, `thank-you`, and `success`
   - Public subdomains, indexed LMS pages, partner pages, campaign pages, and expired application pages
   - Public sitemaps and robots files when useful
5. Trace each important funnel from first-touch channel through CTA, conversion page, sales step, purchase or application, onboarding, retention, and referral.
6. Explain why each motion likely works by connecting the mechanism to observed evidence. Do not claim causal performance without attribution or analytics.
7. Record URLs for every discoverable page and material channel.

## Evidence Rules

- Browse for current information; do not rely on memory.
- Prefer first-party sources, then partner platforms, named customer evidence, reputable reporting, and public community discussions.
- Cite claims next to the relevant text with direct links.
- Label each important finding as one of:
  - **Confirmed:** directly supported by a current public source.
  - **Historical:** supported by an older or inactive source and may no longer apply.
  - **Inferred:** reasoned from public evidence but not explicitly confirmed.
- Treat customer-reported outcomes as individual examples, not guaranteed results.
- Never invent traffic, conversion rates, revenue, ad spend, attribution, pricing, customers, or hidden URLs.
- If a page is not indexed or accessible, state that it was not found.
- When deriving a price from a scholarship total, discount, installment, or third-party comment, show the calculation and label it as an estimate.
- Ignore unrelated companies with similar names.

## Analysis Dimensions

Cover these dimensions when evidence exists:

- Positioning and category
- Target segments and buyer types
- Core, entry, premium, team, service, and free offers
- Founder-led, company-led, partner-led, community-led, product-led, sales-led, and outbound motions
- Organic social, SEO, video, newsletter, events, webinars, communities, partnerships, affiliates, marketplaces, paid media, referrals, and PR
- Lead magnets, free tools, trials, demos, applications, consultations, scholarships, challenges, and waitlists
- Social proof, guarantees, scarcity, urgency, authority, risk reversal, and pricing strategy
- Onboarding, retention, expansion, alumni, certification, community, and referral loops

Do not force unsupported dimensions into the report.

## Output

Lead with a concise executive summary and the competitor's primary GTM thesis.

Then provide:

1. **Company, audiences, and offers**
2. **Go-to-market motions**
3. **Active channels and recurring activities**
4. **Lead-generation activities**
5. **Funnel map**
6. **Pricing findings**
7. **Internal and conversion pages found**
8. **Why the system appears to work**
9. **Weaknesses, risks, and evidence gaps**

For motions, channels, and activities, include:

| Motion or channel | Description | Evidence/URLs | Why it likely works | Confidence |
|---|---|---|---|---|

For conversion pages, include:

| URL | Page type | Funnel role | Status |
|---|---|---|---|

Use compact text flows for materially different funnels:

```text
Acquisition source -> landing page -> conversion action -> sales/purchase step -> onboarding -> retention/referral
```

End with the research date. Keep confirmed evidence separate from hypotheses, and explicitly say when no public fixed price or checkout page was found.
