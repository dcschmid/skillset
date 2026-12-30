# `story-writing`

Plan, draft, continue and revise short stories and novels in any genre: arcs, story bibles, chapter and scene plans, characters, dialogue, pacing and continuity checks.

Profile: Private and Working. Preparation: Provide language, point of view, genre, length and any existing chapters or canon. Approve the arc before the skill drafts chapters in sequence.

Expected result: An editable arc and chapter list, a story bible that keeps confirmed canon apart from proposals, drafted scenes or chapters, or findings that quote the exact passage and its consequence.

Requirements and limits: Your decisions and confirmed canon govern; a revision that needs a new story decision goes back to you. Narrative judgments are editorial assessments, and continuity is checked only against the plan and bible you supply. Not for articles (`article-writing`) or prose polish alone (`human-writing`).

## story-writing: Installation and examples

```bash
# from the repository root
tools/install-skills.sh story-writing
```

Prompts:

**Claude Code:**

```text
Use the story-writing skill. Plan a 24-chapter fantasy novel: premise, central conflict, main characters and an arc I can edit. Do not draft chapters until I approve the arc.
```

**Codex:**

```text
Use the story-writing skill. Check ./novel/ch03.md and ./novel/ch04.md against ./novel/bible.md for continuity. Quote each conflict and the canon it breaks.
```

**oh-my-pi:**

```text
Use the story-writing skill. Rework the dialogue between the two detectives in ./novel/ch07.md so each has a distinct voice. Keep the plot beats.
```

Invoke it with `/story-writing` in Claude Code or `$story-writing` in Codex, or name the workflow in oh-my-pi.

## What to verify

Before advancing a scene, check what each character knows, where they are and which earlier promises remain unresolved. See [continuity checks](references/continuity.md).

## story-writing: Self-test

From the repository root, `tools/verify.sh story-writing` runs the skill’s local tests.

```bash
# from the repository root
python3 -m unittest discover -s skills/story-writing/tests
```

## Files and further reading

Follow the reference table in [SKILL.md](SKILL.md). When installed, `human-writing` provides language and fidelity review.
