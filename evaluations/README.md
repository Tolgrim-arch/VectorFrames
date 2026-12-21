# Evaluations

Two cheap ways to know whether a change in the skills helps. Do not add renders or cases without a reason: each one costs time.

- `cases/`: deliverables that the checks must accept or reject. They run in `pytest`.
  - `sky-good`: a whole production in text and code (no media). Complete, not perfect.
  - `sky-form`: the script and storyboard that the previous checks approved and the user rejected. Fields filled in, no picture.
  - `rich-words`: long descriptions with nothing that can be drawn.
- `briefs.json`: ten briefs for comparing versions with real agents, each with what a mechanical production would wrongly add.

## Comparing two versions of the skills
1. Same model, same brief, same instructions; one agent works in a copy of the repository with the old skills and another in one with the new.
2. A third agent, which does not know which is which, compares the deliverables (`A` and `B`, order drawn at random).
3. Write down what happened, also when the new version loses. One brief is an observation, not a proof.

Results: `results.md`.
