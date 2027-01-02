"""Test voice with edge-tts (extra `voice`), to try scripts, timing and animation. Never for a published video:
`render` accepts it only with `--quality draft`.

edge-tts is a client of Microsoft Edge's online voices: it needs internet (speech.platform.bing.com) and the
service has no guarantee of staying available. Rendering stays offline: this only writes the voice-over file.
"""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path
from urllib.request import getproxies, proxy_bypass

VOICES = {"es": "es-MX-DaliaNeural", "en": "en-US-AriaNeural"}
HOST = "speech.platform.bing.com"
FILE = "voice-edge-tts.mp3"


PAUSES = {"breve": 0.35, "corta": 0.35, "short": 0.35, "larga": 1.1, "long": 1.1}
PAUSE = 0.7


def spoken_parts(script_md: str) -> list[tuple[str, float]]:
    """(text, seconds of silence after it): the voice cannot be asked for a silence, so what [pausa] separates is recorded apart."""
    from vectorframes.project import narration_text

    out: list[tuple[str, float]] = []
    for i, bit in enumerate(re.split(r"(\[[^\]]*\])", narration_text(script_md))):
        if i % 2 == 0:
            text = " ".join(bit.split())
            if re.search(r"\w", text):
                out.append((text, 0.0))
        elif out and re.match(r"\[\s*(pausa|pause|silencio|silence)", bit, re.IGNORECASE):
            out[-1] = (out[-1][0], next((v for k, v in PAUSES.items() if k in bit.lower()), PAUSE))
    merged: list[tuple[str, float]] = []                                       # another direction, such as [ríe], does not cut the sentence
    for text, wait in out:
        if merged and not merged[-1][1]:
            merged[-1] = (f"{merged[-1][0]} {text}", wait)
        else:
            merged.append((text, wait))
    return merged


def _join(parts: list[tuple[Path, float]], out: Path) -> None:
    """One MP3 with the silences of the script, instead of the second or so that the service leaves around each part."""
    from vectorframes.tools import require

    trim = "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.04"
    graph = "".join(f"[{i}:a]{trim},areverse,{trim},areverse,apad=pad_dur={wait or 0.05}[p{i}];" for i, (_, wait) in enumerate(parts))
    graph += "".join(f"[p{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=0:a=1[o]"
    r = subprocess.run([require("ffmpeg"), "-v", "error", "-y", *(a for f, _ in parts for a in ("-i", str(f))), "-filter_complex", graph, "-map", "[o]",
                        "-b:a", "96k", "-f", "mp3", str(out)], capture_output=True, text=True, check=False)
    if r.returncode:
        raise RuntimeError(f"ffmpeg could not join the parts of the test voice: {r.stderr.strip()[-300:]}")


def guide(lines: str | Path, out: str | Path, *, voice: str = VOICES["es"], rate: str = "+0%") -> tuple[list[dict], list[str]]:
    """A test voice whose phrases fall on the seconds that you choose, for a film that is cut on a song: a text file with a line `4.7 | what is said` for each phrase.
    Writes the audio and, beside it, the same name in .json with every word and its exact second (the service gives them: nothing is aligned afterwards).
    Returns those words and what does not fit: a phrase that goes on when the next one begins is moved later, and said."""
    import json

    from vectorframes.tools import require

    rows = []
    for n, line in enumerate(Path(lines).read_text(encoding="utf-8").splitlines(), 1):
        if line.strip() and not line.startswith("#"):
            at, bar, text = line.partition("|")
            try:
                rows.append((float(at), text.strip()))
            except ValueError:
                bar = ""
            if not bar or not text.strip():
                raise ValueError(f"{lines}:{n}: write `second | what is said`, for example `4.7 | Y acá viene lo loco`")
    if not rows:
        raise ValueError(f"{lines} has no phrases")
    out, words, late, free = Path(out), [], [], 0.0
    out.parent.mkdir(parents=True, exist_ok=True)
    pieces: list[tuple[Path, float]] = []
    try:
        for k, (want, text) in enumerate(rows):
            piece = out.with_name(f".{k}-{out.stem}.mp3")
            said = _save(text, voice, rate, piece)
            if not said:
                raise RuntimeError(f"the service gave no words for {text!r}")
            at = max(want, free)
            if at - want > 0.02:
                late.append(f"{text!r} begins at {at:.2f} and not at {want:g}: shorten the phrase before it, or raise --rate")
            lead = said[0][1]                                                  # the service leaves a silence before the first word
            words += [{"text": w, "start": round(at + a - lead, 3), "end": round(at + b - lead, 3), "sentence": k} for w, a, b in said]
            pieces.append((piece, at - lead))
            free = at + said[-1][2] - lead + 0.06
        graph = "".join(f"[{i}:a]atrim=start={max(0.0, -at):.3f},asetpts=PTS-STARTPTS,adelay={max(0, round(at * 1000))}:all=1[p{i}];" for i, (_, at) in enumerate(pieces))
        graph += "".join(f"[p{i}]" for i in range(len(pieces))) + f"amix=inputs={len(pieces)}:normalize=0:duration=longest[o]"
        r = subprocess.run([require("ffmpeg"), "-v", "error", "-y", *(a for f, _ in pieces for a in ("-i", str(f))), "-filter_complex", graph, "-map", "[o]", str(out)], capture_output=True, text=True, check=False)
        if r.returncode:
            raise RuntimeError(f"ffmpeg could not place the phrases: {r.stderr.strip()[-300:]}")
    finally:
        for f in out.parent.glob(f".*-{out.stem}.mp3"):
            f.unlink(missing_ok=True)
    out.with_suffix(".json").write_text(json.dumps(words, ensure_ascii=False, indent=0), encoding="utf-8")
    return words, late


def _save(text: str, voice: str, rate: str, out: Path) -> list[tuple[str, float, float]]:
    """Write the audio of a text. Returns its words with the seconds in which each one begins and ends."""
    try:
        import edge_tts
        from aiohttp import ClientError
        from edge_tts.exceptions import EdgeTTSException
    except ImportError as exc:
        raise RuntimeError("edge-tts is not installed: run `python -m vectorframes setup`") from exc
    if ca := os.environ.get("SSL_CERT_FILE"):  # edge-tts only trusts certifi; a VM behind a TLS proxy needs its own CA too
        from edge_tts import network

        network.SSL_CTX.load_verify_locations(ca)
    # its connection is wss://, for which the libraries ignore HTTPS_PROXY
    proxy = None if proxy_bypass(HOST) else getproxies().get("https")
    try:
        words = []
        with out.open("wb") as f:
            for m in edge_tts.Communicate(text, voice, rate=rate, proxy=proxy, boundary="WordBoundary").stream_sync():
                if m["type"] == "audio":
                    f.write(m["data"])
                elif m["type"] == "WordBoundary":
                    words.append((m["text"], m["offset"] / 1e7, (m["offset"] + m["duration"]) / 1e7))
    except (EdgeTTSException, ClientError, OSError) as exc:
        raise RuntimeError(f"edge-tts failed (it needs internet access to {HOST}): {exc}") from exc
    return words


def synthesize(project: str | Path, *, voice: str | None = None, rate: str = "+0%") -> Path:
    """Write audio/voice-edge-tts.mp3 from script.md. Never replaces a recording the user delivered."""
    from vectorframes.project import project_language, voice_files

    d = Path(project)
    if other := [p.name for p in voice_files(d) if p.name != FILE]:
        raise RuntimeError(f"{d / 'audio'} already has a recording ({', '.join(other)}): move it away to use a test voice")
    lang = project_language(d)
    voice = voice or VOICES.get(lang.split("-")[0])
    if not voice:
        raise RuntimeError(f"no default voice for {lang!r}: choose one from `edge-tts --list-voices` and pass --voice <name>")
    parts = spoken_parts((d / "script.md").read_text(encoding="utf-8"))
    if not parts:
        raise RuntimeError(f"{d / 'script.md'} has no narration yet")
    out = d / "audio" / FILE
    out.parent.mkdir(exist_ok=True)
    tmp = out.with_name(f".{FILE}")
    pieces = [(out.with_name(f".{n}-{FILE}"), wait) for n, (_, wait) in enumerate(parts)]
    try:
        if len(parts) == 1:
            _save(parts[0][0], voice, rate, tmp)
        else:
            for (text, _), (piece, _) in zip(parts, pieces, strict=True):
                _save(text, voice, rate, piece)
            _join(pieces, tmp)
        tmp.replace(out)
    finally:
        for f in (tmp, *(p for p, _ in pieces)):
            f.unlink(missing_ok=True)
    (d / "words.json").unlink(missing_ok=True)  # it timed the previous audio; `status` now asks for intake
    return out
