"""Procedural sound effects: a Python port of the author's SFX Studio DSP core (`audio/dspCore.ts`).

Deterministic multi-layer synthesis (oscillators with PolyBLEP, pink/brown/white noise, FM, RBJ biquad
with sweeps/curves, ADSR + multipoint curves, LFO/vibrato/tremolo, saturation/distortion/bitcrush,
chorus, ping-pong delay, procedural convolution reverb, equal-power pan) and the master bus
(HP/LP, glue drive, compressor, reverb, DC blocker, soft-knee limiter).

Same document format as the studio (`SfxParams` JSON with `layers` + `master`); the 49 studio presets
ship in `sfx_presets.json`. Pure Python; uses numpy for the reverb FFT when it is installed.
"""

from __future__ import annotations

import array
import cmath
import copy
import json
import math
import wave
from functools import lru_cache
from pathlib import Path
from typing import Any

TWO_PI = 2 * math.pi
SAFE_F_MIN, SAFE_F_MAX = 20.0, 18000.0
DUR_MIN_MS, DUR_MAX_MS = 25.0, 2500.0
MAX_MIX_SEC = 12.5
LIMITER_THRESHOLD = 0.85
PRESETS_FILE = Path(__file__).with_name("sfx_presets.json")


def _clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else min(v, hi)


# ----------------------------------------------------------------------------- PRNG + noise
def mulberry32(seed: float):
    a = (math.floor(abs(seed)) & 0xFFFFFFFF) or 1

    def nxt() -> float:
        nonlocal a
        a = (a + 0x6D2B79F5) & 0xFFFFFFFF
        t = ((a ^ (a >> 15)) * (1 | a)) & 0xFFFFFFFF
        t = ((t + (((t ^ (t >> 7)) * (61 | t)) & 0xFFFFFFFF)) & 0xFFFFFFFF) ^ t
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296

    return nxt


def noise(kind: str, n: int, seed: float) -> list[float]:
    r = mulberry32(seed)
    out = [0.0] * n
    if kind == "white":
        for i in range(n):
            out[i] = r() * 2 - 1
    elif kind == "pink":
        b0 = b1 = b2 = b3 = b4 = b5 = b6 = 0.0
        for i in range(n):
            w = r() * 2 - 1
            b0 = 0.99886 * b0 + w * 0.0555179
            b1 = 0.99332 * b1 + w * 0.0750759
            b2 = 0.969 * b2 + w * 0.153852
            b3 = 0.8665 * b3 + w * 0.3104856
            b4 = 0.55 * b4 + w * 0.5329522
            b5 = -0.7616 * b5 - w * 0.016898
            out[i] = _clamp((b0 + b1 + b2 + b3 + b4 + b5 + b6 + w * 0.5362) * 0.145, -1, 1)
            b6 = w * 0.115926
    else:
        last = 0.0
        for i in range(n):
            last = (last + 0.02 * (r() * 2 - 1)) / 1.02
            out[i] = _clamp(last * 3.5, -1, 1)
    return out


# ----------------------------------------------------------------------------- oscillators + filter
def _blep(t: float, dt: float) -> float:
    if dt <= 0:
        return 0.0
    if t < dt:
        x = t / dt
        return x + x - x * x - 1
    if t > 1 - dt:
        x = (t - 1) / dt
        return x * x + x + x + 1
    return 0.0


def _osc(w: str, p: float, inc: float) -> float:
    p -= math.floor(p)
    if w == "sine":
        return math.sin(TWO_PI * p)
    if w == "triangle":
        return 4 * p if p < 0.25 else (2 - 4 * p if p < 0.75 else 4 * p - 4)
    if w == "square":
        return (1.0 if p < 0.5 else -1.0) + _blep(p, inc) - _blep((p + 0.5) % 1, inc)
    return 2 * p - 1 - _blep(p, inc)


def _mod(w: str, p: float) -> float:
    p -= math.floor(p)
    if w == "sine":
        return math.sin(TWO_PI * p)
    if w == "triangle":
        return 4 * p if p < 0.25 else (2 - 4 * p if p < 0.75 else 4 * p - 4)
    if w == "square":
        return 1.0 if p < 0.5 else -1.0
    return 2 * p - 1


class Biquad:
    __slots__ = ("a1", "a2", "b0", "b1", "b2", "z1", "z2")

    def __init__(self) -> None:
        self.b0, self.b1, self.b2, self.a1, self.a2, self.z1, self.z2 = 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0

    def configure(self, kind: str, cutoff: float, q: float, sr: int) -> None:
        f = _clamp(cutoff, 20, max(80, sr * 0.45))
        q = _clamp(q, 0.5, 10)
        w0 = TWO_PI * f / sr
        c, s = math.cos(w0), math.sin(w0)
        al = s / (2 * q)
        if kind == "lowpass":
            b = ((1 - c) / 2, 1 - c, (1 - c) / 2)
        elif kind == "highpass":
            b = ((1 + c) / 2, -(1 + c), (1 + c) / 2)
        elif kind == "bandpass":
            b = (al, 0.0, -al)
        else:
            b = (1.0, -2 * c, 1.0)
        a0, a1, a2 = 1 + al, -2 * c, 1 - al
        inv = 1 / a0 if abs(a0) > 1e-12 else 1
        self.b0, self.b1, self.b2, self.a1, self.a2 = b[0] * inv, b[1] * inv, b[2] * inv, a1 * inv, a2 * inv

    def process(self, x: float) -> float:
        y = self.b0 * x + self.z1
        z1 = self.b1 * x - self.a1 * y + self.z2
        z2 = self.b2 * x - self.a2 * y
        self.z1 = 0.0 if abs(z1) < 1e-24 else z1
        self.z2 = 0.0 if abs(z2) < 1e-24 else z2
        return y if math.isfinite(y) else 0.0


def _curve(pts: list[dict], t: float) -> float:
    n = len(pts)
    if n == 0:
        return 0.0
    if n == 1:
        return pts[0]["value"]
    t = _clamp(t, 0, 1)
    if t <= pts[0]["t"]:
        return pts[0]["value"]
    if t >= pts[-1]["t"]:
        return pts[-1]["value"]
    for i in range(n - 1):
        p0, p1 = pts[i], pts[i + 1]
        if p0["t"] <= t <= p1["t"]:
            span = p1["t"] - p0["t"]
            if span <= 1e-6:
                return p1["value"]
            return p0["value"] + (p1["value"] - p0["value"]) * (t - p0["t"]) / span
    return pts[-1]["value"]


def _adsr(p: dict) -> tuple[float, float, float, float, float, float, float]:
    dur = _clamp(p["durationMs"], DUR_MIN_MS, DUR_MAX_MS) / 1000
    a = _clamp(p["adsr"]["attackMs"] / 1000, 0, dur)
    r = _clamp(p["adsr"]["releaseMs"] / 1000, 0, dur)
    d = _clamp(p["adsr"]["decayMs"] / 1000, 0, dur)
    if a + r > dur and a + r > 0:
        k = dur / (a + r)
        a, r = a * k, r * k
    d = min(d, max(0.0, dur - a - r))
    ss = a + d
    rs = max(ss, dur - r)
    return dur, a, d, ss, rs, r, _clamp(p["adsr"]["sustainLevel"], 0, 1)


# ----------------------------------------------------------------------------- reverb
def reverb_ir(seed: float, sr: int, decay: float, damping: float, max_n: int) -> tuple[list[float], list[float]]:
    decay, damping = _clamp(decay, 0.08, 2.5), _clamp(damping, 0, 1)
    n = max(16, min(max_n, round(decay * sr)))
    rl = mulberry32(_i32(_u32(float(seed) * 2654435761) ^ 0x9E3779B9))  # JS `^` yields a signed int32
    rr = mulberry32(_i32(_u32(float(seed) * 2246822519) ^ 0x85EBCA6B))
    dc = _clamp(0.08 + (1 - damping) * 0.85, 0.05, 0.95)
    rate = 6.907755 / max(0.05, decay)
    L, R = [0.0] * n, [0.0] * n
    lpl = lpr = el = er = 0.0
    att = max(1, sr * 0.002)
    for i in range(n):
        env = math.exp(-rate * i / sr) * min(1, i / att)
        lpl += dc * ((rl() * 2 - 1) * env - lpl)
        lpr += dc * ((rr() * 2 - 1) * env - lpr)
        L[i], R[i] = lpl, lpr
        el += lpl * lpl
        er += lpr * lpr
    for ms, gl, gr in ((5.5, 0.42, 0.28), (11.2, -0.25, 0.36), (18.7, 0.24, -0.22), (27.3, -0.18, 0.2)):
        idx = round(ms / 1000 * sr)
        if 0 < idx < n:
            L[idx] += gl * (1 - damping * 0.4)
            R[idx] += gr * (1 - damping * 0.4)
            el += gl * gl
            er += gr * gr
    nl = 0.65 / math.sqrt(el) if el > 1e-8 else 1
    nr = 0.65 / math.sqrt(er) if er > 1e-8 else 1
    return [v * nl for v in L], [v * nr for v in R]


def _fft(a: list[complex], invert: bool) -> None:
    n = len(a)
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j ^= bit
        if i < j:
            a[i], a[j] = a[j], a[i]
    size = 2
    while size <= n:
        w = cmath.exp((2j if invert else -2j) * math.pi / size)
        half = size // 2
        tw = [1 + 0j] * half
        for k in range(1, half):
            tw[k] = tw[k - 1] * w
        for s in range(0, n, size):
            for k in range(half):
                u, v = a[s + k], a[s + k + half] * tw[k]
                a[s + k], a[s + k + half] = u + v, u - v
        size <<= 1
    if invert:
        for i in range(n):
            a[i] /= n


def convolve(sig: list[float], ir: list[float], out_n: int) -> list[float]:
    irn = min(len(ir), out_n)
    try:
        import numpy as np

        n = 1 << (len(sig) + irn - 1).bit_length()
        y = np.fft.irfft(np.fft.rfft(np.asarray(sig), n) * np.fft.rfft(np.asarray(ir[:irn]), n), n)
        return [float(v) for v in y[:out_n]]
    except ImportError:
        n = 1 << (len(sig) + irn - 1).bit_length()
        A = [complex(v) for v in sig] + [0j] * (n - len(sig))
        B = [complex(v) for v in ir[:irn]] + [0j] * (n - irn)
        _fft(A, False)
        _fft(B, False)
        C = [x * y for x, y in zip(A, B, strict=True)]
        _fft(C, True)
        return [c.real for c in C[:out_n]]


# ----------------------------------------------------------------------------- one layer
def render_layer(layer: dict, sr: int = 48000) -> tuple[list[float], list[float]]:
    p = layer["params"]
    dur, at, de, ss, rs, rl, sus = _adsr(p)
    n = max(16, round(dur * sr))
    inv = 1 / sr
    vol = p["output"]["volume"] * layer["volume"]
    if vol <= 1e-5:
        return [0.0] * n, [0.0] * n
    nz = p["noise"]
    nbuf = noise(nz["type"], n, p["seed"]) if nz["enabled"] and nz["level"] > 1e-4 else None
    ndec = nz["decay"] * 14.0
    oscs = [o for o in p["oscillators"] if o["enabled"] and o["gain"] > 1e-4]
    gs = sum(o["gain"] for o in oscs)
    onorm = 1 / gs if gs > 1 else 1
    ofac = [o["frequencyMultiplier"] * 2 ** (o["detuneCents"] / 1200) for o in oscs]
    owav = [o["waveform"] for o in oscs]
    ogain = [o["gain"] * onorm for o in oscs]
    ph = [0.0] * len(oscs)
    f0 = _clamp(p["baseFrequency"], SAFE_F_MIN, SAFE_F_MAX)
    f1 = _clamp(f0 * 2 ** (p["pitchSweep"]["semitones"] / 12), SAFE_F_MIN, SAFE_F_MAX)
    sw_end = _clamp(dur * p["pitchSweep"]["timeRatio"], 0.004, dur)
    sw_exp = p["pitchSweep"]["mode"] == "exponential"
    ratio = f1 / f0
    flt = p["filter"]
    fon = flt["enabled"]
    bq = Biquad()
    if fon:
        bq.configure(flt["type"], flt["cutoffHz"], flt["q"], sr)
    lfo, vib, trem, fm, drv = p["lfo"], p["vibrato"], p["tremolo"], p["fm"], p["drive"]
    lfo_on = lfo["enabled"] and lfo["depth"] > 0.001
    vib_on = vib["enabled"] and vib["depthSemitones"] > 0.001
    trem_on = trem["enabled"] and trem["depth"] > 0.001
    fm_on = fm["enabled"] and fm["depth"] > 0.001
    fm_dec = fm["decay"] * 6.0
    fcurve_on, fcurve = p["filterCurve"]["enabled"], p["filterCurve"]["points"]
    acurve_on, acurve = p["amplitudeCurve"]["enabled"], p["amplitudeCurve"]["points"]
    pcurve_on, pcurve = p["frequencyCurve"]["enabled"], p["frequencyCurve"]["points"]
    fmod = abs(flt["sweep"]) > 0.002 or fcurve_on or (lfo_on and lfo["target"] == "cutoff")
    sat = drv["saturation"]
    satd = 1 + sat * 4.5
    satn = 1 / math.tanh(satd) if sat > 0.001 else 1
    dist = drv["distortion"]
    dk = dist * 32
    bits = drv["bitDepth"]
    crush = bits < 16
    ql = 2 ** (bits - 1) if crush else 1
    srr = int(drv["sampleRateReduction"])
    held = 0.0
    pan_track = [0.0] * n if lfo_on and lfo["target"] == "pan" else None
    den = max(1, n - 1)
    lp = vp = tp = fp = 0.0
    core = [0.0] * n
    for i in range(n):
        t = i * inv
        u = i / den
        lv = 0.0
        if lfo_on:
            lv = _mod(lfo["waveform"], lp)
            lp = (lp + lfo["rateHz"] * inv) % 1
        if pan_track is not None:
            pan_track[i] = lv * lfo["depth"]
        vs = 0.0
        if vib_on:
            vs = math.sin(TWO_PI * vp) * vib["depthSemitones"]
            vp = (vp + vib["rateHz"] * inv) % 1
        tg = 1.0
        if trem_on:
            tg = 1 - trem["depth"] * (1 - (0.5 + 0.5 * math.sin(TWO_PI * tp)))
            tp = (tp + trem["rateHz"] * inv) % 1
        prog = _clamp(t / sw_end, 0, 1)
        fr = f0 * ratio ** prog if sw_exp else f0 + (f1 - f0) * prog
        ex = vs
        if pcurve_on:
            ex += _curve(pcurve, u)
        if lfo_on and lfo["target"] == "pitch":
            ex += lv * lfo["depth"] * 12
        if abs(ex) > 1e-5:
            fr *= 2 ** (ex / 12)
        fr = _clamp(fr, SAFE_F_MIN, SAFE_F_MAX)
        fo = 0.0
        if fm_on:
            mf = _clamp(fr * fm["ratio"], 1, sr * 0.45) if fm["mode"] == "ratio" else _clamp(fm["frequencyHz"], 1, sr * 0.45)
            fe = math.exp(-fm_dec * u) if fm_dec > 0.001 else 1
            ms = _mod(fm["waveform"], fp)
            fp = (fp + mf * inv) % 1
            fo = ms * fm["depth"] * fe * mf
        sig = 0.0
        for k in range(len(ph)):
            of = _clamp(fr * ofac[k] + fo, SAFE_F_MIN, sr * 0.46)
            inc = of * inv
            sig += _osc(owav[k], ph[k], inc) * ogain[k]
            ph[k] = (ph[k] + inc) % 1
        if nbuf is not None:
            sig += nbuf[i] * nz["level"] * (math.exp(-ndec * u) if ndec > 0.001 else 1)
        if fon:
            if fmod and (i & 7) == 0:
                octs = flt["sweep"] * 3.5 * prog
                if fcurve_on:
                    octs += _curve(fcurve, u)
                if lfo_on and lfo["target"] == "cutoff":
                    octs += lv * lfo["depth"] * 2.5
                bq.configure(flt["type"], _clamp(flt["cutoffHz"] * 2 ** octs, 40, min(18000, sr * 0.45)), flt["q"], sr)
            sig = bq.process(sig)
        if t < at:
            env = t / at if at > 1e-6 else 1
        elif t < ss:
            env = 1 + (sus - 1) * _clamp((t - at) / de if de > 1e-6 else 1, 0, 1)
        elif t < rs:
            env = sus
        else:
            env = sus * (1 - _clamp((t - rs) / rl if rl > 1e-6 else 1, 0, 1))
        if acurve_on:
            env *= _clamp(_curve(acurve, u), 0, 1)
        env *= tg
        if lfo_on and lfo["target"] == "amplitude":
            env *= _clamp(1 - lfo["depth"] * (0.5 - 0.5 * lv), 0, 1)
        sig *= env
        if sat > 0.001:
            sig = math.tanh(sig * satd) * satn
        if dist > 0.001:
            sig = sig * (1 - dist) + ((1 + dk) * sig) / (1 + dk * abs(sig)) * dist
        if srr > 1:
            if i % srr == 0:
                held = sig
            sig = held
        if crush:
            sig = _js_round(sig * ql) / ql
        core[i] = sig if math.isfinite(sig) else 0.0
    L, R = core, list(core)

    ch = p["chorus"]
    if ch["enabled"] and ch["mix"] > 0.001:
        mix, rate = ch["mix"], ch["rateHz"]
        base, depth = 0.012 * sr, ch["depthMs"] / 1000 * sr
        md = math.ceil(base + depth) + 4
        bl, br = [0.0] * md, [0.0] * md
        w = 0
        oL, oR = [0.0] * n, [0.0] * n
        for i in range(n):
            bl[w], br[w] = L[i], R[i]
            phs = TWO_PI * rate * i * inv
            outs = []
            for buf, d in ((bl, _clamp(base + math.sin(phs) * depth, 1, md - 2)), (br, _clamp(base + math.cos(phs) * depth, 1, md - 2))):
                rp = (w - d + md * 2) % md
                i0 = math.floor(rp)
                fr_ = rp - i0
                outs.append(buf[i0] * (1 - fr_) + buf[(i0 + 1) % md] * fr_)
            oL[i] = L[i] * (1 - mix * 0.5) + outs[0] * mix
            oR[i] = R[i] * (1 - mix * 0.5) + outs[1] * mix
            w = (w + 1) % md
        L, R = oL, oR

    dl = p["delay"]
    if dl["enabled"] and dl["mix"] > 0.001:
        mix, fb = dl["mix"], _clamp(dl["feedback"], 0, 0.82)
        nl = max(1, _js_round(dl["timeMs"] / 1000 * sr))
        nr = max(1, _js_round(nl * 1.07))
        bl, br = [0.0] * nl, [0.0] * nr
        il = ir = 0
        dL = dR = 0.0
        oL, oR = [0.0] * n, [0.0] * n
        for i in range(n):
            tl, tr = bl[il], br[ir]
            dL = dL * 0.25 + tl * 0.75
            dR = dR * 0.25 + tr * 0.75
            bl[il] = _clamp(L[i] + dR * fb, -4, 4)
            br[ir] = _clamp(R[i] + dL * fb, -4, 4)
            oL[i] = L[i] * (1 - mix * 0.35) + tl * mix
            oR[i] = R[i] * (1 - mix * 0.35) + tr * mix
            il = (il + 1) % nl
            ir = (ir + 1) % nr
        L, R = oL, oR

    rv = p["reverb"]
    if rv["enabled"] and rv["mix"] > 0.001:
        irl, irr = reverb_ir(p["seed"], sr, rv["decaySec"], rv["damping"], n)
        wl, wr = convolve(L, irl, n), convolve(R, irr, n)
        dg = 1 - rv["mix"] * 0.4
        L = [a * dg + b * rv["mix"] for a, b in zip(L, wl, strict=True)]
        R = [a * dg + b * rv["mix"] for a, b in zip(R, wr, strict=True)]

    bp = _clamp(p["output"]["pan"] + layer["pan"], -1, 1)
    dcr = _clamp(1 - TWO_PI * 18 / sr, 0.9, 0.9995)
    pil = pol = pir = por = 0.0
    for i in range(n):
        ip = _clamp(bp + (pan_track[i] if pan_track else 0), -1, 1)
        ang = (ip + 1) * math.pi / 4
        xl = L[i] * math.cos(ang) * math.sqrt(2) * vol
        xr = R[i] * math.sin(ang) * math.sqrt(2) * vol
        yl = xl - pil + dcr * pol
        pil, pol = xl, (0.0 if abs(yl) < 1e-24 else yl)
        yr = xr - pir + dcr * por
        pir, por = xr, (0.0 if abs(yr) < 1e-24 else yr)
        L[i], R[i] = yl, yr
    if layer.get("reverse"):
        L.reverse()
        R.reverse()
    fade_ms = max(2, p["output"]["microFadeMs"]) if layer.get("reverse") else p["output"]["microFadeMs"]
    fs = min(n // 2, max(1, _js_round(fade_ms / 1000 * sr)))
    for i in range(fs):
        g = 0.5 - 0.5 * math.cos(math.pi * (1 if fs <= 1 else i / fs))
        L[i] *= g
        R[i] *= g
        L[n - 1 - i] *= g
        R[n - 1 - i] *= g
    L[0] = R[0] = L[-1] = R[-1] = 0.0
    return L, R


def _u32(x: float) -> int:
    """JavaScript ToUint32 of a (possibly inexact) float product, as in `(a * b) >>> 0`."""
    if not math.isfinite(x):
        return 0
    return int(math.fmod(math.trunc(x), 4294967296.0)) & 0xFFFFFFFF


def _i32(x: int) -> int:
    x &= 0xFFFFFFFF
    return x - 0x100000000 if x & 0x80000000 else x


def _js_round(x: float) -> int:
    return math.floor(x + 0.5)


# ----------------------------------------------------------------------------- document
def duration_ms(doc: dict) -> float:
    layers = [ly for ly in doc["layers"] if not ly.get("muted")] or doc["layers"]
    end = 0.025
    for ly in layers:
        end = max(end, _clamp(ly["offset"], 0, 6) + _clamp(ly["params"]["durationMs"] / 1000, 0.025, 2.5))
    m = doc["master"]
    if m["reverbMix"] > 0.001:
        end = min(MAX_MIX_SEC, end + min(m["reverbDecay"] * 0.5, 1.2))
    return round(_clamp(end, 0.025, MAX_MIX_SEC) * 1000 * 10) / 10


def render(doc: dict, sr: int = 48000) -> tuple[list[float], list[float]]:
    """Render a full SFX document (layers + master bus) to stereo float samples (peak <= ceiling)."""
    m = doc["master"]
    anysolo = any(ly.get("solo") for ly in doc["layers"])
    active = [ly for ly in doc["layers"] if not ly.get("muted") and (ly.get("solo") or not anysolo)]
    n = max(16, _js_round(duration_ms(doc) / 1000 * sr))
    L, R = [0.0] * n, [0.0] * n
    if not active or m["gain"] <= 1e-5:
        return L, R
    ev = []
    for ly in active:
        g = max(0.0, ly["volume"] * ly["params"]["output"]["volume"])
        if g > 1e-4:
            s = max(0.0, ly["offset"])
            ev += [(s, g), (s + max(0.01, ly["params"]["durationMs"] / 1000), -g)]
    ev.sort(key=lambda e: (e[0], e[1]))
    cur = mx = 0.0
    for _, d in ev:
        cur += d
        mx = max(mx, cur)
    head = 1 / (mx / 1.12) ** 0.42 if len(active) > 1 and mx > 1.25 else 1
    for ly in active:
        a, b = render_layer(ly, sr)
        st = max(0, _js_round(ly["offset"] * sr))
        for i in range(min(len(a), n - st)):
            L[st + i] += a[i] * head
            R[st + i] += b[i] * head
    ang = (_clamp(m["pan"], -1, 1) + 1) * math.pi / 4
    gl, gr = math.cos(ang) * math.sqrt(2) * m["gain"], math.sin(ang) * math.sqrt(2) * m["gain"]
    hp_on, lp_on = m["highPassHz"] > 21, m["lowPassHz"] < 19500
    hpl, hpr, lpl, lpr = Biquad(), Biquad(), Biquad(), Biquad()
    if hp_on:
        hpl.configure("highpass", m["highPassHz"], 0.707, sr)
        hpr.configure("highpass", m["highPassHz"], 0.707, sr)
    if lp_on:
        lpl.configure("lowpass", m["lowPassHz"], 0.707, sr)
        lpr.configure("lowpass", m["lowPassHz"], 0.707, sr)
    dr = m["drive"]
    df = 1 + dr * 3.2
    dn = 1 / math.tanh(df) if dr > 0.001 else 1
    ca = m["compressorAmount"]
    c_on = ca > 0.001
    cth, crt = -6 - ca * 16, 1.5 + ca * 4.5
    catk, crel = math.exp(-1 / (0.008 * sr)), math.exp(-1 / (0.095 * sr))
    mk = 10 ** (ca * 3.2 / 20) if c_on else 1
    ce = 0.0
    for i in range(n):
        sl, sr_ = L[i] * gl, R[i] * gr
        if hp_on:
            sl, sr_ = hpl.process(sl), hpr.process(sr_)
        if lp_on:
            sl, sr_ = lpl.process(sl), lpr.process(sr_)
        if dr > 0.001:
            sl, sr_ = math.tanh(sl * df) * dn, math.tanh(sr_ * df) * dn
        if c_on:
            lv = max(abs(sl), abs(sr_))
            co = catk if lv > ce else crel
            ce = co * ce + (1 - co) * lv
            if ce > 1e-6:
                edb = 20 * math.log10(ce)
                g = 10 ** ((cth + (edb - cth) / crt - edb) / 20) * mk if edb > cth else mk
                sl *= g
                sr_ *= g
        L[i], R[i] = sl, sr_
    if m["reverbMix"] > 0.001:
        seed = ((int(doc["layers"][0]["params"]["seed"]) if doc["layers"] else 101) ^ 0x51A7C3) & 0xFFFFFFFF
        irl, irr = reverb_ir(seed, sr, m["reverbDecay"], 0.42, n)
        wl, wr = convolve(L, irl, n), convolve(R, irr, n)
        dg = 1 - m["reverbMix"] * 0.35
        L = [a * dg + b * m["reverbMix"] for a, b in zip(L, wl, strict=True)]
        R = [a * dg + b * m["reverbMix"] for a, b in zip(R, wr, strict=True)]
    dcr = _clamp(1 - TWO_PI * 16 / sr, 0.9, 0.9995)
    for buf in (L, R):
        pi = po = 0.0
        for i in range(n):
            x = buf[i]
            y = x - pi + dcr * po
            pi, po = x, (0.0 if abs(y) < 1e-24 else y)
            buf[i] = y
        _remove_dc(buf, sr)
    hf = min(n // 4, max(1, _js_round(0.0015 * sr)))
    for i in range(hf):
        g = 0.5 - 0.5 * math.cos(math.pi * (1 if hf <= 1 else i / hf))
        L[i] *= g
        R[i] *= g
    tf = min(n // 4, max(1, _js_round(0.0025 * sr)))
    for i in range(tf):
        g = 0.5 - 0.5 * math.cos(math.pi * (1 if tf <= 1 else i / tf))
        L[n - 1 - i] *= g
        R[n - 1 - i] *= g
    L[0] = R[0] = L[-1] = R[-1] = 0.0
    _limit(L, R, m["limiterCeiling"])
    return L, R


def _remove_dc(buf: list[float], sr: int) -> None:
    n = len(buf)
    if n < 16:
        return
    idx = [i for i, v in enumerate(buf) if abs(v) > 1e-7]
    if not idx or idx[-1] - idx[0] < 15:
        return
    first, last = idx[0], idx[-1]
    total = sum(buf[i] for i in idx)
    if abs(total / n) <= 1e-4:
        return
    span = last - first + 1
    taper = min(span // 4, max(4, _js_round(0.002 * sr)))

    def w(k: int) -> float:
        if k < taper:
            return 0.5 - 0.5 * math.cos(math.pi * k / taper)
        if span - 1 - k < taper:
            return 0.5 - 0.5 * math.cos(math.pi * (span - 1 - k) / taper)
        return 1.0

    ws = sum(w(k) for k in range(span))
    if ws <= 1e-6:
        return
    sc = total / ws
    for k in range(span):
        buf[first + k] -= sc * w(k)


def _limit(L: list[float], R: list[float], ceiling: float) -> None:
    ceil = _clamp(ceiling, 0.7, 0.99)
    thr = _clamp(LIMITER_THRESHOLD, 0.5, max(0.55, ceil - 0.04))
    hr = max(0.01, ceil - thr)
    for i in range(len(L)):
        a, b = L[i], R[i]
        lk = max(abs(a), abs(b))
        if lk > thr:
            s = min(ceil, thr + hr * math.tanh((lk - thr) / hr)) / lk
            a *= s
            b *= s
        L[i], R[i] = _clamp(a, -ceil, ceil), _clamp(b, -ceil, ceil)


# ----------------------------------------------------------------------------- presets + variation
@lru_cache(maxsize=1)
def _presets() -> dict[str, dict]:
    return {p["id"]: p for p in json.loads(PRESETS_FILE.read_text(encoding="utf-8"))}


def presets() -> list[dict]:
    """[{id, name, category, style, description}] of the bundled studio presets."""
    return [{k: v for k, v in p.items() if k != "params"} for p in _presets().values()]


def preset(name: str, *, seed: int | None = None, pitch: float = 0.0, length: float = 1.0, gain: float = 1.0,
           reverb: float | None = None) -> dict:
    """A copy of a preset document with simple, musical tweaks.

    seed: new noise/reverb seed (a different take of the same sound); pitch: semitones; length: duration
    multiplier (stretches envelopes and offsets); gain: master gain multiplier; reverb: master reverb mix.
    """
    doc = copy.deepcopy(_presets()[name]["params"])
    for k, ly in enumerate(doc["layers"]):
        p = ly["params"]
        if seed is not None:
            p["seed"] = (seed * 7919 + k * 104729) % 2147483647 or 1
        if pitch:
            p["baseFrequency"] = _clamp(p["baseFrequency"] * 2 ** (pitch / 12), SAFE_F_MIN, SAFE_F_MAX)
            if p["filter"]["enabled"]:
                p["filter"]["cutoffHz"] = _clamp(p["filter"]["cutoffHz"] * 2 ** (pitch / 24), 40, 18000)
        if length != 1.0:
            p["durationMs"] = _clamp(p["durationMs"] * length, DUR_MIN_MS, DUR_MAX_MS)
            for key in ("attackMs", "decayMs", "releaseMs"):
                p["adsr"][key] *= length
            ly["offset"] = _clamp(ly["offset"] * length, 0, 6)
            ly["duration"] = p["durationMs"] / 1000
    doc["master"]["gain"] = _clamp(doc["master"]["gain"] * gain, 0, 1.5)
    if reverb is not None:
        doc["master"]["reverbMix"] = _clamp(reverb, 0, 1)
    return doc


def write_wav(path: str | Path, L: list[float], R: list[float], sr: int = 48000) -> Path:
    a = array.array("h")
    for x, y in zip(L, R, strict=True):
        a.append(int(_clamp(x, -1, 1) * 32767))
        a.append(int(_clamp(y, -1, 1) * 32767))
    p = Path(path)
    with wave.open(str(p), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(a.tobytes())
    return p


def render_to_wav(doc_or_name: dict | str, path: str | Path, sr: int = 48000, **tweaks: Any) -> Path:
    doc = preset(doc_or_name, **tweaks) if isinstance(doc_or_name, str) else doc_or_name
    L, R = render(doc, sr)
    return write_wav(path, L, R, sr)
