# How the skills work, and why they are built this way

## What was wrong (audit, December 2026)
The skills were discovered and even followed. The superficial results came from the system itself:

1. **The checks demanded a form.** `check` stopped the render unless the script had a story engine from a list of seven, a protagonist, a want, an obstacle and three hooks of
   three types, and unless each scene had an energy from 1 to 5, a "before → after", a pending question and a BUT/SO joint. An agent passes that by filling it in. A blue ray "that wants to
   reach the ground" is what the form asked for.
2. **What is seen was optional.** The storyboard format called `Frame:` "a note". No check asked what was in the picture, so a storyboard without pictures was valid.
3. **The engine filled the hole.** A scene without a drawing showed a blob with eyebrows acting out the moods; the default framing scaled every drawing; whooshes and ambience were added on
   their own; captions and on-screen text popped in tilted boxes. The generic look was the default output.
4. **Art direction was five lines** inside the storyboard skill, and no image was looked at before the animation existed.
5. **Quality was delegated.** Four gates told the agent to stop and ask the user, so nobody else was in charge of judging.
6. **Nothing recorded** which skills a production had consulted. Codex, moreover, lists only skill names and locations by default (since 0.176), not their descriptions, so
   "when to use it" has to be in AGENTS.md.

## Design
- **One copy** in `.claude/skills/`. Claude Code finds it there. `.agents/skills/` holds generated pointers, the folder documented by
  [Codex](https://learn.chatgpt.com/docs/build-skills) and [Antigravity](https://antigravity.google/docs/skills). Symlinks were rejected: they break in Windows clones, and Antigravity does not document them.
- **`registry.json`** is the index: when to use each skill, dependencies, references with their condition, deliverables, and acceptance split into what code verifies and what a reviewer judges.
- **`read`** delivers a document in the agent's own terminal, in any agent, and records its version. Documents are kept small, with an end mark, because tool output is cut in some agents.
- **`status`** says what to read and do now, and never depends on the agent's memory of the process.
- **Gates** replace approvals. A review round must answer each question with a quote that exists or an image that exists; a defect forces changed files and another round; editing a reviewed file reopens it; running out
  of budget is recorded as unresolved, not as approved.
- **The storyboard is drawn with the final code.** `boards` renders the key poses of the same functions that are animated later.

## What code can and cannot verify
| Verified by code | Only judged by a reviewer |
|---|---|
| A skill's text was printed for this production | That it was understood or applied |
| Decisions are written, options differ in words, steps don't repeat | That the design is good, or right for the topic |
| Every figure has a source line | That the source says so, or is reliable |
| A declared protagonist appears | That they carry the story |
| `Picture` names enough concrete things | That the picture is beautiful, clear or original |
| Text size, position, collisions and contrast | Composition, hierarchy, identity |
| A review quotes the real text | That the criticism is honest and finds what matters |
| Loudness, peak, number and time of cues | That the mix sounds good. No agent has listened to it |

An agent determined to deceive the gates can write plausible, empty reviews. An independent reviewer reduces that; it does not remove it.

## Changing a skill
Ask what a reader will do differently after reading it. If a rule could be satisfied mechanically, rewrite it as a question or a contrast between two examples. Compare versions with a brief from `evaluations/`, and do not favour the
new one because it is longer.
