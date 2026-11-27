# Standards & live-probed versions (probe date 2026-11-14, npm registry + engine CLIs on this machine)

Re-probed 2026-11-27 against npm `latest`; release notes read: astro, next-intl, vue-i18n,
@nuxtjs/i18n, i18next (27.1.1 → 27.2.10). svelte-i18n is unchanged. react-i18next (18.0.3)
and intl-messageformat (12.2.1) moved without their changelogs being read: treat those two
rows as version-only and read the project's lockfile.

## Library baselines (npm `latest` at probe time — RE-PROBE against the project lockfile before use)
| lib | version | role |
|---|---|---|
| i18next / react-i18next | 27.2.10 / 18.0.3 | framework-agnostic / React (see i18next notes below) |
| next-intl | 4.16.2 | Next.js App Router |
| intl-messageformat / @formatjs/* | 12.2.1 | ICU MessageFormat runtime |
| messageformat | 4.1.0 | Unicode MessageFormat 2 parser, runtime and polyfill |
| vue-i18n | 11.4.24 | Vue/Nuxt (**>= 11.4.22** if `escapeParameter` is relied on, see web-frameworks.md) |
| @nuxtjs/i18n | 10.7.0 | Nuxt routing+i18n |
| svelte-i18n | 4.0.1 | Svelte |
| astro | 7.4.13 | native i18n routing (no lib needed) |

Never claim a version works that was not probed. Verify maintenance, license
and bundle size on the project's own constraints first (skillset rule: no
unnecessary dependencies).

## i18next 27.2.x changes that affect catalogs and code (changelog read)
- 27.2.3: variables inside the options of a nested `$t(key, {"name": "{{name}}"})` were
  escaped twice (`Tom &amp;amp; Jerry`) and, with `escapeValue: false`, a value could inject
  options such as `lng`. Fixed; stay at 27.2.3 or later if catalogs use nested `$t(...)` with
  user-controlled values. `{{- var}}` in those options still inserts unescaped and warns.
- 27.2.9: a BigInt `count` (database drivers return it for `COUNT(*)`) now selects the plural
  form; earlier versions threw `TypeError`.
- 27.2.6: an empty plural default (`defaultValue_zero: ''`) counts as a value, not as missing.
- 27.2.8: `dir('AR')` returns `'rtl'` where `Intl.Locale` has no `getTextInfo()` (Node 22,
  some browsers); `supportedLngs` matching ignores the case of a bare language code.

## Engine truths (verified on this machine, see adapters/*/NOTES.md)
- Godot 4.7.2-stable ed1daf0bf: `TranslationServer` singleton surface probed;
  `PseudoTranslation` class ABSENT; `get_plural_rules("ar")` returns gettext
  nplurals=6 (matches CLDR).
- Defold: engine not installed → runtime claims are docs-verified only
  (`sys.load_resource` + JSON catalogs, `font.add_font/remove_font/prewarm_text`,
  SheenBidi bidi stack, pivot-based alignment, `custom_resources`, iOS
  `languages` list). Mark engine runs NOT TESTED.

## Locale identifiers
- BCP-47 `language-Script-REGION` (`de-DE`, `zh-Hans-CN`); canonical case
  language=lower, script=Title, region=UPPER. Files frequently use `_`
  (`de_DE`): normalize at every boundary; keep the engine's convention inside
  its files (Godot uses `_`, web uses `-`).
- Region sets are NEVER assumed: ship only regions the project declares
  (`de-AT`, `de-CH`, `en-GB`… add per project need).

## Formats
JSON (flat/nested), YAML subset, CSV (Godot key + locale-columns layout),
PO/POT (gettext, msgctxt, plural msgstr[n]), Fluent FTL (messages, selectors),
XLIFF 1.2 (`trans-unit id`, source/target). ICU MessageFormat vs MessageFormat 2.0 (MF2):
the MF2 specification has been Stable since CLDR 47 (March 2025), so its syntax will not
change incompatibly. Implementation status is uneven: ICU4J 78/79 implements it, ICU4C is
still a technology preview, the `messageformat` npm package ships a parser and runtime, and
the TC39 `Intl.MessageFormat` proposal was Stage 1 with a draft dated 2025-05-12 (no later
stage found; treat browser support as absent). The mainstream libraries above still parse
ICU MessageFormat 1 / their own syntax: do not write MF2 into catalogs a runtime cannot
parse, and never mix both syntaxes in one catalog.

## CLDR plurals (cldr.unicode.org/plurals, matches engine probes)
zero/one/two/few/many/other — sets per language in `scripts/lib/locales.mjs`
(`PLURAL_CATEGORIES`); ar=6, en/de/es/it/pt/nl/sv…=2, ja/ko/zh/tr/th=1,
ru/uk/pl=3, cs=3, he=4, fr: one(0,1)/many(≥1M)/other, lv/ga variants.
Unknown language → report INFO, never guess.

## Standards owners
Unicode UTS#35 (CLDR), UTS#9 (bidi), RFC 5646 (tags), Google localized-and-
regional docs, W3C i18n. Cite version/date in deliverables. Sources read 2026-11-27:
unicode CLDR 47 release (MF2 Stable), ICU release notes (78.1, 79.1 dated 2026-10-22),
TC39 proposal-intl-messageformat, i18next CHANGELOG.md.
