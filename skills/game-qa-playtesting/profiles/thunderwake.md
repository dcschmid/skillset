# thunderwake

For Thunderwake, use a release build and the same aircraft, starting pose and script across runs. Run cargo test, then cargo run --release -- --script tools/encounter.txt --out NEW_DIR. Distinguish encounter victory, defeat and reset from normal flight with no enemies.

Local inputs

- `Cargo.toml`
- `tools/encounter.txt`
