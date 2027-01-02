# Type

**Text is a picture that is read.** Decide its voice (a museum label, a shop receipt, a warning, a newspaper) and keep two levels at most: display and note. Exact information, short.

**Families that exist here.** Offline rendering uses installed fonts: check with `fc-list : family | sort -u`. A missing family silently falls back, so name one that you have seen in `look.png`. Usual in this environment: Inter and Inter Display (neutral, many weights),
JetBrains Mono (code, terminals, tickets), Liberation Serif or Caladea (documents, books, authority), Liberation Sans. Two families are enough: one that speaks and one that belongs to the world (a mono for a receipt, a serif for a contract).

**Weight is not importance.** Size, position and space create it. Weight 500 at 150 px with air around it is stronger than 900 at 80 px in a box. Use extra-bold when the voice shouts.

**Sizes on 1080×1920.** Display 110–220 px, notes 44–60 px, nothing meaningful under 34 px. Text that is texture (code on a monitor) can be smaller; start its id with `deco` so that the checker knows.

**Setting.** Tighten large sizes a little (`letter_spacing=-2`), open small capitals (`+3`). Left-aligned text has a clean edge to build on; centred text suits one or two lines. Break lines by meaning. Real quotation marks, dashes and accents. Numbers that change in place need a mono,
or fixed widths.

**In the frame.** Align it to something in the picture: a horizon, an edge, a gaze. Text can be *in* the world: printed on the receipt, painted on the wall, on the button. That beats a label floating above.

**Dynamic text** (`CAPTIONS = "dynamic"`, the default, chosen by the user for the Shorts): the words of the voice are the layout at the top. Each one is a body of rubber that lands when it is said (crushed, past its shape and back) and pushes its neighbours, and phrases, rows, the word in colour and the large figure are made by the tool. Nothing is written by hand. Draw the picture from y 680 down, and do not repeat in `Text:` what the voice says. Choose only `accent` and `family` in `CAPTION_OPTIONS`, and `feel="crisp"` if the subject is serious ("rubber" for more, None for words that only come into focus).

**Small captions**, for a film whose picture fills the top, are a separate system: discreet, always in the same place, same family as the rest. `clean` is the neutral preset; `bold_pop` and `neon` are loud, with coloured blocks. Set `CAPTIONS` and `CAPTION_OPTIONS` in look.py (`y`, `size`, `family`, `weight`, `color`, `active`, `plate`).
If the captions are what one sees first, they are too big. If they cannot be read at arm's length on a phone, too small: 64 px or more, with a plate or a
quiet area behind them in every scene, not only in the styleframe.
