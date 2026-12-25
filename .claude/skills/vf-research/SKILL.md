---
name: vf-research
description: Use before writing anything about a repository, a technology, news, a videogame controversy or a cultural topic. Finding checkable facts, telling claims from evidence, handling disputes about companies and people fairly, and finding the odd true detail that makes a video worth watching.
---

# Research

A video is as interesting as the most specific true thing in it. Generic writing is nearly always thin research: when
you only know what everybody knows, you can only write what everybody writes.

## Deliverable: research.md
- **Facts**: one per line, `- claim | source | date checked`. The source is a link or a file you opened, not the search result
  that mentions it. Every figure said or shown in the video must be here (the tool compares them).
- **Disputed or unknown**: what sources disagree on, what is only alleged, what you could not confirm.
- **Oddest true thing**: the detail you would tell a friend. If you have none, you have not finished.
  Note too **what it did to someone**: who lost, won or laughed, and what they can no longer do. The oddest fact is often an argument; people stop for a consequence.

## How to look
1. **Go to the origin.** The repository itself, the patch notes, the court filing, the company's statement, the paper. News
   articles repeat each other: ten links with one origin are one source.
2. **Look for the mechanism.** Ask "how does that work?" and "because of what?" until the answer is physical, legal, economic
   or human. An explanation stands on that chain, and a wrong link in it makes the whole video wrong.
3. **Look for the number that changes size.** Not "millions of users", but what one user, one day or one euro looks like.
4. **Look for the person or moment.** Who found it, what they wrote that night, the commit message, the date it broke.
5. **Look for the exception.** The case where the obvious explanation fails is usually the story.
6. **Check the date.** Stars, prices, versions, "currently": note when you checked. In a trend, find out why *now*.

## By type of topic
- **GitHub repository**: `python -m vectorframes repo owner/name --project <slug>` writes stars, licence, dates and releases, with their source. They are not the research: open the README, the code that does the central trick, issues, releases and licence. Run it if you can. Note what
  you verified and what the author claims. Stars show interest, not quality.
- **Technology**: separate what it does today from what is announced.
- **Game news and controversies**: read `references/disputes.md`, and look for how it ended before how it began: the first articles that a search finds are often from before the end.
- **Science and general knowledge**: check the usual explanation; the popular version is often the wrong one. If you simplify,
  what remains must still be true: "blue scatters more than red" is a simplification, "blue bounces off the air" is an error.

## Before moving on
- Could someone who knows the subject object to any line? Fix it now; later it is in the voice.
- Is there at least one fact the viewer will not have heard?
- Do you know why the thing happens, or only that it happens?
