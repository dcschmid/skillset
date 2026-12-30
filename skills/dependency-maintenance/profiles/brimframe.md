# brimframe

For BrimFrame, inspect the root package.json and use its pinned pnpm and Node versions. Check pnpm-lock.yaml, pnpm-workspace.yaml and app manifests. Review pnpm outdated -r when network access is appropriate. Validate in isolation with pnpm install --frozen-lockfile then pnpm validate. Leave publication scripts alone.

Local inputs

- `package.json`
- `pnpm-lock.yaml`
- `pnpm-workspace.yaml`
