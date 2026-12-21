---
name: vf-scriptwriting
description: Use when writing or revising the narration script of a short vertical video (under 60 s) for TikTok, Reels or Shorts. Story engines, hooks, causal beats, open loops, channel personality, calls to action that are not engagement bait, and the voice-direction block for the user's TTS.
---

# Short-form scriptwriting

A viewer stays while waiting for the answer to one specific question. The script's job is to open that question in
the first seconds, make the answer harder to reach, and give it at the very end.
Evidence and sources: `docs/research/STORYTELLING.md`.

## 0. Channel identity (once per channel, then reuse)
Read `projects/CHANNEL.md`. If it doesn't exist, draft it with the first script and get it approved at gate 1:
```
Point of view: what this channel believes that others don't (one arguable sentence)
Voice: 3 adjectives, 3 things it would never say, one sample line
Recurring character: who, what it always wants, its flaw, how it looks (fixed palette and shapes)
Running detail: a prop, gesture or closing beat that regular viewers recognise
Used so far: | video | story engine | hook type | visual thread | results |
```
Identity stays constant; the story does not. Don't repeat the story engine or hook type of the last two videos:
YouTube denies monetization to channels whose videos look template-made.

## 1. Find the story before writing
Answer in one line each:
- **Who** does it happen to? The recurring character, the viewer, the product as a character, or a real person in the source.
- **What do they want**, and **what is in the way**? No obstacle means no story: look again.
- **What is the viewer's question?** Specific and answerable: "will the slime get into the game?", not "is this useful?"
- **What is the send-to-a-friend moment?** The one beat someone would forward, and to whom.

Then pick the engine that fits the material:

| Engine | Shape | Fits |
|---|---|---|
| Transformation | broken → tries → changed; the last shot mirrors the first | tools, before/after |
| Mystery | strange fact → wrong explanation → real one | science, history, bugs |
| Quest | goal → fails → fails worse → the trick | tutorials, challenges |
| Duel | A against B; the advantage flips once | comparisons, controversy |
| Myth-bust | what everyone believes → crack → truth | opinions, education |
| Ticking clock | limit → complications → just in time | launches, demos |
| Confession | mistake → consequence → lesson | real stories only |

Never invent a personal anecdote, test or result. For a first-person voice use an evident character (a talking slime
is fiction everyone understands; "I tried 20 tools" is a lie unless it happened).

## 2. Write in this order
1. **Last line.** The answer. Best when it repeats the hook with a new meaning.
2. **Hook.** Three versions of three different types. Recommend one and show the other two at gate 1.
3. **Beats**, joined only by **but** or **so**. If two beats join with "and then", cut one or find the conflict.
4. **Cut** every sentence whose removal the viewer wouldn't notice.

## 3. Hook (0–3 s, holds past 5 s)
At most 12 words. It names the topic, opens the question and hints at the ending.
- *Problem in progress*: "Este slime está roto. Y nadie sabe por qué."
- *Curiosity gap*: "Hay un píxel que delata a cualquier IA."
- *Contrarian snapback*: "La IA sí sabe dibujar. Pero lo hace a ciegas."
- *Stakes*: "Si este salto falla, se borra todo."
- *Character*: "Me dibujó una IA. Mírame."
Voice, picture and on-screen text show the **same idea** in three ways. Start from the picture: without a strong one,
change the hook. Avoid greetings, logos, "¿sabías que…?" and "en este video…".

## 4. Middle
- **Never leave the viewer without a pending question.** Open the next one in the sentence that closes the last.
- **A turn every 5–8 s**: something gets worse, flips or is revealed. "Pero lo mejor…" is not a turn, because nothing changed.
- **Show the product as the thing that solves the obstacle**, at the moment it is needed. Ads: visible by 15 s.
- **At most 3 features**, each one a consequence of the story. Put the rest in the post description.
- **Concrete nouns and familiar words.** "Un ojo más grande que el otro" beats "inconsistencias de escala".
- **Vary the rhythm**: two short sentences, one longer, one of two words. Leave one real pause before the reveal.

## 5. Ending
Payoff first, then one call to action of 8 words or fewer, then stop.
- Good: a question with a real disagreement in it ("¿Lo dejarías entrar a tu juego?"), a natural send
  ("Para tu amigo que dibuja con IA"), a next chapter that exists, a place to visit.
- **Don't** ask for a specific word, emoji or number ("comenta PIXEL"), and don't gate content behind comments, likes or
  follows. Meta demotes the first as engagement bait and bans the second as spam.
- If the last line leads back into the first, let it loop with no goodbye.

## Length and facts
- Default 30–45 s: 80–120 words at about 160 wpm. Up to 60 s only if every beat still turns.
- Numbers as they are heard ("dos a uno"); brand names as pronounced.
- Every claim comes from the source. If a number is unknown, rephrase without it.

## Output format (script.md)
```
- Story engine: <one from the table>
- Who:
- Wants:
- Obstacle:
- Viewer's question:
- Last line:
- Send-to-a-friend moment:
## Hook (0–3 s)
- (character) <recommended hook; the narration starts with it>
- (contrarian) <alternative>
- (stakes) <alternative>
## Narration
<only the text to record, one sentence per line; [pausa breve] marks a pause>
## Causal chain
<beat → BUT … → SO … → payoff>
## On-screen text ideas
<2–4 texts that add something the voice doesn't say>
## Call to action
```
`vectorframes check` reads these exact labels.

## Voice direction block (give it to the user with the script)
Direct an actor, not a mood. Say who is speaking and how each part changes, for example:
> Eres un slime de videojuego, dramático y orgulloso. Español latinoamericano, unas 160 palabras por minuto.
> Empieza ofendido. En "No paso", seco, casi susurrado. En "Mírame ahora", presumido y más lento.
> Pausa real donde dice [pausa breve]. No leas las marcas entre corchetes.
Ask for WAV or high-quality M4A/MP3, voice only, no music.

## Self-check before gate 1
Run `python -m vectorframes check projects/<slug>`. Fix every error. For each warning, fix it or be able to say why
it stays. It finds long or slow hooks, beats joined by "and then", lists, stretches with no turn, bait, blank
story decisions, and engines or hooks repeated from your last two projects. It cannot tell whether the story is
interesting, so also check:
- Cover the ending: at each sentence, can you say what the viewer is waiting for? Mark where you can't, and fix it.
- Do all the joints read "but" or "so"?
- Could another channel publish this unchanged? If so, it has no point of view yet.
- Would the hook work on mute? Is there one sendable moment?
- Is every fact in the source, and is the CTA free of bait?
Report these as findings, never as a score.
