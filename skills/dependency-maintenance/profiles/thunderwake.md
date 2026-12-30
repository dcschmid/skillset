# thunderwake

For Thunderwake, use a release build and the same aircraft, starting pose and script across runs. Inspect Cargo.toml and Cargo.lock. Compare cargo tree --locked -d before and after. Run cargo test --locked and replay the affected flight before changing the compiler floor.

Local inputs

- `Cargo.toml`
- `Cargo.lock`
