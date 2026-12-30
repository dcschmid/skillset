# `article-writing`

Plan, research, write, fact-check and revise articles, tutorials, interviews, editorials, devlogs and researched long-form pieces in German or English. Claims stay tied to source passages and to the experience you supply.

Profile: Private and Working. Preparation: Provide the topic or draft, audience, purpose, language and target format (Markdown or MDX), plus a research dossier or access to research tools. For a devlog, supply your actual decisions, observations and test status.

Expected result: A plan, draft or revision, and a claim list with source, supporting excerpt and verdict for each factual claim. Unsupported claims are labelled in the text or left out.

Requirements and limits: The skill does not invent sources, quotes, statistics or personal experience. Unknown publishers and community databases stay leads until their provenance is established. A tutorial command counts as tested only if it ran. Not for fiction (`story-writing`), voice-only rework (`human-writing`) or README and API documentation (`documentation-technical-writing`).

## article-writing: Installation and examples

```bash
# from the repository root
tools/install-skills.sh article-writing
```

Prompts:

**Claude Code:**

```text
Use the article-writing skill. Write a 900-word German article on how Mietshäuser-Syndikate work, for my blog in ./content/blog. Cite a source for every figure and list the claims you could not support.
```

**Codex:**

```text
Use the article-writing skill. Fact-check ./drafts/podman-quadlets.md: record each claim with its source passage and a verdict, and run the commands that can run here.
```

**oh-my-pi:**

```text
Use the article-writing skill. Turn ./notes/replay-devlog.md into a devlog post. Keep what we decided and measured, mark the desync as unsolved, and validate the MDX build.
```

Invoke it with `/article-writing` in Claude Code or `$article-writing` in Codex, or name the workflow in oh-my-pi.

## What to verify

Before publication, trace each claim to the supplied evidence. Mark unresolved claims and keep measurements separate from estimates. See [fact-checking](references/fact-checking.md).

## article-writing: Self-test

From the repository root, `tools/verify.sh article-writing` runs the skill’s local tests.

```bash
# from the repository root
python3 -m unittest discover -s skills/article-writing/tests
```

## Files and further reading

Follow the reference table in [SKILL.md](SKILL.md). When installed, `human-writing` provides language and fidelity review.

Music articles use `references/music-evidence.md` for release editions, credits, source-based analysis and illustrative imagery. Research integrity includes a claim registry, bounded adaptive followups and source-backed automatic corrections; unresolved central facts block completion.
