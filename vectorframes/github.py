"""The figures of a public GitHub repository, with their source and the date: `python -m vectorframes repo owner/name --project <slug>`.

GitHub is asked without credentials. A token of the environment (GITHUB_TOKEN, GH_TOKEN) is used only when the free quota
of the machine is spent. Where the network refuses, a form to fill in from the page is left, and the film reads it the same.
It gives figures, not understanding: what the program does, why and where it fails, is found by running it and reading its code.
"""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from collections.abc import Callable
from datetime import date
from pathlib import Path
from typing import Any

API, FILE, SECTION = "https://api.github.com/repos", "repo.json", "Measured by GitHub"
_NAME = r"([A-Za-z0-9][A-Za-z0-9-]*)/([A-Za-z0-9_.-]+)"
Get = Callable[[str, str], tuple[Any, dict[str, str]]]


class Refused(RuntimeError):
    """GitHub, or the network of this machine, did not let us read it."""


def parse(ref: str) -> str:
    """owner/name, from that or from any address of the repository."""
    m = re.search(rf"github\.com[/:]{_NAME}", ref) or re.fullmatch(_NAME, ref.strip())
    if not m:
        raise ValueError(f"{ref!r} is not a repository: write owner/name or its address in github.com")
    return f"{m[1]}/{m[2].rstrip('.').removesuffix('.git')}"


def named_in(request: str) -> str:
    """The repository whose whole name or address is in a request, or "". "24/7" and "y/o" are not one."""
    if m := re.search(rf"github\.com/{_NAME}", request):
        return parse(m[0])
    about = re.search(r"\b(?:repo\w*|github)\b", request, flags=re.IGNORECASE)
    found = [m for m in re.finditer(rf"(?<![\w/.]){_NAME}(?![\w/])", request) if len(m[1]) > 1 and len(m[2]) > 1 and not (m[1] + m[2]).isdigit()]
    return parse(found[0][0].rstrip(".,")) if about and found else ""


# ----------------------------------------------------------------------------- asking
def _get(url: str, accept: str = "application/vnd.github+json") -> tuple[Any, dict[str, str]]:
    def ask(token: str = "") -> tuple[Any, dict[str, str]]:
        head = {"Accept": accept, "User-Agent": "vectorframes", **({"Authorization": f"Bearer {token}"} if token else {})}
        with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=30) as r:
            raw = r.read().decode("utf-8", "replace")
            return (raw if "raw" in accept else json.loads(raw or "null")), {k.lower(): v for k, v in r.headers.items()}

    try:
        return ask()
    except urllib.error.HTTPError as exc:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if token and exc.code == 429 or token and exc.code == 403 and exc.headers.get("X-RateLimit-Remaining") == "0":
            try:
                return ask(token)
            except urllib.error.HTTPError as again:
                exc = again
        if exc.code == 404:
            raise FileNotFoundError(f"{url.removeprefix(API + '/')}: GitHub has no public repository or page with that name") from exc
        raise Refused(f"GitHub answered {exc.code} to {url}") from exc
    except OSError as exc:
        raise Refused(f"no answer from {url}: {exc}") from exc


def _count(get: Get, url: str) -> int | None:
    """How many there are, from the number of the last page of a list of one per page."""
    try:
        rows, head = get(url, "application/vnd.github+json")
    except (Refused, FileNotFoundError):                                       # a list too long for GitHub to count, or an empty repository
        return None
    last = re.search(r"[?&]page=(\d+)[^>]*>; rel=\"last\"", head.get("link", ""))
    return int(last[1]) if last else len(rows or [])


def fetch(ref: str, *, get: Get = _get, today: str = "") -> tuple[dict, str]:
    """(the figures, the README as text)."""
    name = parse(ref)
    j, _ = get(f"{API}/{name}", "application/vnd.github+json")
    try:
        latest, _ = get(f"{API}/{name}/releases/latest", "application/vnd.github+json")
        release = {"tag": latest["tag_name"], "date": (latest.get("published_at") or "")[:10]}
    except (FileNotFoundError, Refused):
        release = None
    langs, _ = get(f"{API}/{name}/languages", "application/vnd.github+json")
    total = sum(langs.values()) or 1
    try:
        readme, _ = get(f"{API}/{name}/readme", "application/vnd.github.raw+json")
    except (FileNotFoundError, Refused):
        readme = ""
    return {
        "name": j["full_name"], "url": j["html_url"], "description": j.get("description") or "", "homepage": j.get("homepage") or "", "topics": j.get("topics") or [],
        "stars": j["stargazers_count"], "forks": j["forks_count"], "license": ((j.get("license") or {}).get("spdx_id") or "").replace("NOASSERTION", "other"),
        "languages": {k: round(100 * n / total, 1) for k, n in sorted(langs.items(), key=lambda kv: -kv[1])[:5] if n * 100 >= total},
        "created": j["created_at"][:10], "pushed": j["pushed_at"][:10], "release": release,
        "commits": _count(get, f"{API}/{name}/commits?per_page=1"), "contributors": _count(get, f"{API}/{name}/contributors?per_page=1&anon=1"),
        "archived": bool(j.get("archived")), "fork_of": ((j.get("parent") or {}).get("full_name") or "") if j.get("fork") else "",
        "checked": today or date.today().isoformat(),
    }, readme


def form(ref: str) -> dict:
    """What to copy from the page by hand when the network refuses. null is "I do not know", and the film does not show it."""
    name = parse(ref)
    return {"name": name, "url": f"https://github.com/{name}", "description": "", "homepage": "", "topics": [], "stars": None, "forks": None, "license": None, "languages": {},
            "created": "", "pushed": "", "release": None, "commits": None, "contributors": None, "archived": False, "fork_of": "", "checked": date.today().isoformat()}


# ----------------------------------------------------------------------------- telling
def rows(r: dict) -> list[str]:
    """One line for each figure, with its source and the date, as research.md writes them."""
    n = lambda v: f"{v:,}"
    said = [
        (f"It has {n(r['stars'])} stars and {n(r['forks'] or 0)} forks", "") if r["stars"] is not None else None,
        (f"Its own description: \"{r['description']}\"", "") if r["description"] else None,
        (f"Licence: {r['license']}", "") if r["license"] else None if r["license"] is None else ("It declares no licence that GitHub recognises: without one nobody has permission to reuse it", ""),
        ("Written in " + ", ".join(f"{k} {v:g}%" for k, v in r["languages"].items()), "") if r["languages"] else None,
        (f"The repository was created on {r['created']}", "") if r["created"] else None,
        (f"Last push on {r['pushed']}", "") if r["pushed"] else None,
        (f"Latest release: {r['release']['tag']}, {r['release']['date']}", "/releases") if r["release"] else None,
        (f"{n(r['commits'])} commits in its main branch", "/commits") if r["commits"] else None,
        (f"{n(r['contributors'])} people with commits, bots included", "/graphs/contributors") if r["contributors"] else None,
        ("It is archived: nobody maintains it any more", "") if r["archived"] else None,
        (f"It is a fork of {r['fork_of']}", "") if r["fork_of"] else None,
    ]
    return [f"- {s[0]} | {r['url']}{s[1]} | {r['checked']}" for s in said if s]


def write(project: str | Path, repos: list[dict], readmes: dict[str, str] | None = None) -> list[Path]:
    """repo.json, which the film reads (the first repository; the rest of a list in its `others`); their lines in research.md, in a section of their own; and each README in build/, to be read and not committed."""
    d, out = Path(project), []
    main, *others = repos
    f = d / FILE
    f.write_text(json.dumps({**main, **({"others": others} if others else {})}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    out.append(f)
    research = d / "research.md"
    md = research.read_text(encoding="utf-8") if research.is_file() else "# Research\n\n## Facts\n"
    told = "\n".join("\n".join(([f"### {r['name']}"] if others else []) + rows(r)) for r in repos)
    part = f"## {SECTION}\n<!-- Written by `python -m vectorframes repo`: run it again before the render, figures age. They do not count as research: what it does, how and where it fails goes in Facts. -->\n{told}\n"
    old = re.search(rf"^## {SECTION}\n.*?(?=^## |\Z)", md, flags=re.MULTILINE | re.DOTALL)
    md = md[:old.start()] + part + ("\n" if md[old.end():] else "") + md[old.end():] if old else md.rstrip() + "\n\n" + part
    research.write_text(md, encoding="utf-8")
    out.append(research)
    for name, text in (readmes or {}).items():
        if text:
            (d / "build").mkdir(exist_ok=True)
            out.append(d / "build" / f"readme-{name.split('/')[1]}.md")
            out[-1].write_text(text, encoding="utf-8")
    return out


def load(project: str | Path) -> dict:
    """The figures of a project, for look.py and video.py."""
    f = Path(project) / FILE
    if not f.is_file():
        raise FileNotFoundError(f"{f} is missing: python -m vectorframes repo <owner/name> --project {project}")
    return json.loads(f.read_text(encoding="utf-8"))


def everyone(project: str | Path) -> list[dict]:
    """All those of a video that recommends several, in the order in which they were asked."""
    main = load(project)
    others = main.pop("others", [])
    return [main, *others]


def run(refs: list[str], project: Path | None, *, get: Get = _get) -> str:
    """Several make a list. Without any, those of the project are brought up to date."""
    known = {r["name"].lower(): r for r in everyone(project)} if project and (project / FILE).is_file() else {}
    if project and not refs:
        if any(r.get("starter") for r in known.values()):
            raise ValueError(f"{project / FILE} is still the one of the starter: python -m vectorframes repo owner/name --project {project}")
        refs = [r["name"] for r in known.values()]
    if not refs:
        raise ValueError("which one? python -m vectorframes repo owner/name [another/one ...] [--project <slug>]")
    repos, readmes, refused = [], {}, []
    for name in dict.fromkeys(map(parse, refs)):
        try:
            r, readmes[name] = fetch(name, get=get)
        except Refused as exc:
            refused.append(f"{exc}. Open https://github.com/{name} with the browser or the web tool you have")
            r = known.get(name.lower()) or form(name)                                # what was already filled in by hand stays
        repos.append(r)
    if refused and not project:
        raise RuntimeError("\n".join([*refused, "With --project <slug> a form is left to write its figures"]))
    told = "\n\n".join("\n".join([*([r["name"]] if len(repos) > 1 else []), *rows(r)]) for r in repos)
    if not project:
        return told + "\n\nTo use it in a video: add --project <slug>, which leaves the README in the project too"
    files = write(project, repos, readmes)
    if refused:
        raise RuntimeError("\n".join([*refused, f"Fill in {project / FILE} by hand, with the date in `checked`: null is 'not known' and is not shown. Never write a figure from memory"]))
    return told + "\n\n" + "\n".join(map(str, files)) + "\nNow read the README, run the program if you can, and write in research.md, under Facts, what it does, how, and where it fails."


__all__ = ["FILE", "Refused", "everyone", "fetch", "form", "load", "named_in", "parse", "rows", "run", "write"]
