# Light and colour

**Value decides, hue seasons.** Do the drawing in grey in your head: background, setting, subject. Two neighbours with the same value merge, however different their hue is.

**One light.** Write its angle once and pass it to every `solid`, tree and character. Then:
- the lit side is the local colour; the shadow is `shadow(color)`: darker, a little more saturated and turned towards blue or red, never black over it;
- the cast shadow has a harder edge near the object, and is the darkest just at the contact;
- the shadow side receives light from the floor: a thin plane, never as light as the lit side;
- planes with a clear edge look designed; a gradient on each object looks like a button. Keep gradients for sky, water, glass and glow.

**Palettes.** One dominant (60 %), one support (30 %), one accent (10 %) that appears only where the story is. Warm against cool gives depth: usually warm near, cool far; reverse it when it says something. Take the saturation down in large areas and save it for the small ones. Start with `palette(base, scheme)` and then bend it to the topic: the real colours of the place, the material, the period.
- Morning: long bluish shadows, pale yellow light. Midday: short shadows, high contrast. Evening: orange light, violet shadow, low contrast far away. Night: not black but blue or violet, with a lamp that decides what is seen. Rain: everything closer in value, reflections below.

**Night interiors.** Choose the source (screen, lamp, window). What is near it takes its colour and is the lightest; everything falls away from it. Put a weak `glow` over the scene and behind the face, not a white film over the subject: if skin and clothes go grey, lower its strength.

**Materials**, by how the light ends on them:
- metal: hard bands, very light next to very dark, plus the colour of the surroundings;
- glass: almost nothing, a bright edge, a diagonal `gleam`, and what is behind slightly moved;
- plastic: a small hard gleam; ceramic: a larger one;
- cloth: no gleam, broad planes; leather: a wide soft one;
- skin: warm in the shadow, redder on nose, ears, cheeks and knuckles; every skin has this, dark skins with cooler and brighter lights;
- wood: grain along the length, the end darker; paper: flat, with a sharp shadow.

**Atmosphere.** With distance, contrast and saturation go down together and the colour approaches the air. Do it with `haze`, not with a white rectangle on top. Dust, snow or rain in two sizes, near and far.

**Handmade surface** (`finish=`). It says "somebody made this", so it goes on what deserves the eye: the person, the object of the story, one title. Leave sky, floor and far things clean; if everything is rough, nothing is, and the picture turns to noise. One finish per picture, two at most. `handmade` trembles: keep it for one small thing, never behind text that has to be read. Muted colours suit it (`soften`).

**Line or no line.** Flat shapes without a line by default. If there is one, it has a colour (the shadow of what it surrounds), it is thicker below and outside and thinner inside, and it follows the same rule in the whole picture.
