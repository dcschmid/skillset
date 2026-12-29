# Skill audit · 2026-12-29

The review covers 31 skills in the local working tree. It checks metadata,
instructions, selected upstream claims, cross-skill boundaries, executable
fixtures and client discovery. A passing fixture does not certify every
example, project profile, platform or external service.

The subsequent [Claude live evaluation](skill-live-2026-12-29.md) covers
all activation queries, documented gaps and paired behavior controls.

## Evidence

- `tools/verify.sh` passed 41 checks. Nested suites have separate coverage
  limits. Forma CLI, live Orca speech, GPU audio generation, production
  exports and visual acceptance were outside the run.
- `skill-orchestrator test --all` passed 101 checks, including validation of
  62 case files. Each skill scored 90/100 in the portable, Codex and Claude
  static audits. The remaining ten points cover execution and model behavior,
  which the static scorer does not measure.
- Descriptions went from 20,240 to 15,687 characters across the full catalog.
  Individual clients load subsets. The reduction does not measure latency.
- Codex 0.180.0 exposed 28 skills through skills/list. Claude Code 2.1.358
  exposed the same 28 through command initialization. OMP 19.8.16 rendered
  28 repository skills in private and 21 in working. Both OMP sets matched
  the manifest. Forma was disabled. React and Figma were working-only.
- The collection has 240 activation queries and 39 behavior cases. No live
  model or disabled-skill control runs were performed. 35 historical
  known_gap cases across 18 skills remain flagged. Discovery alone cannot
  establish correct selection or answer quality.

## Review by skill

| Skill | Focus and result |
|---|---|
| accessibility | Firefox default, CLI override and project configuration tested. Missing speech evidence no longer earns a pass. [Browser management](https://playwright.dev/docs/browsers) and [WCAG](https://www.w3.org/TR/WCAG22/). |
| agent-harness-engineering | Reviewed scope for tool failures, context and retries. Existing trigger gaps retained. |
| article-writing | Added a reference-selection case for disputed facts. Author experience remains constrained by supplied evidence. |
| astro | Updated the remaining version note and retained project-first stack selection. [Astro release](https://github.com/withastro/astro/releases/tag/astro%407.5.4). |
| backend-api-engineering | Added contract-diff case for the local validator. Its structural checks cover a subset of [OpenAPI](https://spec.openapis.org/oas/latest.html). |
| brimframe-pixel-art-animation-factory | Added selection and review cases. Verified Defold walk-cycle routing and Godot exclusion. |
| ci-triage | Checked classification of permissions, dependencies and unknown failures. No live CI jobs changed. |
| defold-development | Checked seven generated Lua references against the 1.14.2 API. Added the API-checker case. |
| design-authenticity | Reduced listing text and fixed the false UI match in “build”. Retained explicit UI routing. |
| design-system-ui | Added token and audit tool selection case. Reviewed [DTCG format baseline](https://www.designtokens.org/tr/2025.10/). |
| documentation-technical-writing | Checked source verification and evidence labels for unrun commands. |
| figma-source-of-truth | Added activation cases and a design-owner decision case. No live design file changed. |
| forma-character-production | Added a missing-visual-evidence case. Existing local edits retained. CLI unavailable. |
| game-asset-pipeline-shaders | Updated [Defold](https://defold.com/2026/12/10/Defold-1-14-2/) and [Godot](https://godotengine.org/releases/4.8/) gates and removed obsolete beta guidance. No GPU visual sign-off. |
| game-audio-sound-design | Corrected linear gain, resource paths, looping, [SoundDesc fields](https://github.com/defold/defold/blob/1.14.2/engine/gamesys/proto/gamesys/sound_ddf.proto) and Godot version detection. Bob built a temporary project with generated component. Godot 4.8 parsed the emitted director and its API dump confirmed bus and spatial properties. No listening test. |
| godot | Tested dual-engine comparisons and added headless tool selection case. The installed headless test uses 4.7.2. |
| human-writing | Reviewed editorial fidelity and continuity evidence. Style metrics remain advisory. |
| lean-engineering | Moved Claude-specific command hint into the body and tested portable syntax and mode coverage. |
| lowpoly-reference-to-blender | Added visual review case. Blender pipeline and API reference tests ran on 5.3.0. |
| playwright | Made the Firefox selection explicit in the opening command. No additional CLI installed. |
| react-nextjs | Added hydration, hooks and neighboring-stack cases. Verified that NextJS websites exclude Astro while named comparisons keep both. |
| review-followup | Checked the separation of received feedback from new reviews and the local revision check. No remote comments sent. |
| semgrep-security | Aligned hardening guidance with repository rule precedence. Verified scanner fixtures, without claiming a project-wide security scan. |
| seo-performance | Removed duplicate tool pins and refreshed the Astro note. Added a field-data and performance CLI case. |
| skill-orchestrator | Added case schema checks, dual-stack and pixel-art routing tests. Checked client discovery against the installed profiles. |
| story-writing | Added a canon and scene continuity reference case. |
| ultimate-code-quality-refactoring | Checked baseline comparison and treatment of pre-existing test failures. |
| ultimate-code-review | Reviewed diff scope and evidence requirements. Local tests ran without publishing a review. |
| ultimate-i18n-localization | Shortened activation text while preserving RTL, locale routing, plurals and message workflows. |
| ultimate-security-hardening | Removed contradictory automatic [Semgrep configuration](https://semgrep.dev/docs/metrics), corrected [OSV v2 installation](https://google.github.io/osv-scanner/installation/) and distinguished Gitleaks candidates from execution failures without a shared report file. |
| ultimate-testing-qa | Reviewed browser coverage and framework boundaries. Cross-browser tests remain explicit. |

## Remaining validation

Run live evaluations separately for each intended client and installed
profile. Compare each new case with a disabled-skill control before drawing
conclusions about skill effectiveness. Reassess known gaps with the same
fixtures and settings. Keep historical measurements until replaced by
comparable evidence.
