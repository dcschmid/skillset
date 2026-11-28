---
name: design-authenticity
description: >
  Keeps UI from looking generic or AI-generated. Use whenever a page, section or
  screen is built (before writing its markup, including a single-file HTML answer)
  or restyled: landing pages, Startseite or Webseite bauen, hero, feature and
  pricing sections, dashboards, docs, PWA, game menus/HUDs, "make it look modern"
  or "schöner machen" requests, and reviews of existing React/Next/Astro UI.
  Detects default patterns (the split hero with eyebrow label, two-tone headline
  and tilted card; indigo-violet gradients; hero+3-card grids; glass/glow blobs;
  template headlines) and replaces them with product-specific layout and copy.
  Modes: CREATE, REVIEW, REFACTOR, GUARD; visual gate (target at least 90),
  screenshot review when a browser exists, WCAG AA as hard floor. Framework skills
  own the code, accessibility owns a11y engineering; this skill owns visual
  originality and product fit.
---

# Design Authenticity (universal)

Every design decision is **justified and product-fit**, never a recycled recipe.
This skill stops unexamined, interchangeable, obviously-AI output. It does NOT
ban gradients, cards, glass, shadows, or any specific look — those are legal when
they earn their place. Read the mode, run the discovery proportional to scope,
then gate the result.

## Prime Directive

1. **Product context before pixels.** Never ship a design chosen only from a
   generic template. If a decision cannot be traced to the product, audience,
   task, or brand, it is decoration — justify or drop it.
2. **Originality preserves usability.** Distinctive, not confusing. Do not break
   UX conventions the user needs to operate the product. Accessibility (WCAG AA)
   and working interaction are hard floors a "look" never overrides.
3. **Existing brand/system wins.** In a project with tokens/components, improve
   *within* the system by default. Touch base tokens only with a stated reason.
   Small task → no surprise full redesign.
4. **Evidence over assertion.** Judge from the rendered surface when a browser
   exists; from source only when it does not. Never claim a review/screenshot you
   did not perform.

## Mode gate (pick the spine first)

Greenfield / authoring:

| Mode | Trigger | Spine | Detail |
|---|---|---|---|
| **CREATE** | new UI/page/design system | discovery → direction → system → build → render → authenticity → refine → gate | `workflows/create.md` |
| **REVIEW** | audit existing design, "check/review", no code change | capture → detect → classify → report | `workflows/review.md` |
| **REFACTOR** | improve existing design, keep behavior | preserve inventory → targeted improve → regression check | `workflows/refactor.md` |
| **GUARD** | inline during UI coding, catch slop early | cheap pattern scan → fix-in-place → proceed | `workflows/guard.md` |

Existing projects (auto project-discovery first — `references/project-discovery.md`;
selective scope stays scope; report `references/audit-report-format.md`):

| Mode | Trigger | Spine | Detail |
|---|---|---|---|
| **AUDIT** | full/selective analysis, ZERO code changes | discovery → render → A–H categories → consistency → score | `workflows/existing-project-audit.md` |
| **AUDIT_AND_FIX** | analyze + fix, prioritized P0–P3 | baseline → diagnose → plan → safe fixes → verify → re-audit | `workflows/audit-and-fix.md` |
| **DESIGN_MODERNIZATION** | modernize without killing brand | identity lock → evolve-in-system → anti-template guard → preservation regression | `workflows/design-modernization.md` |
| **ANTI_AI_SLOP_CLEANUP** | targeted generic-pattern sweep | detect A–K → context-filter → safe-remove → verify | `workflows/anti-ai-slop-cleanup.md` |
| **VISUAL_REGRESSION_REVIEW** | did changes break surfaces? | change inventory → parity capture → classify diffs → repair | `workflows/visual-regression-review.md` |

GUARD auto-engages on relevant UI tasks (new/edited UI code, styling, layout) and
stays light — it never blocks a whole step for trivia. It does NOT fire on backend,
pure-logic, or non-visual refactors. AUDIT never becomes a fix without a fix task
(`references/safe-auto-fix.md`).

## Discovery (proportional, before CREATE / REFACTOR)

Read the project first — never ask what the project already answers. Extract:

1. Product & audience & core tasks. 2. Existing brand/identity.
3. Existing tokens/components/`references`. 4. Binding design constraints.
5. Design problems to solve. 6. Tech constraints. 7. A11y needs.
8. What must be preserved.

Sources: source files, design tokens/CSS, components, docs, screenshots, any
`profiles/<project>.md` overlay named by the invocation. Simple change → 1-2
sentence internal discovery. Large/greenfield → full pass; if direction is
ambiguous, draft **2-3 distinct** directions and pick the most defensible (state why).

## Composition check (binding before any page or section markup)

The default is no longer the violet gradient. Today it is one split hero, and models
produce it with or without this skill: eyebrow label over a two-tone headline, a
filled + an outlined button, a row of facts or "no credit card" microcopy on the left;
a tilted paper card, receipt or phone mockup with a stamp or overlapping card on the
right; cream background with a rust/orange accent (`anti-ai-patterns.md` K).
Using a product artifact (the timesheet, the lending slip) does not escape it when the
artifact is just the tilted card on the right.

1. Write the layout you would reach for by default, in one line.
2. Change the **structure**, not the props. Answer in one line each: what must
   this visitor know or do first? Which real object, place, number, person or
   moment of this product shows that? What shape does that thing have in the real
   world? Build the first screen in that shape: derive it, do not borrow a
   ready-made alternative layout, which becomes the next template.
3. Sketch three first screens that start from different answers to those
   questions (not three arrangements of the same content), pick one with a
   one-line reason tied to the product, then build.
4. Keep the default only with a product-specific reason, and say so in the summary.
5. After building, `node scripts/slop_scan.mjs <files>`: a K hit means the default
   came back; redo step 2 unless the reason from step 4 holds.

## Headline check (binding with the composition check)

The copy converges like the layout. Six generated pages for one flood alert service,
with and without this skill, carried the same headline ("Wenn die Mulde steigt,
klingelt Ihr Telefon."); a tool library got "Die Bohrmaschine teilen wir uns" twice.
The first headline that comes to mind is the one every model writes.

1. Write that first headline down and treat it as the default, not the answer.
2. Write three alternatives, each built on one fact only this product has: a
   place, a number, a person, a moment of use, the thing it replaces, a
   constraint it removes. No invented facts: use what the brief says.
3. Pick the one a competitor or a neighbouring product could not use unchanged,
   and give the subline and the main button label the same treatment.
4. The default stays only if it is also the most specific option; say so.

Longer copy (sections, about texts, articles) is a writing task: hand it to a
writing skill such as `human-writing` when one is installed.

## Design Identity Engine (CREATE)

Define, per product — do not reuse a house style. Details in `references/`:

- **Typography** (`references/typography.md`): family, hierarchy, weights, scale,
  leading, rhythm, license/technical usability. No reflexive same-font default.
  System fonts are valid when *chosen*.
- **Color & composition** (`references/color-and-composition.md`): brand/functional/
  semantic/neutrals, contrast, light+dark, contextual color psychology. No
  auto purple-blue.
- **Layout & composition**: hierarchy, varied rhythm, deliberate whitespace,
  meaningful grid, density, asymmetry/editorial when fitting, alignment, emphasis.
  Never usability-for-novelty.
- **Components** (`references/design-principles.md`): derive from function + system,
  not card-by-default. Buttons/nav/cards/forms/tables/dialogs/tabs/search/dataviz/
  status/notices.
- **Imagery/icons**: project-relevant; consistent; purposeful icons; no placeholder
  illustrations as a fake "done"; no invented logos/testimonials/product data.
- **Directions** (`references/design-directions.md`): editorial/minimal/brutalist/
  swiss/retro/industrial/futurist/corporate/playful/typographic/dense/premium/
  experimental/gaming/pixel/musical/technical/organic — inspiration, not templates.

## Anti-AI-Slop Detection Engine (REVIEW / GUARD / gate in CREATE / AUDIT modes)

Systematic scan of existing and new surfaces. Categories A-K and finding schema
(finding → severity → component → observation → rationale → fix → optional
before/after) in `references/anti-ai-patterns.md`. Start with the machine scan:
`node scripts/slop_scan.mjs <changed files or src/>` lists candidates for A, B, C, D, G,
H, J, K with file:line (E, F, I stay manual). Candidates are not findings: run the
classification filter below on each before reporting or fixing.

**Classify every finding** as real design problem / deliberate style choice /
project constraint / taste. Report **no false positives**: a well-built card is
not a defect for being a card. Severity + component + concrete observation +
rationale + fix.

## Visual Quality Gate (100 pts, target >=90)

Weighted rubric — independent identity 20 · typography/hierarchy 15 · layout/
composition 15 · product/audience-fit 15 · components/consistency 10 · content
credibility 10 · responsive 5 · accessibility 10. Rubric and scoring rules in
`references/visual-quality-gates.md`. A high score never hides a blocker:
a11y blockers, broken interaction, or real responsive failures MUST be fixed
regardless of score. Cite concrete observations; without a real render emit
`VISUAL_REVIEW_REQUIRED`, never a fabricated number. Existing-project modes add
a before/after column pair (`visual-regression.md` + audit report); numbers are
real observations or withheld, never invented.

## Rendering / screenshot review (optional, browser-gated)

Prefer repo tooling. Playwright + axe live under the `accessibility` skill's
`tooling/a11y-audit`; use `scripts/screenshot_audit.sh` to drive an available
browser for viewports (mobile/tablet/desktop/large) × light/dark × hover/focus/
menus/dialogs/form-errors/loading/empty/long-text/responsive-nav. **No browser →
screenshot checks are NOT reported as passed.** Source-only inference is stated as
such. Diff ≠ quality verdict. Before/after parity + diff classification:
`references/visual-regression.md`. `references/visual-quality-gates.md` § tooling.

## Accessibility floor

WCAG 2.2 AA minimum (AAA where realistic) via the `accessibility` skill;
`references/accessibility-integration.md`. Originality never excuses a barrier.
This skill owns visual originality/coherence; a11y engineering stays with the
accessibility skill — do not duplicate its rules.

## Framework & skill integration

Framework skills (`astro`, `react-nextjs`, `godot`, `defold-development`) own
technical architecture + best practices; `accessibility` owns a11y; **this skill**
owns visual quality, originality, coherence. On conflict: explicit project
requirements + functional/a11y-operable UX win. `references/framework-integration.md`.
Independent: no cross-skill import required; integration is opportunistic reuse of
existing tooling, never a dependency.

## Existing-project discipline (AUDIT modes)

Auto-discover before touching anything (`references/project-discovery.md`);
selective scope from the request stays the scope. Fixes follow
`references/safe-auto-fix.md`: minimal, reversible, token/component-first, no
dependency creep, uncommitted work never overwritten, audit never silently
becomes refactor. Cross-page consistency checked, deliberately different page
types kept different (`anti-ai-patterns.md` J). Content facts/prices/legal copy
read-only unless tasked; editorial rewrite → Human-Writing capability when the
project's skill set has one. CI fit: report + advisory findings by default;
subjective design scores NEVER block builds — only blocker-class a11y/broken
interaction gates, and only where the project's CI already gates. Report via
`references/audit-report-format.md`.

## Binding rules for coding agents

1. No design from a generic template alone. 2. Product context before styling.
3. Respect existing brand identity. 4. No arbitrary decorative effects.
5. No reflexive repeat of typical AI layouts. 6. Choose typography deliberately.
7. Information architecture before decoration. 8. Derive components from real need.
9. Handle responsive. 10. Never trade a11y for effects. 11. Review the render when a
browser exists. 12. Detect generic patterns, improve with rationale. 13. Preserve
working features. 14. No unnecessary dependencies. 15. No false claims about checks
performed. + Originality never destroys helpful UX conventions.

## Configuration (optional, never required)

Defaults are sane; a config sharpens them. `examples/design-config.example.yaml`
(authoring) and `examples/existing-project-config.example.yaml` (mode, selective
scope, project tools, preservation list, risk ceiling, fix priorities, report
path) document direction, brand colors, typography, existing design system,
anti-pattern strictness, minimum quality, allowed effects, preferred components,
screenshot testing, max refine iterations, a11y target, project notes. Absent
config → sensible defaults. Load a `profiles/<project>.md` overlay only when the
invocation names it.

## Files

`references/`: `design-principles.md` · `anti-ai-patterns.md` · `typography.md` ·
`color-and-composition.md` · `design-directions.md` · `accessibility-integration.md`
· `visual-quality-gates.md` · `framework-integration.md` · `project-discovery.md` ·
`safe-auto-fix.md` · `visual-regression.md` · `audit-report-format.md`.
`workflows/`: `create.md` · `review.md` · `refactor.md` · `guard.md` ·
`existing-project-audit.md` · `audit-and-fix.md` · `design-modernization.md` ·
`anti-ai-slop-cleanup.md` · `visual-regression-review.md`.
`examples/`: `design-config.example.yaml` · `design-review.example.md` ·
`existing-project-config.example.yaml` · `existing-project-audit.example.md`.
`scripts/`: `slop_scan.mjs` (anti-AI candidate scan, zero deps; `--max N` for a GUARD/CI
gate), `screenshot_audit.sh` (browser-gated), `validate_config.mjs` (opt-in).
Validation: `python3 tests/test_skill.py` → VERDICT.

## Iterate bound

Cap auto-refine loops at the configured maximum (default 2). On cap, deliver best +
list open issues. Never loop forever.
