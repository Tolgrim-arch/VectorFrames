# Results

Observations, not proofs: one brief, one model, one run per version, no viewers. Nobody has published or listened to these videos.

## December 2026: autonomous skills against the previous ones
Brief `controversy`. Every agent received the same request, worked in its own copy of the repository, had no user to ask, and stopped at the
storyboard. The reviewer was another agent with a clean context, anonymous folders in random order, and the client's
wish ("dopaminic, immersive, striking, with a call to act"). It could see that the formats differ, so it was blind to which one was new, not to the differences.

| | Previous skills | New, first run | New, corrected |
|---|---|---|---|
| Time | 4 min | 13 min | 14 min |
| Tokens | 147k | 272k | 294k |
| Human interventions | 0 (the process asked for 2 approvals; the instructions told the agent to go on) | 0 | 0 |
| Estimated length | 44 s | 61 s | 58 s |
| Scenes drawn | 0 of 9 (stand-in characters) | 6 of 6 | 10 of 10 |
| Review rounds (script / look / storyboard) | none | 4 / 3 / 2 | 5 / 2 / 3 |
| Script preferred by the reviewer | - | previous ("fairly sure") | new ("fairly sure") |
| Storyboard preferred by the reviewer | - | new ("very sure") | new ("practically certain") |

**First run.** The pictures were far better and the script was worse: "a third-person diary entry" as opening, a legal argument before anyone cared, scenes of 12 to 15 s, "too calm". The skills
rewarded the oddest fact and exactness, and said nothing about who loses something or when. That was corrected in `vf-storytelling`, `vf-scriptwriting`, `vf-storyboarding` and the review questions, and
the brief was run again. The third agent reused the first one's research and also had the client's wish in its prompt, so part of the improvement may come from there.

**Corrected run.** What the reviewer still found: the topic (ownership) arrives at second 20, and the action (two-step verification) answers theft and not ownership; the ending is slack; one shopfront
in five scenes. The agent's own reviews had not seen the first two. Two rules were added afterwards (`[subject]` in the script review and the matching line in `vf-storytelling`); they have not been tried.

**Friction found by the agents and corrected in the tool:** evidence invalidated by its own correction; a crash with text waiting outside the frame; false contrast and size warnings (hidden, flickering or
flipping text); boards of 3 frames missed key moments; no warning when the storyboard exceeds the brief's length; stale quotes in the voice direction; a passed gate opened another round; unclear review template.

**Costs and limits**
- About twice the tokens and three times the time of the previous process.
- An agent reviewing itself misses things that an independent one sees at once. Use an independent reviewer where the environment has one.
- Not tried: Codex and Antigravity live, other models, animation and sound made with the new skills, other briefs.
