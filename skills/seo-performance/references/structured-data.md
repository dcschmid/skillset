# Structured data — validation & discipline

Three verdict tiers, never collapsed (schema.mjs):
1. **valid-schema** — parses, types/fields exist per schema.org.
2. **google-conform** — matches Google feature docs (required fields for the
   rich-result type); subset of what's valid.
3. **rich-result-award** — whether Google shows the rich snippet:
   UNDETERMINED offline; needs Rich Results Test / live SERP.

`scripts/seo.mjs schema <target>` prints tiers + issues + content cross-check.

## Required-field floor (Google feature docs, verified 2026-11-14)
| type | required for rich result |
|---|---|
| Article/BlogPosting | headline, datePublished, author |
| Organization/LocalBusiness | name (+url; LocalBusiness+address) |
| BreadcrumbList | itemListElement[] (positioned, named) |
| Event | name, startDate, location |
| Product | name, description (+offers for price snippet) |
| VideoObject | name, uploadDate, thumbnailUrl |
| WebSite/WebPage | url (no SearchAction needed: the sitelinks search box is retired) |
Full curated set in `schema.mjs KNOWN`; schema.org has 800+ — unknown types
warn, not error.

## Retired Google rich results (Search Central changelog, checked 2026-11-27)

Valid schema.org, but no rich result in Google Search any more. Do not add them for
Google; keep existing markup only if another consumer uses it, and say so.
- **FAQ** (`FAQPage`): no longer shown since 2026-05-07; documentation removed in 2026-06.
- **HowTo**: deprecated in 2023.
- **Sitelinks search box** (`WebSite` + `SearchAction`): retired in 2024-11.
- **Practice problem** (`Quiz`): removed in Google's 2025 results simplification.
The current list is Google's search gallery
(developers.google.com/search/docs/appearance/structured-data/search-gallery); check
it and the changelog (developers.google.com/search/updates) before recommending a
rich result. `scripts/lib/schema.mjs` warns on the types above.

## Rules
- JSON-LD preferred, in <head> or body; one block per entity is fine;
  @graph for multi-entity.
- Only mark up what is visible on the page (content cross-check: name/
  headline/ratingValue must appear in visible text or flagged
  not-in-visible-text).
- Absolute URLs; dates ISO-8601, dateModified ≥ datePublished.
- No fabricated Reviews/Ratings/Offers/FAQ. If the site has no reviews,
  emit no review markup — absence is correct, fabrication is wrong.
- Framework emission: Astro components (head.astro), Next metadata/JSON-LD
  components, React <script type="application/ld+json"> in returned JSX.

## Validation ladder
offline `schema <target>` → Schema Markup Validator (validator.schema.org) →
Google Rich Results Test (search.google.com/test/rich-results) → live.
Skill stops at tier 2 + instructs tiers 3 on request; never claims awarded.
