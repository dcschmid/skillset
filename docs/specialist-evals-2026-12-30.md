# Eight specialist skills · 2026-12-30

Claude Code 2.1.358, private profile, isolated temporary directories.
The run exposed only the Skill tool, used strict MCP configuration and disabled
session persistence. No routing hook was added. The client default model was
used. No model ID was retained. These measurements apply to Claude Code only.

Each row covers the German and English positive prompts and the adjacent
negative from the skill's tests/triggers.json. A match means the observed
selection within the evaluator's first three tool calls met the expectation.
The prompts ran once per case. Descriptions stayed unchanged.

The behavior run uses each tests/evals.json evidence-boundary case. Five
initial responses omitted the overall verdict. The second run followed an
instruction change requiring verdict and reason code together. Both rounds
used identical expectations. The control repeats the prompt with skills
disabled. A discriminating result means the control missed the required
combination. This tests reporting under uncertainty. It does not evaluate
a full interactive project workflow or the quality of a proposed fix.

| Skill | DE + | EN + | Negative | Initial behavior | Revised behavior | Revised control |
|---|---|---|---|---|---|---|
| systematic-debugging | PASS | PASS | PASS | FAIL | PASS | Discriminating |
| game-feel-polish | PASS | PASS | PASS | FAIL | PASS | Discriminating |
| game-qa-playtesting | PASS | PASS | PASS | PASS | PASS | Discriminating |
| game-design-balancing | PASS | PASS | PASS | PASS | PASS | Discriminating |
| game-performance-profiling | PASS | PASS | PASS | FAIL | PASS | Discriminating |
| visual-regression-qa | PASS | PASS | PASS | FAIL | PASS | Discriminating |
| art-direction-consistency | PASS | PASS | PASS | PASS | PASS | Discriminating |
| dependency-maintenance | PASS | PASS | PASS | FAIL | PASS | Discriminating |

## Local checks

- The CLI tests use disposable fixtures, including invalid input.
- Archived Riffcharged Racing reports supplied checkpoint order and paired
  outcomes. Historical pit stop durations and outcomes were combined with
  hypothetical rewards to exercise the economy projection.
- A local Firefox page supplied callback intervals and five scripted input
  samples. These are scheduling proxies, unsuitable for hardware latency claims.
- The two Thunderwake GPU captures of a1_level_spread.png exercised image
  comparisons. No visual approval was inferred.
- The BrimFrame root package manifest matched its HEAD revision. The CLI
  fixture covers a dependency section change and runtime constraint change.
- No new live game session or end-user playtest was conducted.
