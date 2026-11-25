# Long-form fiction

Use the approved plan as the source for required events, the point of view and the ending. Build scenes around a change in knowledge, intent, stakes, relationships or physical circumstances. Connect that change to the next scene. Preserve deliberate pauses and leave room for dialogue to carry subtext.

For each chapter, give the writer its intended events, character knowledge at the opening, relevant world facts and the previous scene's ending. Give the reviewer the actual chapter and the applicable plan. Track characters, locations, chronology, causal dependencies, object state, clothing, appearance, foreshadowing and payoffs as the draft advances. Record when and how a figure learns a fact. Canon is authoritative. Store confirmed events with evidence and keep proposals, ambiguity and open questions distinguishable.

## Audit

- Continuity and structure: look for wrong identities, premature knowledge, contradictory times or travel, unexplained moves or changes of clothing and missing planned events. Cite the involved passages or the violated plan constraint. Check whether choices have credible causes and consequences and whether the ending follows the premise.
- Editorial quality: compare the prose for interchangeable lines, inflated description, empty emotional summaries, predictable sentence structures, habitual contrast frames, artificial closing lines, and repeated dialogue, metaphors, explanations or events. Read across chapter boundaries, including openings and closing turns. Respect deliberate motifs and genre rhythm.
- Story review: assess scene construction, tension, emotional engagement, character development, originality, plot coherence and narrative effect. Support each observation with an exact passage. Mark subjective choices as notes. Provide no aggregate or authorship score.

Use `scripts/fiction_audit.py` for verifiable repetition candidates, clothing and clock cues, and for validating the evidence in a semantic review. Identical wording can be detected mechanically. The model or editor assesses intent, causality, dialogue and literary quality. A protected motif is a reason to retain the words, not to omit the surrounding passage from review.

## Verification and corrections

Record an exact passage, category, severity, specific reason, proposed correction, verification method and status. For a narrative contradiction, cite the conflicting line or approved requirement as well. Treat the first assessment as a claim. Independently verify central conflicts against the passage, scene order and canon. A plausible alternative leaves the claim unconfirmed. Establish a feasible time range before calling approximate language contradictory. A phrase such as “a few hours” can cover roughly four hours.

Only a confirmed, material conflict or text integrity failure blocks production. Local punctuation, grammar and accidental duplication are candidates for a bounded correction. Subjective style, unconfirmed observations and disproved conflicts stay in the report. A genuine continuity question requires a precise reason along with its evidence.

Apply a patch to a copy of the current version. Use unique exact passages or offsets for deterministic repairs, and reject overlapping edits. Include sentence punctuation in the edited span when it changes. Compare patched boundaries and nearby repeated wording before saving. Preserve established facts, clock times, protected quotations, approved motifs and strong passages. Keep the prior version and compare the candidate with it. Allow at most two correction passes and pause only for unresolved confirmed blockers. Manuscript review records findings with chapter references without authorizing a full rewrite.
