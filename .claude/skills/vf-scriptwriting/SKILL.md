---
name: vf-scriptwriting
description: Use after story.md exists, to write or revise the narration of a short video so that it sounds like a person talking - spoken Spanish or English, openings, rhythm, precise words, endings, calls to action, what the voice leaves to the picture, and the direction for whoever records the voice. Produces script.md.
---

# Writing for the ear

story.md decided the order of discovery. Your job is to make someone want to hear the next sentence, in words that a person would say.

The listener cannot go back, does not see your punctuation and is looking at pictures at the same time. So: one idea per sentence, the known part first and the new part last,
and nothing said that the picture tells better.

## How to write it
1. **Say it before you write it.** Explain the story to an imaginary friend in the video's language, following the progression. Write down what you said. That is a better draft than
   any "script".
2. **Find the ending.** Write the last sentence of the story and work towards it.
3. **Write the opening last**, when you know what it has to promise. Write 5 to 8 candidates under `## Openings` in at least 4 formats of `references/hooks.md`, that differ in *image* and not in
   wording, and compare them with `python -m vectorframes hooks <slug>`. Work on it more than on any other sentence: whoever leaves there does not hear the rest.
4. **Give each piece of information to one channel**: voice, picture, on-screen text, sound or silence (`references/channels.md`). Then delete from the voice what another channel now carries.
5. **Read it aloud, or simulate it**: mark where you breathe, where the stress falls, where two sentences have the same music. Rewrite those.
6. **Cut a fifth.** It is always there: throat-clearing, second adjectives, the sentence that says what you are about to say.

How the people who do this best work, step by step and with an example of a flat script and a built one: `references/masters.md`.

## What good spoken narration has
- **Connected thought.** "Because", "so", "but", "until", said when they are true. A chain of four-word sentences is a list of slogans; a person explaining something links it.
- **Uneven rhythm.** A long sentence that carries you and a short one that lands. Pauses where the listener needs to think, not where a template says.
- **Concrete nouns and working verbs.** "The server decides whether your disc opens", not "access is subject to server availability".
- **A point of view.** The narrator finds this funny, unfair or beautiful. It is noticed in what they choose to mention.
- **Exactness.** The right word even when the vague one sounds bigger.

## Energy: read it as someone about to scroll
- **Second 3.** Write what the listener knows after three seconds (about eight words). If it is only who, where or when, the opening has not begun. Dates, long names and
  who said what go on screen, or later.
- **Heard once.** Say each explaining sentence once to someone who does not know the topic. If it has a negation inside a condition, or two people whose claims must be kept apart,
  split it or let the picture carry half.
- **Impact words last.** "Trabajó en ese parche once meses. Lo borró un becario." The sentence ends where it hurts or makes one laugh.
- **Somewhere in the middle it gets worse** (or funnier, or bigger). If the intensity of the middle is the same as at the start, the viewer has already felt everything.
- **Not telegrams either.** Energy comes from what is being told and from contrast, not from chopping it into four-word lines.

## What gives away an automatic text
Lines that fit any topic ("esto lo cambia todo"). "It's not X, it's Y" as a reflex. Three-part lists by default. A rhetorical question every two sentences. Grand abstract endings. Adjectives doing the
work of facts. Every sentence of the same length. The tool flags stock phrases; you must notice the rest. `references/spanish.md` and `references/english.md` list the ones of each language.

## Heuristics, not laws
- 2.3 to 2.8 words per second is a natural pace. Forty seconds is about a hundred words. The length in brief.md is a ceiling, not a target: most ideas are told in 30 to 45 seconds,
  and a script cut down until it just fits is usually still too long.
- Under a minute, one voice with one attitude. Change it only for an effect.
- There is no fixed place for the hook, the turn or the product, and no quota of questions.

## Deliverable: script.md
- **Openings** (optional, recommended): the candidates, `- format: line`. The chosen one is the one the narration starts with.
- **Narration**: only what is recorded. `[pausa]` where silence is part of the meaning. Numbers as they are said.
- **Voice direction**: who is speaking, to whom, what they feel about it and where it changes. See `references/voice-direction.md`.
- **Channels**: what picture, text, sound and silence carry instead of the voice. This is the first brief for the storyboard.
- **Call to action**: what you ask and why it follows from the ending (`references/openings-endings.md`). This channel wants viewers to act, so having one is the normal case;
  "none" needs a reason.

Then `python -m vectorframes check <slug>`, and the script gate. No findings means that nothing is missing; whether it is worth hearing is what the review decides.
