# Game UI/UX

Reviews HUD readability, game menus and controller focus. Use for HUD-Lesbarkeit, Controller-Navigation, Spielmenüs or gamepad focus traps.

Scope — Private. Excludes website navigation, device drivers or analog steering curves.

## Invocation
In Claude Code use `/game-ui-ux` followed by the request. In Codex use
`$game-ui-ux`. In oh-my-pi ask `Use the game-ui-ux skill`.

- Prüfe HUD-Lesbarkeit und Controller-Navigation im Pausenmenü, besonders Fokusfallen nach dem Schließen eines Dialogs.
- Audit gamepad focus traps in the pause menu and HUD readability during combat.

## Direct tools
From this skill directory run `python3 scripts/check.py --help`.
Run `python3 scripts/check.py input.json`. Use `{"entry":"play","controls":{"play":{"down":"back"},"back":{"up":"play"}}}` per active screen. List visible focusable controls. Optional arrays locked and activated identify focusable locked items and observed command dispatches. Return reachability uses modeled directional edges. Test cancel and restoration separately.
Use a separate output directory for captures. Check the verdict rules in
[SKILL.md](SKILL.md) before treating a measurement as approval.

For [Godot focus navigation](https://docs.godotengine.org/en/stable/tutorials/ui/gui_navigation.html), compare explicit neighbors with the focus actually observed at runtime. Verify initial focus again after closing a modal.

## Verify
From the repository root run `tools/verify.sh game-ui-ux`.
Model probes use `skills/skill-orchestrator/scripts/skill-orchestrator eval --skill game-ui-ux --triggers`
and `eval --skill game-ui-ux --baseline` with the same executable.
