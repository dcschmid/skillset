#!/usr/bin/env node
/**
 * slop_scan.mjs — find CANDIDATES for the generic "AI look" in markup, styles and copy.
 * Implements the machine-checkable heuristics of references/anti-ai-patterns.md
 * (categories A, B, C, D, G, H, J, K). E (identity), F (unneeded components) and
 * I (hierarchy) need judgment and are listed as manual checks, never scored.
 *
 * A hit is a candidate, not a finding: run the classification filter of
 * anti-ai-patterns.md (repeatable template? hurts THIS product? fix fits?) and
 * check the brand source before reporting anything. A violet gradient that IS the
 * brand is not slop.
 *
 * Usage: node slop_scan.mjs <file|dir>... [--json] [--max N]
 *   --max N   exit 1 when more than N candidates are found (GUARD/CI use)
 * Exit: 0 ok · 1 over --max · 2 usage. Zero dependencies, read-only.
 */
import { readFileSync, readdirSync, statSync, existsSync } from 'node:fs';
import { join, extname, relative } from 'node:path';

const EXT = new Set(['.html', '.htm', '.astro', '.jsx', '.tsx', '.vue', '.svelte', '.css', '.scss', '.md', '.mdx']);
const SKIP_DIRS = new Set(['node_modules', '.git', 'dist', 'build', '.next', '.astro', 'out', 'coverage', '.turbo']);

// A — default indigo/violet/purple treatment (Tailwind palette + its hex values)
const VIOLET_CLASS = /\b(?:from|via|to|bg|text|border|ring|shadow)-(?:indigo|violet|purple|fuchsia)-[1-9]00\b/g;
const VIOLET_HEX = /#(?:6366f1|4f46e5|4338ca|818cf8|8b5cf6|7c3aed|6d28d9|a78bfa|a855f7|9333ea|c084fc|d946ef)\b/gi;
const GRADIENT = /\bbg-(?:gradient|linear)-to-[trbl]{1,2}\b|linear-gradient\(/g;
// B — template typography
const INTER_ONLY = /font-family:\s*['"]?Inter['"]?\s*[,;]|['"]Inter['"]\s*,\s*(?:sans-serif|system-ui)|next\/font\/google['"][^\n]*\bInter\b|\bfont-\[?['"]?Inter/g;
const TRACKING_TIGHT = /\btracking-tight(?:er)?\b/g;
// D — effect stack ingredients
const BLUR = /\bbackdrop-blur(?:-[a-z0-9]+)?\b|backdrop-filter:\s*blur/g;
const TRANSLUCENT = /\bbg-(?:white|black|slate-900|gray-900)\/(?:[1-9]|[1-4]\d)\b/g;
const BIG_SHADOW = /\bshadow-(?:xl|2xl)\b|\bshadow-\[0_0_/g;
const BIG_RADIUS = /\brounded-(?:2xl|3xl)\b/g;
// H — decorative blobs: absolutely positioned, heavily blurred shapes
const BLOB_CLASS = /class(?:Name)?=["'`][^"'`]*\babsolute\b[^"'`]*\bblur-(?:2xl|3xl)\b[^"'`]*["'`]|class(?:Name)?=["'`][^"'`]*\bblur-(?:2xl|3xl)\b[^"'`]*\babsolute\b[^"'`]*["'`]/g;
const EMOJI_HEADING = /<h[1-3][^>]*>[^<]*\p{Extended_Pictographic}/gu;
// G — marketing filler (en + de), matched in visible-ish text
const FILLER = /\b(?:unlock|unleash|seamless(?:ly)?|effortless(?:ly)?|empower(?:s|ing)?|elevate|supercharge|revolutioni[sz]e|streamline|next[- ]level|game[- ]chang(?:er|ing)|cutting[- ]edge|world[- ]class|all[- ]in[- ]one|lorem ipsum|nahtlos|mühelos|revolution(?:är|ieren)|auf das nächste level|im handumdrehen|ganz einfach|die zukunft (?:der|des|von))\b/gi;
// C — repeated identical class strings (template rhythm) and default 3-up grids
const CLASS_ATTR = /class(?:Name)?=["'`]([^"'`]{20,})["'`]/g;
const GRID3 = /\b(?:sm:|md:|lg:)?grid-cols-3\b/g;
// K — the current default landing template: count co-occurring hero markers
// eyebrow: a small label (pill or bordered tag) in the ~700 chars before the first <h1>
const kPill = (t) => { const i = t.search(/<h1/i); if (i < 0) return false; const w = t.slice(Math.max(0, i - 700), i);
  return [...w.matchAll(/class(?:Name)?=["'`]([^"'`]*)["'`]/g)].some(([, c]) =>
    /\b(?:text-(?:xs|sm)|uppercase)\b/.test(c) && /\b(?:rounded-full|border)\b/.test(c)); };
// two-tone: a <span> inside the <h1> carrying a text color (any token, not a size/alignment)
const kTwoTone = (t) => { const m = t.match(/<h1[\s\S]*?<\/h1>/i); if (!m) return false;
  return [...m[0].matchAll(/<span[^>]*class(?:Name)?=["'`]([^"'`]*)["'`]/gi)].some(([, c]) =>
    c.split(/\s+/).some((x) => /^text-/.test(x) && !/^text-(?:xs|sm|base|lg|[2-9]?xl|left|center|right|justify|balance|pretty|wrap|nowrap|ellipsis|clip|\[)/.test(x))); };
// CTA pair: two links/buttons side by side right after the headline (classes vary:
// utilities or component classes like btn-primary / btn-secondary)
const kCtaPair = (t) => { const i = t.search(/<\/h1>/i); if (i < 0) return false;
  return /<\/(?:a|button)>\s*<(?:a|button)\b/i.test(t.slice(i, i + 1600)); };
const K_TRUST = /\b(?:no credit card(?: required)?|cancel anytime|keine kreditkarte(?: nötig| erforderlich)?|ohne zahlungsdaten|keine zahlungsdaten|monatlich kündbar|jederzeit kündbar)\b/i;
// J — scale drift
const RADIUS_ANY = /\brounded(?:-(?:none|sm|md|lg|xl|2xl|3xl|full|\[[^\]]+\]))?\b/g;
const ACCENT = /\b(?:bg|text|border)-(red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose)-[1-9]00\b/g;

function files(paths) {
  const out = [];
  const walk = (p) => {
    let st; try { st = statSync(p); } catch { return; }
    if (st.isDirectory()) { for (const e of readdirSync(p)) if (!SKIP_DIRS.has(e)) walk(join(p, e)); }
    else if (EXT.has(extname(p).toLowerCase())) out.push(p);
  };
  for (const p of paths) walk(p);
  return out;
}

function lineOf(text, index) { return text.slice(0, index).split('\n').length; }
function visibleText(text) {
  return text.replace(/<script[\s\S]*?<\/script>/gi, ' ').replace(/<style[\s\S]*?<\/style>/gi, ' ')
    .replace(/class(?:Name)?=["'`][^"'`]*["'`]/g, ' ').replace(/<[^>]+>/g, ' ');
}

function scan(paths) {
  const list = files(paths);
  const cats = { A: [], B: [], C: [], D: [], G: [], H: [], J: [], K: [] };
  const add = (c, file, text, idx, what) => cats[c].push({ file, line: lineOf(text, idx), what });
  let lines = 0;
  const radii = new Set(); const accents = new Set(); let gridFiles = 0;
  for (const f of list) {
    const text = readFileSync(f, 'utf8'); lines += text.split('\n').length;
    const rel = relative(process.cwd(), f) || f;
    for (const m of text.matchAll(VIOLET_CLASS)) add('A', rel, text, m.index, `violet/indigo class ${m[0]}`);
    for (const m of text.matchAll(VIOLET_HEX)) add('A', rel, text, m.index, `violet/indigo hex ${m[0]}`);
    const grads = [...text.matchAll(GRADIENT)];
    if (grads.length >= 3) add('A', rel, text, grads[0].index, `${grads.length} gradients in one file`);
    for (const m of text.matchAll(INTER_ONLY)) add('B', rel, text, m.index, 'Inter as the (only) typeface');
    const tt = [...text.matchAll(TRACKING_TIGHT)];
    if (tt.length >= 4) add('B', rel, text, tt[0].index, `tracking-tight on ${tt.length} elements`);
    // C: same long class string repeated 3+ times; default 3-up grids
    const seen = new Map();
    for (const m of text.matchAll(CLASS_ATTR)) { const k = m[1].trim().replace(/\s+/g, ' '); seen.set(k, [...(seen.get(k) || []), m.index]); }
    // only card-like boxes count: radius + a surface (shadow, border or background) + padding;
    // shared section containers and table cells are consistency, not template rhythm
    const CARD = (k) => /\brounded-(?:lg|xl|2xl|3xl)\b/.test(k) && /\b(?:shadow|border|bg-)/.test(k)
      && /\bp[xy]?-\d/.test(k) && !/\bmax-w-|\bmx-auto\b|\babsolute\b/.test(k);
    for (const [k, idxs] of seen) if (idxs.length >= 3 && CARD(k))
      add('C', rel, text, idxs[0], `identical card classes x${idxs.length}: "${k.slice(0, 60)}"`);
    if ([...text.matchAll(GRID3)].length) gridFiles++;
    // D: one class attribute stacking 3+ effect ingredients
    for (const m of text.matchAll(CLASS_ATTR)) {
      const c = m[1];
      const parts = [BLUR, TRANSLUCENT, BIG_SHADOW, BIG_RADIUS, GRADIENT].filter((re) => { re.lastIndex = 0; return re.test(c); }).length;
      if (parts >= 3) add('D', rel, text, m.index, `effect stack (${parts} of blur/translucent/shadow-xl/rounded-2xl/gradient) on one element`);
    }
    const blurs = [...text.matchAll(BLUR)].length;
    if (blurs >= 3) add('D', rel, text, text.search(BLUR), `backdrop blur on ${blurs} elements`);
    for (const m of text.matchAll(BLOB_CLASS)) add('H', rel, text, m.index, 'absolutely positioned blur-2xl/3xl blob');
    for (const m of text.matchAll(EMOJI_HEADING)) add('H', rel, text, m.index, 'emoji in a heading');
    const vis = visibleText(text);
    for (const m of vis.matchAll(FILLER)) {
      const at = text.toLowerCase().indexOf(m[0].toLowerCase());
      add('G', rel, text, at >= 0 ? at : 0, `filler phrase "${m[0]}"`);
    }
    const kHits = [['eyebrow label above H1', kPill], ['two-tone headline', kTwoTone], ['two CTAs side by side', kCtaPair], ['trust microcopy', (x) => K_TRUST.test(x)]]
      .filter(([, f]) => f(text)).map(([n]) => n);
    if (kHits.length >= 3) { const at = text.search(/<h1/i); add('K', rel, text, at >= 0 ? at : 0, `default landing template (${kHits.length}/4: ${kHits.join(', ')}); check the render for a device mockup with an overlapping card`); }
    for (const m of text.matchAll(RADIUS_ANY)) radii.add(m[0]);
    for (const m of text.matchAll(ACCENT)) accents.add(m[1]);
  }
  if (gridFiles >= 2) cats.C.push({ file: '(collection)', line: 0, what: `grid-cols-3 layouts in ${gridFiles} files` });
  if (radii.size >= 5) cats.J.push({ file: '(collection)', line: 0, what: `${radii.size} different radius classes: ${[...radii].slice(0, 8).join(' ')}` });
  if (accents.size >= 4) cats.J.push({ file: '(collection)', line: 0, what: `${accents.size} accent hue families: ${[...accents].join(' ')}` });
  const total = Object.values(cats).reduce((n, a) => n + a.length, 0);
  return {
    files: list.length, lines, total,
    per100Lines: lines ? Math.round((total / lines) * 1000) / 10 : 0,
    categories: Object.fromEntries(Object.entries(cats).map(([k, v]) => [k, { count: v.length, hits: v.slice(0, 12) }])),
    manual: {
      E: 'swap test: rename the product; does anything else have to change?',
      F: 'removal test per component: does comprehension drop without it?',
      I: 'squint test: is the primary action findable in 2 seconds?',
    },
    note: 'candidates only; apply the classification filter and the brand source before reporting',
  };
}

const NAMES = { A: 'generic color', B: 'template typography', C: 'repetitive layout', D: 'overdone effects', G: 'filler copy', H: 'generic imagery', J: 'inconsistent scales', K: 'default template' };
const args = process.argv.slice(2);
const json = args.includes('--json');
const maxI = args.indexOf('--max');
const max = maxI >= 0 ? Number(args[maxI + 1]) : null;
const paths = args.filter((a, i) => !a.startsWith('--') && !(maxI >= 0 && i === maxI + 1));
if (!paths.length || paths.some((p) => !existsSync(p))) {
  console.error('usage: slop_scan.mjs <file|dir>... [--json] [--max N]'); process.exit(2);
}
const r = scan(paths);
if (json) console.log(JSON.stringify(r, null, 2));
else {
  console.log(`slop scan: ${r.files} files, ${r.lines} lines, ${r.total} candidates (${r.per100Lines} per 100 lines)`);
  for (const [k, v] of Object.entries(r.categories)) {
    console.log(`  ${k} ${NAMES[k].padEnd(20)} ${v.count}`);
    for (const h of v.hits.slice(0, 5)) console.log(`      ${h.file}${h.line ? ':' + h.line : ''}  ${h.what}`);
  }
  console.log('  manual (not scanned): E identity swap test · F component removal test · I squint test');
  console.log(`  ${r.note}`);
}
process.exit(max !== null && r.total > max ? 1 : 0);
