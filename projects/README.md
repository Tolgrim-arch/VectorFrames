# Projects

One folder per video, created with `python -m vectorframes new <slug>`. Commit the sources (every `.md`, look.py, video.py, sound_design.py,
words.json, reviews/, production.json). Never commit rendered videos.

- `CHANNEL.md` (optional): the channel's point of view and what past videos did, for keeping an identity without repeating a template.
- `LESSONS.md`: what past videos and the user's comments taught, written with `python -m vectorframes lessons add` and shown by `status`.
- `studio.json` (optional): `{"tts": "<local command>"}` authorises a local voice engine (see README).
