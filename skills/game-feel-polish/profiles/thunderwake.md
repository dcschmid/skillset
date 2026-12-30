# thunderwake

For Thunderwake, use a release build and the same aircraft, starting pose and script across runs. Run cargo run --release -- --script tools/baseline_turns.txt --out NEW_DIR with a fresh path. Compare turn onset, release and camera recentering at the same speeds. Use tools/combat_feedback.txt for hit timing.

Local inputs

- `Cargo.toml`
- `tools/baseline_turns.txt`
- `tools/combat_feedback.txt`
