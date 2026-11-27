# Legal / regulatory context (as of 2026-11-27; not legal advice)

Layers — keep them separate in reports:

1. Technical standard: WCAG 2.2 (W3C Recommendation). A/AA/AAA are technical
   levels, not legal outcomes.
2. European standard EN 301 549: **V4.1.1 (2026-09)**, published by ETSI/CEN/CENELEC
   on 2026-09-02, references WCAG 2.2 normatively and aligns clauses 9 (web), 10
   (documents) and 11 (software) with it; Annex ZA and ZB relate it to the EU
   directives. **V3.2.1 (2021-03)** references WCAG 2.1. Presumption of conformity
   comes from the citation in the EU Official Journal: check which edition is cited
   for the directive in question before relying on it (not verified by this skill).
3. National law:
   - EU WAD (Directive 2016/2102) → public sector bodies: WCAG via EN 301 549
     (DE: BITV 2.0 §3 references EN 301 549 "Stand der Technik").
   - EAA (Directive 2019/882) → BFSG (DE) from 2025-06-28: consumer-facing
     services/products (e-commerce checkout, banking, e-books…), not general
     websites.
   - US: Section 508 (agencies) references WCAG 2.0 AA; ADA case law often
     cites WCAG 2.x.

## Reporting rules derived

- Always name the EN 301 549 edition. V3.2.1 predates WCAG 2.2's new criteria;
  meeting 2.2 AA satisfies its web clause 9, but say so per document: "WCAG 2.2 AA
  satisfied; EN 301 549 V3.2.1 clause 9 (WCAG 2.1 AA) satisfied". For V4.1.1 the
  web clause tracks WCAG 2.2.
- Non-web (desktop, mobile native, games): EN 301 549 clauses 5.1–13 apply
  via platform APIs (see native-platforms.md) — do not paste web WCAG pass
  statements; ICT product ≠ website content.
- Automated test output is evidence, never a legal claim. A report may state:
  "automated checks pass; manual slice outstanding; no conformance claim made."
- BFSG applies to transactional flows (order buttons, checkout forms) with
  focus on operability, NOT full AA site-wide; distinguish in scoping.
- Public sector DE: BITV 2.0 + BGG; federal guidance:
  bundesfachstelle-barrierefreiheit.de (EN 301 549 references, BFSG papers).
- ETSI: EN 301 549 is maintained by ETSI TC HF. V4.1.1 PDF:
  etsi.org/deliver/etsi_en/301500_301599/301549/04.01.01_60/. axe-core 4.14.1
  already tags `target-size` with `EN-301-549v4` / `EN-9.2.5.8`.

## When asked "are we compliant?"

Answer format: "Against WCAG 2.2 A/AA: <result> on tested scope <pages/states>
with tools <x> and manual pass <y>; remaining manual items: <list>. Conformance
claims need WCAG-EM sample; this is audit evidence, not a declaration."
