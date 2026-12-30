# Version Gate — Astro

## Contents

- Central version config
- Detecting the project version
- Feature floors (verify before use on older projects)
- CLI flags that help agents and CI (7.x)
- Channel discipline
- Update routine (refresh this skill's baseline)
- Node.js floor moves in patch releases (verified 2026-11-27)
- Patch notes worth knowing (astro 7.4.13, 2026-11-18)

## Central version config

```
BASELINE          = astro 7.5.5 (stable, npm dist-tag "latest")
BASELINE_PROBE    = 2026-12-30 via `npm view astro version`
ASTRO_7_0         = 2026-06-22 (Rust compiler, Sätteri, Vite 8 + Rolldown)
DOCS              = https://docs.astro.build/ (versioned per release)
RELEASES          = https://github.com/withastro/astro/releases
UPGRADE_GUIDES    = https://docs.astro.build/en/upgrade-astro/
```

Baselines rot. Re-probe at task start; never trust a stored number over
`npm view astro version` (stable) and the release notes.

[Astro 7.5.5](https://github.com/withastro/astro/releases/tag/astro%407.5.5)
escapes `<` in dynamic attributes inside iframe/noscript. Test the emitted HTML.
With `experimental.incrementalBuild`, test a pruned cache against a clean build
to verify the fallback to the full content bundle.

[Astro 7.5.4](https://github.com/withastro/astro/releases/tag/astro%407.5.4)
fixes HTML escaping of hydrated island attributes. When upgrading, check server
output and hydration for framework components with special characters in URLs.

## Detecting the project version

```bash
node -p "require('./node_modules/astro/package.json').version"  # installed
grep '"astro"' package.json                                      # declared
npm view astro version            # latest stable (channel: latest only)
```

`astro` has no `--version`-style CLI guarantee; read package.json.

## Feature floors (verify before use on older projects)

Checked 2026-11-27 against the GitHub release notes of every 5.x, 6.x and 7.x minor.

| Feature | Floor | Notes |
|---|---|---|
| Content Layer (`src/content.config.ts`, loaders) | 5.0 | `src/content/config.ts` = legacy on 5+ |
| `output: 'static'` default + per-route `prerender` | 5.0 | `output: 'hybrid'` removed |
| Sessions (`Astro.session`, `sessionDrivers`) | 5.7 | driver required off node/cf/netlify |
| Actions (`astro:actions`, `defineAction`) | 4.15 | form actions + `Astro.callAction` |
| Server islands (`server:defer`) | 5.0 | experimental 4.12; adapter required; props serializable. `server:defer` is the only `server:` directive |
| Advanced routing (`src/fetch.ts`, handlers from `astro/fetch` or `astro/hono`) | 7.0 | default since 7.0; experimental 6.3 with `src/app.ts`. `fetchFile` renames the entrypoint, `fetchFile: null` disables it (needed if `src/fetch.ts` exists for another purpose). Middleware still works |
| Route caching (`Astro.cache`, `routeRules`) | 7.0 | providers; Netlify/Vercel/CF CDN providers experimental |
| Fonts API (`fonts` config) | 6.0 | experimental 5.7 (`experimental.fonts`); providers |
| Built-in CSP (`security.csp`, `Astro.csp`/`context.csp`) | 6.0 | experimental 5.9; `Astro.csp` is `undefined` when off, use `?.` |
| CSP `kind` option (`script-src-elem`, `-attr`, `style-src-elem`, `-attr`) | 7.1 | |
| `glob()` loader `deferRender` | 7.1 | |
| `notFound()` in `astro/fetch` and `astro/hono` | 7.4 | renders the custom 404 page, prerendered `404.astro` included |
| Separate `build` and `runtime` image services | 7.4 | |
| ` paginate()` `format` option | 7.1 | |
| `session: false` opt-out | 7.2 | |
| Rust compiler / Sätteri MD / Vite 8 Rolldown | 7.0 | mostly compat; see upgrades.md |

Experimental on 7.x (never a default, written risk note): `experimental.incrementalBuild` (7.2),
`experimental.redirectPage` (7.4), parallel prerendering (7.4), `collectionStorage` (7.1).

## CLI flags that help agents and CI (7.x)

| Flag | Floor | Use |
|---|---|---|
| background dev server management | 7.0 | built for AI coding agents; check `astro dev status` / `astro dev logs` |
| `astro dev --ignore-lock` | 7.1 | a second dev server for the same project without touching the lock file |
| `astro preview --background` | 7.2 | preview server as a background process |
| `astro preview --ignore-lock` | 7.3 | several preview servers on different ports, e.g. parallel Playwright projects |
| `astro build --timings` | 7.4 | find what slows the build |

Removed in 7.0: `@astrojs/db` (no longer maintained). Changed default in 7.0:
`compressHTML` is `'jsx'`.

Rule: feature used ⇒ floor met ⇒ if project's installed version < floor,
either upgrade (minor within same major, project decision) or implement the
pre-floor idiom and record the reason.

## Channel discipline

- Stable only. No `@next`, `@dev`, `@alpha`, `@beta`, nightly as a default.
- `astro@latest` == `npm view astro dist-tags.latest` (ignore the many stale
  `next--*` dist-tags on the astro package; they are branch previews).
- New features require: project version ≥ floor AND user decision on upgrade
  if an upgrade is needed. Experimental flags (`experimental.*`) ship only
  with a written risk note (build output may change between minors).

## Update routine (refresh this skill's baseline)

```bash
npm view astro version && npm view @astrojs/node version \
  && npm view @astrojs/netlify version && npm view @astrojs/vercel version \
  && npm view @astrojs/cloudflare version && npm view @astrojs/check version
```
Then diff docs for the new version's "upgrade to vX" guide, update
`BASELINE`, feature floors, and run `tests/test_skill.py`. Adapters ship with
Astro-compatible majors — an Astro major usually means adapter majors too.

## Node.js floor moves in patch releases (verified 2026-11-27)

Astro's Node.js policy lets the core team raise the minimum Maintenance LTS in a
**patch** release when a Node security flaw affects Astro. It has happened on
7.x: 7.4.0 raised the minimum to 22.22.0; 7.4.2 raised it to **22.23.4**. The
installed package is authoritative: `npm view astro@<version> engines.node`
(7.5.5 declares `>=22.23.4`) or `node_modules/astro/package.json`. A project
that pins an older Node 22 patch fails the engines check after a routine
`npm update`; fix the Node install, not the check.

## Patch notes worth knowing (astro 7.4.13, 2026-11-18)

- `i18n.fallback` no longer fails with `i18nNoLocaleFoundInPath` when the
  fallback target is a locale defined with a custom `path`.
- `<Font preload>` now emits preload links when the requested weight range
  (`"400 700"`) sits inside a variable font file's range (`"400 900"`).
- A `security.allowedDomains` entry with an explicit default `port` (for
  example `443`) no longer blocks cross-origin requests to the dev server;
  `BaseApp.validateForwardedHost()` honors it.
- Hydration of framework components with sparse-array props serializes holes
  as `undefined`.
- Server bundles no longer include every renderable collection entry when no
  server route calls `render()` from `astro:content`.
- Dev toolbar a11y audit: `a11y-missing-content` ignores `visibility: hidden`
  and `aria-hidden` subtrees; it no longer re-fetches `loading="lazy"` images.
