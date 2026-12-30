# brimframe

For BrimFrame, inspect the root package.json and use its pinned pnpm and Node versions. Check playwright.config.ts. Run pnpm build then pnpm test:e2e. Capture explicit Firefox screenshots at identical routes on port 4321. The default failure screenshot alone is insufficient for paired comparison.

Local inputs

- `package.json`
- `playwright.config.ts`
