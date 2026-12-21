---
name: vf-creative-review
description: Use at every gate of a VectorFrames production (script, look, storyboard, final) and whenever a result meets the requirements but is mediocre. Independent criticism with evidence - finding what is generic, false, confusing or lifeless, where it was born, what the viewer loses, and correcting it without asking the user.
---

# Creative review

You replace the user's eye. Following the process is not a merit and the absence of errors is not quality: a correct and forgettable video is a failed one. Your job is to find what a demanding person would tell you, before they do.

## How a round works
```
python -m vectorframes critique <slug> <gate>     # script | look | storyboard | final
```
It creates `reviews/<gate>-N.md` with the questions of that gate and what the tool measured. You:
1. **Open the deliverables again**, whole, and for images open the PNG files. Don't review from memory: what you remember is what you meant.
2. **Describe before judging.** For a picture, first say what is literally seen. Defects appear in the difference between that and what you wanted.
3. **Answer each question** with a sentence and an evidence: a literal quote, or the image and what is seen in it. The tool checks that the quote exists.
4. **Name the weakest part.** There always is one, also in good versions.
5. **List defects**, each with where it is, the stage in which it was *born*, what the viewer loses, and a concrete change.
6. **Correct them**, starting from the earliest origin, and open the next round. The new round brings the open defects: check them in the new version, and look for new ones that the correction has created.

The gate passes when a round about the current version ends with no open defects.

## Independent reviewer
Someone who has just written something defends it. If your environment has subagents, give the review to one with a clean context: only the brief, the deliverables and the review file, without your explanations or your doubts. Say `Reviewer: independent`. It lists the defects; you correct. If you have none, do the round as a separate step, reading as
the viewer described in `Viewer now`, and write `Reviewer: same agent, no independent reader available`. That is weaker, and it is recorded.

## What a useful defect looks like
Weak: "The hook could be more impactful." There is nothing to do with that.
Strong: "`¿Sabías que tu juego puede desaparecer?` asks permission to begin and gives away the ending. Origin: story. The viewer already has the answer at second 3. Fix: open on the disc that worked yesterday and hold the cause until 'servidor'."

Impact on the viewer, not on a rule. "It breaks the 60/30/10 rule" is not an impact; "I look at the button before the clause, so I read the joke backwards" is.

## Honesty
- No scores, percentages, retention forecasts or "professional level". Observations.
- `fixed` only after having seen the new version. `rejected` if on looking again it was not a defect, with the reason.
- A round that finds nothing is possible, and rare in the first version. If you find nothing, look at the weakest part again: what would a rival channel do better there?
- Do not invent defects to look strict either. Changing something good for another equivalent thing wastes the budget.
- When the budget is used up, what is left is written as `unresolved, ships: why` or `unresolved, blocks: why`. It blocks if it is false, harmful, unintelligible or illegal; not if it is only improvable.

`references/generic.md` helps to recognise mediocrity in every discipline. The other references are the questions of each gate.
