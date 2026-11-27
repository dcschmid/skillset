# Web framework integration — verify against the project's lockfile first

Baselines (probe 2026-11-14; astro, next-intl, vue-i18n, @nuxtjs/i18n re-probed 2026-11-27):
astro 7.4.13, next-intl 4.16.2, i18next 27.1.1,
react-i18next 18.0.1, vue-i18n 11.4.24, @nuxtjs/i18n 10.7.0, svelte-i18n 4.0.1,
intl-messageformat 12.1.5. Never emit config for a major you didn't check.

## Astro (prefer native, no lib)
`astro.config.mjs`:
```js
i18n: { locales: ['de','en'], defaultLocale: 'de', routing: { prefixDefaultLocale: true } }
```
Middleware auto-redirects by Accept-Language only when no explicit locale is
chosen; user choice must win (persist + honor it). `getRelativeLocaleUrl`,
`getAbsoluteLocaleUrl` for links. Catalogs: plain JSON/TS in `src/i18n/` or
content collections for pages. `<html lang>` from the locale; dir for RTL
locales. SEO: emit hreflang alternates per locale route (self + all siblings).

## Next.js App Router
next-intl 4.x: `next.config → createNextIntlPlugin`, `src/i18n/request.ts`,
`middleware` with matcher, `[locale]` segment, `setRequestLocale` for static
rendering. Messages as JSON/TS, per-namespace `getMessages()`. Don't hand-roll
a locale detector that overrides a persisted user choice.

## React (SPA/Vite) + i18next
`i18next` + `react-i18next`, namespaces, `Suspense` lazy loads, backend only
when catalogs are runtime-served. Key rules identical to skill core.

## Vue/Nuxt
@nuxtjs/i18n 10: `i18n` key in nuxt.config, locales files, `localePath`,
strategy `prefix_and_default` mirrors the Astro prefix choice. vue-i18n 11
composition mode (`useI18n`) for components.

Translations are an injection surface. vue-i18n fixed two security issues in the
`escapeParameter` sanitizer (release notes, verified 2026-11-27):
- 11.4.21 ([GHSA-4fx6-3h3f-fh66](https://github.com/intlify/vue-i18n/security/advisories/GHSA-4fx6-3h3f-fh66)):
  non-string parameters (arrays, objects) are now escaped after conversion to text.
- 11.4.22: the sanitizer closes elements a translation leaves open and removes stray end
  tags like a browser does; an unclosed `<form>` and SVG/MathML-only elements such as
  `<foreignObject>`, `<desc>`, `<mi>` outside SVG/MathML are turned into text.
If the project renders translated HTML or relies on `escapeParameter`, require
vue-i18n >= 11.4.22 and say so in the report. Treat catalog text from outside the
team as untrusted, and prefer component interpolation over `v-html`.

@nuxtjs/i18n 10.7.0: a `vue-i18n` the project installs itself is now the copy the app is
built with (with its `@intlify` dependencies), so the security floor above applies to the
project's own dependency, not only to the module's. It also supports Nuxt 5; Nuxt 4 is
unchanged. next-intl 4.16: `useRouter` methods, `redirect` and `getPathname` accept a
`query` string.

## Svelte/SvelteKit
svelte-i18n 4 or paraglide-js; init in `+$lib`, await in `+layout`. Route
locale via `[lang]` param + handle hook.

## Coherence rules (every framework)
- Locale codes canonical in config, tolerant on disk (`de_DE`→`de-DE`).
- One default, explicit fallback chain, persisted user choice beats
  Accept-Language.
- hreflang: every locale page self+siblings, absolute URLs, valid codes
  (audit enforces). Canonical = own URL per locale.
- No machine translations silently shipped as final; mark draft until
  human-reviewed.
- Tests: switch locale → assert rendered text, dir, lang attr; pseudo locale
  for overflow (references/testing-strategy.md).
