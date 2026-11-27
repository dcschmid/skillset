# Standards register — status, dates, provenance

Probe date: 2026-11-14. Re-probe before any rules change (see audit-methodology.md §Update workflow).

## Normative baselines (what the skill treats as binding)

| Standard | Status (probed) | Binding use |
|---|---|---|
| WCAG 2.2 | W3C Recommendation, consolidated 2024-12-12 (`REC-WCAG22-20241212`) | A + AA = mandatory floor; AAA = advisory quality goal |
| Understanding WCAG 2.2 | living docs under w3.org/WAI/WCAG22/Understanding | rationale + techniques (informative) |
| WCAG 2.2 quickref | filterable view of SC + techniques | audit checklist source |
| ARIA APG | W3C guide, continuously updated | pattern recipes (informative) |
| WCAG-EM 2.0 | W3C Group Note, 2026-07-23 (`NOTE-wcag-em-2-20260723`) | audit methodology (not normative SC) |
| WCAG 3.0 | Working Draft 2026-09-10 (`WD-wcag-3.0-20260910`) | observation only — NEVER as WCAG 2.2 requirement |
| EN 301 549 V4.1.1 (2026-09) | ETSI/CEN/CENELEC, published 2026-09-02; normative reference WCAG 2.2 | current edition; clauses 9 (web), 10 (documents), 11 (software) aligned to WCAG 2.2; Annex ZA/ZB map the EU directives |
| EN 301 549 V3.2.1 (2021-03) | previous edition, references WCAG 2.1 | still relevant where V3.2.1 is the cited or contracted version (see legal-context.md) |
| BITV 2.0 | in force (DE); cites EN 301 549 | DE public-sector mandate |
| BFSG/EAA | DE implementation of EAA, applies from 2025-06-28 | product/service mandates, partial web overlap |

## Hard rules

1. WCAG 2.2 A/AA are the only mandatory development target. AAA is a
   quality tier reported separately and NEVER allowed to mask an AA failure.
2. Edition matters: EN 301 549 V4.1.1 (2026-09) aligns clauses 9 (web), 10
   (documents) and 11 (software) with WCAG 2.2; V3.2.1 references WCAG 2.1 and lacks
   the 6 A/AA criteria WCAG 2.2 added. Meeting WCAG 2.2 AA covers the V3.2.1 web
   clauses, but a "V3.2.1 pass" is not a "WCAG 2.2 AA pass". Name the edition in
   every EN 301 549 statement. Report both separately when the
   legal context is procurement.
3. WCAG 3 WD items (outcomes, methods, scores) must never appear as
   requirements. Cite as "WCAG 3 draft (2026-09-10)" if mentioned.
4. Automated PASS ≠ conformance. No automated tool run, including this repo's
   `tooling/a11y-audit`, licenses a "WCAG conformant" statement without the
   manual slice (audit-methodology.md).
5. axe-core 4.14.1 has exactly one rule tagged `wcag22aa`: `target-size` (2.5.8). The
   other new WCAG 2.2 A/AA criteria (2.4.11, 2.5.7, 3.2.6, 3.3.7, 3.3.8) have no
   automated rule and must be checked by hand; the tool lists them as manual items.
   axe keeps AAA rules default-off — the tool enables
   them per level (tooling/a11y-audit/src/audit.ts).

## Version pin of the tool's rule engine

axe-core 4.14.1 · Playwright 1.65.1 · Node 22.x type-stripping execution.
Guidepup: @guidepup/guidepup 0.40.0, @guidepup/playwright 0.21.0,
@guidepup/setup 0.29.3 (assets under ~/.cache/guidepup — project scope only).

## Update triggers

Re-verify when: axe-core major/minor bump, new W3C WCAG publication (watch
w3.org/TR/wcag/all/), EN 301 549 revision to 4.x, Guidepup release notes
mentioning Orca/NVDA/VoiceOver changes, or every ~90 days. Use
`scripts/check-standards.mjs` (runs network probe + diff report).

## axe-core 4.14.0 → 4.14.1: counts are not comparable (release notes, 2026-11-16)

A patch release that changes results in both directions. Never compare an issue
count from one axe version with another; record `axeVersion` next to every count
(the tool's JSON already does) and re-baseline after a bump.
- Fewer issues: false positives removed in `empty-table-header`, `link-in-text-block`,
  `target-size` and `aria-valid-attr-value`.
- More issues possible: `meta-viewport-scale` now reports invalid `user-scalable` and
  `maximum-scale` values.
- Either direction: elements with `position: absolute` and `fixed` are placed correctly
  when working out what is on top, which changes `color-contrast` and `target-size`.
- `heading-order` lists the previous heading as a related node (counts unchanged);
  `axe.runVirtualRule` now runs the `after` steps, so it matches `axe.run`.
