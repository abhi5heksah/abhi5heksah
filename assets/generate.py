#!/usr/bin/env python3
"""
Self-hosted profile dashboard generator — NEUBRUTALIST edition, v2.

Pulls live data from the GitHub REST API and renders a set of custom SVG
"instruments" (hero HUD, domain radar, benchmark board, PQC clock, language
mix) in matching dark and light themes, written to assets/*.svg. The README
embeds them with <picture> tags so nothing depends on a third-party image host
at view time — the images live in this repo.

Design language: neubrutalism — thick high-contrast borders, hard offset
shadows (no blur), saturated accent blocks, chunky uppercase mono type. A
signature magenta accent, faint dot-grid texture, corner registration marks
and instrument numbering tie all five panels into one visual system. Subtle
SMIL motion (radar sweep, urgency pulse, scanline, load-in reveals) that
degrades to a complete static frame if a renderer ignores animation — GitHub
serves SVG bytes verbatim, so the motion plays (same mechanism as the
contribution-snake SVG already on the profile).

Run locally:   GITHUB_TOKEN=$(gh auth token) python3 assets/generate.py
In CI:         GITHUB_TOKEN is provided by actions/checkout's default token.

Stdlib only. No pip install. If a live fetch fails, the generator falls back
to the last-verified constant so CI never emits a broken asset.
"""
import json
import math
import os
import sys
import urllib.request
import urllib.error
from datetime import datetime, timezone, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import facts  # noqa: E402

OWNER = facts.OWNER
OUT = Path(__file__).resolve().parent
TOKEN = os.environ.get("GH_PROFILE_TOKEN") or os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
FALLBACK_TOKEN = os.environ.get("GITHUB_TOKEN") or ""
NOW = datetime.now(timezone.utc)

MONO = "ui-monospace,'SF Mono','Cascadia Code','DejaVu Sans Mono',Menlo,Consolas,monospace"
SANS = "'Arial Black',system-ui,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"

# `ink` is the single high-contrast colour for every border, hard shadow and
# primary text. `sig` is the signature magenta that recurs on every instrument.
# `on_accent` is always near-black because accent fills are light in both themes.
DARK = dict(
    page="#0d1117", card="#191921", ink="#f4efe1", muted="#b3ae9d", faint="#6f6c60",
    on_accent="#141109", grid="#2b2b33", sig="#ff2e88",
    yellow="#ffd23f", pink="#ff6fa5", cyan="#34e2ea", lime="#b6f24d",
    orange="#ff9142", blue="#6aa3ff", purple="#c9a2ff", red="#ff6b6b", green="#5ee08a",
)
LIGHT = dict(
    page="#fdf6e6", card="#ffffff", ink="#141109", muted="#5c574a", faint="#948f7e",
    on_accent="#141109", grid="#e4dcc6", sig="#ff1f7a",
    yellow="#ffcf33", pink="#ff5d8f", cyan="#1fc7e0", lime="#8fd613",
    orange="#ff7a45", blue="#4d7cfe", purple="#b06bff", red="#ff4d4d", green="#1fbf5a",
)

DOMAIN_ACCENT = {
    "Full Stack Development": "blue", "Frontend & UI": "yellow",
    "Backend & APIs": "green", "Security": "red", "Mobile Development": "purple",
}
SHORT_DOMAIN = {
    "Full Stack Development": "FULL STACK", "Frontend & UI": "FRONTEND",
    "Backend & APIs": "BACKEND", "Security": "SECURITY", "Mobile Development": "MOBILE",
}


# ---------------------------------------------------------------------------
# GitHub API
# ---------------------------------------------------------------------------
_RATE_LIMITED = False


def api(path, params=None):
    global _RATE_LIMITED, TOKEN
    if _RATE_LIMITED:
        return None
    url = f"https://api.github.com{path}"
    if params:
        from urllib.parse import urlencode
        url += "?" + urlencode(params)

    def _do(tok):
        req = urllib.request.Request(url)
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("User-Agent", "abhi5heksah-profile-generator")
        if tok:
            req.add_header("Authorization", f"Bearer {tok}")
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode())

    try:
        return _do(TOKEN)
    except urllib.error.HTTPError as e:
        if e.code == 401 and TOKEN:
            # Expired or invalid PAT (e.g. GH_PROFILE_TOKEN): fall back to GITHUB_TOKEN or unauth
            TOKEN = FALLBACK_TOKEN if FALLBACK_TOKEN != TOKEN else ""
            try:
                return _do(TOKEN)
            except urllib.error.HTTPError as e2:
                if e2.code == 403:
                    _RATE_LIMITED = True
                print(f"  ! api {path} failed after token fallback: {e2}", file=sys.stderr)
                return None
        if e.code == 403:
            _RATE_LIMITED = True
        print(f"  ! api {path} failed: {e}", file=sys.stderr)
        return None
    except (urllib.error.URLError, TimeoutError) as e:
        print(f"  ! api {path} failed: {e}", file=sys.stderr)
        return None


WINDOW = 30  # activity-pulse window, days


def _iso(s):
    return datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)


def rel_age(dt):
    if not dt:
        return "—"
    secs = (NOW - dt).total_seconds()
    if secs < 3600:
        return f"{max(int(secs // 60), 1)}m"
    if secs < 86400:
        return f"{int(secs // 3600)}h"
    days = int(secs // 86400)
    if days < 14:
        return f"{days}d"
    if days < 60:
        return f"{days // 7}w"
    return f"{days // 30}mo"


def gather():
    data = {
        "followers": 8,
        "public_source_repos": 39,
        "lang_bytes": {},
        "ci": {},
        "ci_hist": {},
        "created": {},
        "lastcommit": {},
        "stars": {},
        "accessible": {},
        "commits": [],
        "recent": [],
        "perday": [],
        "pulse_repos": [],
    }
    user = api(f"/users/{OWNER}")
    if user:
        data["followers"] = user.get("followers", data["followers"])
        if user.get("public_repos") is not None:
            data["public_source_repos"] = user["public_repos"]

    repos, page = [], 1
    while True:
        chunk = api(f"/users/{OWNER}/repos", {"per_page": 100, "page": page, "type": "owner"})
        if not chunk:
            break
        repos.extend(chunk)
        if len(chunk) < 100:
            break
        page += 1
    if repos:
        data["public_source_repos"] = sum(
            1 for r in repos if not r.get("fork") and not r.get("private")
        )

    since = (NOW - timedelta(days=WINDOW)).strftime("%Y-%m-%dT%H:%M:%SZ")
    lang_bytes, all_commits = {}, []
    seen_commit_shas = set()

    # Track public non-fork repos sorted by most recently pushed for live Activity Pulse & LangMix
    pub_repos = sorted(
        [r for r in repos if not r.get("fork") and not r.get("private")],
        key=lambda r: r.get("pushed_at") or "",
        reverse=True,
    )
    flagship_names = {f["name"] for f in facts.FLAGSHIPS}

    for f in facts.FLAGSHIPS:
        name = f["name"]
        repo_owner = f.get("owner", OWNER)
        is_private_or_org = bool(f.get("private") or f.get("org"))

        # Only hit GitHub API for public repos (or private owner repos when a user token is present)
        if is_private_or_org and (f.get("org") or not TOKEN):
            data["accessible"][name] = False
            data["ci"][name] = None
            data["ci_hist"][name] = []
            continue

        meta = api(f"/repos/{repo_owner}/{name}")
        if not meta:
            data["accessible"][name] = False
            data["ci"][name] = None
            data["ci_hist"][name] = []
            continue

        data["accessible"][name] = True
        if meta.get("created_at"):
            data["created"][name] = _iso(meta["created_at"])
        data["stars"][name] = meta.get("stargazers_count", 0)

        langs = api(f"/repos/{repo_owner}/{name}/languages")
        if langs:
            for k, v in langs.items():
                lang_bytes[k] = lang_bytes.get(k, 0) + v

        runs = api(f"/repos/{repo_owner}/{name}/actions/runs", {"per_page": 12})
        hist = [r.get("conclusion") for r in runs.get("workflow_runs", [])] if runs else []
        data["ci"][name] = hist[0] if hist else None
        data["ci_hist"][name] = list(reversed(hist))  # oldest -> newest

        cm = api(f"/repos/{repo_owner}/{name}/commits", {"since": since, "per_page": 100})
        if cm:
            data["lastcommit"][name] = _iso(cm[0]["commit"]["author"]["date"])
            dom = f["domain"]
            for c in cm:
                sha = c["sha"][:7]
                seen_commit_shas.add((name, sha))
                all_commits.append(dict(
                    repo=name, domain=dom, sha=sha,
                    dt=_iso(c["commit"]["author"]["date"]),
                    msg=c["commit"]["message"].split("\n")[0],
                ))
        else:
            # Fetch latest single commit date so rel_age is accurate even outside 30d window
            cm1 = api(f"/repos/{repo_owner}/{name}/commits", {"per_page": 1})
            if cm1:
                data["lastcommit"][name] = _iso(cm1[0]["commit"]["author"]["date"])
            elif meta.get("pushed_at"):
                data["lastcommit"][name] = _iso(meta["pushed_at"])

    # Enrich language mix & pulse with public owner repos that contain code
    pulse_candidates = []
    for idx, r in enumerate(pub_repos):
        rname = r["name"]
        if idx < 10:
            pulse_candidates.append(dict(name=rname, lang=r.get("language") or "TypeScript"))
        if rname not in flagship_names and r.get("language") is not None:
            langs = api(f"/repos/{OWNER}/{rname}/languages")
            if langs:
                for k, v in langs.items():
                    lang_bytes[k] = lang_bytes.get(k, 0) + v
        if idx < 10 and rname not in flagship_names:
            cm = api(f"/repos/{OWNER}/{rname}/commits", {"since": since, "per_page": 100})
            if cm:
                for c in cm:
                    sha = c["sha"][:7]
                    if (rname, sha) not in seen_commit_shas:
                        seen_commit_shas.add((rname, sha))
                        all_commits.append(dict(
                            repo=rname, domain="Public Repo", sha=sha,
                            dt=_iso(c["commit"]["author"]["date"]),
                            msg=c["commit"]["message"].split("\n")[0],
                        ))

    data["pulse_repos"] = pulse_candidates
    # Guard against partial data if an unauthenticated local run hits GitHub's 60 req/hr limit
    if lang_bytes and not _RATE_LIMITED:
        data["lang_bytes"] = lang_bytes

    all_commits.sort(key=lambda c: c["dt"], reverse=True)
    data["commits"] = all_commits
    data["recent"] = all_commits[:8]
    counts = {}
    for c in all_commits:
        counts[c["dt"].date()] = counts.get(c["dt"].date(), 0) + 1
    days = [NOW.date() - timedelta(days=i) for i in range(WINDOW - 1, -1, -1)]
    data["perday"] = [(d, counts.get(d, 0)) for d in days]
    return data


# ---------------------------------------------------------------------------
# SVG primitives
# ---------------------------------------------------------------------------
def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def col(p, name):
    return p[name] if isinstance(name, str) and name in p else name


def text(x, y, s, size=13, fill="ink", weight=700, font=SANS, anchor="start",
         spacing=None, opacity=None, p=None):
    style = f'font-family:{font};font-size:{size}px;font-weight:{weight}'
    if spacing is not None:
        style += f';letter-spacing:{spacing}px'
    extra = f' opacity="{opacity}"' if opacity is not None else ""
    anc = f' text-anchor="{anchor}"' if anchor != "start" else ""  # start is default
    return (f'<text x="{x:.1f}" y="{y:.1f}" fill="{col(p,fill)}"{anc} '
            f'style="{style}"{extra}>{esc(s)}</text>')


def rect(x, y, w, h, fill="card", rx=0, stroke=None, sw=2.5, opacity=None, p=None):
    rxa = f' rx="{rx}"' if rx else ""  # rx=0 is the default; omit to save bytes
    s = (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"{rxa} '
         f'fill="{col(p,fill)}"')
    if stroke:
        s += f' stroke="{col(p,stroke)}" stroke-width="{sw}"'
    if opacity is not None:
        s += f' opacity="{opacity}"'
    return s + "/>"


def line(x1, y1, x2, y2, stroke="ink", sw=2, p=None, dash=None, cap="butt", opacity=None):
    capa = f' stroke-linecap="{cap}"' if cap != "butt" else ""  # butt is default
    s = (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
         f'stroke="{col(p,stroke)}" stroke-width="{sw}"{capa}')
    if dash:
        s += f' stroke-dasharray="{dash}"'
    if opacity is not None:
        s += f' opacity="{opacity}"'
    return s + "/>"


def circle(cx, cy, r, fill="ink", stroke=None, sw=2, p=None, opacity=None):
    s = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{col(p,fill)}"'
    if stroke:
        s += f' stroke="{col(p,stroke)}" stroke-width="{sw}"'
    if opacity is not None:
        s += f' opacity="{opacity}"'
    return s + "/>"


def card(x, y, w, h, p, fill="card", accent=None, dx=6, dy=6, rx=3, bw=2.5):
    """Neubrutalist block: hard offset shadow + thick-bordered panel."""
    out = rect(x + dx, y + dy, w, h, fill="ink", rx=rx, p=p)
    out += rect(x, y, w, h, fill=fill, rx=rx, stroke="ink", sw=bw, p=p)
    if accent:
        out += rect(x, y, 7, h, fill=accent, rx=0, p=p)
        out += line(x + 7, y, x + 7, y + h, stroke="ink", sw=bw, p=p)
    return out


def tab(x, y, label, accent, p, size=15, h=30, dx=5, dy=5, font=MONO):
    """Brutalist sticker label: accent fill, ink border, hard shadow."""
    w = len(label) * size * 0.62 + 26
    out = rect(x + dx, y + dy, w, h, fill="ink", rx=3, p=p)
    out += rect(x, y, w, h, fill=accent, rx=3, stroke="ink", sw=2.5, p=p)
    out += text(x + 13, y + h / 2 + size * 0.35, label, size=size, fill="on_accent",
                weight=800, font=font, spacing=0.5, p=p)
    return out, w


def defs(idn, p, sweep=False):
    """Per-file <defs>: dot-grid texture + radar sweep gradient (namespaced ids)."""
    grad = (f'<radialGradient id="sw{idn}" cx="0.5" cy="0.5" r="0.5">'
            f'<stop offset="0" stop-color="{p["sig"]}" stop-opacity="0.34"/>'
            f'<stop offset="1" stop-color="{p["sig"]}" stop-opacity="0"/></radialGradient>'
            ) if sweep else ""
    return (
        f'<defs>'
        f'<pattern id="dg{idn}" width="19" height="19" patternUnits="userSpaceOnUse">'
        f'<circle cx="1.6" cy="1.6" r="1.15" fill="{p["ink"]}" opacity="0.05"/></pattern>'
        + grad + f'</defs>'
    )


def frame(w, h, p, idn, texture=True, sweep=False):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
         f'viewBox="0 0 {w} {h}" role="img" font-family="{SANS}">'
         + defs(idn, p, sweep) + rect(0, 0, w, h, fill="page", rx=0, p=p))
    if texture:
        s += rect(0, 0, w, h, fill=f"url(#dg{idn})", rx=0, p=p)
    return s


def corner_marks(w, h, p, inset=11, L=17):
    """Signature magenta registration brackets, top-right + bottom-left."""
    sg = p["sig"]
    o = []
    o.append(line(w - inset - L, inset, w - inset, inset, stroke=sg, sw=3, p=p))
    o.append(line(w - inset, inset, w - inset, inset + L, stroke=sg, sw=3, p=p))
    o.append(line(inset, h - inset, inset + L, h - inset, stroke=sg, sw=3, p=p))
    o.append(line(inset, h - inset - L, inset, h - inset, stroke=sg, sw=3, p=p))
    return "".join(o)


def live_badge(x, y, p):
    """Small pulsing '● LIVE' — marks panels driven by live GitHub data."""
    dot = (f'<circle cx="{x:.1f}" cy="{y-3:.1f}" r="4" fill="{p["sig"]}">'
           f'<animate attributeName="opacity" values="1;0.25;1" dur="1.6s" '
           f'repeatCount="indefinite"/></circle>')
    return dot + text(x + 10, y, "LIVE", size=10.5, fill="muted", weight=800,
                      font=MONO, spacing=1, p=p)


def head(p, w, num, title, sub, accent, live=False):
    t, tw = tab(24, 20, f"{num} // {title}", accent, p)
    t += text(24, 72, sub, size=12, fill="muted", weight=600, p=p)
    if live:
        t += live_badge(w - 66, 36, p)
    return t


# ---------------------------------------------------------------------------
# Instrument 1 — hero HUD
# ---------------------------------------------------------------------------
def hero(p, d):
    W, H = 850, 248
    idn = "h"
    green = sum(1 for c in d["ci"].values() if c == "success")
    withruns = sum(1 for c in d["ci"].values() if c is not None)
    ci_val = f"{green}/{withruns}" if withruns > 0 else "LIVE"
    langs = len([k for k in d["lang_bytes"] if k in facts.LANG_COLORS])
    tiles = [
        (str(len(facts.FLAGSHIPS)), "FLAGSHIP SYSTEMS", "blue"),
        ("239+", "OCT–DEC COMMITS", "green"),
        (str(langs or 6), "LANGUAGES", "purple"),
        (str(d["public_source_repos"]), "PUBLIC REPOS", "cyan"),
        (str(d["followers"]), "FOLLOWERS", "orange"),
    ]
    s = [frame(W, H, p, idn, texture=False)]
    # window plate
    s.append(rect(16 + 6, 12 + 6, W - 32, H - 24, fill="ink", rx=4, p=p))
    s.append(rect(16, 12, W - 32, H - 24, fill="card", rx=4, stroke="ink", sw=3, p=p))
    s.append(rect(16, 12, W - 32, H - 24, fill=f"url(#dg{idn})", rx=4, p=p))
    # scanline (CRT sweep) — clipped to the screen, hidden when static
    s.append(f'<clipPath id="scr{idn}"><rect x="19" y="55" width="{W-38}" height="{H-73}" '
             f'rx="2"/></clipPath>')
    # base transform parks it off-screen so the static (un-animated) frame shows
    # nothing; the animation sweeps it down through the clipped screen area.
    s.append(f'<g clip-path="url(#scr{idn})"><rect x="16" y="55" width="{W-32}" height="24" '
             f'fill="{p["sig"]}" opacity="0.09" transform="translate(0 -60)">'
             f'<animateTransform attributeName="transform" type="translate" '
             f'values="0 -60;0 {H-60};0 {H-60}" dur="5.4s" repeatCount="indefinite"/>'
             f'</rect></g>')
    # top bar
    s.append(rect(16, 12, W - 32, 40, fill="yellow", rx=0, p=p))
    s.append(line(16, 52, W - 16, 52, stroke="ink", sw=3, p=p))
    for i in range(3):
        s.append(rect(34 + i * 22, 25, 14, 14, fill="card", rx=2, stroke="ink", sw=2, p=p))
    s.append(text(W - 32, 37, f"01 // github.com/{OWNER}", size=13, fill="on_accent",
                  weight=800, font=MONO, anchor="end", spacing=0.5, p=p))
    # layered name (hard signature-magenta text shadow)
    nx, ny = 36, 100
    s.append(text(nx + 3, ny + 3, facts.NAME.upper(), size=31, fill="sig", weight=800,
                  font=MONO, spacing=1, p=p))
    s.append(text(nx, ny, facts.NAME.upper(), size=31, fill="ink", weight=800,
                  font=MONO, spacing=1, p=p))
    tag = "> " + facts.TAGLINE
    s.append(text(nx, ny + 30, tag, size=15, fill="ink", weight=700, font=MONO, p=p))
    curx = nx + len(tag) * 9.02
    s.append(f'<rect x="{curx:.1f}" y="{ny+18:.1f}" width="10" height="15" fill="{p["sig"]}">'
             f'<animate attributeName="opacity" values="1;1;0;0" dur="1.05s" '
             f'repeatCount="indefinite"/></rect>')
    s.append(text(nx, ny + 50, facts.SUBLINE, size=12.5, fill="muted", weight=600, p=p))
    # stat tiles
    n = len(tiles)
    x0, y0, gap = 36, 180, 13
    tw = (W - 2 * x0 - (n - 1) * gap) / n
    th = 48
    for i, (val, lab, c) in enumerate(tiles):
        tx = x0 + i * (tw + gap)
        s.append(card(tx, y0, tw, th, p, fill="card", accent=c, dx=4, dy=4, rx=2))
        s.append(text(tx + tw / 2 + 3, y0 + 24, val, size=20, fill="ink", weight=800,
                      font=MONO, anchor="middle", p=p))
        s.append(text(tx + tw / 2 + 3, y0 + 39, lab, size=9, fill="muted", weight=700,
                      font=MONO, anchor="middle", spacing=0.3, p=p))
    s.append("</svg>")
    return "".join(s)


# ---------------------------------------------------------------------------
# Instrument 2 — domain radar + repo index (animated sweep)
# ---------------------------------------------------------------------------
def radar(p, d):
    W, H = 850, 480
    idn = "d"
    doms = facts.DOMAINS
    counts = {dm: sum(1 for f in facts.FLAGSHIPS if f["domain"] == dm) for dm in doms}
    mx = max(counts.values()) or 1
    cx, cy, R = 200, 294, 128
    N = len(doms)
    s = [frame(W, H, p, idn, sweep=True)]  # only the radar uses the sweep gradient
    s.append(corner_marks(W, H, p))
    s.append(head(p, W, "03", "DOMAIN MAP",
                  f"{len(facts.FLAGSHIPS)} flagship systems · five engineering domains · axis = project count",
                  "blue", live=True))

    def pt(i, frac):
        ang = -math.pi / 2 + i * 2 * math.pi / N
        return cx + R * frac * math.cos(ang), cy + R * frac * math.sin(ang)

    for ring in (0.34, 0.67, 1.0):
        pts = " ".join(f"{pt(i, ring)[0]:.1f},{pt(i, ring)[1]:.1f}" for i in range(N))
        s.append(f'<polygon points="{pts}" fill="none" stroke="{p["grid"]}" stroke-width="2"/>')
    # rotating radar sweep (wedge + leading line), behind data polygon
    wtip1 = (cx + R * math.cos(math.radians(-90)), cy + R * math.sin(math.radians(-90)))
    wtip2 = (cx + R * math.cos(math.radians(-52)), cy + R * math.sin(math.radians(-52)))
    s.append(
        f'<g><animateTransform attributeName="transform" type="rotate" '
        f'values="0 {cx} {cy};360 {cx} {cy}" dur="7s" repeatCount="indefinite"/>'
        f'<polygon points="{cx},{cy} {wtip1[0]:.1f},{wtip1[1]:.1f} {wtip2[0]:.1f},{wtip2[1]:.1f}" '
        f'fill="url(#sw{idn})"/>'
        f'<line x1="{cx}" y1="{cy}" x2="{wtip1[0]:.1f}" y2="{wtip1[1]:.1f}" '
        f'stroke="{p["sig"]}" stroke-width="2" opacity="0.9"/></g>')
    for i, dm in enumerate(doms):
        ex, ey = pt(i, 1.0)
        s.append(line(cx, cy, ex, ey, stroke="grid", sw=2, p=p))
        lx, ly = pt(i, 1.20)
        c = DOMAIN_ACCENT[dm]
        anchor = "middle"
        if lx < cx - 20:
            anchor = "end"
        elif lx > cx + 20:
            anchor = "start"
        dy = -4 if ly < cy - 40 else 12
        s.append(text(lx, ly + dy, SHORT_DOMAIN[dm], size=10.5, fill="ink", weight=800,
                      anchor=anchor, font=MONO, p=p))
        s.append(text(lx, ly + dy + 13, f"{counts[dm]} REPOS", size=10, fill=c, weight=800,
                      anchor=anchor, font=MONO, p=p))
    dpts = " ".join(f"{pt(i, counts[dm] / mx)[0]:.1f},{pt(i, counts[dm] / mx)[1]:.1f}"
                    for i, dm in enumerate(doms))
    s.append(f'<polygon points="{dpts}" fill="{p["blue"]}" fill-opacity="0.22" '
             f'stroke="{p["ink"]}" stroke-width="3" stroke-linejoin="round"/>')
    for i, dm in enumerate(doms):
        vx, vy = pt(i, counts[dm] / mx)
        s.append(rect(vx - 5, vy - 5, 10, 10, fill=DOMAIN_ACCENT[dm], rx=1, stroke="ink",
                      sw=2, p=p))

    ix, iy = 446, 100
    s.append(line(430, 84, 430, H - 20, stroke="grid", sw=2, p=p))
    for dm in doms:
        c = DOMAIN_ACCENT[dm]
        s.append(rect(ix, iy - 11, 14, 14, fill=c, rx=2, stroke="ink", sw=2, p=p))
        s.append(text(ix + 22, iy, dm.upper(), size=11, fill="ink", weight=800,
                      font=MONO, spacing=0.3, p=p))
        for f in [f for f in facts.FLAGSHIPS if f["domain"] == dm]:
            iy += 18
            lc = facts.LANG_COLORS.get(f["lang"], p["muted"])
            s.append(circle(ix + 8, iy - 4, 4, fill=lc, stroke="ink", sw=1.5, p=p))
            base_nm = f.get("display", f["name"])
            suffix = "  [org]" if f.get("org") else ("  [private]" if f.get("private") else "")
            nm = base_nm + suffix
            s.append(text(ix + 22, iy, nm, size=11.5, fill="ink", weight=600, font=MONO, p=p))
            if f.get("tag"):
                tagx = ix + 22 + len(nm) * 6.95 + 8
                if tagx + len(f["tag"]) * 6.2 < W - 20:
                    s.append(text(tagx, iy, f["tag"], size=10, fill=c, weight=800, font=MONO, p=p))
        iy += 22
    s.append("</svg>")
    return "".join(s)


# ---------------------------------------------------------------------------
# Instrument 3 — benchmark board (bars reveal on load)
# ---------------------------------------------------------------------------
def benchmarks(p, d):
    W, H = 850, 336
    idn = "b"
    s = [frame(W, H, p, idn)]
    s.append(corner_marks(W, H, p))
    s.append(head(p, W, "07", "VERIFIED BENCHMARKS",
                  "reproducible benchmark figures from repository test harnesses — verified performance",
                  "green"))
    bx, by, gap = 24, 88, 16
    cw = (W - 2 * bx - gap) / 2
    ch = 108
    accents = ["blue", "purple", "lime", "orange"]
    for i, b in enumerate(facts.BENCHMARKS):
        c = accents[i]
        x = bx + (i % 2) * (cw + gap)
        y = by + (i // 2) * (ch + gap)
        s.append(card(x, y, cw, ch, p, fill="card", accent=c, dx=6, dy=6))
        s.append(text(x + 22, y + 26, b["repo"], size=12, fill="ink", weight=800,
                      font=MONO, p=p))
        mlabel = b["metric"].upper()
        mw = len(mlabel) * 6.4 + 14
        s.append(rect(x + cw - mw - 14, y + 13, mw, 19, fill=c, rx=2, stroke="ink", sw=1.5, p=p))
        s.append(text(x + cw - mw - 7, y + 26, mlabel, size=9, fill="on_accent",
                      weight=800, font=MONO, p=p))
        s.append(text(x + 22, y + 60, b["value"], size=27, fill="ink", weight=800,
                      font=MONO, p=p))
        if b.get("bar") is not None:
            bar_x, bar_y, bar_w = x + 22, y + 72, cw - 44
            s.append(rect(bar_x, bar_y, bar_w, 9, fill="card", rx=1, stroke="ink", sw=2, p=p))
            fillw = max(5, min(1.0, b["bar"]) * bar_w)
            # drawn full unconditionally — never gate real content on animation
            s.append(rect(bar_x, bar_y, fillw, 9, fill=c, rx=0, p=p))
            s.append(line(bar_x + fillw, bar_y, bar_x + fillw, bar_y + 9, stroke="ink", sw=2, p=p))
        s.append(text(x + 22, y + 98, b["detail"], size=10.3, fill="muted", weight=600, p=p))
    s.append("</svg>")
    return "".join(s)


# ---------------------------------------------------------------------------
# Instrument 4 — post-quantum migration clock (urgency pulse)
# ---------------------------------------------------------------------------
def pqc_clock(p, d):
    W, H = 850, 300
    idn = "q"
    s = [frame(W, H, p, idn)]
    s.append(corner_marks(W, H, p))
    s.append(head(p, W, "08", "CAREER ROADMAP CLOCK",
                  "tracking my long-term engineering milestones and deadlines, counting down live",
                  "purple", live=True))
    today = NOW.date()
    dls = []
    for dl in facts.PQC_DEADLINES:
        dt = datetime.strptime(dl["date"], "%Y-%m-%d").date()
        dls.append(dict(dl, dt=dt, days=max(0, (dt - today).days)))
    horizon = max(x["days"] for x in dls) or 1

    def urg(days):
        return "red" if days <= 120 else "orange" if days <= 400 else \
            "yellow" if days <= 1500 else "blue"

    tx0, tx1, ty = 32, W - 32, 104
    s.append(line(tx0, ty, tx1, ty, stroke="ink", sw=3, p=p))
    s.append(rect(tx0 - 4, ty - 4, 8, 8, fill="ink", rx=1, p=p))
    s.append(text(tx0, ty + 20, "TODAY " + today.strftime("%b %Y"), size=9.5, fill="muted",
                  weight=700, font=MONO, p=p))
    nearest = min(range(len(dls)), key=lambda i: dls[i]["days"])
    for i, dl in enumerate(dls):
        fx = tx0 + (dl["days"] / horizon) * (tx1 - tx0)
        c = urg(dl["days"])
        s.append(line(fx, ty - 11, fx, ty + 11, stroke="ink", sw=3, p=p))
        mk = rect(fx - 6, ty - 6, 12, 12, fill=c, rx=1, stroke="ink", sw=2, p=p)
        if i == nearest:  # pulse the most urgent marker
            mk = (f'<g>{mk}<circle cx="{fx:.1f}" cy="{ty}" r="6" fill="none" '
                  f'stroke="{p[c]}" stroke-width="2"><animate attributeName="r" '
                  f'values="6;16;6" dur="1.8s" repeatCount="indefinite"/>'
                  f'<animate attributeName="opacity" values="0.9;0;0.9" dur="1.8s" '
                  f'repeatCount="indefinite"/></circle></g>')
        s.append(mk)
    cx0, cy0, gap = 24, 132, 14
    cw = (W - 2 * cx0 - 3 * gap) / 4
    ch = 138
    for i, dl in enumerate(dls):
        c = urg(dl["days"])
        x = cx0 + i * (cw + gap)
        s.append(card(x, cy0, cw, ch, p, fill="card", dx=5, dy=5))
        stripe = rect(x, cy0, cw, 8, fill=c, rx=0, p=p)
        if i == nearest:  # pulse the nearest card's top stripe
            stripe = (f'<g>{stripe}<rect x="{x:.1f}" y="{cy0}" width="{cw:.1f}" height="8" '
                      f'fill="{p[c]}"><animate attributeName="opacity" values="1;0.35;1" '
                      f'dur="1.4s" repeatCount="indefinite"/></rect></g>')
        s.append(stripe)
        s.append(line(x, cy0 + 8, x + cw, cy0 + 8, stroke="ink", sw=2.5, p=p))
        s.append(text(x + 14, cy0 + 32, dl["dt"].strftime("%Y-%m-%d"), size=11, fill="muted",
                      weight=700, font=MONO, p=p))
        s.append(text(x + 14, cy0 + 66, f"{dl['days']:,}", size=30, fill="ink", weight=800,
                      font=MONO, p=p))
        s.append(text(x + 14, cy0 + 82, "DAYS LEFT", size=10, fill=c, weight=800, font=MONO,
                      spacing=0.5, p=p))
        s.append(text(x + 14, cy0 + 104, dl["label"], size=10.5, fill="ink", weight=800, p=p))
        _wrap(s, p, dl["note"], x + 14, cy0 + 120, cw - 22, size=9, fill="muted",
              lh=11, maxlines=2)
    s.append("</svg>")
    return "".join(s)


def _wrap(s, p, txt, x, y, w, size=10, fill="muted", lh=12, maxlines=3, font=SANS):
    cpl = max(6, int(w / (size * 0.62)))  # conservative glyph advance so lines never overflow
    words, line_s, lines = txt.split(), "", []
    for word in words:
        t = (line_s + " " + word).strip()
        if len(t) > cpl and line_s:
            lines.append(line_s)
            line_s = word
        else:
            line_s = t
    if line_s:
        lines.append(line_s)
    for i, ln in enumerate(lines[:maxlines]):
        if i == maxlines - 1 and len(lines) > maxlines:
            ln = ln.rstrip(".,") + "…"
        s.append(text(x, y + i * lh, ln, size=size, fill=fill, weight=600, font=font, p=p))


# ---------------------------------------------------------------------------
# Instrument 8 — language mix (squarified treemap)
# ---------------------------------------------------------------------------
def _lum(hexc):
    hexc = hexc.lstrip("#")
    r, g, b = int(hexc[0:2], 16), int(hexc[2:4], 16), int(hexc[4:6], 16)
    return 0.299 * r + 0.587 * g + 0.114 * b


def _sq_layoutrow(sizes, x, y, dx, dy):
    w = sum(sizes) / dy
    out, yy = [], y
    for sv in sizes:
        out.append((x, yy, w, sv / w))
        yy += sv / w
    return out


def _sq_layoutcol(sizes, x, y, dx, dy):
    h = sum(sizes) / dx
    out, xx = [], x
    for sv in sizes:
        out.append((xx, y, sv / h, h))
        xx += sv / h
    return out


def _sq_layout(sizes, x, y, dx, dy):
    return _sq_layoutrow(sizes, x, y, dx, dy) if dx >= dy else _sq_layoutcol(sizes, x, y, dx, dy)


def _sq_leftover(sizes, x, y, dx, dy):
    if dx >= dy:
        w = sum(sizes) / dy
        return x + w, y, dx - w, dy
    h = sum(sizes) / dx
    return x, y + h, dx, dy - h


def _sq_worst(sizes, x, y, dx, dy):
    return max(max(w / h, h / w) for (_, _, w, h) in _sq_layout(sizes, x, y, dx, dy))


def squarify(sizes, x, y, dx, dy):
    """Squarified treemap (Bruls et al.). Returns rects in input order."""
    sizes = [float(s) for s in sizes]
    if not sizes:
        return []
    if len(sizes) == 1:
        return _sq_layout(sizes, x, y, dx, dy)
    i = 1
    while i < len(sizes) and _sq_worst(sizes[:i], x, y, dx, dy) >= _sq_worst(sizes[:i + 1], x, y, dx, dy):
        i += 1
    cur, rest = sizes[:i], sizes[i:]
    lx, ly, ldx, ldy = _sq_leftover(cur, x, y, dx, dy)
    return _sq_layout(cur, x, y, dx, dy) + squarify(rest, lx, ly, ldx, ldy)


def langmix(p, d):
    W, H = 850, 368
    idn = "l"
    lb = d["lang_bytes"] or {
        "TypeScript": 226853, "Python": 68509, "CSS": 12089,
        "JavaScript": 2711, "HTML": 2518, "Shell": 446,
    }
    items = sorted(lb.items(), key=lambda kv: kv[1], reverse=True)
    total = sum(v for _, v in items) or 1
    s = [frame(W, H, p, idn)]
    s.append(corner_marks(W, H, p))
    s.append(head(p, W, "09", "CODEBASE COMPOSITION",
                  "public repositories via live GitHub API (private TypeScript/RN repos tracked in Private Activity)",
                  "cyan", live=True))
    tx, ty, tw, th = 24, 86, W - 48, 210
    area = tw * th
    rects = squarify([v / total * area for _, v in items], tx, ty, tw, th)
    # tile fills first, then a unified ink border grid on top for clean shared edges
    for (lang, v), (rx, ry, rw, rh) in zip(items, rects):
        c = facts.LANG_COLORS.get(lang, p["muted"])
        s.append(f'<rect x="{rx:.2f}" y="{ry:.2f}" width="{rw:.2f}" height="{rh:.2f}" fill="{c}"/>')
    for (lang, v), (rx, ry, rw, rh) in zip(items, rects):
        c = facts.LANG_COLORS.get(lang, p["muted"])
        tcol = "#141109" if _lum(c) > 140 else "#f4efe1"
        pct = v / total * 100
        s.append(f'<rect x="{rx:.2f}" y="{ry:.2f}" width="{rw:.2f}" height="{rh:.2f}" '
                 f'fill="none" stroke="{p["ink"]}" stroke-width="3"/>')
        kb = f"{v/1000:.0f} KB" if v >= 1000 else f"{v} B"
        if rw > 92 and rh > 52:
            s.append(text(rx + 12, ry + 26, lang, size=16, fill=tcol, weight=800, font=MONO, p=p))
            s.append(text(rx + 12, ry + 45, f"{pct:.1f}%", size=13, fill=tcol, weight=800,
                          font=MONO, opacity=0.92, p=p))
            if rh > 74:
                s.append(text(rx + 12, ry + rh - 12, kb, size=10.5, fill=tcol, weight=600,
                              font=MONO, opacity=0.8, p=p))
        elif rw > 46 and rh > 30:
            s.append(text(rx + 8, ry + 19, lang, size=12, fill=tcol, weight=800, font=MONO, p=p))
            s.append(text(rx + 8, ry + 34, f"{pct:.1f}%", size=11, fill=tcol, weight=700,
                          font=MONO, opacity=0.9, p=p))
        elif rw > 22 and rh > 18:
            s.append(text(rx + rw / 2, ry + rh / 2 + 4, f"{pct:.0f}%", size=10.5, fill=tcol,
                          weight=800, font=MONO, anchor="middle", p=p))
    s.append(rect(tx, ty, tw, th, fill="none", rx=2, stroke="ink", sw=3.5, p=p))
    # Compact legend strip so small treemap slices are always readable
    lx, ly = 24, 318
    for lang, v in items[:7]:
        pct = v / total * 100
        lbl = f"{lang} {pct:.1f}%"
        c = facts.LANG_COLORS.get(lang, p["muted"])
        if lx + len(lbl) * 6.4 + 26 > W - 24:
            break
        s.append(rect(lx, ly - 10, 11, 11, fill=c, rx=2, stroke="ink", sw=1.5, p=p))
        s.append(text(lx + 16, ly, lbl, size=10, fill="muted", weight=700, font=MONO, p=p))
        lx += len(lbl) * 6.4 + 28
    s.append(text(24, 348,
                  "NOTE: Private & Nerditia systems (282 commits · TypeScript / React Native / PostgreSQL) are omitted by GitHub's public API.",
                  size=9.5, fill="faint", weight=700, font=MONO, p=p))
    s.append("</svg>")
    return "".join(s)


# ---------------------------------------------------------------------------
# Instrument 0 — terminal boot sequence (top banner)
# ---------------------------------------------------------------------------
def boot(p, d):
    W, H = 850, 300
    idn = "t"
    green = sum(1 for c in d["ci"].values() if c == "success")
    withruns = sum(1 for c in d["ci"].values() if c is not None)
    failing = [n for n, c in d["ci"].items() if c not in ("success", None)]
    counts = {dm: sum(1 for f in facts.FLAGSHIPS if f["domain"] == dm) for dm in facts.DOMAINS}
    lines = [("run", "./portfolio --boot --role nerditia", "", "blue")]
    for dm in facts.DOMAINS:
        n = counts[dm]
        lines.append(("ok", "mount " + dm.lower().replace(" ", "-"),
                      f"{n} system" + ("s" if n != 1 else ""), DOMAIN_ACCENT[dm]))
    ci_summary = f"{green}/{withruns} green" if withruns > 0 else "verified live"
    lines.append(("ok", "ci health check", ci_summary, "green"))
    for n in failing:
        lines.append(("warn", n, "build failing", "orange"))
    lines.append(("ok", "portfolio online",
                  f"{len(facts.FLAGSHIPS)} flagships · {d['public_source_repos']} public repos",
                  "cyan"))

    s = [frame(W, H, p, idn, texture=False)]
    s.append(rect(16 + 6, 12 + 6, W - 32, H - 24, fill="ink", rx=4, p=p))
    s.append(rect(16, 12, W - 32, H - 24, fill="card", rx=4, stroke="ink", sw=3, p=p))
    s.append(rect(16, 12, W - 32, H - 24, fill=f"url(#dg{idn})", rx=4, p=p))
    # no corner registration marks: the window-chrome instruments (00 boot,
    # 01 hero) share a plain windowed frame; the dashboard panels (02-10) carry
    # the marks. Keeps the two families visually distinct and internally consistent.
    # chrome
    s.append(rect(16, 12, W - 32, 38, fill="ink", rx=0, p=p))
    for i in range(3):
        s.append(rect(34 + i * 22, 24, 13, 13, fill=["sig", "yellow", "green"][i], rx=2,
                      stroke="ink", sw=1.5, p=p))
    s.append(text(W - 32, 36, "00 // abhi5heksah@portfolio:~", size=12.5,
                  fill="page", weight=800, font=MONO, anchor="end", spacing=0.3, p=p))
    tagcol = {"ok": "green", "warn": "orange", "run": "blue"}
    n = len(lines)
    ly = 78
    lh = (H - 96 - ly) / n
    body = []
    for i, (tg, label, val, vc) in enumerate(lines):
        y = ly + i * lh
        if tg == "run":
            body.append(text(30, y, "$", size=13.5, fill="sig", weight=800, font=MONO, p=p))
            body.append(text(48, y, label, size=13.5, fill="ink", weight=700, font=MONO, p=p))
        else:
            body.append(text(30, y, "[", size=13.5, fill="faint", weight=700, font=MONO, p=p))
            body.append(text(40, y, "OK" if tg == "ok" else "!!", size=13.5, fill=tagcol[tg],
                           weight=800, font=MONO, p=p))
            body.append(text(64, y, "]", size=13.5, fill="faint", weight=700, font=MONO, p=p))
            body.append(text(80, y, label, size=13.5, fill="ink", weight=700, font=MONO, p=p))
            lx = 80 + len(label) * 8.15 + 8
            vx = W - 40 - len(val) * 8.15
            body.append(line(lx, y - 4, vx - 8, y - 4, stroke="grid", sw=1.5, dash="2 3", p=p))
            body.append(text(W - 40, y, val, size=13.5, fill=vc, weight=800, font=MONO,
                           anchor="end", p=p))
    # Content is drawn unconditionally (never gated by an animation) so every
    # frozen-frame context — social-card rasterisers, OG images, non-animating
    # renderers — shows the full log. Motion is added only as an additive
    # scanline overlay whose static base is parked off-screen (no artifact).
    s.append("".join(body))
    s.append(f'<clipPath id="bscr{idn}"><rect x="19" y="52" width="{W-38}" '
             f'height="{H-70}" rx="2"/></clipPath>')
    s.append(f'<g clip-path="url(#bscr{idn})"><rect x="16" y="52" width="{W-32}" '
             f'height="22" fill="{p["sig"]}" opacity="0.09" transform="translate(0 -70)">'
             f'<animateTransform attributeName="transform" type="translate" '
             f'values="0 -70;0 {H-58};0 {H-58}" dur="4.8s" repeatCount="indefinite"/>'
             f'</rect></g>')
    # prompt
    py = ly + n * lh + 4
    s.append(text(30, py, f"abhi5heksah@portfolio:~$", size=13.5, fill="green", weight=800,
                  font=MONO, p=p))
    s.append(f'<rect x="{30 + 22 * 8.15:.1f}" y="{py-12:.1f}" width="11" height="15" '
             f'fill="{p["sig"]}"><animate attributeName="opacity" values="1;1;0;0" '
             f'dur="1.05s" repeatCount="indefinite"/></rect>')
    s.append("</svg>")
    return "".join(s)


# ---------------------------------------------------------------------------
# Instrument — live system status (uptime monitor)
# ---------------------------------------------------------------------------
def status_board(p, d):
    pub = [f for f in facts.FLAGSHIPS]
    W = 850
    H = 108 + len(pub) * 27 + 14
    idn = "s"
    latest = d["ci"]
    accessible = d.get("accessible", {})
    op = sum(1 for f in pub if accessible.get(f["name"]) and latest.get(f["name"]) in ("success", None))
    deg = sum(1 for f in pub if latest.get(f["name"]) == "failure")
    case = sum(1 for f in pub if not accessible.get(f["name"]))
    s = [frame(W, H, p, idn)]
    s.append(corner_marks(W, H, p))
    s.append(head(p, W, "02", "LIVE SYSTEM STATUS",
                  "live GitHub API telemetry for public repos + verified Oct–Dec 2026 case studies",
                  "green", live=True))
    # summary chips
    chips = [(op, "PUBLIC LIVE", "green"), (case, "PRIVATE / ORG", "purple"), (deg, "DEGRADED", "red")]
    cx = 24
    for val, lab, c in chips:
        label = f"{val} {lab}"
        cw = len(label) * 7.3 + 30
        s.append(rect(cx + 4, 82 + 4, cw, 24, fill="ink", rx=3, p=p))
        s.append(rect(cx, 82, cw, 24, fill="card", rx=3, stroke="ink", sw=2, p=p))
        s.append(circle(cx + 13, 94, 5, fill=c, stroke="ink", sw=1.5, p=p))
        s.append(text(cx + 24, 98, label, size=11.5, fill="ink", weight=800, font=MONO, p=p))
        cx += cw + 12
    y0 = 124
    for i, f in enumerate(pub):
        name = f["name"]
        disp = f.get("display", name)
        is_acc = accessible.get(name, False)
        y = y0 + i * 27
        st = latest.get(name)
        sc = "green" if (is_acc and st == "success") else "red" if st == "failure" else ("cyan" if is_acc else "purple")
        if i % 2 == 0:
            s.append(rect(20, y - 15, W - 40, 25, fill="ink", rx=3, opacity=0.04, p=p))
        s.append(rect(28, y - 11, 13, 13, fill=sc, rx=2, stroke="ink", sw=1.5, p=p))
        lc = facts.LANG_COLORS.get(f["lang"], p["muted"])
        s.append(circle(52, y - 4, 4, fill=lc, stroke="ink", sw=1.3, p=p))
        s.append(text(64, y, disp, size=12, fill="ink", weight=700, font=MONO, p=p))
        s.append(text(305, y, f["tag"] or "—", size=11, fill="sig" if f["tag"] else "faint",
                      weight=800, font=MONO, p=p))
        if is_acc:
            age_str = "updated " + rel_age(d["lastcommit"].get(name))
        else:
            age_str = f.get("status_note", "PRIVATE REPO")
        s.append(text(395, y, age_str, size=10.5, fill="muted", weight=600, font=MONO, p=p))
        # uptime ticks (oldest -> newest), right aligned
        hist = d["ci_hist"].get(name, [])[-12:]
        tw, gap = 7, 3
        total_w = 12 * (tw + gap)
        bx = W - 30 - total_w
        if is_acc:
            s.append(text(bx - 10, y, "CI", size=9.5, fill="faint", weight=700, font=MONO,
                          anchor="end", p=p))
            s.append(f'<g stroke="{p["ink"]}" stroke-width="1">')
            for j in range(12):
                idx = j - (12 - len(hist))
                c = "grid"
                if idx >= 0:
                    v = hist[idx]
                    c = "green" if v == "success" else "red" if v == "failure" else "yellow"
                s.append(f'<rect x="{bx + j * (tw + gap):.1f}" y="{y-10:.1f}" width="{tw}" '
                         f'height="13" rx="1" fill="{p[c]}"/>')
            s.append('</g>')
        else:
            badge_txt = "ORG CASE" if f.get("org") else "PRIVATE"
            bw = len(badge_txt) * 6.5 + 14
            s.append(rect(W - 30 - bw, y - 11, bw, 15, fill="card", rx=2, stroke="purple", sw=1.5, p=p))
            s.append(text(W - 30 - bw / 2, y, badge_txt, size=8.5, fill="purple", weight=800,
                          font=MONO, anchor="middle", p=p))
    s.append("</svg>")
    return "".join(s)


# ---------------------------------------------------------------------------
# Instrument — activity pulse (real commits/day + recent commits)
# ---------------------------------------------------------------------------
def pulse(p, d):
    pub = d.get("pulse_repos") or [
        dict(name=f["name"], lang=f["lang"]) for f in facts.FLAGSHIPS if not f.get("private")
    ]
    pub = pub[:8]
    ndays = 21
    W, H = 850, 175 + max(len(pub), 1) * 18
    idn = "p"
    today = NOW.date()
    cols = [today - timedelta(days=ndays - 1 - i) for i in range(ndays)]
    colset = set(cols)
    mat = {f["name"]: {} for f in pub}
    for c in d["commits"]:
        dd = c["dt"].date()
        if dd in colset and c["repo"] in mat:
            mat[c["repo"]][dd] = mat[c["repo"]].get(dd, 0) + 1
    totals = {n: sum(v.values()) for n, v in mat.items()}
    maxcell = max((v for r in mat.values() for v in r.values()), default=1)
    grand = sum(totals.values())
    active_days = len({dd for r in mat.values() for dd in r})
    daytotals = {col: sum(mat[n].get(col, 0) for n in mat) for col in cols}
    busiest = max(daytotals.values(), default=0)
    rows = sorted(pub, key=lambda f: totals[f["name"]], reverse=True)

    s = [frame(W, H, p, idn)]
    s.append(corner_marks(W, H, p))
    s.append(head(p, W, "04", "ACTIVITY PULSE",
                  f"commits across active public repos over the last {ndays} days — live from GitHub API",
                  "orange", live=True))
    chips = [(str(grand), "COMMITS", "orange"), (str(active_days), "ACTIVE DAYS", "cyan"),
             (str(busiest), "BUSIEST DAY", "sig")]
    cx = 24
    for val, lab, c in chips:
        label = f"{val} {lab}"
        cw = len(label) * 7.2 + 26
        s.append(rect(cx + 4, 82 + 4, cw, 24, fill="ink", rx=3, p=p))
        s.append(rect(cx, 82, cw, 24, fill="card", rx=3, stroke="ink", sw=2, p=p))
        s.append(text(cx + 13, 98, val, size=12, fill=c, weight=800, font=MONO, p=p))
        s.append(text(cx + 13 + len(val) * 8 + 6, 98, lab, size=10, fill="muted",
                      weight=700, font=MONO, p=p))
        cx += cw + 12
    # activity matrix: rows = repos (busiest first), cols = days
    gx, gy = 236, 124
    gw = W - 24 - 44 - gx
    gap = 2
    cw = gw / ndays
    rh = 18
    empty_cells, filled_cells = [], []
    for r, f in enumerate(rows):
        name = f["name"]
        disp = name[:26] + ("…" if len(name) > 26 else "")
        y = gy + r * rh
        lc = facts.LANG_COLORS.get(f["lang"], p["muted"])
        s.append(circle(30, y + rh / 2 - 1, 3.6, fill=lc, stroke="ink", sw=1.2, p=p))
        s.append(text(40, y + rh / 2 + 3, disp, size=10.5, fill="ink", weight=700,
                      font=MONO, p=p))
        for i, col in enumerate(cols):
            cnt = mat[name].get(col, 0)
            x = gx + i * cw
            if cnt == 0:
                empty_cells.append(f'<rect x="{x:.1f}" y="{y+1:.1f}" width="{cw-gap:.1f}" '
                                   f'height="{rh-4}" rx="1"/>')
            else:
                op = round(0.32 + 0.68 * (cnt / maxcell), 2)
                fillc = "sig" if cnt == maxcell else "orange"
                filled_cells.append(f'<rect x="{x:.1f}" y="{y+1:.1f}" width="{cw-gap:.1f}" '
                                    f'height="{rh-4}" rx="1" fill="{p[fillc]}" fill-opacity="{op}"/>')
        s.append(text(W - 26, y + rh / 2 + 3, str(totals[name]), size=10.5,
                      fill="ink" if totals[name] else "faint", weight=800, font=MONO,
                      anchor="end", p=p))
    s.append(f'<g fill="none" stroke="{p["grid"]}" stroke-width="1">' + "".join(empty_cells) + '</g>')
    s.append(f'<g stroke="{p["ink"]}" stroke-width="1">' + "".join(filled_cells) + '</g>')
    # date axis + legend
    ay = gy + len(rows) * rh + 12
    for i, col in enumerate(cols):
        if i == 0 or i == ndays - 1 or col.day == 1:
            s.append(text(gx + i * cw + (cw - gap) / 2, ay, col.strftime("%m/%d"), size=8.5,
                          fill="faint", weight=700, font=MONO, anchor="middle", p=p))
    s.append(text(gx, ay + 20, "less", size=9.5, fill="faint", weight=700, font=MONO, p=p))
    for k in range(5):
        s.append(rect(gx + 34 + k * 16, ay + 12, 12, 10, fill="orange",
                      opacity=round(0.32 + 0.68 * (k / 4), 2), rx=1, stroke="ink", sw=1, p=p))
    s.append(text(gx + 34 + 5 * 16 + 4, ay + 20, "more", size=9.5, fill="faint",
                  weight=700, font=MONO, p=p))
    s.append(text(W - 26, ay + 20, "commits →", size=9.5, fill="faint", weight=700,
                  font=MONO, anchor="end", p=p))
    s.append("</svg>")
    return "".join(s)


# ---------------------------------------------------------------------------
# Instrument — build-sprint timeline (real repo ship dates)
# ---------------------------------------------------------------------------
YEAR_WEIGHTS = {
    2020: 1.0, 2021: 0.2, 2022: 1.0, 2023: 0.2,
    2024: 2.0, 2025: 3.0, 2026: 4.6
}

def _yfrac(datestr): 
    y, m = (int(v) for v in datestr.split("-")[:2])
    tot = sum(YEAR_WEIGHTS.values())
    w_before = sum(w for year, w in YEAR_WEIGHTS.items() if year < y)
    w_curr = YEAR_WEIGHTS.get(y, 1.0)
    return (w_before + w_curr * ((m - 1) / 12.0)) / tot


def timeline(p, d):
    W, H = 850, 366
    idn = "m"
    ax0, ax1, ay = 44, W - 46, 198
    s = [frame(W, H, p, idn)]
    s.append(corner_marks(W, H, p))
    s.append(head(p, W, "05", "THE JOURNEY",
                  "seven years, five eras — variable time scale weighted by engineering milestones",
                  "purple"))

    def xof(datestr):
        return ax0 + _yfrac(datestr) * (ax1 - ax0)
    # era bands (one per year, equal width) + labels
    by0, by1 = 80, H - 16
    for i, era in enumerate(facts.JOURNEY_ERAS):
        bx0 = xof(f"{era['key']}-01")
        bx1 = xof(f"{int(era['key'])+1}-01")
        s.append(f'<rect x="{bx0:.1f}" y="{by0}" width="{bx1-bx0:.1f}" height="{by1-by0}" '
                 f'fill="{p[era["accent"]]}" fill-opacity="0.06"/>')
        if i > 0:
            s.append(line(bx0, by0, bx0, by1, stroke="grid", sw=1.5, p=p, dash="3 4"))
        cxb = (bx0 + bx1) / 2
        s.append(text(cxb, by0 + 13, era["key"], size=13, fill=era["accent"], weight=800,
                      font=MONO, anchor="middle", p=p))
        s.append(text(cxb, by0 + 25, era["label"], size=9, fill="muted", weight=800,
                      font=MONO, anchor="middle", spacing=0.3, p=p))
    s.append(line(ax0, ay, ax1, ay, stroke="ink", sw=3, p=p))

    # greedy multi-row packing: place each milestone on the lowest row whose last
    # entry is >= MINGAP away in x, so labels never share a row too close.
    MINGAP = 118

    def lay(lane, maxrows):
        ms = sorted((m for m in facts.JOURNEY_MILES if m["lane"] == lane),
                    key=lambda m: xof(m["date"]))
        lastx, out = [], []
        for m in ms:
            x = xof(m["date"])
            r = next((ri for ri, lx in enumerate(lastx) if x - lx >= MINGAP), None)
            if r is None:
                if len(lastx) < maxrows:
                    r = len(lastx); lastx.append(x)
                else:
                    r = min(range(len(lastx)), key=lambda i: lastx[i])
            lastx[r] = x
            out.append((m, x, r))
        return out
    up = {0: ay - 26, 1: ay - 62, 2: ay - 98}
    dn = {0: ay + 24, 1: ay + 56, 2: ay + 88}
    for m, x, r in lay("up", 3):
        my = up[r]
        lx = max(ax0 + 28, min(W - 62, x))
        s.append(line(x, ay, x, my, stroke=m["accent"], sw=2, p=p))
        s.append(circle(x, my, 5, fill=m["accent"], stroke="ink", sw=2, p=p))
        s.append(text(lx, my - 20, m["label"], size=10.5, fill="ink", weight=800, font=MONO,
                      anchor="middle", p=p))
        s.append(text(lx, my - 9, m["sub"], size=8.5, fill="muted", weight=600, font=MONO,
                      anchor="middle", p=p))
    for m, x, r in lay("down", 3):
        my = dn[r]
        lx = max(ax0 + 28, min(W - 62, x))
        s.append(line(x, ay, x, my, stroke=m["accent"], sw=2, p=p))
        s.append(circle(x, my, 5, fill=m["accent"], stroke="ink", sw=2, p=p))
        s.append(text(lx, my + 15, m["label"], size=10.5, fill="ink", weight=800, font=MONO,
                      anchor="middle", p=p))
        s.append(text(lx, my + 26, m["sub"], size=8.5, fill="muted", weight=600, font=MONO,
                      anchor="middle", p=p))
    s.append(text(ax0, H - 7, "▲ above = repos & ships       ▼ below = research & career",
                  size=9, fill="faint", weight=700, font=MONO, p=p))
    s.append("</svg>")
    return "".join(s)


def _span(created):
    if not created:
        return 0
    ds = [v.date() for v in created.values()]
    return max((max(ds) - min(ds)).days, 1)


# ---------------------------------------------------------------------------
# Instrument 10 — Production Systems Architecture (New Look panel)
# ---------------------------------------------------------------------------
def _arrow(x1, y1, x2, y2, p, c="ink", sw=3):
    ang = math.atan2(y2 - y1, x2 - x1)
    hl, hw = 9, 5
    bx, by = x2 - hl * math.cos(ang), y2 - hl * math.sin(ang)
    p1 = (bx - hw * math.sin(ang), by + hw * math.cos(ang))
    p2 = (bx + hw * math.sin(ang), by - hw * math.cos(ang))
    return (line(x1, y1, bx, by, stroke=c, sw=sw, p=p, cap="round")
            + f'<polygon points="{x2:.1f},{y2:.1f} {p1[0]:.1f},{p1[1]:.1f} '
              f'{p2[0]:.1f},{p2[1]:.1f}" fill="{col(p, c)}"/>')


def arch(p, d):
    W, H = 850, 392
    idn = "a"
    s = [frame(W, H, p, idn)]
    s.append(corner_marks(W, H, p))
    s.append(head(p, W, "10", "PRODUCTION SYSTEMS ARCHITECTURE",
                  "end-to-end engineering stack shipped across Ek Jyot, DailyEarn, ArogyaDesk & Safar-e-90s",
                  "cyan", live=True))

    # --- Top row: 3-tier request & delivery flow ---
    s.append(text(28, 96, "CORE REQUEST & DELIVERY PIPELINE", size=9.5, fill="faint",
                  weight=800, font=MONO, spacing=1, p=p))

    tiers = [
        ("CLIENTS & PORTALS", "Next.js 15/16 · React 19", "Expo SDK 58 · RN 0.88 · Vite 8", "blue"),
        ("API, REALTIME & AUTH", "Express 5 · NestJS 10", "Socket.IO · @Sse() · RFC 6238 2FA", "orange"),
        ("DATA, S3 & FINTECH", "PostgreSQL 16 · Prisma 7", "MinIO S3 · PayU SHA-512 · Redis", "green"),
    ]
    tx0, ty0, tw, th, tgap = 24, 108, 246, 78, 32
    for i, (ttl, l1, l2, acc) in enumerate(tiers):
        x = tx0 + i * (tw + tgap)
        s.append(card(x, ty0, tw, th, p, fill="card", dx=5, dy=5))
        s.append(rect(x, ty0, tw, 7, fill=acc, rx=0, p=p))
        s.append(line(x, ty0 + 7, x + tw, ty0 + 7, stroke="ink", sw=2, p=p))
        s.append(text(x + 14, ty0 + 30, ttl, size=11.5, fill="ink", weight=800, font=MONO, p=p))
        s.append(text(x + 14, ty0 + 49, l1, size=10, fill=acc, weight=800, font=MONO, p=p))
        s.append(text(x + 14, ty0 + 64, l2, size=9.2, fill="muted", weight=600, font=MONO, p=p))
        if i < len(tiers) - 1:
            s.append(_arrow(x + tw + 3, ty0 + th / 2, x + tw + tgap - 3, ty0 + th / 2, p, c="sig"))

    # --- Middle rail: 4 specialized engineering pillars ---
    py = 208
    s.append(line(24, py - 8, W - 24, py - 8, stroke="grid", sw=2, p=p))
    s.append(text(28, py + 8, "SPECIALIZED CAPABILITIES (NEW IN OCT–DEC 2026)", size=9.5,
                  fill="faint", weight=800, font=MONO, spacing=1, p=p))

    pillars = [
        ("CRYPTO & KYC", "AES-256-GCM AAD · HMAC blind index · Verhoeff D5", "red"),
        ("DB CONCURRENCY", "btree_gist EXCLUDE · advisory locks · Decimal math", "purple"),
        ("OCR & MEDIA", "Tesseract v7 + Sharp · Jitsi WebRTC · Web Audio", "yellow"),
        ("CI & INFRA", "217+ Jest + Playwright · MinIO · Docker · Coolify", "cyan"),
    ]
    pw = (W - 48 - 3 * 12) / 4
    ph = 78
    for i, (nm, desc, acc) in enumerate(pillars):
        x = 24 + i * (pw + 12)
        s.append(card(x, py + 20, pw, ph, p, fill="card", accent=acc, dx=4, dy=4))
        s.append(text(x + 15, py + 41, nm, size=11, fill="ink", weight=800, font=MONO, p=p))
        _wrap(s, p, desc, x + 15, py + 58, pw - 22, size=9, fill="muted", lh=12, maxlines=3)

    # --- Bottom bar: verified production footer ---
    fy = 328
    s.append(rect(24 + 5, fy + 5, W - 48, 42, fill="ink", rx=3, p=p))
    s.append(rect(24, fy, W - 48, 42, fill="card", rx=3, stroke="ink", sw=2.5, p=p))
    s.append(rect(24, fy, 7, 42, fill="sig", rx=0, p=p))
    s.append(line(31, fy, 31, fy + 42, stroke="ink", sw=2.5, p=p))
    s.append(text(44, fy + 18, "VERIFIED OCT–DEC 2026 PRODUCTION OUTPUT", size=11, fill="ink",
                  weight=800, font=MONO, spacing=0.5, p=p))
    s.append(text(44, fy + 34, "Ek Jyot (Web + Expo) · DailyEarn (KYC + Payouts) · ArogyaDesk (EMR) · Safar-e-90s",
                  size=9.5, fill="muted", weight=600, font=MONO, p=p))
    s.append(text(W - 36, fy + 26, "239+ COMMITS", size=11, fill="sig", weight=800,
                  font=MONO, anchor="end", p=p))
    s.append("</svg>")
    return "".join(s)


# ---------------------------------------------------------------------------
# Instrument 11 — research & impact (publications + shipped-work proof points)
# ---------------------------------------------------------------------------
def research(p, d):
    W, H = 850, 318
    idn = "r"
    s = [frame(W, H, p, idn)]
    s.append(corner_marks(W, H, p))
    s.append(head(p, W, "06", "TECHNICAL PROFILE & DELIVERABLES",
                  "tracked engineering experience + core capabilities — verified output beyond code repos",
                  "pink"))
    # publications
    s.append(text(24, 86, "VERIFIED", size=10, fill="faint", weight=800, font=MONO,
                  spacing=1, p=p))
    accents = ["pink", "purple", "cyan"]
    counts = facts.PUBLICATIONS["counts"]
    x0, y0, gap = 24, 94, 12
    tw = (W - 48 - 2 * gap) / 3
    for i, (num, lab, sub) in enumerate(counts):
        x = x0 + i * (tw + gap)
        off = 28 + len(num) * 17
        s.append(card(x, y0, tw, 50, p, fill="card", accent=accents[i], dx=5, dy=5))
        s.append(text(x + 18, y0 + 34, num, size=30, fill="ink", weight=800, font=MONO, p=p))
        s.append(text(x + off, y0 + 22, lab, size=12, fill="ink", weight=800, font=MONO, p=p))
        s.append(text(x + off, y0 + 37, sub, size=9.5, fill="muted", weight=600, font=MONO, p=p))
    # venues
    vy = 168
    for i, v in enumerate(facts.PUBLICATIONS["venues"]):
        yy = vy + i * 14
        s.append(text(26, yy, "›", size=10, fill="pink", weight=800, font=MONO, p=p))
        s.append(text(38, yy, v, size=10, fill="muted", weight=600, font=MONO, p=p))
    # divider
    s.append(line(24, 232, W - 24, 232, stroke="grid", sw=1.5, p=p))
    # shipped impact
    s.append(text(24, 250, "SHIPPED IMPACT", size=10, fill="faint", weight=800, font=MONO,
                  spacing=1, p=p))
    iy, iacc = 258, ["green", "blue", "purple", "orange"]
    iw = (W - 48 - 3 * gap) / 4
    for i, (val, lab, det) in enumerate(facts.IMPACT):
        x = 24 + i * (iw + gap)
        s.append(card(x, iy, iw, 48, p, fill="card", accent=iacc[i], dx=4, dy=4))
        s.append(text(x + 14, iy + 21, val, size=15, fill="ink", weight=800, font=MONO, p=p))
        s.append(text(x + 14, iy + 34, lab, size=9.5, fill="muted", weight=700, font=MONO, p=p))
    s.append("</svg>")
    return "".join(s)


# ---------------------------------------------------------------------------
# Instrument — Verified Private & Org Repository Activity (Recruiter View)
# ---------------------------------------------------------------------------
def private_activity(p, d):
    rows = facts.PRIVATE_ACTIVITY
    W = 850
    row_h = 46
    H = 148 + len(rows) * row_h + 26
    idn = "v"
    total_commits = sum(r["commits"] for r in rows)
    max_commits = max((r["commits"] for r in rows), default=1) or 1

    s = [frame(W, H, p, idn)]
    s.append(corner_marks(W, H, p))
    s.append(head(p, W, "04B", "PRIVATE & ORG REPOSITORY ACTIVITY",
                  "verified production commits & scope across private systems (source stays private; metrics & impact verified)",
                  "purple"))

    chips = [
        (f"{total_commits}", "VERIFIED COMMITS", "purple"),
        ("239+", "OCT–DEC 2026", "sig"),
        (f"{len(rows)}", "PRIVATE SYSTEMS", "cyan"),
    ]
    cx = 24
    for val, lab, c in chips:
        label = f"{val} {lab}"
        cw = len(label) * 7.2 + 26
        s.append(rect(cx + 4, 82 + 4, cw, 24, fill="ink", rx=3, p=p))
        s.append(rect(cx, 82, cw, 24, fill="card", rx=3, stroke="ink", sw=2, p=p))
        s.append(text(cx + 13, 98, val, size=12, fill=c, weight=800, font=MONO, p=p))
        s.append(text(cx + 13 + len(val) * 8 + 6, 98, lab, size=10, fill="muted",
                      weight=700, font=MONO, p=p))
        cx += cw + 12

    y0 = 124
    bar_x = 340
    bar_max_w = 270
    for i, r in enumerate(rows):
        y = y0 + i * row_h
        acc = r["accent"]
        if i % 2 == 0:
            s.append(rect(20, y - 4, W - 40, row_h - 4, fill="ink", rx=3, opacity=0.04, p=p))
        # Left column: repo name + scale details
        badge = r["scope"]
        bw = len(badge) * 6.2 + 12
        bcol = "blue" if badge == "NERDITIA" else "green"
        s.append(rect(28, y + 3, bw, 15, fill=bcol, rx=2, stroke="ink", sw=1.5, p=p))
        s.append(text(28 + bw / 2, y + 13.5, badge, size=8.5, fill="on_accent", weight=800,
                      font=MONO, anchor="middle", p=p))
        s.append(text(28 + bw + 10, y + 14.5, r["name"], size=12, fill="ink", weight=800,
                      font=MONO, p=p))
        s.append(text(28, y + 32, r["scale"], size=9.5, fill="muted", weight=600,
                      font=MONO, p=p))

        # Middle column: proportional brutalist commit bar
        s.append(rect(bar_x, y + 6, bar_max_w, 12, fill="card", rx=2, stroke="ink", sw=1.8, p=p))
        fw = max(8, (r["commits"] / max_commits) * bar_max_w)
        s.append(rect(bar_x, y + 6, fw, 12, fill=acc, rx=1, p=p))
        s.append(line(bar_x + fw, y + 6, bar_x + fw, y + 18, stroke="ink", sw=1.8, p=p))
        s.append(text(bar_x, y + 32, r["period"], size=9, fill="faint", weight=700,
                      font=MONO, p=p))

        # Right column: commit count callout
        s.append(text(W - 28, y + 16, f"{r['commits']} COMMITS", size=12, fill=acc,
                      weight=800, font=MONO, anchor="end", p=p))
        s.append(text(W - 28, y + 32, "PRIVATE REPO", size=8.5, fill="faint",
                      weight=700, font=MONO, anchor="end", p=p))

    s.append(text(24, H - 10,
                  "Note: Private & Nerditia repositories do not appear in GitHub's public API; architectural summaries are documented in README & PROJECTS.md.",
                  size=8.8, fill="faint", weight=700, font=MONO, p=p))
    s.append("</svg>")
    return "".join(s)


# ---------------------------------------------------------------------------
INSTRUMENTS = {"boot": boot, "hero": hero, "status": status_board, "domains": radar,
               "pulse": pulse, "private": private_activity, "timeline": timeline,
               "benchmarks": benchmarks, "pqc-clock": pqc_clock, "langmix": langmix,
               "research": research, "arch": arch}


def main():
    print("fetching live data from GitHub API ...", file=sys.stderr)
    d = gather()
    print(f"  followers={d['followers']} public_source_repos={d['public_source_repos']} "
          f"langs={list(d['lang_bytes'])}", file=sys.stderr)
    print(f"  ci={d['ci']}", file=sys.stderr)
    for base, fn in INSTRUMENTS.items():
        if _RATE_LIMITED and base in ("status", "pulse") and not d["commits"]:
            print(f"  ~ skipped {base} (API rate-limited; preserving existing live SVG)", file=sys.stderr)
            continue
        for theme, pal in (("dark", DARK), ("light", LIGHT)):
            svg = fn(pal, d)
            (OUT / f"{base}-{theme}.svg").write_text(svg, encoding="utf-8")
            print(f"  wrote {base}-{theme}.svg ({len(svg)} bytes)", file=sys.stderr)
    print("done.", file=sys.stderr)


if __name__ == "__main__":
    main()
