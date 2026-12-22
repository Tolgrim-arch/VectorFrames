"""Composition of caida-bioware. storyboard.md drives timing, camera, transitions and text; look.py holds the pieces."""

from pathlib import Path

from vectorframes import Storyboard
from vectorframes.project import project_audio, project_look, project_words

HERE = Path(__file__).parent
look = project_look(HERE)
words = project_words(HERE)  # words.json after `intake`; estimated from script.md before the voice exists
board = Storyboard.load(HERE / "storyboard.md", words)

# One function per scene, above board.build(): @board.scene("name"), receives s (s.duration, s.T("word")), returns elements.

composition = board.build(captions=look.CAPTIONS, caption_options=look.CAPTION_OPTIONS, text_style=look.TEXT_STYLE)
composition.audio = project_audio(HERE)  # mix.m4a, else the voice alone, else silent
