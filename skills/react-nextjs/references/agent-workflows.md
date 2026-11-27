# AI Coding Agents & MCP — agent-native workflows

## Existing rules win

A project's `AGENTS.md`/`CLAUDE.md` (and this skill) coexist: **append or
edit surgically; never overwrite** project rules. Next.js 16+ ships agent
surface: version-matched docs in `node_modules/next/dist/docs/`, official
first-party skills/agent rules for its own workflows — use those for
framework depth; this skill routes to them (version-policy.md priority 1).
Check which are installed before duplicating.

## Next.js agent mechanisms (Next 16.2+; checked in the bundled docs of 16.4.6)

Next's own position (`01-app/02-guides/ai-agents.md`): framework knowledge comes
from the bundled docs, not from skills; skills are for multi-step workflows. So
this skill decides *how* to work and *what to verify*; API facts come from
`node_modules/next/dist/docs/` of the installed version.

- **Version-matched docs**: `node_modules/next/dist/docs/` (16.2+). In a monorepo
  the path is per app (`apps/<app>/node_modules/next/dist/docs/`). Error messages
  link to `nextjs.org/docs/messages/<id>` pages written for agents.
- **Running dev server**: `next dev` writes PID, port and URL to `.next/dev/lock`;
  a second `next dev` prints the existing server instead of starting one. Read the
  lock before starting a server, and respect project port tooling.
- **MCP endpoint** `/_next/mcp` (dev server, 16+): `get_errors`, `get_logs`,
  `get_routes`, `get_page_metadata`, `get_project_metadata`,
  `get_server_action_by_id`, `get_compilation_issues` (whole module graph, no
  browser), `compile_route` (one route without an HTTP request). Client bridge:
  `next-devtools-mcp`. Use it only if the environment has it.
- **Browser errors in the terminal**: `logging.browserToTerminal` in
  `next.config`, so the output you already read carries client errors.
- **Prerender failures**: with Cache Components, a blocking route error lists
  labeled fixes (`[stream]` Suspense, `[cache]` `"use cache"`, `[block]`
  `export const instant = false`) in dev and in `next build` output. Production
  builds minify; `next build --debug-prerender` keeps readable stacks.
- **Official workflow skills** (`npx skills add vercel/next.js --skill <name>`):
  `next-dev-loop`, `next-bundle-optimizer`, `next-cache-components-adoption`,
  `next-cache-components-optimizer`, `next-partial-prefetching-adoption`,
  `next-partial-prefetching-optimizer`. If one is installed and matches the task,
  use it instead of restating its workflow here. Installing one is a project
  decision.
- **Agent options in `next.config`**:
  - `agentRules` (default on): `next dev` writes a managed block into the project
    `AGENTS.md` when it detects an agent; `agentRules: false` stops that and removes
    the block on the next run. If a project set it to `false`, do not re-enable it.
  - `experimental.agentFeedback` (default off): when the owner enables it, the
    managed block asks agents to collect anonymized Next.js issue reports. Each
    report goes to the user for review; never send one on your own.
  - `experimental.agentUpgrade` (`false` | `security` default | `latest` |
    `experimental-future`) sets reminders and the default policy of
    `next upgrade --agent`. Upgrading stays an ordered decision (migrations.md).

## Working modes (agent-optimized)

- **Analysis:** read census first (scripts/*), then change; report file
  inventory with versions (version-policy.md probes).
- **Small packages:** one committable slice per increment, gate each
  (testing.md); no multi-concern mega-diffs.
- **Bugfix:** reproduce → minimal fix → regression test (SKILL Step 0-D).
- **Review:** diff against invariants (SKILL Step 4 list) + release gate
  commands.

## MCP & external tooling policy

Install/invoke MCP servers, official skills, and agent integrations ONLY when
(a) available in the environment, (b) version-compatible, (c) the task needs
them. Otherwise the file-based workflow (this skill + local docs) is complete.
Never invent an MCP tool name; never assume DevTools MCP presence.

## Handoff documentation

Every non-trivial session updates: version facts used, decisions + reasons
(server/client split, cache policy, state choice), gate command outputs,
UNVERIFIED list. AGENTS.md additions: project commands + conventions only —
the kind of facts that save the next agent a repo tour.
