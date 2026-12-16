#!/usr/bin/env python3
"""
Self-hosted Avengers / Stark-HUD GitHub Profile Dashboard Generator for @abhi5heksah.

Fuses live GitHub REST API telemetry (public repos, followers, languages, CI,
commit ages) + verified production case studies with REAL multi-frame animated
Marvel character scenes, Abhishek's real GitHub profile photo on a swinging
S.H.I.E.L.D. clearance ID card, and holographic Stark HUD instrumentation.

Stdlib only. Falls back cleanly to verified baselines if offline/rate-limited.
"""
import json
import math
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import facts  # noqa: E402
import fonts  # noqa: E402
import marvel_art  # noqa: E402
import media_frames  # noqa: E402

OWNER = facts.OWNER
OUT = Path(__file__).resolve().parent
MEDIA = media_frames.MEDIA
TOKEN = (
    os.environ.get("GH_PROFILE_TOKEN")
    or os.environ.get("GITHUB_TOKEN")
    or os.environ.get("GH_TOKEN")
    or ""
)
FALLBACK_TOKEN = os.environ.get("GITHUB_TOKEN") or ""
NOW = datetime.now(timezone.utc)

# ---------------------------------------------------------------------------
# Color Palettes (Dark Stark-HUD & Light Comic-Blueprint)
# ---------------------------------------------------------------------------
DARK = dict(
    bg="#0b0d13",
    panel_top="#151926",
    panel_bot="#0e111a",
    card="#171b28",
    tile="#1d2233",
    border="#272e42",
    ink="#eef1f7",
    muted="#8b93a7",
    faint="#586075",
    cyan="#00e5ff",
    blue="#4aa8ff",
    red="#e2383f",
    gold="#ffb52e",
    orange="#ff7a1a",
    green="#2fd48a",
    pink="#ff4d94",
    dot_opacity="0.05",
    tile_fill="rgba(255,255,255,0.035)",
    bar_bg="rgba(255,255,255,0.06)",
    shadow_op="0.62",
)

LIGHT = dict(
    bg="#f4f6fb",
    panel_top="#ffffff",
    panel_bot="#edf2fa",
    card="#ffffff",
    tile="#f7f9fe",
    border="#d4dce9",
    ink="#111827",
    muted="#4b5563",
    faint="#9ca3af",
    cyan="#0284c7",
    blue="#2563eb",
    red="#dc2626",
    gold="#d97706",
    orange="#ea580c",
    green="#059669",
    pink="#db2777",
    dot_opacity="0.06",
    tile_fill="rgba(15,23,42,0.035)",
    bar_bg="rgba(15,23,42,0.08)",
    shadow_op="0.18",
)


# ---------------------------------------------------------------------------
# GitHub REST API Client
# ---------------------------------------------------------------------------
_RATE_LIMITED = False


def api(path, params=None, return_headers=False):
    global _RATE_LIMITED, TOKEN
    if _RATE_LIMITED:
        return (None, {}) if return_headers else None
    url = f"https://api.github.com{path}"
    if params:
        from urllib.parse import urlencode
        url += "?" + urlencode(params)

    def _do(tok):
        req = urllib.request.Request(url)
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("User-Agent", "abhi5heksah-marvel-profile")
        if tok:
            req.add_header("Authorization", f"Bearer {tok}")
        with urllib.request.urlopen(req, timeout=20) as r:
            body = json.loads(r.read().decode())
            hdrs = {k.lower(): v for k, v in r.headers.items()}
            return (body, hdrs) if return_headers else body

    try:
        return _do(TOKEN)
    except urllib.error.HTTPError as e:
        if e.code == 401 and TOKEN:
            TOKEN = FALLBACK_TOKEN if FALLBACK_TOKEN != TOKEN else ""
            try:
                return _do(TOKEN)
            except urllib.error.HTTPError as e2:
                if e2.code == 403:
                    _RATE_LIMITED = True
                return (None, {}) if return_headers else None
        if e.code == 403:
            _RATE_LIMITED = True
        return (None, {}) if return_headers else None
    except (urllib.error.URLError, TimeoutError, OSError):
        return (None, {}) if return_headers else None


def graphql(query, variables=None):
    """Run a GitHub GraphQL query when a token is available."""
    if not TOKEN or _RATE_LIMITED:
        return None
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables or {}}).encode("utf-8"),
        method="POST",
    )
    req.add_header("Content-Type", "application/json")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "abhi5heksah-marvel-profile")
    req.add_header("Authorization", f"Bearer {TOKEN}")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            res = json.loads(r.read().decode())
            return res.get("data")
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, OSError):
        return None


def count_commits(owner, repo):
    """Exact repo commit count via Link rel=last header (1 lightweight request)."""
    import re
    body, hdrs = api(f"/repos/{owner}/{repo}/commits", {"per_page": 1}, return_headers=True)
    if not body or not isinstance(body, list):
        return None
    link = hdrs.get("link", "")
    m = re.search(r'[?&]page=(\d+)>;\s*rel="last"', link)
    if m:
        return int(m.group(1))
    return len(body)


def _iso(s):
    return datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)


def rel_age(dt):
    if not dt:
        return "verified"
    secs = max(0, (NOW - dt).total_seconds())
    if secs < 3600:
        return f"{max(int(secs // 60), 1)}m ago"
    if secs < 86400:
        return f"{int(secs // 3600)}h ago"
    days = int(secs // 86400)
    if days < 14:
        return f"{days}d ago"
    if days < 60:
        return f"{days // 7}w ago"
    return f"{days // 30}mo ago"


def gather():
    """Collect live GitHub REST + GraphQL data with verified offline fallbacks."""
    data = {
        "followers": 8,
        "public_repos": 41,
        "stars_total": 0,
        "contributions_year": None,
        "prod_commits_display": f"{facts.PRIVATE_COMMITS_TOTAL}+",
        "mission_commits": {},
        "lang_bytes": {
            "TypeScript": 480000,
            "JavaScript": 210000,
            "Dart": 108000,
            "Python": 85000,
            "CSS": 66000,
            "HTML": 45000,
            "Go": 24000,
        },
        "ci": {},
        "lastcommit": {},
        "stars": {},
        "accessible": {},
        "live": False,
    }
    user = api(f"/users/{OWNER}")
    if user:
        data["live"] = True
        data["followers"] = user.get("followers", data["followers"])
        if user.get("public_repos") is not None:
            data["public_repos"] = user["public_repos"]

    # Check if TOKEN is a user-scoped PAT (e.g. GH_PROFILE_TOKEN) so we can read private/org telemetry too
    auth_user = api("/user") if TOKEN else None
    has_user_pat = bool(auth_user and auth_user.get("login", "").lower() == OWNER.lower())

    if has_user_pat:
        gql = graphql(
            """
            query($login: String!) {
              user(login: $login) {
                followers { totalCount }
                contributionsCollection {
                  totalCommitContributions
                  restrictedContributionsCount
                  contributionCalendar { totalContributions }
                }
              }
            }
            """,
            {"login": OWNER},
        )
        if gql and gql.get("user"):
            u = gql["user"]
            cc = u.get("contributionsCollection") or {}
            total_c = cc.get("contributionCalendar", {}).get("totalContributions")
            if total_c:
                data["contributions_year"] = total_c
                if total_c > facts.PRIVATE_COMMITS_TOTAL:
                    data["prod_commits_display"] = f"{total_c}+"

    repos, page = [], 1
    repo_endpoint = "/user/repos" if has_user_pat else f"/users/{OWNER}/repos"
    repo_params = {"per_page": 100, "affiliation": "owner,organization_member"} if has_user_pat else {"per_page": 100, "type": "owner"}
    while True:
        chunk = api(repo_endpoint, {**repo_params, "page": page})
        if not chunk:
            break
        repos.extend(chunk)
        if len(chunk) < 100:
            break
        page += 1

    if repos:
        non_forks = [r for r in repos if not r.get("fork") and not r.get("private")]
        data["public_repos"] = len(non_forks)
        data["stars_total"] = sum(r.get("stargazers_count", 0) for r in non_forks)
        live_langs = {}
        scan_repos = [r for r in repos if not r.get("fork")] if has_user_pat else non_forks
        pub_sorted = sorted(scan_repos, key=lambda r: r.get("pushed_at") or "", reverse=True)
        for r in pub_sorted[:25]:
            if r.get("language"):
                r_owner = r.get("owner", {}).get("login", OWNER)
                langs = api(f"/repos/{r_owner}/{r['name']}/languages")
                if langs:
                    for k, v in langs.items():
                        live_langs[k] = live_langs.get(k, 0) + v
        if live_langs:
            data["lang_bytes"] = live_langs

    flagship_map = {f["name"]: f for f in facts.FLAGSHIPS}
    for name, f in flagship_map.items():
        if (f.get("org") or f.get("private")) and not has_user_pat:
            data["accessible"][name] = False
            continue
        r_owner = f.get("owner", OWNER)
        meta = api(f"/repos/{r_owner}/{name}")
        if not meta:
            data["accessible"][name] = False
            continue
        data["accessible"][name] = True
        data["stars"][name] = meta.get("stargazers_count", 0)
        if meta.get("pushed_at"):
            data["lastcommit"][name] = _iso(meta["pushed_at"])
        runs = api(f"/repos/{r_owner}/{name}/actions/runs", {"per_page": 5})
        if runs and runs.get("workflow_runs"):
            data["ci"][name] = runs["workflow_runs"][0].get("conclusion")
        cnt = count_commits(r_owner, name)
        if cnt is not None:
            data["mission_commits"][name] = cnt

    return data


# ---------------------------------------------------------------------------
# Shared SVG & SMIL Frame-Animation Helpers
# ---------------------------------------------------------------------------
def esc(s):
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def frame_sequence_svg(seq, x, y, w, h, preserve="xMidYMid slice"):
    """Emit a smooth SMIL discrete-opacity looping sequence of real JPEG frames."""
    frames = seq["frames"]
    dur = seq["dur"]
    n = len(frames)
    if n == 0:
        return ""
    if n == 1:
        return f'<image x="{x}" y="{y}" width="{w}" height="{h}" href="data:image/jpeg;base64,{frames[0]}" preserveAspectRatio="{preserve}"/>'

    out = []
    # Base static fallback frame underneath so frame 0 is always painted
    out.append(
        f'<image x="{x}" y="{y}" width="{w}" height="{h}" href="data:image/jpeg;base64,{frames[0]}" preserveAspectRatio="{preserve}"/>'
    )
    for i in range(1, n):
        t0 = i / n
        t1 = (i + 1) / n
        if i < n - 1:
            anim = (
                f'<animate attributeName="opacity" calcMode="discrete" '
                f'values="0;1;0" keyTimes="0;{t0:.4f};{t1:.4f}" dur="{dur}s" repeatCount="indefinite"/>'
            )
            op = "0"
        else:
            anim = (
                f'<animate attributeName="opacity" calcMode="discrete" '
                f'values="0;1" keyTimes="0;{t0:.4f}" dur="{dur}s" repeatCount="indefinite"/>'
            )
            op = "0"
        out.append(
            f'<g opacity="{op}">{anim}'
            f'<image x="{x}" y="{y}" width="{w}" height="{h}" '
            f'href="data:image/jpeg;base64,{frames[i]}" preserveAspectRatio="{preserve}"/></g>'
        )
    return "".join(out)


def base_styles(extra=""):
    return (
        f"<style>{fonts.FONT_CSS}\n"
        "text{font-family:'JBM',ui-monospace,Menlo,Consolas,monospace}\n"
        ".sg{font-family:'SG','Segoe UI',Helvetica,Arial,sans-serif;font-weight:700}\n"
        ".sgm{font-family:'SGM','Segoe UI',Helvetica,Arial,sans-serif;font-weight:500}\n"
        ".jb{font-family:'JBM',ui-monospace,Menlo,Consolas,monospace}\n"
        ".jbb{font-family:'JBMB',ui-monospace,Menlo,Consolas,monospace;font-weight:700}\n"
        "@keyframes fadeUp{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:translateY(0)}}\n"
        "@keyframes fadeIn{from{opacity:0}to{opacity:1}}\n"
        "@keyframes fadeL{from{opacity:0;transform:translateX(-14px)}to{opacity:1;transform:translateX(0)}}\n"
        "@keyframes spin{to{transform:rotate(360deg)}}\n"
        "@keyframes flt{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}\n"
        "@keyframes gp{0%,100%{opacity:.38}50%{opacity:.85}}\n"
        "@keyframes bl{0%,50%{opacity:1}50.01%,100%{opacity:0}}\n"
        ".fu{animation:fadeUp .7s cubic-bezier(.2,.8,.2,1) both}\n"
        ".fi{animation:fadeIn .7s ease both}\n"
        ".fl{animation:fadeL .7s cubic-bezier(.2,.8,.2,1) both}\n"
        ".float{animation:flt 6.5s ease-in-out infinite}\n"
        ".spin{transform-box:fill-box;transform-origin:center;animation:spin 11s linear infinite}\n"
        ".spin2{transform-box:fill-box;transform-origin:center;animation:spin 16s linear infinite reverse}\n"
        ".glowpulse{animation:gp 3.4s ease-in-out infinite}\n"
        ".blink{animation:bl 1.1s step-end infinite}\n"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important;opacity:1!important;transform:none!important}}\n"
        f"{extra}</style>"
    )


def hud_corners(w, h, color, inset=14, L=20):
    """Stark-HUD targeting corner brackets."""
    return (
        f'<g fill="none" stroke="{color}" stroke-width="1.8" stroke-opacity="0.55" stroke-linecap="square">'
        f'<path d="M{inset} {inset+L}V{inset}H{inset+L}"/>'
        f'<path d="M{w-inset-L} {inset}H{w-inset}V{inset+L}"/>'
        f'<path d="M{inset} {h-inset-L}V{h-inset}H{inset+L}"/>'
        f'<path d="M{w-inset-L} {h-inset}H{w-inset}V{h-inset-L}"/>'
        f'</g>'
    )


def panel_shell(w, h, p, pid, c1="cyan", c2="red"):
    dot_fill = "#ffffff" if p is DARK else "#0f172a"
    return (
        f'<linearGradient id="{pid}p" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{p["panel_top"]}"/><stop offset="1" stop-color="{p["panel_bot"]}"/></linearGradient>'
        f'<linearGradient id="{pid}e" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{p[c1]}" stop-opacity=".65"/>'
        f'<stop offset=".5" stop-color="{p["border"]}"/>'
        f'<stop offset="1" stop-color="{p[c2]}" stop-opacity=".6"/></linearGradient>'
        f'<pattern id="{pid}d" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<circle cx="12" cy="12" r=".9" fill="{dot_fill}" fill-opacity="{p["dot_opacity"]}"/></pattern>'
        f'<filter id="glow" x="-30%" y="-30%" width="160%" height="160%">'
        f'<feGaussianBlur stdDeviation="3" result="b"/>'
        f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
        f'<filter id="blur60" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="60"/></filter>',
        f'<rect width="{w}" height="{h}" rx="24" fill="url(#{pid}p)"/>'
        f'<rect width="{w}" height="{h}" rx="24" fill="url(#{pid}d)"/>'
        f'<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="23.25" fill="none" stroke="url(#{pid}e)" stroke-width="1.5"/>'
        f'{hud_corners(w, h, p[c1])}',
    )


# ---------------------------------------------------------------------------
# 1. J.A.R.V.I.S. // MARK-85 STARK-OS COCKPIT HERO (1280 x 620)
# ---------------------------------------------------------------------------
def build_hero(p, d):
    extra = (
        ".role{opacity:0;animation:role 9.9s cubic-bezier(.2,.8,.2,1) infinite}\n"
        "@keyframes role{0%{opacity:0;transform:translateY(10px)}5%{opacity:1;transform:translateY(0)}"
        "28%{opacity:1;transform:translateY(0)}33%{opacity:0;transform:translateY(-10px)}100%{opacity:0;transform:translateY(-10px)}}\n"
        ".chakra{animation:rise 5s ease-in-out infinite}\n"
        "@keyframes rise{0%{transform:translateY(0);opacity:0}18%{opacity:.85}80%{opacity:.5}100%{transform:translateY(-110px);opacity:0}}\n"
        ".sweepline{animation:swp 4.4s ease-in-out infinite}\n"
        "@keyframes swp{0%{transform:translateX(-140px);opacity:0}20%{opacity:.55}80%{opacity:.55}100%{transform:translateX(560px);opacity:0}}\n"
        "@media (prefers-reduced-motion:reduce){.role-extra{display:none!important}}\n"
    )
    defs_shell, rect_shell = panel_shell(1280, 620, p, "h", "cyan", "red")

    def _chamfer(x, y, w, h, cut=12):
        return (
            f"M{x+cut} {y} H{x+w-cut} L{x+w} {y+cut} V{y+h-cut} "
            f"L{x+w-cut} {y+h} H{x+cut} L{x} {y+h-cut} V{y+cut} Z"
        )

    # Uncropped Tony Stark Mark-50 suit-up placed cleanly inside right Holo-Bay
    vx, vy, vw, vh = 870, 82, 360, 500
    pcx, pcy = 1050, 332
    # Left-of-Name Pilot Biometric Core (Real GitHub Photo)
    avx, avy, avr = 114, 166, 50
    avatar_uri = f"data:image/jpeg;base64,{MEDIA['avatar_b64']}"
    hero_defs = (
        f'<linearGradient id="nameG" x1="0" y1="0" x2="1" y2="0" gradientUnits="objectBoundingBox">'
        f'<stop offset="0" stop-color="{p["cyan"]}"/><stop offset=".5" stop-color="{p["gold"]}"/>'
        f'<stop offset="1" stop-color="{p["red"]}"/>'
        f'<animateTransform attributeName="gradientTransform" type="translate" values="-.25 0;.25 0;-.25 0" dur="7s" repeatCount="indefinite"/>'
        f'</linearGradient>'
        f'<linearGradient id="nameLine" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{p["cyan"]}"/><stop offset=".6" stop-color="{p["gold"]}"/><stop offset="1" stop-color="{p["cyan"]}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="vfadeL" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="#000"/><stop offset=".12" stop-color="#fff"/><stop offset=".90" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
        f'<linearGradient id="vfadeB" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#000"/><stop offset=".02" stop-color="#fff"/><stop offset=".90" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
        f'<mask id="vmaskL" maskUnits="userSpaceOnUse" x="{vx}" y="{vy}" width="{vw}" height="{vh}">'
        f'<rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="url(#vfadeL)"/></mask>'
        f'<mask id="vmaskB" maskUnits="userSpaceOnUse" x="{vx}" y="{vy}" width="{vw}" height="{vh}">'
        f'<rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="url(#vfadeB)"/></mask>'
        f'<radialGradient id="auraC"><stop offset="0" stop-color="{p["cyan"]}" stop-opacity=".26"/><stop offset="1" stop-color="{p["cyan"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="auraR"><stop offset="0" stop-color="{p["red"]}" stop-opacity=".20"/><stop offset="1" stop-color="{p["red"]}" stop-opacity="0"/></radialGradient>'
        f'<clipPath id="cardClip"><rect width="1280" height="620" rx="24"/></clipPath>'
        f'<clipPath id="roleClip"><rect x="52" y="246" width="642" height="52"/></clipPath>'
        f'<clipPath id="pilotClip"><circle cx="{avx}" cy="{avy}" r="{avr}"/></clipPath>'
    )

    roles = [
        ("Full Stack &amp; React Native Architect", p["cyan"], "0s", ""),
        ("Next.js &amp; Expo Mobile Builder", p["gold"], "3.3s", " role-extra"),
        ("Zero-Plaintext Crypto &amp; FinTech", p["red"], "6.6s", " role-extra"),
    ]
    role_svg = "".join(
        f'<g class="role{extra_cls}" style="animation-delay:{delay}">'
        f'<rect x="68" y="260" width="8" height="24" rx="4" fill="{col}" filter="url(#glow)"/>'
        f'<text class="sg" x="88" y="279" font-size="21" fill="{p["ink"]}">{label}</text>'
        f'</g>'
        for label, col, delay, extra_cls in roles
    )

    stats = [
        (str(d["public_repos"]), "PUBLIC REPOS", p["cyan"], "01"),
        (d["prod_commits_display"], "COMMITS (LIVE)" if d["contributions_year"] else "PROD COMMITS", p["gold"], "02"),
        (str(len(facts.FLAGSHIPS)), "FLAGSHIPS", p["red"], "03"),
        ("OPEN TO", "COLLAB", p["green"], "04"),
    ]
    pills = []
    px = 52
    for idx, (val, lbl, col, num) in enumerate(stats):
        w, h = 150, 92
        pd = _chamfer(px, 388, w, h, 11)
        pills.append(
            f'<g class="fu" style="animation-delay:{0.45 + idx*0.09:.2f}s">'
            f'<path d="{pd}" fill="{p["tile_fill"]}" stroke="{col}" stroke-opacity=".42" stroke-width="1.2"/>'
            f'<rect x="{px+14}" y="399" width="24" height="3" rx="1.5" fill="{col}"/>'
            f'<text class="jb" x="{px+w-14}" y="405" font-size="8.5" fill="{p["faint"]}" text-anchor="end">{num}</text>'
            f'<text class="sg" x="{px+14}" y="438" font-size="25" fill="{p["ink"]}">{esc(val)}</text>'
            f'<text class="jb" x="{px+14}" y="462" font-size="9.2" fill="{p["muted"]}" letter-spacing="1.2">{esc(lbl)}</text>'
            f'</g>'
        )
        px += w + 14

    # 3 Suit Callouts Tethered to Tony Stark's Armor (x=714..848)
    callouts = [
        (714, 152, "ARC CORE · 99.8%", p["cyan"], 940, 182),
        (714, 310, "NANOTECH · ARMED", p["gold"], 910, 326),
        (714, 468, "UPTIME · 24/7 PROD", p["green"], 930, 452),
    ]
    callout_svgs = []
    for cx, cy, clbl, ccol, tx, ty in callouts:
        cd = _chamfer(cx, cy, 134, 28, 7)
        callout_svgs.append(
            f'<path d="M{cx+134} {cy+14} L{tx-24} {cy+14} L{tx} {ty}" fill="none" stroke="{ccol}" stroke-opacity=".55" stroke-width="1.3"/>'
            f'<circle cx="{tx}" cy="{ty}" r="3.5" fill="{ccol}" filter="url(#glow)"/>'
            f'<path d="{cd}" fill="{p["card"]}" fill-opacity=".86" stroke="{ccol}" stroke-opacity=".5"/>'
            f'<circle cx="{cx+12}" cy="{cy+14}" r="3" fill="{ccol}"/>'
            f'<text class="jbb" x="{cx+22}" y="{cy+18}" font-size="8.4" fill="{p["ink"]}" letter-spacing="0.6">{esc(clbl)}</text>'
        )

    # J.A.R.V.I.S. Biometric Pilot Photo Core (Directly Left of Name)
    pilot_node = (
        f'<g class="fi" style="animation-delay:.18s">'
        # Rotating Outer JARVIS HUD Rings
        f'<circle cx="{avx}" cy="{avy}" r="63" fill="none" stroke="{p["cyan"]}" stroke-width="1.1" stroke-opacity=".5" stroke-dasharray="10 7 3 7" class="spin2"/>'
        f'<circle cx="{avx}" cy="{avy}" r="56" fill="none" stroke="{p["gold"]}" stroke-width="1.4" stroke-opacity=".68" stroke-dasharray="22 12" class="spin"/>'
        f'<circle cx="{avx}" cy="{avy}" r="{avr+2}" fill="{p["card"]}" stroke="{p["cyan"]}" stroke-width="2" filter="url(#glow)"/>'
        # Real GitHub Profile Photo inside Circular Biometric Clip
        f'<g clip-path="url(#pilotClip)">'
        f'<image x="{avx-avr}" y="{avy-avr-3}" width="{avr*2}" height="{avr*2+12}" href="{avatar_uri}" preserveAspectRatio="xMidYMid slice"/>'
        f'</g>'
        f'<circle cx="{avx}" cy="{avy}" r="{avr}" fill="none" stroke="{p["cyan"]}" stroke-opacity=".75" stroke-width="1.6"/>'
        # Live green verified dot on ring
        f'<circle cx="{avx+36}" cy="{avy+36}" r="7" fill="{p["card"]}"/>'
        f'<circle cx="{avx+36}" cy="{avy+36}" r="4.5" fill="{p["green"]}"><animate attributeName="opacity" values="1;.3;1" dur="1.6s" repeatCount="indefinite"/></circle>'
        # Neural Link connector from Photo Ring to Name Identity Block
        f'<line x1="{avx+63}" y1="{avy}" x2="194" y2="{avy}" stroke="{p["cyan"]}" stroke-opacity=".45" stroke-width="1.4" stroke-dasharray="4 3"/>'
        f'</g>'
    )

    # Top Header Infinity LEDs
    led_svgs = "".join(
        f'<circle cx="{680 + i*16}" cy="54" r="3.5" fill="{lcol}" opacity="0.85">'
        f'<animate attributeName="opacity" values="0.3;1;0.3" dur="2.2s" begin="{i*0.3:.1f}s" repeatCount="indefinite"/></circle>'
        for i, lcol in enumerate([p["cyan"], p["gold"], p["red"], p["pink"], p["green"], p["orange"]])
    )

    particles = "".join(
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col}" class="chakra" style="animation-delay:{dl}"/>'
        for cx, cy, r, col, dl in [
            (890, 520, 2.5, p["cyan"], "0s"),
            (960, 540, 3.0, p["gold"], "1.1s"),
            (1160, 510, 2.2, p["cyan"], "2.3s"),
            (1200, 490, 2.8, p["red"], "0.7s"),
            (1020, 545, 2.0, p["gold"], "3.1s"),
        ]
    )

    video_block = frame_sequence_svg(MEDIA["hero_im"], vx, vy, vw, vh, preserve="xMidYMid meet")
    holo_bay_d = _chamfer(854, 82, 386, 504, 22)
    role_box_d = _chamfer(52, 246, 642, 52, 12)
    quote_box_d = _chamfer(52, 504, 642, 62, 14)

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 620" width="1280" height="620" '
        f'role="img" aria-label="Abhishek Kumar Sah — J.A.R.V.I.S. Mark-85 Cockpit Hero">'
        f'<title>Abhishek Kumar Sah — Full Stack &amp; React Native Developer</title>'
        f'<defs>{base_styles(extra)}{defs_shell}{hero_defs}</defs>'
        f'<g clip-path="url(#cardClip)">'
        f'{rect_shell}'
        f'<g filter="url(#blur60)">'
        f'<circle cx="230" cy="180" r="210" fill="url(#auraR)"/>'
        f'<circle cx="1050" cy="332" r="230" fill="url(#auraC)"/>'
        f'</g>'
        f'{marvel_art.avengers_crest(330, 340, scale=1.65, color=p["cyan"], opacity="0.04")}'
        # Subtle Cockpit Perspective Horizon Lines
        f'<line x1="20" y1="84" x2="1260" y2="84" stroke="{p["border"]}" stroke-opacity=".55" stroke-width="1"/>'
        f'<line x1="52" y1="588" x2="830" y2="588" stroke="{p["border"]}" stroke-opacity=".45" stroke-width="1"/>'
        # Right Holo-Bay Container + Targeting Rings + Uncropped Mark-50 Suit-Up
        f'<path d="{holo_bay_d}" fill="{p["tile_fill"]}" stroke="{p["cyan"]}" stroke-opacity=".35" stroke-width="1.3"/>'
        f'<g opacity="0.52">'
        f'<circle cx="{pcx}" cy="{pcy}" r="204" fill="none" stroke="{p["cyan"]}" stroke-width="1.1" stroke-dasharray="16 10 4 10" class="spin2"/>'
        f'<circle cx="{pcx}" cy="{pcy}" r="176" fill="none" stroke="{p["gold"]}" stroke-width="1.2" stroke-dasharray="36 22" class="spin"/>'
        f'</g>'
        f'<g mask="url(#vmaskL)"><g mask="url(#vmaskB)">{video_block}</g></g>'
        f'{particles}'
        f'{pilot_node}'
        f'{"".join(callout_svgs)}'
        # Top Cockpit Bar
        f'<g class="fi">'
        f'<rect x="52" y="34" width="520" height="36" rx="10" fill="{p["tile_fill"]}" stroke="{p["border"]}"/>'
        f'<circle cx="72" cy="52" r="5" fill="{p["red"]}"/>'
        f'<circle cx="90" cy="52" r="5" fill="{p["gold"]}"/>'
        f'<circle cx="108" cy="52" r="5" fill="{p["green"]}"/>'
        f'<text class="jb" x="128" y="56" font-size="12" fill="{p["muted"]}">jarvis@stark-tower:~$ summon --avenger abhi5heksah</text>'
        f'<rect x="514" y="44" width="7" height="15" fill="{p["cyan"]}" class="blink"/>'
        f'{led_svgs}'
        f'<rect x="1032" y="36" width="206" height="32" rx="16" fill="{p["card"]}" fill-opacity=".86" stroke="{p["cyan"]}" stroke-opacity=".48"/>'
        f'<circle cx="1050" cy="52" r="4.5" fill="{p["green"]}"><animate attributeName="opacity" values="1;.25;1" dur="1.7s" repeatCount="indefinite"/></circle>'
        f'<text class="jbb" x="1142" y="56" font-size="10" fill="{p["cyan"]}" text-anchor="middle" letter-spacing="1.2">MARK-85 &#183; ONLINE</text>'
        f'</g>'
        # Left Identity Core (Positioned cleanly to the right of the Pilot Photo Core)
        f'<rect x="196" y="106" width="290" height="24" rx="12" fill="{p["cyan"]}" fill-opacity=".10" stroke="{p["cyan"]}" stroke-opacity=".4"/>'
        f'<text class="jbb" x="341" y="122" font-size="9.2" fill="{p["cyan"]}" text-anchor="middle" letter-spacing="1.4">STARK INDUSTRIES &#183; ARCHITECT</text>'
        f'<text class="sgm fu" x="196" y="156" font-size="20" fill="{p["muted"]}" style="animation-delay:.12s">Hi, I&#39;m</text>'
        f'<text class="sg fu" x="196" y="206" font-size="46" fill="url(#nameG)" letter-spacing="-0.8" style="animation-delay:.2s">Abhishek Kumar Sah</text>'
        f'<rect x="196" y="220" width="440" height="2.5" rx="1.2" fill="url(#nameLine)"/>'
        # Chamfered Cycling Role Scanner Pod
        f'<path d="{role_box_d}" fill="{p["tile_fill"]}" stroke="{p["border"]}" stroke-width="1.2"/>'
        f'<g clip-path="url(#roleClip)">'
        f'<rect x="52" y="246" width="110" height="52" fill="{p["cyan"]}" fill-opacity=".07" class="sweepline"/>'
        f'{role_svg}'
        f'</g>'
        # Mission Summary
        f'<text class="sgm fu" x="52" y="332" font-size="15" fill="{p["muted"]}" style="animation-delay:.4s">Architecting multi-portal Next.js systems, Expo mobile apps &amp;</text>'
        f'<text class="sgm fu" x="52" y="356" font-size="15" fill="{p["muted"]}" style="animation-delay:.45s">zero-plaintext FinTech &amp; HealthTech &#8212; built to survive load.</text>'
        # 4 Chamfered Stat Pods
        f'{"".join(pills)}'
        # Bottom Stark Arc-Reactor Quote Dock
        f'<path d="{quote_box_d}" fill="{p["tile_fill"]}" stroke="{p["gold"]}" stroke-opacity=".35" stroke-width="1.2"/>'
        f'{marvel_art.arc_reactor(86, 535, r=18, p=p, spin=True)}'
        f'<text class="jbb" x="116" y="531" font-size="9.5" fill="{p["gold"]}" letter-spacing="1.4">STARK PROTOCOL &#183; NOIDA, INDIA</text>'
        f'<text class="sgm" x="116" y="551" font-size="13.5" fill="{p["ink"]}">&#8220;I don&#39;t just ship UI. I armor the entire stack.&#8221;</text>'
        f'</g></svg>'
    )


# ---------------------------------------------------------------------------
# 2. AVENGERS TRINITY CITADEL & WORTHY SHIELD-GATE (1280 x 640)
# ---------------------------------------------------------------------------
def build_protocol(p, d):
    extra = (
        ".ecg{stroke-dasharray:520;stroke-dashoffset:520;animation:ecg 3.6s linear infinite}\n"
        "@keyframes ecg{0%{stroke-dashoffset:520;opacity:.35}50%{opacity:1}100%{stroke-dashoffset:0;opacity:.35}}\n"
        ".shock{transform-box:fill-box;transform-origin:center;animation:shk 2.8s ease-out infinite}\n"
        "@keyframes shk{0%{transform:scale(.85);opacity:.8}100%{transform:scale(1.45);opacity:0}}\n"
    )
    defs_shell, rect_shell = panel_shell(1280, 640, p, "ap", "red", "cyan")

    vx, vy, vw, vh = 48, 140, 498, 280
    proto_defs = (
        f'<linearGradient id="artF" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="#000"/><stop offset=".06" stop-color="#fff"/><stop offset=".94" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
        f'<linearGradient id="artFB" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#000"/><stop offset=".05" stop-color="#fff"/><stop offset=".95" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
        f'<mask id="amL" maskUnits="userSpaceOnUse" x="{vx}" y="{vy}" width="{vw}" height="{vh}">'
        f'<rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" rx="16" fill="url(#artF)"/></mask>'
        f'<mask id="amB" maskUnits="userSpaceOnUse" x="{vx}" y="{vy}" width="{vw}" height="{vh}">'
        f'<rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" rx="16" fill="url(#artFB)"/></mask>'
        f'<radialGradient id="warmP"><stop offset="0" stop-color="{p["blue"]}" stop-opacity=".30"/><stop offset="1" stop-color="{p["blue"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="warmR"><stop offset="0" stop-color="{p["red"]}" stop-opacity=".22"/><stop offset="1" stop-color="{p["red"]}" stop-opacity="0"/></radialGradient>'
    )

    def _chamfer(x, y, w, h, cut=16):
        return (
            f"M{x+cut} {y} H{x+w-cut} L{x+w} {y+cut} V{y+h-cut} "
            f"L{x+w-cut} {y+h} H{x+cut} L{x} {y+h-cut} V{y+cut} Z"
        )

    cap_anim = frame_sequence_svg(MEDIA["protocol_cap"], vx, vy, vw, vh, preserve="xMidYMid meet")
    gate_d = _chamfer(42, 118, 510, 316, 18)
    mon_d = _chamfer(42, 450, 510, 148, 14)

    # Animated Mjolnir Lightning Bolts crackling around the Shield-Gate
    bolts = (
        f'<path d="M58 148 L84 176 L70 184 L98 214" fill="none" stroke="{p["cyan"]}" stroke-width="2" stroke-linecap="round" filter="url(#glow)">'
        f'<animate attributeName="opacity" values=".2;1;.3;.9;.2" dur="2.1s" repeatCount="indefinite"/></path>'
        f'<path d="M538 148 L512 178 L526 186 L496 218" fill="none" stroke="{p["blue"]}" stroke-width="2" stroke-linecap="round" filter="url(#glow)">'
        f'<animate attributeName="opacity" values=".9;.2;1;.3;.9" dur="2.4s" repeatCount="indefinite"/></path>'
    )

    # 3 Live Stat Pills inside Bottom-Left Resilience Monitor
    stat_pills = []
    for i, (val, lbl, col) in enumerate([
        (f"{d['public_repos']} REPOS", "PUBLIC", p["cyan"]),
        (f"{d['prod_commits_display']}", "COMMITS", p["gold"]),
        (f"{d['followers']} FOLLOWERS", "NETWORK", p["green"]),
    ]):
        sx = 56 + i * 164
        stat_pills.append(
            f'<rect x="{sx}" y="544" width="154" height="38" rx="10" fill="{p["card"]}" fill-opacity=".86" stroke="{col}" stroke-opacity=".38"/>'
            f'<circle cx="{sx+14}" cy="563" r="3.5" fill="{col}"/>'
            f'<text class="jbb" x="{sx+25}" y="560" font-size="11" fill="{p["ink"]}">{esc(val)}</text>'
            f'<text class="jb" x="{sx+25}" y="574" font-size="8" fill="{p["muted"]}" letter-spacing="1">{esc(lbl)}</text>'
        )

    # 3 Curved Energy Conduits from Shield-Gate (x=552) to 3 Citadels (x=608)
    conduits = []
    for idx, (cy_target, ccol) in enumerate([(192, p["cyan"]), (358, p["red"]), (524, p["green"])]):
        path_d = f"M 552 276 C 584 276, 578 {cy_target}, 608 {cy_target}"
        conduits.append(
            f'<path d="{path_d}" fill="none" stroke="{ccol}" stroke-opacity=".42" stroke-width="2.2" stroke-dasharray="6 4"/>'
            f'<circle r="4.5" fill="{ccol}" filter="url(#glow)">'
            f'<animateMotion dur="{2.1 + idx*0.4:.1f}s" repeatCount="indefinite" path="{path_d}"/></circle>'
        )

    # 3 Monumental Chamfered Hero Protocol Citadels on Right (x=608..1238)
    citadel_specs = [
        dict(
            hero="IRON MAN", code="MARK-85 FULL STACK", acc="cyan", pct=96,
            title="Multi-Portal Web & Mobile Architecture",
            desc="Next.js, React, Expo & React Native systems shipped to production",
            tags=["MULTI-PORTAL UI", "NATIVE EXPO", "EDGE & SSR"],
            emblem=lambda cx, cy: marvel_art.arc_reactor(cx, cy, r=32, p=p, spin=True),
        ),
        dict(
            hero="CAPTAIN AMERICA", code="VIBRANIUM CRYPTO SHIELD", acc="red", pct=98,
            title="Zero-Plaintext Security & Auth",
            desc="AES-256-GCM (AAD), HMAC blind indexing, Verhoeff & TOTP 2FA",
            tags=["AES-256-GCM AAD", "BLIND INDEX", "RFC 6238 TOTP"],
            emblem=lambda cx, cy: f'<g class="spin2">{marvel_art.captain_shield(cx, cy, r=32, p=p)}</g>',
        ),
        dict(
            hero="HULK", code="GAMMA DB CONCURRENCY", acc="green", pct=95,
            title="Unbreakable Data & Ledger Integrity",
            desc="PostgreSQL btree_gist exclusions, advisory locks & PayU ledgers",
            tags=["BTREE_GIST LOCKS", "FOR UPDATE", "DOUBLE-ENTRY"],
            emblem=lambda cx, cy: (
                f'<g transform="translate({cx},{cy})">'
                f'<circle cx="0" cy="0" r="32" fill="none" stroke="{p["green"]}" stroke-width="1.5" class="shock"/>'
                f'</g>{marvel_art.hulk_gamma(cx, cy, scale=0.58, p=p)}'
            ),
        ),
    ]

    citadels = []
    for idx, cs in enumerate(citadel_specs):
        col = p[cs["acc"]]
        cx_box, cy_box, cw_box, ch_box = 608, 118 + idx * 166, 630, 148
        cd = _chamfer(cx_box, cy_box, cw_box, ch_box, 16)
        em_cx, em_cy = cx_box + 56, cy_box + 74
        delay = f"{0.22 + idx * 0.14:.2f}s"
        scan_begin = f"{idx * 2.0:.1f}s"

        tag_svgs = []
        for ti, tg in enumerate(cs["tags"]):
            tx = cx_box + 112 + ti * 144
            tag_svgs.append(
                f'<rect x="{tx}" y="{cy_box+108}" width="136" height="24" rx="7" fill="{col}" fill-opacity=".11" stroke="{col}" stroke-opacity=".38"/>'
                f'<text class="jbb" x="{tx+68}" y="{cy_box+124}" font-size="8.6" fill="{col}" text-anchor="middle" letter-spacing="0.7">{esc(tg)}</text>'
            )

        citadels.append(
            f'<g class="fl" style="animation-delay:{delay}">'
            f'<path d="{cd}" fill="{p["tile_fill"]}" stroke="{col}" stroke-opacity=".35" stroke-width="1.2"/>'
            f'<path d="{cd}" fill="none" stroke="{col}" stroke-width="2" stroke-opacity="0">'
            f'<animate attributeName="stroke-opacity" values="0;.9;0;0" keyTimes="0;.10;.28;1" dur="6s" begin="{scan_begin}" repeatCount="indefinite"/>'
            f'</path>'
            f'<rect x="{cx_box+2}" y="{cy_box+20}" width="4" height="{ch_box-40}" rx="2" fill="{col}"/>'
            # Hero Animated Emblem Socket
            f'<circle cx="{em_cx}" cy="{em_cy}" r="42" fill="{col}" fill-opacity=".07" stroke="{col}" stroke-opacity=".28" stroke-dasharray="4 4"/>'
            f'{cs["emblem"](em_cx, em_cy)}'
            # Copy & Blueprint Tags
            f'<text class="jbb" x="{cx_box+112}" y="{cy_box+32}" font-size="10" fill="{col}" letter-spacing="1.4">{esc(cs["hero"])} &#183; {esc(cs["code"])}</text>'
            f'<text class="sg" x="{cx_box+112}" y="{cy_box+60}" font-size="19" fill="{p["ink"]}">{esc(cs["title"])}</text>'
            f'<text class="jb" x="{cx_box+112}" y="{cy_box+86}" font-size="11.5" fill="{p["muted"]}">{esc(cs["desc"])}</text>'
            f'{"".join(tag_svgs)}'
            # Top-right Power Readiness Pill
            f'<rect x="{cx_box+cw_box-88}" y="{cy_box+18}" width="68" height="24" rx="12" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-opacity=".48"/>'
            f'<text class="jbb" x="{cx_box+cw_box-54}" y="{cy_box+34}" font-size="9.5" fill="{col}" text-anchor="middle">{cs["pct"]}%</text>'
            f'</g>'
        )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 640" width="1280" height="640" '
        f'role="img" aria-label="Avengers Trinity Citadel — Systems That Never Break">'
        f'<title>My Avengers Protocol — Assemble Systems That Never Break</title>'
        f'<defs>{base_styles(extra)}{defs_shell}{proto_defs}</defs>'
        f'{rect_shell}'
        f'<circle cx="290" cy="270" r="230" fill="url(#warmP)" filter="url(#blur60)"/>'
        f'<circle cx="960" cy="340" r="240" fill="url(#warmR)" filter="url(#blur60)"/>'
        # Header
        f'<g class="fu" style="animation-delay:.1s">'
        f'<text class="jbb" x="42" y="54" font-size="12" fill="{p["red"]}" letter-spacing="2.1">// AVENGERS TRINITY CITADEL &#183; PROTOCOL</text>'
        f'<text class="sg" x="42" y="92" font-size="28" fill="{p["ink"]}" letter-spacing="-.4">Assemble systems that never break</text>'
        f'<rect x="974" y="64" width="264" height="30" rx="15" fill="{p["red"]}" fill-opacity=".10" stroke="{p["red"]}" stroke-opacity=".45"/>'
        f'<circle cx="992" cy="79" r="4" fill="{p["red"]}"><animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></circle>'
        f'<text class="jbb" x="1112" y="83" font-size="9.8" fill="{p["red"]}" text-anchor="middle" letter-spacing="1.1">TRINITY DEFENSE // ZERO-FAIL</text>'
        f'</g>'
        # Left Worthy Shield-Gate (Uncropped Real Cap x Mjolnir Video + Lightning)
        f'<path d="{gate_d}" fill="{p["tile_fill"]}" stroke="{p["cyan"]}" stroke-opacity=".42" stroke-width="1.4"/>'
        f'<g mask="url(#amL)"><g mask="url(#amB)">{cap_anim}</g></g>'
        f'{bolts}'
        f'<rect x="58" y="128" width="246" height="22" rx="11" fill="#0b0d13" fill-opacity=".8" stroke="{p["cyan"]}" stroke-opacity=".48"/>'
        f'<text class="jbb" x="181" y="143" font-size="8.8" fill="{p["cyan"]}" text-anchor="middle" letter-spacing="1.1">CAPTAIN &#215; MJOLNIR &#183; WORTHY</text>'
        # Bottom-Left Stark Resilience ECG Monitor
        f'<path d="{mon_d}" fill="{p["tile_fill"]}" stroke="{p["border"]}" stroke-width="1.2"/>'
        f'<text class="jbb" x="58" y="476" font-size="10" fill="{p["cyan"]}" letter-spacing="1.4">RESILIENCE HEARTBEAT &#183; 99.98% INTEGRITY</text>'
        f'<text class="jbb" x="536" y="476" font-size="9.5" fill="{p["green"]}" text-anchor="end">NERDITIA PROD</text>'
        f'<path d="M58 514 H168 L184 494 L198 532 L214 486 L228 526 L242 514 H338 L354 498 L368 528 L382 492 L396 522 L410 514 H536" '
        f'fill="none" stroke="{p["green"]}" stroke-opacity=".22" stroke-width="2"/>'
        f'<path class="ecg" d="M58 514 H168 L184 494 L198 532 L214 486 L228 526 L242 514 H338 L354 498 L368 528 L382 492 L396 522 L410 514 H536" '
        f'fill="none" stroke="{p["cyan"]}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)"/>'
        f'{"".join(stat_pills)}'
        # Curved Energy Conduits
        f'{"".join(conduits)}'
        # Right 3 Monumental Citadels
        f'{"".join(citadels)}'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# 3. STARK MARK-85 NANO-MATRIX & 6 CHAMFERED HERO VAULTS (1280 x 640)
# ---------------------------------------------------------------------------
def build_arsenal(p):
    extra = (
        ".chip{animation:pop .55s cubic-bezier(.2,.8,.3,1.25) both}\n"
        "@keyframes pop{0%{opacity:0;transform:translateY(10px) scale(.9)}70%{opacity:1;transform:translateY(-2px) scale(1.02)}100%{opacity:1;transform:translateY(0) scale(1)}}\n"
        ".beam{animation:flick 4.2s ease-in-out infinite}\n"
        "@keyframes flick{0%,100%{opacity:.55}18%{opacity:.82}34%{opacity:.46}56%{opacity:.86}78%{opacity:.60}}\n"
        ".dust{animation:drift 6.5s linear infinite}\n"
        "@keyframes drift{0%{transform:translate(0,0);opacity:0}18%{opacity:.8}85%{opacity:.55}100%{transform:translate(52px,-28px);opacity:0}}\n"
    )
    defs_shell, rect_shell = panel_shell(1280, 640, p, "ar", "gold", "cyan")
    ar_defs = (
        f'<linearGradient id="beamG" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="#ffe9b0" stop-opacity=".88"/>'
        f'<stop offset=".20" stop-color="{p["cyan"]}" stop-opacity=".30"/>'
        f'<stop offset="1" stop-color="{p["cyan"]}" stop-opacity=".02"/></linearGradient>'
        f'<linearGradient id="artM_L" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="#000"/><stop offset=".06" stop-color="#fff"/><stop offset=".80" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
        f'<linearGradient id="artM_B" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#000"/><stop offset=".06" stop-color="#fff"/><stop offset=".94" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
        f'<mask id="arMaskL" maskUnits="userSpaceOnUse" x="46" y="126" width="384" height="160">'
        f'<rect x="46" y="126" width="384" height="160" fill="url(#artM_L)"/></mask>'
        f'<mask id="arMaskB" maskUnits="userSpaceOnUse" x="46" y="126" width="384" height="160">'
        f'<rect x="46" y="126" width="384" height="160" fill="url(#artM_B)"/></mask>'
        f'<linearGradient id="rkF" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#000"/><stop offset=".04" stop-color="#fff"/><stop offset=".92" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
        f'<mask id="rkMask" maskUnits="userSpaceOnUse" x="54" y="330" width="146" height="190">'
        f'<rect x="54" y="330" width="146" height="190" rx="12" fill="url(#rkF)"/></mask>'
        f'<radialGradient id="repCore"><stop offset="0" stop-color="#fff6d8" stop-opacity=".95"/>'
        f'<stop offset=".35" stop-color="{p["cyan"]}" stop-opacity=".55"/><stop offset="1" stop-color="{p["cyan"]}" stop-opacity="0"/></radialGradient>'
        f'<filter id="softb" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="16"/></filter>'
    )

    def _chamfer(x, y, w, h, cut=14):
        return (
            f"M{x+cut} {y} H{x+w-cut} L{x+w} {y+cut} V{y+h-cut} "
            f"L{x+w-cut} {y+h} H{x+cut} L{x} {y+h-cut} V{y+cut} Z"
        )

    # 6 Hero Armory Vaults (2 cols x 3 rows on right side: x=464..1240, y=114..600)
    vaults = [
        ("01 // IRON MAN", "WEB & COMPILER", "cyan", 96,
         '<circle cx="0" cy="0" r="8" fill="none" stroke="C" stroke-width="1.7"/><polygon points="0,-5 4.5,3.5 -4.5,3.5" fill="C"/>',
         [("TypeScript", "CORE", 96), ("Next.js", "SSR/APP", 95), ("React", "UI COMP", 96)]),
        ("02 // ROCKET", "MOBILE & STORAGE", "orange", 90,
         '<path d="M-7-4l-2-5 5 3h8l5-3-2 5c1 5-2 9-7 11-5-2-8-6-7-11z" fill="none" stroke="C" stroke-width="1.6"/><circle cx="-3" cy="1" r="1.5" fill="C"/><circle cx="3" cy="1" r="1.5" fill="C"/>',
         [("React Native", "NATIVE", 91), ("Expo", "SDK/OTA", 92), ("MinIO S3", "BUCKETS", 89)]),
        ("03 // THOR", "BACKEND & CACHE", "blue", 94,
         '<path d="M2-9l-6 9h5l-3 9 8-10h-5z" fill="C"/>',
         [("NestJS", "MODULES", 93), ("Express", "APIS", 95), ("Redis", "STREAMS", 90)]),
        ("04 // HULK", "DATA & DEVOPS", "green", 95,
         '<rect x="-7" y="-7" width="14" height="14" rx="3" fill="none" stroke="C" stroke-width="1.7"/><path d="M-4 0h8M0-4v8" stroke="C" stroke-width="1.8" stroke-linecap="round"/>',
         [("PostgreSQL", "GiST/DB", 96), ("Prisma", "DECIMAL", 94), ("Docker / CI", "DEPLOY", 88)]),
        ("05 // CAPTAIN", "SHIELD & LEDGER", "red", 98,
         '<circle cx="0" cy="0" r="8.5" fill="none" stroke="C" stroke-width="1.6"/><circle cx="0" cy="0" r="4.5" fill="none" stroke="C" stroke-width="1.4"/><circle cx="0" cy="0" r="1.8" fill="C"/>',
         [("AES-256-GCM", "CRYPTO", 98), ("PayU Ledger", "WALLET", 95), ("HMAC / TOTP", "2FA/KYC", 96)]),
        ("06 // WANDA × STRANGE", "CREATIVE & AI", "pink", 92,
         '<polygon points="0,-9 8,-4.5 8,4.5 0,9 -8,4.5 -8,-4.5" fill="none" stroke="C" stroke-width="1.6"/><circle cx="0" cy="0" r="3" fill="C"/>',
         [("Tailwind CSS", "DESIGN", 96), ("Three.js", "3D/R3F", 88), ("Audio & AI", "SYNTH/LLM", 91)]),
    ]

    # Repulsor Energy Tendrils branching from Iron Man's palm (366, 204) to the 3 vault rows
    tendrils = []
    for idx, (ty, tcol) in enumerate([(189, p["cyan"]), (357, p["gold"]), (525, p["pink"])]):
        path_d = f"M 366 204 C 428 204, 424 {ty}, 464 {ty}"
        tendrils.append(
            f'<path d="{path_d}" fill="none" stroke="{tcol}" stroke-opacity=".38" stroke-width="2" stroke-dasharray="6 4"/>'
            f'<circle r="4" fill="{tcol}" filter="url(#glow)">'
            f'<animateMotion dur="{2.0 + idx*0.45:.1f}s" repeatCount="indefinite" path="{path_d}"/></circle>'
        )

    vault_svgs = []
    r_mini = 8.5
    c_mini = 2 * math.pi * r_mini
    for idx, (hero_lbl, div_lbl, acc, pwr, ico_tpl, items) in enumerate(vaults):
        col = p[acc]
        row, cidx = divmod(idx, 2)
        vx = 464 + cidx * 396
        vy = 114 + row * 168
        vw, vh = 380, 150
        vault_d = _chamfer(vx, vy, vw, vh, 14)
        delay = f"{0.18 + idx * 0.08:.2f}s"
        ripple_begin = f"{idx * 1.15:.2f}s"

        # Left Hero Hexagon Icon Socket inside Vault Header
        hx, hy = vx + 30, vy + 31
        hex_pts = " ".join(
            f"{hx + 16*math.cos(math.radians(60*k + 30)):.1f},{hy + 16*math.sin(math.radians(60*k + 30)):.1f}"
            for k in range(6)
        )
        ico = ico_tpl.replace("C", col)

        # 3 Chamfered Tech Pods inside the Vault
        chip_svgs = []
        for ci, (tname, ttag, pct) in enumerate(items):
            cx = vx + 16 + ci * 118
            cy = vy + 64
            cw, ch = 112, 70
            cd = _chamfer(cx, cy, cw, ch, 9)
            fsize = "11.5" if len(tname) >= 11 else "12.5"
            dash_m = round(c_mini * (pct / 100.0), 1)
            gx, gy = cx + cw - 17, cy + 18
            chip_svgs.append(
                f'<path d="{cd}" fill="{p["card"]}" fill-opacity=".88" stroke="{col}" stroke-opacity=".38" stroke-width="1.1"/>'
                f'<circle cx="{cx+12}" cy="{cy+16}" r="3" fill="{col}" filter="url(#glow)"/>'
                f'<text class="jb" x="{cx+20}" y="{cy+19}" font-size="7.8" fill="{p["muted"]}" letter-spacing="0.5">{esc(ttag)}</text>'
                # Mini Radial Readiness Ring in top-right of each chip
                f'<circle cx="{gx}" cy="{gy}" r="{r_mini}" fill="none" stroke="{p["bar_bg"]}" stroke-width="2.4"/>'
                f'<circle cx="{gx}" cy="{gy}" r="{r_mini}" fill="none" stroke="{col}" stroke-width="2.4" stroke-linecap="round" '
                f'stroke-dasharray="{dash_m} {c_mini:.1f}" transform="rotate(-90 {gx} {gy})"/>'
                f'<text class="sg" x="{cx+10}" y="{cy+44}" font-size="{fsize}" fill="{p["ink"]}">{esc(tname)}</text>'
                f'<rect x="{cx+10}" y="{cy+56}" width="{cw-20}" height="3" rx="1.5" fill="{col}" fill-opacity=".55"/>'
            )

        vault_svgs.append(
            f'<g class="chip" style="animation-delay:{delay}">'
            f'<path d="{vault_d}" fill="{p["tile_fill"]}" stroke="{col}" stroke-opacity=".32" stroke-width="1.2"/>'
            f'<path d="{vault_d}" fill="none" stroke="{col}" stroke-width="1.8" stroke-opacity="0">'
            f'<animate attributeName="stroke-opacity" values="0;.85;0;0" keyTimes="0;.08;.24;1" dur="6.9s" begin="{ripple_begin}" repeatCount="indefinite"/>'
            f'</path>'
            f'<rect x="{vx+2}" y="{vy+18}" width="3.5" height="{vh-36}" rx="1.7" fill="{col}"/>'
            # Hero Hex Socket + Header
            f'<polygon points="{hex_pts}" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-opacity=".55" stroke-width="1.4"/>'
            f'<g transform="translate({hx},{hy})">{ico}</g>'
            f'<text class="jbb" x="{vx+56}" y="{vy+26}" font-size="9.6" fill="{col}" letter-spacing="1.2">{esc(hero_lbl)}</text>'
            f'<text class="sg" x="{vx+56}" y="{vy+46}" font-size="15.5" fill="{p["ink"]}">{esc(div_lbl)}</text>'
            f'<rect x="{vx+vw-68}" y="{vy+16}" width="50" height="22" rx="11" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-opacity=".45"/>'
            f'<text class="jbb" x="{vx+vw-43}" y="{vy+31}" font-size="9.5" fill="{col}" text-anchor="middle">{pwr}%</text>'
            f'{"".join(chip_svgs)}'
            f'</g>'
        )

    # Bottom-Left 6-Axis Infinity Armory Radar Dial beside Rocket (centered at 318, 434)
    dcx, dcy, dr = 318, 434, 58
    dial_axes = [
        ("WEB", "cyan", 0.96),
        ("MOB", "orange", 0.90),
        ("API", "blue", 0.94),
        ("DB", "green", 0.95),
        ("SEC", "red", 0.98),
        ("AI", "pink", 0.92),
    ]
    dial_rings = "".join(
        f'<polygon points="{" ".join(f"{dcx + dr*fr*math.cos(math.radians(60*i-90)):.1f},{dcy + dr*fr*math.sin(math.radians(60*i-90)):.1f}" for i in range(6))}" '
        f'fill="none" stroke="{p["border"]}" stroke-width="1"/>'
        for fr in (0.45, 0.72, 1.0)
    )
    dial_pts, dial_nodes = [], []
    for i, (dlbl, dacc, dsc) in enumerate(dial_axes):
        ang = math.radians(60 * i - 90)
        ax, ay = dcx + dr * math.cos(ang), dcy + dr * math.sin(ang)
        px, py = dcx + dr * dsc * math.cos(ang), dcy + dr * dsc * math.sin(ang)
        lx, ly = dcx + (dr + 18) * math.cos(ang), dcy + (dr + 16) * math.sin(ang)
        dial_pts.append(f"{px:.1f},{py:.1f}")
        dcol = p[dacc]
        dial_nodes.append(
            f'<line x1="{dcx}" y1="{dcy}" x2="{ax:.1f}" y2="{ay:.1f}" stroke="{p["border"]}" stroke-width="1"/>'
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.8" fill="{dcol}" filter="url(#glow)"/>'
            f'<text class="jbb" x="{lx:.1f}" y="{ly+3:.1f}" font-size="8.6" fill="{dcol}" text-anchor="middle">{dlbl}</text>'
        )

    dust = "".join(
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{p["cyan"]}" class="dust" style="animation-delay:{dl}"/>'
        for cx, cy, r, dl in [
            (405, 210, 2.2, "0s"),
            (470, 175, 1.8, "1.1s"),
            (550, 310, 2.5, "2.2s"),
            (740, 195, 2.0, "0.6s"),
            (920, 400, 2.2, "3.0s"),
        ]
    )

    im_blast = frame_sequence_svg(MEDIA["arsenal_im"], 46, 126, 384, 160, preserve="xMidYMid meet")
    rocket_anim = frame_sequence_svg(MEDIA["rocket_armory"], 54, 330, 146, 190, preserve="xMidYMid meet")
    top_bay_d = _chamfer(40, 114, 396, 184, 16)
    bot_bay_d = _chamfer(40, 314, 396, 286, 16)

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 640" width="1280" height="640" '
        f'role="img" aria-label="Stark Mark-85 Nano-Matrix — Infinity Tech Arsenal">'
        f'<title>Stark Mark-85 Nano-Matrix — Tools I Armor Production With</title>'
        f'<defs>{base_styles(extra)}{defs_shell}{ar_defs}</defs>'
        f'{rect_shell}'
        # Wide Multi-Layer Repulsor Beam Cone Across Armory
        f'<g class="beam">'
        f'<path d="M366 204 L1254 88 L1254 596 Z" fill="url(#beamG)"/>'
        f'<path d="M366 204 L1254 176 L1254 440 Z" fill="url(#beamG)" opacity=".55" filter="url(#softb)"/>'
        f'</g>'
        f'{dust}'
        # Header
        f'<g class="fu" style="animation-delay:.1s">'
        f'<text class="jbb" x="42" y="54" font-size="12" fill="{p["gold"]}" letter-spacing="2.1">// STARK MARK-85 NANO-MATRIX &#183; TECH ARSENAL</text>'
        f'<text class="sg" x="42" y="92" font-size="28" fill="{p["ink"]}" letter-spacing="-.4">Tools I armor production with</text>'
        f'<rect x="978" y="64" width="258" height="30" rx="15" fill="{p["cyan"]}" fill-opacity=".10" stroke="{p["cyan"]}" stroke-opacity=".42"/>'
        f'<circle cx="996" cy="79" r="4" fill="{p["cyan"]}"><animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></circle>'
        f'<text class="jbb" x="1114" y="83" font-size="10" fill="{p["cyan"]}" text-anchor="middle" letter-spacing="1.1">18 MODULES &#183; 6 HERO VAULTS</text>'
        f'</g>'
        # Top-Left Chamfered Bay: Real Animated Iron Man Repulsor Emitter
        f'<path d="{top_bay_d}" fill="{p["tile_fill"]}" stroke="{p["gold"]}" stroke-opacity=".45" stroke-width="1.3"/>'
        f'<g mask="url(#arMaskL)"><g mask="url(#arMaskB)">{im_blast}</g></g>'
        f'<circle cx="366" cy="204" r="48" fill="url(#repCore)" class="beam"/>'
        f'<circle cx="366" cy="204" r="32" fill="none" stroke="{p["cyan"]}" stroke-width="1.2" stroke-dasharray="8 6" class="spin"/>'
        f'<rect x="56" y="128" width="154" height="22" rx="11" fill="#0b0d13" fill-opacity=".78" stroke="{p["cyan"]}" stroke-opacity=".45"/>'
        f'<text class="jbb" x="133" y="143" font-size="8.8" fill="{p["cyan"]}" text-anchor="middle" letter-spacing="1">REPULSOR // 99.4%</text>'
        # Repulsor Conduit Tendrils
        f'{"".join(tendrils)}'
        # Bottom-Left Chamfered Bay: Rocket Forge + 6-Axis Power Reactor Dial
        f'<path d="{bot_bay_d}" fill="{p["tile_fill"]}" stroke="{p["orange"]}" stroke-opacity=".42" stroke-width="1.3"/>'
        f'<rect x="54" y="330" width="146" height="190" rx="12" fill="{p["card"]}" stroke="{p["orange"]}" stroke-opacity=".35"/>'
        f'<g mask="url(#rkMask)">{rocket_anim}</g>'
        f'<rect x="64" y="338" width="108" height="20" rx="10" fill="#0b0d13" fill-opacity=".78" stroke="{p["orange"]}" stroke-opacity=".45"/>'
        f'<text class="jbb" x="118" y="351" font-size="8.2" fill="{p["orange"]}" text-anchor="middle">ROCKET // FORGE</text>'
        f'<text class="jbb" x="318" y="346" font-size="10" fill="{p["orange"]}" text-anchor="middle" letter-spacing="1.3">ARMORY HEX-RADAR</text>'
        f'{dial_rings}'
        f'<polygon points="{" ".join(dial_pts)}" fill="{p["cyan"]}" fill-opacity=".18" stroke="{p["cyan"]}" stroke-width="1.8"/>'
        f'{"".join(dial_nodes)}'
        f'<circle cx="{dcx}" cy="{dcy}" r="18" fill="{p["card"]}" stroke="{p["cyan"]}" stroke-width="1.4"/>'
        f'<text class="sg" x="{dcx}" y="{dcy+4}" font-size="11" fill="{p["ink"]}" text-anchor="middle">94%</text>'
        f'<rect x="54" y="542" width="368" height="38" rx="10" fill="{p["card"]}" fill-opacity=".82" stroke="{p["border"]}"/>'
        f'<text class="jbb" x="238" y="565" font-size="9.6" fill="{p["gold"]}" text-anchor="middle" letter-spacing="1.2">&#9670; 6 HERO DIVISIONS &#183; ZERO SINGLE-POINT FAILURES</text>'
        # Right 6 Chamfered Hero Armory Vaults
        f'{"".join(vault_svgs)}'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# 4. SWINGING S.H.I.E.L.D. ID (REAL PHOTO!) + WANDA HORROR AVENGERS HUD (1280 x 680)
# ---------------------------------------------------------------------------
def build_shield_id(p, d):
    scarlet = p["red"]
    chaos = p["pink"]
    hex_col = "#ff2a55" if p is DARK else "#be123c"
    extra = (
        ".swing{transform-box:view-box;transform-origin:204px -40px;"
        "animation:drop 2.2s cubic-bezier(.3,1,.5,1) both, sway 6.4s ease-in-out 2.2s infinite}\n"
        "@keyframes drop{0%{transform:translateY(-680px)}24%{transform:translateY(0) rotate(0deg)}"
        "44%{transform:rotate(3.0deg)}64%{transform:rotate(-2.0deg)}82%{transform:rotate(1.0deg)}100%{transform:rotate(0deg)}}\n"
        "@keyframes sway{0%,100%{transform:rotate(-1.5deg)}50%{transform:rotate(1.5deg)}}\n"
        ".foil{animation:foil 6.5s ease-in-out infinite}\n"
        "@keyframes foil{0%{transform:translateX(-330px)}55%,100%{transform:translateX(370px)}}\n"
        ".scan{animation:scan 3.2s ease-in-out infinite}\n"
        "@keyframes scan{0%,100%{transform:translateY(0px);opacity:.9}50%{transform:translateY(170px);opacity:.28}}\n"
        ".scan2{animation:scan2 4.1s ease-in-out infinite}\n"
        "@keyframes scan2{0%,100%{transform:translateY(170px);opacity:.75}50%{transform:translateY(0px);opacity:.2}}\n"
        "@keyframes glitchR{0%,84%,89%,93%,100%{transform:translate(0,0);opacity:.0}"
        "85%{transform:translate(-4px,-1px);opacity:.75}87%{transform:translate(3px,1px);opacity:.55}"
        "90%{transform:translate(-2px,1px);opacity:.7}92%{transform:translate(2px,-1px);opacity:.4}}\n"
        "@keyframes glitchC{0%,84%,89%,93%,100%{transform:translate(0,0);opacity:.0}"
        "86%{transform:translate(4px,1px);opacity:.7}88%{transform:translate(-3px,-1px);opacity:.5}"
        "91%{transform:translate(2px,-1px);opacity:.65}}\n"
        "@keyframes hexFloat{0%{transform:translateY(0) scale(.9);opacity:0}20%{opacity:.85}"
        "80%{opacity:.55}100%{transform:translateY(-190px) scale(1.25);opacity:0}}\n"
        "@keyframes tendril{0%{stroke-dashoffset:240}100%{stroke-dashoffset:0}}\n"
        ".gr{animation:glitchR 4.2s infinite}\n"
        ".gc{animation:glitchC 4.2s infinite}\n"
        ".tend{stroke-dasharray:14 10;animation:tendril 5.5s linear infinite}\n"
    )
    defs_shell, rect_shell = panel_shell(1280, 680, p, "sid", "red", "cyan")

    def _chamf(x, y, w, h, cut=12):
        return (
            f"M{x+cut} {y} H{x+w-cut} L{x+w} {y+cut} V{y+h-cut} "
            f"L{x+w-cut} {y+h} H{x+cut} L{x} {y+h-cut} V{y+cut} Z"
        )

    # Background Scarlet Chaos Tendrils + Horror Mist + Floating Ash Embers
    bg_chaos = [
        f'<ellipse cx="1060" cy="340" rx="340" ry="260" fill="url(#wandaFog)"/>',
        f'<ellipse cx="520" cy="140" rx="260" ry="130" fill="url(#scarletAura)"/>',
        # Fractured scarlet eldritch lightning tendrils across backdrop
        f'<path d="M376 112 L428 134 L468 118 L526 146 L592 128" fill="none" stroke="{hex_col}" stroke-opacity=".22" stroke-width="1.3" class="tend"/>',
        f'<path d="M846 244 L882 280 L934 262 L1012 310 L1180 286 L1258 318" fill="none" stroke="{chaos}" stroke-opacity=".24" stroke-width="1.4" class="tend"/>',
        f'<path d="M378 588 L452 562 L512 586 L618 552 L704 584 L856 544" fill="none" stroke="{hex_col}" stroke-opacity=".18" stroke-width="1.2" class="tend"/>',
    ]
    # Floating scarlet chaos embers
    embers = []
    for idx, (ex, ey, er, edur, edel) in enumerate([
        (410, 635, 2.4, "5.2s", "0s"),
        (520, 650, 1.9, "6.1s", "1.1s"),
        (680, 642, 2.8, "4.8s", "0.4s"),
        (795, 655, 2.1, "5.7s", "2.0s"),
        (915, 638, 2.6, "4.5s", "0.9s"),
        (1035, 652, 3.0, "5.3s", "1.6s"),
        (1140, 640, 2.0, "6.4s", "0.2s"),
        (1225, 648, 2.5, "4.9s", "2.5s"),
        (960, 440, 2.2, "4.1s", "0.7s"),
        (1165, 455, 2.7, "4.6s", "1.8s"),
    ]):
        ec = chaos if idx % 2 == 0 else (p["gold"] if idx % 3 == 0 else hex_col)
        embers.append(
            f'<circle cx="{ex}" cy="{ey}" r="{er}" fill="{ec}" '
            f'style="animation:hexFloat {edur} ease-out {edel} infinite"/>'
        )

    # Top 4 Heavy Animated Avenger Telemetry Reactors (y=120..226)
    tiles = [
        ("IRON MAN", str(d["public_repos"]), "PUBLIC REPOS", p["cyan"]),
        ("SCARLET WITCH", d["prod_commits_display"], "YEAR CONTRIBUTIONS" if d["contributions_year"] else "PROD COMMITS", hex_col),
        ("HULK GAMMA", str(len(facts.FLAGSHIPS)), "FLAGSHIP SYSTEMS", p["green"]),
        ("THOR ODINSON", str(d["followers"]), "FOLLOWERS", p["gold"]),
    ]
    tile_svgs = []
    tx = 396.0
    for idx, (hero_lbl, val, lbl, col) in enumerate(tiles):
        delay = f"{0.25 + idx * 0.1:.2f}s"
        rcx, rcy = tx + 170.0, 160.0
        tile_svgs.append(
            f'<g class="fu" style="animation-delay:{delay}">'
            f'<path d="{_chamf(tx, 120, 204, 104, 11)}" fill="{p["card"]}" fill-opacity=".9" stroke="{col}" stroke-opacity=".48" stroke-width="1.2"/>'
            f'<rect x="{tx+16:.1f}" y="128" width="44" height="3" rx="1.5" fill="{col}"/>'
            f'<text class="jbb" x="{tx+16:.1f}" y="144" font-size="8.6" fill="{col}" letter-spacing="1.3">{hero_lbl}</text>'
            # Spinning dual reactor rings
            f'<g transform="translate({rcx:.1f},{rcy:.1f})">'
            f'<circle r="19" fill="{col}" fill-opacity=".10" stroke="{col}" stroke-opacity=".35" stroke-width="1"/>'
            f'<circle r="14" fill="none" stroke="{col}" stroke-width="2" stroke-dasharray="14 8" class="spin"/>'
            f'<circle r="8" fill="none" stroke="{chaos}" stroke-width="1.4" stroke-dasharray="6 6" class="spin2"/>'
            f'<circle r="3.4" fill="{col}"><animate attributeName="r" values="2.5;4.5;2.5" dur="1.8s" repeatCount="indefinite"/></circle>'
            f'</g>'
            f'<text class="sg" x="{tx+16:.1f}" y="188" font-size="31" fill="{p["ink"]}">{esc(val)}</text>'
            f'<text class="jb" x="{tx+16:.1f}" y="209" font-size="9.2" fill="{p["muted"]}" letter-spacing="1.2">{lbl}</text>'
            # Animated bottom energy bar
            f'<rect x="{tx+16:.1f}" y="216" width="172" height="3" rx="1.5" fill="{p["bar_bg"]}"/>'
            f'<rect x="{tx+16:.1f}" y="216" width="60" height="3" rx="1.5" fill="{col}">'
            f'<animate attributeName="x" values="{tx+16:.1f};{tx+128:.1f};{tx+16:.1f}" dur="{2.6 + idx*0.3:.1f}s" repeatCount="indefinite"/></rect>'
            f'</g>'
        )
        tx += 216.5

    # Mission Commit Loadout (Left Box: x=396..856, y=242..652)
    mission_repo_map = {
        "Ek Jyot Monorepo": "EKJYOT",
        "Safar-e-90s": "safar",
        "ArogyaDesk": "ArogyaDesk",
        "abhisheksah_portfolio": "abhisheksah_portfolio",
        "DailyEarn": "Dailyearn_web",
        "Ek Jyot Mobile": "Ek_Jyot_Mobile",
        "@abhi5heksah/snoweffect": "snoweffect",
    }
    missions = []
    for m in facts.TOP_MISSIONS:
        rkey = mission_repo_map.get(m["name"])
        live_c = d["mission_commits"].get(rkey)
        missions.append({**m, "commits": live_c if live_c else m["commits"]})

    max_c = max(m["commits"] for m in missions)
    bars = []
    by = 298
    for idx, m in enumerate(missions):
        col = p[m["accent"]]
        bw = max(16.0, (m["commits"] / max_c) * 194.0)
        dur = f"{1.2 + idx * 0.14:.2f}s"
        path_d = f"M 606 {by + 4} L {606 + bw:.1f} {by + 4}"
        bars.append(
            f'<rect x="410" y="{by-14}" width="432" height="40" rx="9" fill="{p["tile"]}" fill-opacity=".68" stroke="{p["border"]}" stroke-width=".9"/>'
            f'<circle cx="424" cy="{by+5}" r="4.5" fill="{col}"/>'
            f'<text class="jbb" x="436" y="{by+1}" font-size="11.2" fill="{p["ink"]}">{esc(m["name"])}</text>'
            f'<text class="jb" x="436" y="{by+15}" font-size="8.8" fill="{p["muted"]}">{esc(m["hero"])} &#183; {esc(m["note"])}</text>'
            f'<rect x="606" y="{by-1}" width="194" height="10" rx="5" fill="{p["bar_bg"]}"/>'
            f'<rect x="606" y="{by-1}" width="{bw:.1f}" height="10" rx="5" fill="{col}" fill-opacity=".9">'
            f'<animate attributeName="width" values="0;{bw:.1f}" dur="{dur}" fill="freeze" calcMode="spline" keySplines=".2 .8 .2 1"/>'
            f'</rect>'
            # Travelling plasma orb along each commit bar
            f'<circle r="3.2" fill="#ffffff" filter="url(#glow)">'
            f'<animateMotion dur="{1.7 + idx*0.22:.2f}s" repeatCount="indefinite" path="{path_d}"/></circle>'
            f'<text class="jbb" x="832" y="{by+8}" font-size="11.2" fill="{col}" text-anchor="end">{m["commits"]}</text>'
        )
        by += 49

    # Avengers Squad Active Status (Right Bottom Box: x=872..1250, y=452..652)
    squad_rows = []
    sy = 492
    for idx, (hero, domain, acc) in enumerate([
        ("Iron Man", "Ek Jyot · Full Stack", "cyan"),
        ("Wanda", "Safar-e-90s · Audio UI", "pink"),
        ("Hulk", "ArogyaDesk · GiST DB", "green"),
        ("Dr. Strange", "3D Portfolio · Groq AI", "gold"),
        ("Capt. America", "DailyEarn · AES-GCM", "red"),
        ("Rocket", "Ek Jyot Mobile · Expo", "orange"),
        ("Thor", "@abhi5heksah/snoweffect", "blue"),
    ]):
        col = p[acc]
        squad_rows.append(
            f'<circle cx="894" cy="{sy-3}" r="3.8" fill="{col}">'
            f'<animate attributeName="opacity" values="1;.35;1" dur="{1.4 + idx*0.2:.1f}s" repeatCount="indefinite"/></circle>'
            f'<text class="jbb" x="906" y="{sy}" font-size="10.2" fill="{p["ink"]}">{esc(hero)}</text>'
            f'<text class="jb" x="1234" y="{sy}" font-size="9.4" fill="{p["muted"]}" text-anchor="end">{esc(domain)}</text>'
        )
        sy += 22

    live_label = f"LIVE &#183; {NOW.strftime('%b %d, %Y').upper()}" if d["live"] else "VERIFIED &#183; DEC 2026"
    avatar_uri = f"data:image/jpeg;base64,{MEDIA['avatar_b64']}"
    wanda_frames = frame_sequence_svg(MEDIA["connect_wanda"], 888, 260, 346, 174, preserve="xMidYMid slice")

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 680" width="1280" height="680" '
        f'role="img" aria-label="Wanda Chaos Horror S.H.I.E.L.D. ID Card and Avengers Mission Telemetry">'
        f'<title>Darkhold Scarlet Witch &amp; Avengers Mission Field Telemetry</title>'
        f'<defs>{base_styles(extra)}{defs_shell}'
        f'<radialGradient id="wandaFog" cx="50%" cy="50%" r="55%">'
        f'<stop offset="0" stop-color="{hex_col}" stop-opacity=".22"/>'
        f'<stop offset=".55" stop-color="{chaos}" stop-opacity=".08"/>'
        f'<stop offset="1" stop-color="{hex_col}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="scarletAura" cx="50%" cy="50%" r="55%">'
        f'<stop offset="0" stop-color="{scarlet}" stop-opacity=".18"/><stop offset="1" stop-color="{scarlet}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="strapG" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="#580a16"/><stop offset=".5" stop-color="{hex_col}"/><stop offset="1" stop-color="#580a16"/></linearGradient>'
        f'<linearGradient id="idbg" x1="0" y1="0" x2=".7" y2="1">'
        f'<stop offset="0" stop-color="#1b1220"/><stop offset=".55" stop-color="#121420"/><stop offset="1" stop-color="#240e16"/></linearGradient>'
        f'<linearGradient id="metal" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#e3e7ef"/><stop offset=".45" stop-color="#9aa1b2"/><stop offset="1" stop-color="#cbd5e1"/></linearGradient>'
        f'<linearGradient id="foilG" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{hex_col}" stop-opacity="0"/><stop offset=".4" stop-color="{chaos}" stop-opacity=".16"/>'
        f'<stop offset=".5" stop-color="#ffffff" stop-opacity=".24"/><stop offset=".6" stop-color="{p["cyan"]}" stop-opacity=".16"/>'
        f'<stop offset="1" stop-color="{p["cyan"]}" stop-opacity="0"/></linearGradient>'
        f'<clipPath id="idClip"><rect x="48" y="164" width="312" height="456" rx="20"/></clipPath>'
        f'<clipPath id="photoClip"><rect x="122" y="216" width="164" height="178" rx="16"/></clipPath>'
        f'<clipPath id="wandaClip"><rect x="888" y="260" width="346" height="174" rx="12"/></clipPath>'
        f'<filter id="shadow" x="-30%" y="-30%" width="160%" height="160%">'
        f'<feDropShadow dx="0" dy="16" stdDeviation="18" flood-color="#000" flood-opacity="{p["shadow_op"]}"/></filter>'
        f'</defs>'
        f'{rect_shell}'
        + "".join(bg_chaos)
        + "".join(embers) +
        # Dashboard Header with Scarlet Witch Horror Glitch
        f'<g class="fu" style="animation-delay:.1s">'
        f'<text class="jbb" x="396" y="48" font-size="11.5" fill="{hex_col}" letter-spacing="2.2">// DARKHOLD TELEMETRY &#183; WANDA CHAOS OVERRIDE</text>'
        f'<text class="sg gr" x="396" y="92" font-size="30" fill="{hex_col}" letter-spacing="-.4">Stats from the field</text>'
        f'<text class="sg gc" x="396" y="92" font-size="30" fill="{p["cyan"]}" letter-spacing="-.4">Stats from the field</text>'
        f'<text class="sg" x="396" y="92" font-size="30" fill="{p["ink"]}" letter-spacing="-.4">Stats from the field</text>'
        f'<g transform="translate(1038,70)">'
        f'<rect x="0" y="-19" width="212" height="30" rx="15" fill="{hex_col}" fill-opacity=".12" stroke="{hex_col}" stroke-opacity=".55"/>'
        f'<circle cx="18" cy="-4" r="4.2" fill="{hex_col}"><animate attributeName="opacity" values="1;.15;1" dur="1.1s" repeatCount="indefinite"/></circle>'
        f'<text class="jbb" x="31" y="0" font-size="9.6" fill="{p["ink"]}" letter-spacing="1.1">{live_label}</text>'
        f'</g></g>'
        f'{"".join(tile_svgs)}'
        # Left Mission Combat Loadout (x=396..856, y=242..652)
        f'<g class="fu" style="animation-delay:.65s">'
        f'<path d="{_chamf(396, 242, 460, 410, 14)}" fill="{p["card"]}" fill-opacity=".88" stroke="{p["border"]}" stroke-width="1.2"/>'
        f'<text class="jbb" x="414" y="268" font-size="10.5" fill="{p["cyan"]}" letter-spacing="1.6">OMEGA MISSIONS &#183; VERIFIED COMMIT STREAM</text>'
        f'{"".join(bars)}'
        f'</g>'
        # Right Top: Real Animated Scarlet Witch Chaos Horror Portal (x=872..1250, y=242..444)
        f'<g class="fu" style="animation-delay:.78s">'
        f'<path d="{_chamf(872, 242, 378, 202, 14)}" fill="{p["card"]}" fill-opacity=".92" stroke="{hex_col}" stroke-opacity=".65" stroke-width="1.3"/>'
        f'<g clip-path="url(#wandaClip)">'
        f'{wanda_frames}'
        # Crimson horror vignette + Darkhold rotating eldritch hex ring over video
        f'<rect x="888" y="260" width="346" height="174" fill="{hex_col}" fill-opacity=".14"/>'
        f'<g transform="translate(1061,347)">'
        f'<circle r="66" fill="none" stroke="{hex_col}" stroke-width="1.5" stroke-dasharray="10 6" stroke-opacity=".65" class="spin"/>'
        f'<circle r="52" fill="none" stroke="{chaos}" stroke-width="1.2" stroke-dasharray="4 7" stroke-opacity=".55" class="spin2"/>'
        f'</g>'
        # Horror CRT scan line across Wanda video
        f'<rect x="888" y="260" width="346" height="3" fill="{hex_col}" opacity=".6" class="scan"/>'
        f'</g>'
        f'<rect x="888" y="260" width="346" height="174" rx="12" fill="none" stroke="{hex_col}" stroke-opacity=".75" stroke-width="1.4"/>'
        f'<rect x="898" y="270" width="194" height="22" rx="6" fill="#0b0d13" fill-opacity=".82" stroke="{hex_col}" stroke-opacity=".6"/>'
        f'<circle cx="910" cy="281" r="3.4" fill="{hex_col}"><animate attributeName="opacity" values="1;.2;1" dur=".9s" repeatCount="indefinite"/></circle>'
        f'<text class="jbb" x="920" y="284.5" font-size="8.6" fill="#eef1f7" letter-spacing="1.1">WANDA // CHAOS MATRIX</text>'
        f'</g>'
        # Right Bottom: Avengers Squad Status (x=872..1250, y=454..652)
        f'<g class="fu" style="animation-delay:.9s">'
        f'<path d="{_chamf(872, 454, 378, 198, 12)}" fill="{p["card"]}" fill-opacity=".9" stroke="{p["border"]}" stroke-width="1.2"/>'
        f'<text class="jbb" x="892" y="474" font-size="9.8" fill="{p["gold"]}" letter-spacing="1.5">AVENGERS WAR ROOM &#183; ACTIVE ROSTER</text>'
        f'{"".join(squad_rows)}'
        f'</g>'
        # Left: Swinging Darkhold / S.H.I.E.L.D. Clearance ID Card with Real Photo
        f'<g class="swing">'
        # Rotating Crimson Hex Seal behind ID clasp
        f'<g transform="translate(204,164)">'
        f'<circle r="48" fill="none" stroke="{hex_col}" stroke-opacity=".35" stroke-width="1.4" stroke-dasharray="8 6" class="spin"/>'
        f'<circle r="36" fill="none" stroke="{chaos}" stroke-opacity=".3" stroke-width="1.2" stroke-dasharray="4 5" class="spin2"/>'
        f'</g>'
        f'<path d="M180 -44 L190 150 L218 150 L228 -44 Z" fill="url(#strapG)"/>'
        f'<text class="jbb" x="204" y="72" font-size="8.5" fill="#ffd9a0" text-anchor="middle" letter-spacing="1.4" transform="rotate(-90 204 72)">DARKHOLD &#183; LVL 10</text>'
        f'<rect x="186" y="144" width="36" height="24" rx="6" fill="url(#metal)" stroke="#64748b" stroke-width="1.2"/>'
        f'<circle cx="204" cy="156" r="4" fill="#1e293b"/>'
        f'<g filter="url(#shadow)">'
        f'<rect x="48" y="164" width="312" height="456" rx="20" fill="url(#idbg)" stroke="{hex_col}" stroke-opacity=".72" stroke-width="1.8"/>'
        f'</g>'
        f'<g clip-path="url(#idClip)">'
        f'<text class="jbb" x="70" y="196" font-size="9.5" fill="{hex_col}" letter-spacing="1.8">WANDA HEX // STARK ID</text>'
        f'<text class="jbb" x="338" y="196" font-size="9.5" fill="#ffb52e" text-anchor="end">OMEGA-10</text>'
        # Real GitHub Profile Photo with Dual Cyan + Scarlet Biometric Scanners
        f'<g clip-path="url(#photoClip)">'
        f'<image x="122" y="216" width="164" height="178" href="{avatar_uri}" preserveAspectRatio="xMidYMid slice"/>'
        f'<rect x="122" y="218" width="164" height="3" fill="#00e5ff" opacity="0.75" class="scan"/>'
        f'<rect x="122" y="218" width="164" height="3" fill="#ff2a55" opacity="0.75" class="scan2"/>'
        f'</g>'
        f'<rect x="122" y="216" width="164" height="178" rx="16" fill="none" stroke="{hex_col}" stroke-opacity=".8" stroke-width="1.7"/>'
        f'<path d="M130 232v-8h8M270 224h8v8M130 378v8h8M270 386h8v-8" fill="none" stroke="#00e5ff" stroke-width="2"/>'
        f'<circle cx="274" cy="382" r="7" fill="#141824"/><circle cx="274" cy="382" r="4.5" fill="#2fd48a"/>'
        # Identity Text
        f'<text class="sg" x="204" y="428" font-size="20" fill="#eef1f7" text-anchor="middle">Abhishek Kumar Sah</text>'
        f'<text class="jb" x="204" y="450" font-size="12" fill="{hex_col}" text-anchor="middle">@abhi5heksah</text>'
        f'<rect x="78" y="468" width="252" height="28" rx="8" fill="{hex_col}" fill-opacity=".14" stroke="{hex_col}" stroke-opacity=".45"/>'
        f'<text class="jbb" x="204" y="486" font-size="10.2" fill="#ffd23f" text-anchor="middle" letter-spacing="1.2">FULL STACK &amp; RN ARCHITECT</text>'
        f'<text class="jb" x="204" y="520" font-size="11" fill="#94a3b8" text-anchor="middle">NERDITIA &#183; NOIDA, INDIA</text>'
        f'<text class="jb" x="204" y="542" font-size="10.5" fill="#cbd5e1" text-anchor="middle">NEXT &#183; EXPO &#183; NESTJS &#183; POSTGRES</text>'
        f'<rect x="88" y="562" width="232" height="18" rx="4" fill="#ffffff" fill-opacity=".08"/>'
        f'<path d="M102 566v10M108 566v10M116 566v10M122 566v10M134 566v10M142 566v10M154 566v10M162 566v10M176 566v10M186 566v10M200 566v10M212 566v10M224 566v10M236 566v10M248 566v10M260 566v10M272 566v10M286 566v10M298 566v10" stroke="#94a3b8" stroke-width="2"/>'
        f'<rect class="foil" x="48" y="164" width="140" height="456" fill="url(#foilG)"/>'
        f'</g></g></svg>'
    )


# ---------------------------------------------------------------------------
# 5. STARK TACTICAL RADAR & 3-TIER END-TO-END SYSTEM REACTOR (1280 x 640)
# ---------------------------------------------------------------------------
def build_squad_domains(p):
    extra = (
        ".sweep{transform-box:fill-box;transform-origin:0px 0px;animation:spin 6s linear infinite}\n"
        ".pulse{animation:pls 2.8s ease-in-out infinite}\n"
        "@keyframes pls{0%,100%{opacity:.45}50%{opacity:1}}\n"
        "@keyframes sonarRing{0%{r:22;stroke-opacity:.85}100%{r:162;stroke-opacity:0}}\n"
        "@keyframes dashOrbit{to{stroke-dashoffset:-160}}\n"
        ".sonar{animation:sonarRing 3.6s cubic-bezier(.1,.6,.3,1) infinite}\n"
        ".orbit-dash{animation:dashOrbit 9s linear infinite}\n"
    )
    defs_shell, rect_shell = panel_shell(1280, 640, p, "sd", "blue", "green")

    def _chamfer(x, y, w, h, cut=14):
        return (
            f"M{x+cut} {y} H{x+w-cut} L{x+w} {y+cut} V{y+h-cut} "
            f"L{x+w-cut} {y+h} H{x+cut} L{x} {y+h-cut} V{y+cut} Z"
        )

    rcx, rcy, rr = 292, 318, 146
    sd_defs = (
        f'<linearGradient id="sweepG" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{p["cyan"]}" stop-opacity=".42"/>'
        f'<stop offset="1" stop-color="{p["cyan"]}" stop-opacity="0"/></linearGradient>'
        f'<radialGradient id="polyFill" cx="50%" cy="50%" r="60%">'
        f'<stop offset="0" stop-color="{p["cyan"]}" stop-opacity=".34"/>'
        f'<stop offset=".7" stop-color="{p["blue"]}" stop-opacity=".22"/>'
        f'<stop offset="1" stop-color="{p["green"]}" stop-opacity=".14"/></radialGradient>'
        f'<radialGradient id="radarBack" cx="50%" cy="50%" r="55%">'
        f'<stop offset="0" stop-color="{p["cyan"]}" stop-opacity=".11"/>'
        f'<stop offset=".65" stop-color="{p["blue"]}" stop-opacity=".06"/>'
        f'<stop offset="1" stop-color="{p["blue"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="sdGlow1"><stop offset="0" stop-color="{p["blue"]}" stop-opacity=".24"/><stop offset="1" stop-color="{p["blue"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="sdGlow2"><stop offset="0" stop-color="{p["green"]}" stop-opacity=".18"/><stop offset="1" stop-color="{p["green"]}" stop-opacity="0"/></radialGradient>'
    )

    scores = [0.96, 0.90, 0.92, 0.94, 0.88]
    rings = []
    for fi, frac in enumerate([0.25, 0.5, 0.75, 1.0]):
        pts = [
            f"{rcx + rr*frac*math.cos(-math.pi/2 + i*2*math.pi/5):.1f},{rcy + rr*frac*math.sin(-math.pi/2 + i*2*math.pi/5):.1f}"
            for i in range(5)
        ]
        rings.append(
            f'<polygon points="{" ".join(pts)}" fill="{"url(#radarBack)" if fi == 3 else "none"}" '
            f'stroke="{p["cyan"] if fi == 3 else p["border"]}" '
            f'stroke-opacity="{".45" if fi == 3 else ".85"}" stroke-width="{1.5 if fi == 3 else 1.1}"/>'
        )

    # Outer Zoomed Circular Stark Orbital Gimbal (replaces flat square frame)
    compass_ticks = []
    for deg in range(0, 360, 10):
        rad = math.radians(deg)
        r_in = 160 if deg % 30 == 0 else 163
        r_out = 169
        x1, y1 = rcx + r_in * math.cos(rad), rcy + r_in * math.sin(rad)
        x2, y2 = rcx + r_out * math.cos(rad), rcy + r_out * math.sin(rad)
        t_col = p["cyan"] if deg % 90 == 0 else (p["blue"] if deg % 30 == 0 else p["border"])
        t_w = "2" if deg % 30 == 0 else "1"
        compass_ticks.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{t_col}" stroke-width="{t_w}" stroke-opacity=".8"/>'
        )
    orbital_gimbal = (
        f'<g>'
        f'<circle cx="{rcx}" cy="{rcy}" r="168" fill="none" stroke="{p["blue"]}" stroke-opacity=".22" stroke-width="1"/>'
        f'<circle cx="{rcx}" cy="{rcy}" r="164" fill="none" stroke="{p["cyan"]}" stroke-opacity=".42" stroke-width="1.6" stroke-dasharray="28 14 8 14" class="spin"/>'
        f'<circle cx="{rcx}" cy="{rcy}" r="154" fill="none" stroke="{p["blue"]}" stroke-opacity=".3" stroke-width="1.2" stroke-dasharray="14 10" class="spin2"/>'
        f'<circle cx="{rcx}" cy="{rcy}" r="22" fill="none" stroke="{p["cyan"]}" stroke-width="1.6" class="sonar"/>'
        f'{"".join(compass_ticks)}'
        f'</g>'
    )

    # Sweeping Radar Wedge Sector (full zoomed radius rr=146)
    sw_x = rr * math.cos(math.radians(-50))
    sw_y = rr * math.sin(math.radians(-50))
    radar_sweep = (
        f'<g transform="translate({rcx},{rcy})">'
        f'<path d="M0 0 L0 {-rr} A{rr} {rr} 0 0 1 {sw_x:.1f} {sw_y:.1f} Z" fill="url(#sweepG)">'
        f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="4.8s" repeatCount="indefinite"/>'
        f'</path></g>'
    )

    axes, poly_pts, labels, bottom_pills = [], [], [], []
    # Explicit pill anchor coordinates for the 5 zoomed radar vertices (no square border clipping)
    pill_offsets = [
        (rcx, 126, "middle"),   # 0: Top
        (456, 250, "start"),    # 1: Upper Right
        (402, 444, "start"),    # 2: Lower Right
        (182, 444, "end"),      # 3: Lower Left
        (128, 250, "end"),      # 4: Upper Left
    ]
    for i, ((dom, hero, acc), sc) in enumerate(zip(facts.DOMAINS, scores)):
        ang = -math.pi / 2 + i * 2 * math.pi / 5
        ax, ay = rcx + rr * math.cos(ang), rcy + rr * math.sin(ang)
        px, py = rcx + rr * sc * math.cos(ang), rcy + rr * sc * math.sin(ang)
        lx, ly, anc = pill_offsets[i]
        col = p[acc]
        axes.append(
            f'<line x1="{rcx}" y1="{rcy}" x2="{ax:.1f}" y2="{ay:.1f}" stroke="{col}" stroke-opacity=".3" stroke-width="1.2" stroke-dasharray="3 3"/>'
        )
        poly_pts.append(f"{px:.1f},{py:.1f}")
        # Chamfered vertex readout callout badge
        bx_pill = lx - 48 if anc == "middle" else (lx if anc == "start" else lx - 96)
        labels.append(
            f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{lx}" y2="{ly+10}" stroke="{col}" stroke-opacity=".45" stroke-width="1" stroke-dasharray="2 2"/>'
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="8.5" fill="{col}" fill-opacity=".18">'
            f'<animate attributeName="r" values="6.5;11;6.5" dur="{2.2 + i*0.25:.2f}s" repeatCount="indefinite"/></circle>'
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="{col}" stroke="{p["card"]}" stroke-width="1.6" filter="url(#glow)"/>'
            f'<path d="{_chamfer(bx_pill, ly - 6, 96, 32, 7)}" fill="{p["card"]}" fill-opacity=".92" stroke="{col}" stroke-opacity=".55" stroke-width="1.1"/>'
            f'<text class="jbb" x="{bx_pill + 48}" y="{ly + 7}" font-size="9.2" fill="{col}" text-anchor="middle">{esc(hero)}</text>'
            f'<text class="jb" x="{bx_pill + 48}" y="{ly + 20}" font-size="8.6" fill="{p["ink"]}" text-anchor="middle">{int(sc*100)}% LOCKED</text>'
        )
        # Bottom 5 Chamfered Domain Gauge Pods (x=42..546, y=528..594)
        bx = 42 + i * 102
        pod_d = _chamfer(bx, 528, 95, 66, 9)
        circ = 2 * math.pi * 13.0
        dash_len = circ * sc
        bottom_pills.append(
            f'<path d="{pod_d}" fill="{p["card"]}" fill-opacity=".9" stroke="{col}" stroke-opacity=".48" stroke-width="1.2"/>'
            f'<rect x="{bx+10}" y="534" width="22" height="2.6" rx="1.3" fill="{col}"/>'
            f'<circle cx="{bx+73}" cy="554" r="13" fill="none" stroke="{p["bar_bg"]}" stroke-width="3"/>'
            f'<circle cx="{bx+73}" cy="554" r="13" fill="none" stroke="{col}" stroke-width="3" '
            f'stroke-dasharray="{dash_len:.1f} {circ:.1f}" stroke-linecap="round" transform="rotate(-90 {bx+73} 554)"/>'
            f'<text class="sg" x="{bx+12}" y="560" font-size="16.5" fill="{p["ink"]}">{int(sc*100)}%</text>'
            f'<text class="jbb" x="{bx+12}" y="581" font-size="7.8" fill="{col}" letter-spacing=".8">{esc(dom.split(" ")[0].upper())}</text>'
        )

    # Center Neural Data Bus cleanly linked from Outer Orbital Gimbal (x=460, y=318) -> Hub (554, 357) -> Tiers (614)
    bus_paths = [
        f'<path d="M 460 318 C 510 318, 520 357, 554 357" fill="none" stroke="{p["cyan"]}" stroke-opacity=".55" stroke-width="2" class="orbit-dash" stroke-dasharray="6 4"/>',
        f'<circle cx="554" cy="357" r="7" fill="{p["card"]}" stroke="{p["cyan"]}" stroke-width="2" filter="url(#glow)"/>',
        f'<circle cx="554" cy="357" r="3" fill="{p["cyan"]}"/>',
    ]
    for idx, (ty, tcol) in enumerate([(186, p["cyan"]), (357, p["blue"]), (528, p["green"])]):
        pd = f"M 554 357 C 588 357, 582 {ty}, 614 {ty}"
        bus_paths.append(
            f'<path d="{pd}" fill="none" stroke="{tcol}" stroke-opacity=".42" stroke-width="2" stroke-dasharray="5 4"/>'
            f'<circle r="4" fill="{tcol}" filter="url(#glow)">'
            f'<animateMotion dur="{2.0 + idx*0.4:.1f}s" repeatCount="indefinite" path="{pd}"/></circle>'
        )

    # Right 3 Monumental End-to-End Architecture Tiers (x=614..1238, y=114, 285, 456)
    tiers = [
        dict(
            num="TIER 01", title="EDGE & CLIENTS", squad="IRON MAN × WANDA", pill="UI + MOBILE", acc="cyan",
            ico='<rect x="-8" y="-7" width="16" height="14" rx="2.5" fill="none" stroke="C" stroke-width="1.7"/><path d="M-8-2.5h16M-2-2.5V7" stroke="C" stroke-width="1.5"/>',
            nodes=[
                ("Next.js", "App Router · SSR"),
                ("Expo / RN", "42 Native Screens"),
                ("Three.js & Audio", "R3F · Canvas · Synth"),
            ],
        ),
        dict(
            num="TIER 02", title="API, STREAMS & AUTH", squad="THOR × ROCKET", pill="SSE · WEBRTC", acc="blue",
            ico='<path d="M2-9l-6 9h5l-3 9 8-10h-5z" fill="C"/>',
            nodes=[
                ("NestJS & Express", "46 Modules · REST"),
                ("Socket.IO & @Sse()", "Live Queues & Chat"),
                ("Jitsi WebRTC", "Gated Telehealth"),
            ],
        ),
        dict(
            num="TIER 03", title="DATA, CRYPTO & LEDGER", squad="HULK × CAPTAIN", pill="ZERO-PLAINTEXT", acc="green",
            ico='<path d="M0-9l7 3.5v4.5c0 4.5-3 7.5-7 9.5-4-2-7-5-7-9.5v-4.5z" fill="none" stroke="C" stroke-width="1.7"/><circle cx="0" cy="0" r="2.5" fill="C"/>',
            nodes=[
                ("PostgreSQL & Redis", "GiST · Advisory Lock"),
                ("AES-256-GCM", "AAD · Blind Index"),
                ("MinIO & PayU", "S3 · Double-Entry"),
            ],
        ),
    ]

    tier_svgs = []
    for idx, t in enumerate(tiers):
        col = p[t["acc"]]
        tx, ty, tw, th = 614, 114 + idx * 171, 624, 144
        td = _chamfer(tx, ty, tw, th, 15)
        hx, hy = tx + 42, ty + 72
        hex_pts = " ".join(
            f"{hx + 24*math.cos(math.radians(60*k + 30)):.1f},{hy + 24*math.sin(math.radians(60*k + 30)):.1f}"
            for k in range(6)
        )
        ico = t["ico"].replace("C", col)
        scan_begin = f"{idx * 1.9:.1f}s"

        # 3 Sub-Node Modules inside each Tier
        sub_svgs = []
        for ni, (nname, ndesc) in enumerate(t["nodes"]):
            nx = tx + 86 + ni * 176
            ny = ty + 58
            nw, nh = 166, 68
            nd = _chamfer(nx, ny, nw, nh, 9)
            sub_svgs.append(
                f'<path d="{nd}" fill="{p["card"]}" fill-opacity=".88" stroke="{col}" stroke-opacity=".40" stroke-width="1.1"/>'
                f'<circle cx="{nx+12}" cy="{ny+18}" r="3.2" fill="{col}" filter="url(#glow)"/>'
                f'<text class="sg" x="{nx+22}" y="{ny+22}" font-size="12.5" fill="{p["ink"]}">{esc(nname)}</text>'
                f'<text class="jb" x="{nx+12}" y="{ny+46}" font-size="9.6" fill="{p["muted"]}">{esc(ndesc)}</text>'
                f'<rect x="{nx+12}" y="{ny+56}" width="{nw-24}" height="2.5" rx="1.2" fill="{col}" fill-opacity=".5"/>'
            )

        tier_svgs.append(
            f'<g class="fu" style="animation-delay:{0.2 + idx*0.12:.2f}s">'
            f'<path d="{td}" fill="{p["tile_fill"]}" stroke="{col}" stroke-opacity=".38" stroke-width="1.2"/>'
            f'<path d="{td}" fill="none" stroke="{col}" stroke-width="1.9" stroke-opacity="0">'
            f'<animate attributeName="stroke-opacity" values="0;.88;0;0" keyTimes="0;.09;.25;1" dur="5.7s" begin="{scan_begin}" repeatCount="indefinite"/>'
            f'</path>'
            f'<rect x="{tx+2}" y="{ty+18}" width="4" height="{th-36}" rx="2" fill="{col}"/>'
            # Left Hex Socket
            f'<polygon points="{hex_pts}" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-opacity=".58" stroke-width="1.5"/>'
            f'<g transform="translate({hx},{hy})">{ico}</g>'
            # Tier Header & Squad Tag
            f'<text class="jbb" x="{tx+86}" y="{ty+28}" font-size="10" fill="{col}" letter-spacing="1.3">{esc(t["num"])} &#183; {esc(t["title"])}</text>'
            f'<text class="jbb" x="{tx+tw-118}" y="{ty+28}" font-size="9.2" fill="{p["muted"]}" text-anchor="end">{esc(t["squad"])}</text>'
            f'<rect x="{tx+tw-106}" y="{ty+14}" width="88" height="20" rx="10" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-opacity=".45"/>'
            f'<text class="jbb" x="{tx+tw-62}" y="{ty+27}" font-size="7.8" fill="{col}" text-anchor="middle">{esc(t["pill"])}</text>'
            f'{"".join(sub_svgs)}'
            f'</g>'
        )

        # Inter-Tier Vertical Animated Data Conduits between Tier 1->2 and Tier 2->3
        if idx < 2:
            y_top = ty + th
            y_bot = ty + 171
            for ci, (cx_pipe, pcol) in enumerate([(783, p["cyan"]), (959, p["gold"]), (1135, p["green"])]):
                tier_svgs.append(
                    f'<line x1="{cx_pipe}" y1="{y_top}" x2="{cx_pipe}" y2="{y_bot}" stroke="{pcol}" stroke-opacity=".42" stroke-width="1.8" stroke-dasharray="4 3"/>'
                    f'<circle cx="{cx_pipe}" r="3.2" fill="{pcol}" filter="url(#glow)">'
                    f'<animate attributeName="cy" values="{y_top};{y_bot}" dur="{1.2 + ci*0.3:.1f}s" repeatCount="indefinite"/></circle>'
                )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 640" width="1280" height="640" '
        f'role="img" aria-label="Stark Tactical Radar and End-to-End System Stack">'
        f'<title>Squad Domain Radar &amp; End-to-End Production Architecture</title>'
        f'<defs>{base_styles(extra)}{defs_shell}{sd_defs}</defs>'
        f'{rect_shell}'
        f'<circle cx="{rcx}" cy="{rcy}" r="220" fill="url(#sdGlow1)" filter="url(#blur60)"/>'
        f'<circle cx="940" cy="350" r="230" fill="url(#sdGlow2)" filter="url(#blur60)"/>'
        # Header
        f'<g class="fu" style="animation-delay:.1s">'
        f'<text class="jbb" x="42" y="54" font-size="12" fill="{p["blue"]}" letter-spacing="2.1">// SQUAD TACTICAL RADAR</text>'
        f'<text class="sg" x="42" y="92" font-size="26" fill="{p["ink"]}">5 Engineering Domains</text>'
        f'<text class="jbb" x="614" y="54" font-size="12" fill="{p["green"]}" letter-spacing="2.1">// STARK PRODUCTION ARCHITECTURE</text>'
        f'<text class="sg" x="614" y="92" font-size="26" fill="{p["ink"]}">End-to-End System Stack</text>'
        f'<rect x="1032" y="64" width="206" height="28" rx="14" fill="{p["green"]}" fill-opacity=".10" stroke="{p["green"]}" stroke-opacity=".42"/>'
        f'<circle cx="1048" cy="78" r="4" fill="{p["green"]}"><animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></circle>'
        f'<text class="jbb" x="1142" y="82" font-size="9.5" fill="{p["green"]}" text-anchor="middle" letter-spacing="1">3-TIER LIVE PIPELINE</text>'
        f'</g>'
        # Left Zoomed Orbital Gimbal Radar (No Plain Square Box)
        f'{orbital_gimbal}'
        f'{"".join(rings)}{"".join(axes)}'
        f'{radar_sweep}'
        f'<polygon points="{" ".join(poly_pts)}" fill="url(#polyFill)" stroke="{p["cyan"]}" stroke-width="2.5"/>'
        f'{marvel_art.arc_reactor(rcx, rcy, r=21, p=p, spin=True)}'
        f'{"".join(labels)}'
        f'{"".join(bottom_pills)}'
        # Center Neural Data Bus
        f'{"".join(bus_paths)}'
        # Right 3 End-to-End System Reactor Tiers
        f'{"".join(tier_svgs)}'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# 6. STARK INFINITY BENCHMARK REACTORS & EYE OF AGAMOTTO ROADMAP (1280 x 640)
# ---------------------------------------------------------------------------
def build_benchmarks_roadmap(p):
    extra = (
        ".pulse-ring{animation:pring 2.8s ease-out infinite}\n"
        "@keyframes pring{0%{transform:scale(1);opacity:.75}100%{transform:scale(1.95);opacity:0}}\n"
        ".eq1{transform-box:fill-box;transform-origin:bottom;animation:eq .9s ease-in-out infinite alternate}\n"
        ".eq2{transform-box:fill-box;transform-origin:bottom;animation:eq .7s ease-in-out .2s infinite alternate}\n"
        ".eq3{transform-box:fill-box;transform-origin:bottom;animation:eq 1.1s ease-in-out .4s infinite alternate}\n"
        "@keyframes eq{from{transform:scaleY(.35)}to{transform:scaleY(1)}}\n"
    )
    defs_shell, rect_shell = panel_shell(1280, 640, p, "br", "green", "gold")

    # Circular portal clip + feather mask for Doctor Strange live animation
    pcx, pcy, pr = 1122, 134, 80
    strange_defs = (
        f'<radialGradient id="brGlow1"><stop offset="0" stop-color="{p["green"]}" stop-opacity=".20"/><stop offset="1" stop-color="{p["green"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="brGlow2"><stop offset="0" stop-color="{p["gold"]}" stop-opacity=".24"/><stop offset="1" stop-color="{p["gold"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="portalFade"><stop offset="0" stop-color="#fff"/><stop offset=".68" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>'
        f'<mask id="portalMask" maskUnits="userSpaceOnUse" x="{pcx-pr}" y="{pcy-pr}" width="{pr*2}" height="{pr*2}">'
        f'<circle cx="{pcx}" cy="{pcy}" r="{pr}" fill="url(#portalFade)"/></mask>'
        f'<clipPath id="portalClip"><circle cx="{pcx}" cy="{pcy}" r="{pr}"/></clipPath>'
        f'<linearGradient id="conduitG" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{p["cyan"]}" stop-opacity=".1"/>'
        f'<stop offset=".5" stop-color="{p["gold"]}" stop-opacity=".75"/>'
        f'<stop offset="1" stop-color="{p["green"]}" stop-opacity=".1"/></linearGradient>'
    )

    # 2x2 Holographic Arc-Reactor Telemetry Pods
    pod_specs = [
        dict(
            repo="ArogyaDesk", hero="HULK · DB", pill="CI PASS",
            val="217 TESTS", line1="Jest + Supertest suites", line2="Playwright E2E · GiST",
            pct=96, acc="green", eq=False,
        ),
        dict(
            repo="Ek Jyot", hero="IRON MAN · OPS", pill="PROD SCALE",
            val="28 MODULES", line1="61 test suites · Prisma", line2="MinIO S3 · PayU Wallet",
            pct=92, acc="cyan", eq=False,
        ),
        dict(
            repo="DailyEarn", hero="CAPTAIN · SHIELD", pill="ZERO-PII",
            val="AES-256-GCM", line1="AAD + HMAC Blind Index", line2="Verhoeff + Tesseract OCR",
            pct=98, acc="red", eq=False,
        ),
        dict(
            repo="Safar-e-90s", hero="WANDA · AUDIO", pill="MEDIA UI",
            val="792 TRACKS", line1="Web Audio Synth Engine", line2="MediaSession · Canvas",
            pct=90, acc="pink", eq=True,
        ),
    ]

    pods = []
    r_gauge = 33
    circ = 2 * math.pi * r_gauge
    for idx, ps in enumerate(pod_specs):
        col = p[ps["acc"]]
        row, cidx = divmod(idx, 2)
        px = 42 + cidx * 292
        py = 118 + row * 212
        pw, ph = 278, 198
        gx, gy = px + 54, py + 100
        dash_len = circ * (ps["pct"] / 100.0)
        delay = f"{0.25 + idx * 0.12:.2f}s"

        # Segmented power cells (6 cells at bottom-right of pod)
        cells = []
        lit_cells = round(6 * ps["pct"] / 100)
        for ci in range(6):
            cx_cell = px + 110 + ci * 25
            fill_c = col if ci < lit_cells else p["border"]
            op_c = "0.9" if ci < lit_cells else "0.4"
            cells.append(f'<rect x="{cx_cell}" y="{py+168}" width="20" height="6" rx="2" fill="{fill_c}" opacity="{op_c}"/>')

        # Optional live equalizer inside Wanda pod
        eq_svg = ""
        if ps["eq"]:
            eq_svg = (
                f'<g transform="translate({px+236},{py+154})">'
                f'<rect x="0" y="-12" width="3.5" height="12" rx="1.5" fill="{col}" class="eq1"/>'
                f'<rect x="6" y="-16" width="3.5" height="16" rx="1.5" fill="{col}" class="eq2"/>'
                f'<rect x="12" y="-10" width="3.5" height="10" rx="1.5" fill="{col}" class="eq3"/>'
                f'<rect x="18" y="-14" width="3.5" height="14" rx="1.5" fill="{col}" class="eq1"/>'
                f'</g>'
            )

        pods.append(
            f'<g class="fu" style="animation-delay:{delay}">'
            f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="18" fill="{p["tile_fill"]}" stroke="{col}" stroke-opacity=".42"/>'
            # Top-left HUD bracket + pill
            f'<path d="M{px+12} {py+24}V{py+12}H{px+28}" fill="none" stroke="{col}" stroke-width="2"/>'
            f'<text class="jbb" x="{px+34}" y="{py+24}" font-size="9.5" fill="{col}" letter-spacing="1.2">{esc(ps["hero"])}</text>'
            f'<rect x="{px+pw-84}" y="{py+11}" width="72" height="19" rx="9.5" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-opacity=".45"/>'
            f'<text class="jbb" x="{px+pw-48}" y="{py+24}" font-size="8.4" fill="{col}" text-anchor="middle">{esc(ps["pill"])}</text>'
            # Radial Arc-Reactor Gauge
            f'<circle cx="{gx}" cy="{gy}" r="42" fill="none" stroke="{col}" stroke-width="1" stroke-opacity=".45" stroke-dasharray="6 5" class="spin"/>'
            f'<circle cx="{gx}" cy="{gy}" r="{r_gauge}" fill="none" stroke="{p["bar_bg"]}" stroke-width="6"/>'
            f'<circle cx="{gx}" cy="{gy}" r="{r_gauge}" fill="none" stroke="{col}" stroke-width="6" stroke-linecap="round" '
            f'stroke-dasharray="{dash_len:.1f} {circ:.1f}" transform="rotate(-90 {gx} {gy})" filter="url(#glow)">'
            f'<animate attributeName="stroke-dasharray" values="0 {circ:.1f};{dash_len:.1f} {circ:.1f}" dur="{1.1 + idx*0.18:.2f}s" fill="freeze"/>'
            f'</circle>'
            f'<circle cx="{gx}" cy="{gy}" r="22" fill="{col}" fill-opacity=".08"/>'
            f'<text class="sg" x="{gx}" y="{gy+5}" font-size="14" fill="{p["ink"]}" text-anchor="middle">{ps["pct"]}%</text>'
            f'<text class="jb" x="{gx}" y="{py+162}" font-size="9.5" fill="{p["muted"]}" text-anchor="middle">{esc(ps["repo"])}</text>'
            # Metric Value & Specs
            f'<text class="sg" x="{px+110}" y="{py+84}" font-size="21" fill="{p["ink"]}">{esc(ps["val"])}</text>'
            f'<text class="jb" x="{px+110}" y="{py+110}" font-size="10.8" fill="{p["muted"]}">{esc(ps["line1"])}</text>'
            f'<text class="jb" x="{px+110}" y="{py+128}" font-size="10.8" fill="{p["muted"]}">{esc(ps["line2"])}</text>'
            f'{eq_svg}'
            f'{"".join(cells)}'
            f'</g>'
        )

    # Center Quantum Conduit Spine
    conduit = (
        f'<line x1="634" y1="118" x2="634" y2="528" stroke="url(#conduitG)" stroke-width="2.5"/>'
        f'<circle cx="634" cy="118" r="4" fill="{p["cyan"]}"/>'
        f'<circle cx="634" cy="528" r="4" fill="{p["green"]}"/>'
        f'<circle cx="634" cy="150" r="4.5" fill="{p["gold"]}" filter="url(#glow)">'
        f'<animate attributeName="cy" values="128;518;128" dur="4.2s" repeatCount="indefinite"/></circle>'
        f'<circle cx="634" cy="480" r="3.5" fill="{p["cyan"]}" filter="url(#glow)">'
        f'<animate attributeName="cy" values="518;128;518" dur="3.4s" repeatCount="indefinite"/></circle>'
    )

    # Top-Right Doctor Strange Live Portal + Eye of Agamotto Rings
    strange_anim = frame_sequence_svg(MEDIA["strange_portal"], pcx - 130, pcy - 95, 260, 190, preserve="xMidYMid slice")
    portal_group = (
        f'<g mask="url(#portalMask)" clip-path="url(#portalClip)">{strange_anim}</g>'
        # 3 Counter-Rotating Mystic Eldritch Rings
        f'<g transform="translate({pcx},{pcy})">'
        f'<g class="spin">'
        f'<circle cx="0" cy="0" r="96" fill="none" stroke="{p["gold"]}" stroke-width="1.6" stroke-dasharray="14 6" stroke-opacity=".8"/>'
        f'<rect x="-66" y="-66" width="132" height="132" fill="none" stroke="{p["gold"]}" stroke-width="1.3" stroke-opacity=".6"/>'
        f'<rect x="-66" y="-66" width="132" height="132" fill="none" stroke="{p["gold"]}" stroke-width="1.3" stroke-opacity=".6" transform="rotate(45)"/>'
        f'</g>'
        f'<g class="spin2">'
        f'<circle cx="0" cy="0" r="84" fill="none" stroke="{p["green"]}" stroke-width="1.8" stroke-dasharray="6 5" stroke-opacity=".85"/>'
        f'</g>'
        # Time Stone Crest at Top of Mandala
        f'<ellipse cx="0" cy="-96" rx="14" ry="8" fill="{p["card"]}" stroke="{p["gold"]}" stroke-width="1.6"/>'
        f'<circle cx="0" cy="-96" r="4.5" fill="{p["green"]}" filter="url(#glow)"/>'
        f'</g>'
    )

    # Next Milestone Countdown Card (next to Strange Portal)
    first_dt = datetime.strptime(facts.ROADMAP_DEADLINES[0]["date"], "%Y-%m-%d").replace(tzinfo=timezone.utc)
    first_days = max(0, (first_dt - NOW).days)
    chrono_card = (
        f'<rect x="654" y="118" width="348" height="106" rx="16" fill="{p["tile_fill"]}" stroke="{p["gold"]}" stroke-opacity=".45"/>'
        f'<text class="jbb" x="674" y="144" font-size="10" fill="{p["gold"]}" letter-spacing="1.5">ACTIVE TIME-STONE LOCK</text>'
        f'<text class="sg" x="674" y="178" font-size="27" fill="{p["ink"]}">T-{first_days} DAYS</text>'
        f'<text class="jb" x="674" y="202" font-size="11" fill="{p["muted"]}">Next: {esc(facts.ROADMAP_DEADLINES[0]["label"])} ({facts.ROADMAP_DEADLINES[0]["date"]})</text>'
    )

    # Curved Mystic Orbit Timeline + 4 Milestone Cards
    curve_path = "M 678 268 C 708 320, 708 420, 678 504"
    r_cards = []
    node_pts = [(684, 272), (700, 344), (700, 418), (684, 492)]
    for idx, (rm, (nx, ny)) in enumerate(zip(facts.ROADMAP_DEADLINES, node_pts)):
        col = p[rm["accent"]]
        dt = datetime.strptime(rm["date"], "%Y-%m-%d").replace(tzinfo=timezone.utc)
        days_left = max(0, (dt - NOW).days)
        badge = f"T-{days_left}d" if days_left < 400 else rm["date"][:7]
        cx_box = nx + 26
        cw_box = 1236 - cx_box
        cy_box = ny - 30
        r_cards.append(
            f'<g class="fu" style="animation-delay:{0.35 + idx*0.12:.2f}s">'
            f'<circle cx="{nx}" cy="{ny}" r="11" fill="{col}" fill-opacity=".22" class="pulse-ring" style="transform-box:fill-box;transform-origin:center;animation-delay:{idx*0.6:.1f}s"/>'
            f'<circle cx="{nx}" cy="{ny}" r="8" fill="{p["card"]}" stroke="{col}" stroke-width="2.6"/>'
            f'<circle cx="{nx}" cy="{ny}" r="3.5" fill="{col}"/>'
            f'<line x1="{nx+9}" y1="{ny}" x2="{cx_box}" y2="{ny}" stroke="{col}" stroke-opacity=".5" stroke-width="1.5"/>'
            f'<rect x="{cx_box}" y="{cy_box}" width="{cw_box}" height="60" rx="13" fill="{p["tile_fill"]}" stroke="{p["border"]}"/>'
            f'<rect x="{cx_box}" y="{cy_box}" width="4" height="60" rx="2" fill="{col}"/>'
            f'<text class="sg" x="{cx_box+18}" y="{cy_box+25}" font-size="15.5" fill="{p["ink"]}">{esc(rm["label"])}</text>'
            f'<text class="jb" x="{cx_box+18}" y="{cy_box+45}" font-size="10.8" fill="{p["muted"]}">{esc(rm["note"])}</text>'
            f'<rect x="{cx_box+cw_box-92}" y="{cy_box+16}" width="78" height="28" rx="14" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-opacity=".48"/>'
            f'<text class="jbb" x="{cx_box+cw_box-53}" y="{cy_box+34}" font-size="10.2" fill="{col}" text-anchor="middle">{esc(badge)}</text>'
            f'</g>'
        )

    # Bottom Infinity-Stone Diagnostics Bar
    stones = [
        ("SPACE", p["blue"]),
        ("MIND", p["gold"]),
        ("REALITY", p["red"]),
        ("POWER", p["pink"]),
        ("TIME", p["green"]),
        ("SOUL", p["orange"]),
    ]
    stone_svgs = []
    sx = 62
    for idx, (sname, scol) in enumerate(stones):
        stone_svgs.append(
            f'<polygon points="{sx},{580-7} {sx+7},{580} {sx},{580+7} {sx-7},{580}" fill="{scol}" filter="url(#glow)">'
            f'<animate attributeName="opacity" values="0.45;1;0.45" dur="2.4s" begin="{idx*0.35:.2f}s" repeatCount="indefinite"/></polygon>'
            f'<text class="jbb" x="{sx+14}" y="584" font-size="9.5" fill="{p["muted"]}" letter-spacing="1.1">{sname}</text>'
        )
        sx += 94

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 640" width="1280" height="640" '
        f'role="img" aria-label="Stark Infinity Benchmarks and Doctor Strange Time-Stone Roadmap">'
        f'<title>Stark Infinity Benchmarks &amp; Eye of Agamotto Roadmap</title>'
        f'<defs>{base_styles(extra)}{defs_shell}{strange_defs}</defs>'
        f'{rect_shell}'
        f'<circle cx="220" cy="280" r="220" fill="url(#brGlow1)" filter="url(#blur60)"/>'
        f'<circle cx="1060" cy="180" r="210" fill="url(#brGlow2)" filter="url(#blur60)"/>'
        # Left Header
        f'<text class="jbb" x="42" y="54" font-size="12" fill="{p["green"]}" letter-spacing="2.1">// STARK INFINITY BENCHMARKS</text>'
        f'<text class="sg" x="42" y="92" font-size="26" fill="{p["ink"]}">Reactor Telemetry Pods</text>'
        f'{"".join(pods)}'
        f'{conduit}'
        # Right Header
        f'<text class="jbb" x="654" y="54" font-size="12" fill="{p["gold"]}" letter-spacing="2.1">// EYE OF AGAMOTTO &#183; ROADMAP</text>'
        f'<text class="sg" x="654" y="92" font-size="26" fill="{p["ink"]}">2027 &#8211; 2030 Trajectory</text>'
        f'{chrono_card}'
        f'{portal_group}'
        f'<path d="{curve_path}" fill="none" stroke="{p["gold"]}" stroke-width="2.2" stroke-opacity=".55" stroke-dasharray="5 5"/>'
        f'{"".join(r_cards)}'
        # Bottom Infinity Diagnostics Strip
        f'<rect x="42" y="556" width="1194" height="48" rx="14" fill="{p["tile_fill"]}" stroke="{p["border"]}"/>'
        f'{"".join(stone_svgs)}'
        f'<text class="jbb" x="1214" y="584" font-size="10" fill="{p["cyan"]}" text-anchor="end" letter-spacing="1.2">ALL BENCHMARKS VERIFIED &#183; UTC LIVE SYNC</text>'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# 7. S.H.I.E.L.D. HELICARRIER FLIGHT DECK, ORBITAL LANG RING & BIFROST (1280 x 640)
# ---------------------------------------------------------------------------
def build_telemetry(p, d):
    extra = (
        ".scanx{animation:sx 5.4s ease-in-out infinite}\n"
        "@keyframes sx{0%{transform:translateX(0);opacity:0}15%{opacity:.65}85%{opacity:.65}100%{transform:translateX(620px);opacity:0}}\n"
    )
    defs_shell, rect_shell = panel_shell(1280, 640, p, "tm", "cyan", "pink")

    tm_defs = (
        f'<linearGradient id="bifrostG" x1="0" y1="1" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{p["cyan"]}"/><stop offset=".25" stop-color="{p["blue"]}"/>'
        f'<stop offset=".5" stop-color="{p["orange"]}"/><stop offset=".75" stop-color="{p["pink"]}"/>'
        f'<stop offset="1" stop-color="{p["green"]}"/></linearGradient>'
        f'<radialGradient id="tmGlow1"><stop offset="0" stop-color="{p["cyan"]}" stop-opacity=".18"/><stop offset="1" stop-color="{p["cyan"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="tmGlow2"><stop offset="0" stop-color="{p["pink"]}" stop-opacity=".18"/><stop offset="1" stop-color="{p["pink"]}" stop-opacity="0"/></radialGradient>'
        f'<clipPath id="bladeClip"><rect x="42" y="114" width="684" height="252" rx="18"/></clipPath>'
    )

    # 1. Top-Left: Supersonic Slanted Flight-Deck Mission Blades (6 items)
    tele_items = [
        next(f for f in facts.FLAGSHIPS if f["name"] == n)
        for n in (
            "EKJYOT",
            "ArogyaDesk",
            "Dailyearn_web",
            "snoweffect",
            "parlour_booking_system",
            "compli_sec",
        )
    ]
    hero_col_map = {
        "Iron Man": p["cyan"],
        "Hulk": p["green"],
        "Captain America": p["red"],
        "Thor": p["blue"],
        "Wanda": p["pink"],
        "Rocket": p["orange"],
        "Doctor Strange": p["gold"],
    }
    blades = []
    for idx, f in enumerate(tele_items):
        name = f["name"]
        disp = f.get("display", name)
        hcol = hero_col_map.get(f["hero"], p["cyan"])
        by = 122 + idx * 40
        bh = 33
        bx, bw = 52, 664
        # Slanted aerospace parallelogram blade
        blade_d = f"M{bx+10} {by} H{bx+bw} L{bx+bw-10} {by+bh} H{bx} Z"
        wing_d = f"M{bx+10} {by} H{bx+24} L{bx+14} {by+bh} H{bx} Z"

        if d["accessible"].get(name):
            age = rel_age(d["lastcommit"].get(name))
            ci = d["ci"].get(name) or "ACTIVE"
            badge_col = p["green"] if ci == "success" else p["cyan"]
            status_txt = f"LIVE · {age}"
            sig_bars = 5
        else:
            badge_col = p["gold"] if f.get("org") else p["pink"]
            status_txt = f.get("status_note", "VERIFIED")
            sig_bars = 5 if f.get("org") else 4

        # 5-bar avionics telemetry signal meter at x=462..494
        bars = []
        for bi in range(5):
            bh_i = 5 + bi * 3
            bx_i = 464 + bi * 6
            by_i = by + 24 - bh_i
            bfill = badge_col if bi < sig_bars else p["border"]
            bars.append(f'<rect x="{bx_i}" y="{by_i}" width="3.5" height="{bh_i}" rx="1.5" fill="{bfill}"/>')

        blades.append(
            f'<g class="fl" style="animation-delay:{0.18 + idx*0.07:.2f}s">'
            f'<path d="{blade_d}" fill="{p["card"]}" fill-opacity=".86" stroke="{hcol}" stroke-opacity=".34"/>'
            f'<path d="{wing_d}" fill="{hcol}"/>'
            f'<circle cx="{bx+34}" cy="{by+16.5}" r="3.5" fill="{badge_col}">'
            f'<animate attributeName="opacity" values="1;.35;1" dur="2.1s" begin="{idx*0.3:.1f}s" repeatCount="indefinite"/></circle>'
            f'<text class="jbb" x="{bx+46}" y="{by+20}" font-size="11.2" fill="{p["ink"]}">{esc(disp)}</text>'
            f'<text class="jb" x="{bx+234}" y="{by+20}" font-size="9.8" fill="{p["muted"]}">{esc(f["hero"])} &#183; {esc(f["lang"])}</text>'
            f'{"".join(bars)}'
            f'<text class="jbb" x="{bx+bw-20}" y="{by+20}" font-size="9.5" fill="{badge_col}" text-anchor="end">{esc(status_txt)}</text>'
            f'</g>'
        )

    # 2. Top-Right: Animated Orbital Codebase Spectrum Ring (Donut + Satellite Legend)
    items = sorted(d["lang_bytes"].items(), key=lambda kv: kv[1], reverse=True)[:7]
    total_b = sum(v for _, v in items) or 1
    ocx, ocy, orad = 866, 240, 74
    circ = 2 * math.pi * orad
    gap = 4.5
    arcs, legend_rows = [], []
    offset_acc = 0.0
    for idx, (lang, sz) in enumerate(items):
        col = facts.LANG_COLORS.get(lang, p["cyan"])
        pct = sz / total_b
        seg_len = max(6.0, circ * pct - gap)
        # Rotate each segment progressively around the donut ring
        arcs.append(
            f'<circle cx="{ocx}" cy="{ocy}" r="{orad}" fill="none" stroke="{col}" stroke-width="16" '
            f'stroke-dasharray="{seg_len:.2f} {circ:.2f}" stroke-dashoffset="{-offset_acc:.2f}" '
            f'transform="rotate(-90 {ocx} {ocy})">'
            f'<animate attributeName="stroke-dasharray" values="0 {circ:.2f};{seg_len:.2f} {circ:.2f}" dur="{0.8 + idx*0.14:.2f}s" fill="freeze"/>'
            f'</circle>'
        )
        offset_acc += circ * pct

        ly = 148 + idx * 29
        bar_w = max(8.0, round(68 * pct, 1))
        legend_rows.append(
            f'<rect x="976" y="{ly-9}" width="4" height="14" rx="2" fill="{col}"/>'
            f'<text class="jbb" x="988" y="{ly+2}" font-size="11" fill="{p["ink"]}">{esc(lang)}</text>'
            f'<rect x="1084" y="{ly-5}" width="68" height="5" rx="2.5" fill="{p["bar_bg"]}"/>'
            f'<rect x="1084" y="{ly-5}" width="{bar_w}" height="5" rx="2.5" fill="{col}"/>'
            f'<text class="jb" x="1216" y="{ly+2}" font-size="10.2" fill="{p["muted"]}" text-anchor="end">{pct*100:.1f}%</text>'
        )

    # 3. Bottom: Ascending Bifrost Quantum Trajectory (2020 -> 2026)
    n_miles = len(facts.JOURNEY_MILES)
    pts_b = [(122 + i * 172, 562 - i * 21) for i in range(n_miles)]
    bifrost_d = f"M{pts_b[0][0]} {pts_b[0][1]} " + " ".join(f"L{x} {y}" for x, y in pts_b[1:])
    nodes = []
    for idx, (m, (nx, ny)) in enumerate(zip(facts.JOURNEY_MILES, pts_b)):
        col = p[m["accent"]]
        # Place even nodes above (0,2,4) and odd + peak node below (1,3,5,6) so zero collisions occur
        above = idx in (0, 2, 4)
        pin_end = ny - 20 if above else ny + 20
        ly = ny - 42 if above else ny + 38
        sy = ny - 27 if above else ny + 53
        nodes.append(
            f'<line x1="{nx}" y1="{ny}" x2="{nx}" y2="{pin_end}" stroke="{col}" stroke-opacity=".55" stroke-width="1.5"/>'
            f'<circle cx="{nx}" cy="{ny}" r="9" fill="{col}" fill-opacity=".22">'
            f'<animate attributeName="r" values="8;13;8" dur="2.6s" begin="{idx*0.35:.2f}s" repeatCount="indefinite"/></circle>'
            f'<circle cx="{nx}" cy="{ny}" r="5.5" fill="{p["card"]}" stroke="{col}" stroke-width="2.5"/>'
            f'<text class="jbb" x="{nx}" y="{ly}" font-size="11.5" fill="{p["ink"]}" text-anchor="middle">{esc(m["label"])}</text>'
            f'<text class="jb" x="{nx}" y="{sy}" font-size="9.2" fill="{p["muted"]}" text-anchor="middle">{esc(m["date"])} &#183; {esc(m["sub"])}</text>'
        )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 640" width="1280" height="640" '
        f'role="img" aria-label="S.H.I.E.L.D. Helicarrier Flight Deck, Orbital Language Ring and Bifrost Trajectory">'
        f'<title>Live GitHub Telemetry, Orbital Language Mix &amp; Bifrost Trajectory</title>'
        f'<defs>{base_styles(extra)}{defs_shell}{tm_defs}</defs>'
        f'{rect_shell}'
        f'<circle cx="320" cy="240" r="220" fill="url(#tmGlow1)" filter="url(#blur60)"/>'
        f'<circle cx="960" cy="240" r="210" fill="url(#tmGlow2)" filter="url(#blur60)"/>'
        # Headers
        f'<text class="jbb" x="42" y="54" font-size="12" fill="{p["cyan"]}" letter-spacing="2.1">// HELICARRIER FLIGHT DECK &#183; TELEMETRY</text>'
        f'<text class="sg" x="42" y="92" font-size="25" fill="{p["ink"]}">Flagship &amp; Live Repo Status</text>'
        f'<text class="jbb" x="752" y="54" font-size="12" fill="{p["pink"]}" letter-spacing="2.1">// ORBITAL CODEBASE SPECTRUM</text>'
        f'<text class="sg" x="752" y="92" font-size="25" fill="{p["ink"]}">Public Language Composition</text>'
        # Top-Left Slanted Blade Bay + Laser Cursor Sweep
        f'<rect x="42" y="114" width="684" height="252" rx="18" fill="{p["tile_fill"]}" stroke="{p["cyan"]}" stroke-opacity=".32"/>'
        f'<g clip-path="url(#bladeClip)">'
        f'<rect x="42" y="114" width="64" height="252" fill="{p["cyan"]}" fill-opacity=".06" class="scanx"/>'
        f'</g>'
        f'{"".join(blades)}'
        # Top-Right Orbital Spectrum Ring Panel
        f'<rect x="752" y="114" width="486" height="252" rx="18" fill="{p["tile_fill"]}" stroke="{p["pink"]}" stroke-opacity=".32"/>'
        f'<circle cx="{ocx}" cy="{ocy}" r="{orad}" fill="none" stroke="{p["bar_bg"]}" stroke-width="16"/>'
        f'{"".join(arcs)}'
        f'<circle cx="{ocx}" cy="{ocy}" r="54" fill="none" stroke="{p["border"]}" stroke-width="1.2" stroke-dasharray="6 4" class="spin2"/>'
        f'<text class="sg" x="{ocx}" y="{ocy+2}" font-size="22" fill="{p["ink"]}" text-anchor="middle">{len(items)}</text>'
        f'<text class="jbb" x="{ocx}" y="{ocy+18}" font-size="8.5" fill="{p["cyan"]}" text-anchor="middle" letter-spacing="1.2">LANGUAGES</text>'
        f'{"".join(legend_rows)}'
        # Bottom Ascending Bifrost Trajectory Panel
        f'<rect x="42" y="384" width="1196" height="222" rx="18" fill="{p["tile_fill"]}" stroke="{p["border"]}"/>'
        f'<text class="jbb" x="62" y="412" font-size="11" fill="{p["gold"]}" letter-spacing="1.9">// BIFROST ENGINEERING TRAJECTORY &#183; 2020 TO 2026</text>'
        f'<rect x="1038" y="396" width="180" height="24" rx="12" fill="{p["gold"]}" fill-opacity=".12" stroke="{p["gold"]}" stroke-opacity=".42"/>'
        f'<text class="jbb" x="1128" y="412" font-size="8.8" fill="{p["gold"]}" text-anchor="middle">6 YEARS &#183; 282+ COMMITS</text>'
        # Glowing Bifrost Bridge Path + Traveling Light Orbs
        f'<path d="{bifrost_d}" fill="none" stroke="url(#bifrostG)" stroke-width="6" stroke-opacity=".22" stroke-linecap="round"/>'
        f'<path d="{bifrost_d}" fill="none" stroke="url(#bifrostG)" stroke-width="2.6" stroke-linecap="round"/>'
        f'<circle r="4.5" fill="{p["cyan"]}" filter="url(#glow)"><animateMotion dur="4.6s" repeatCount="indefinite" path="{bifrost_d}"/></circle>'
        f'<circle r="3.5" fill="{p["gold"]}" filter="url(#glow)"><animateMotion dur="4.6s" begin="2.3s" repeatCount="indefinite" path="{bifrost_d}"/></circle>'
        f'{"".join(nodes)}'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# 8. SCARLET WITCH CHAOS HEX NEXUS & MULTIVERSE COMM-ARRAY (1280 x 540)
# ---------------------------------------------------------------------------
def build_connect(p):
    extra = (
        ".arrow{animation:nudge 1.8s ease-in-out infinite}\n"
        "@keyframes nudge{0%,100%{transform:translateX(0)}50%{transform:translateX(5px)}}\n"
        ".hexfloat{animation:hflt 5.2s ease-in-out infinite}\n"
        "@keyframes hflt{0%,100%{transform:translateY(0)}50%{transform:translateY(-7px)}}\n"
    )
    defs_shell, rect_shell = panel_shell(1280, 540, p, "cn", "pink", "gold")

    pcx, pcy = 276, 274
    wx, wy, ww, wh = pcx - 175, pcy - 196, 350, 392
    cn_defs = (
        f'<linearGradient id="kf" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="#000"/><stop offset=".12" stop-color="#fff"/><stop offset=".88" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
        f'<linearGradient id="kfb" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#000"/><stop offset=".03" stop-color="#fff"/><stop offset=".90" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
        f'<mask id="kmL" maskUnits="userSpaceOnUse" x="{wx}" y="{wy}" width="{ww}" height="{wh}">'
        f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="28" fill="url(#kf)"/></mask>'
        f'<mask id="kmB" maskUnits="userSpaceOnUse" x="{wx}" y="{wy}" width="{ww}" height="{wh}">'
        f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="28" fill="url(#kfb)"/></mask>'
        f'<radialGradient id="cGlow1"><stop offset="0" stop-color="{p["red"]}" stop-opacity=".30"/><stop offset="1" stop-color="{p["red"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="cGlow2"><stop offset="0" stop-color="{p["pink"]}" stop-opacity=".22"/><stop offset="1" stop-color="{p["pink"]}" stop-opacity="0"/></radialGradient>'
    )

    # Outer Scarlet Witch Rotating Chaos Hexagrams & Floating Hex Runes
    hex_pts_outer = " ".join(
        f"{204*math.cos(math.radians(60*i)):.1f},{204*math.sin(math.radians(60*i)):.1f}"
        for i in range(6)
    )
    hex_pts_inner = " ".join(
        f"{184*math.cos(math.radians(60*i + 30)):.1f},{184*math.sin(math.radians(60*i + 30)):.1f}"
        for i in range(6)
    )

    orbit_runes = []
    for i, ang_deg in enumerate([35, 145, 215, 325]):
        rx = pcx + 218 * math.cos(math.radians(ang_deg))
        ry = pcy + 218 * math.sin(math.radians(ang_deg))
        rcol = p["pink"] if i % 2 == 0 else p["red"]
        small_hex = " ".join(
            f"{rx + 11*math.cos(math.radians(60*k)):.1f},{ry + 11*math.sin(math.radians(60*k)):.1f}"
            for k in range(6)
        )
        orbit_runes.append(
            f'<g class="hexfloat" style="animation-delay:{i*0.7:.1f}s">'
            f'<polygon points="{small_hex}" fill="{rcol}" fill-opacity=".18" stroke="{rcol}" stroke-width="1.5" filter="url(#glow)"/>'
            f'<circle cx="{rx:.1f}" cy="{ry:.1f}" r="3" fill="{rcol}"/></g>'
        )

    wanda_anim = frame_sequence_svg(MEDIA["connect_wanda"], wx, wy, ww, wh, preserve="xMidYMid meet")

    # Chaos Energy Conduit Tendrils branching from Wanda Portal to the 3 Comm Rows
    tendrils = []
    for idx, (ty, tcol) in enumerate([(167, p["pink"]), (271, p["blue"]), (375, p["gold"])]):
        path_d = f"M 468 {pcy} C 508 {pcy}, 508 {ty}, 548 {ty}"
        tendrils.append(
            f'<path d="{path_d}" fill="none" stroke="{tcol}" stroke-opacity=".35" stroke-width="2" stroke-dasharray="6 4"/>'
            f'<circle r="4" fill="{tcol}" filter="url(#glow)">'
            f'<animateMotion dur="{2.2 + idx*0.4:.1f}s" repeatCount="indefinite" path="{path_d}"/></circle>'
        )

    # 6 Beveled Hex-Cut Chaos-Nexus Comm Pods (2x3 staggered honeycomb)
    links = [
        ("Portfolio", "abhi5heksah.in", "LIVE 3D", p["pink"],
         '<circle cx="0" cy="0" r="8" fill="none" stroke="C" stroke-width="1.8"/><path d="M-8 0h16M0-8c3 3 3 13 0 16M0-8c-3 3-3 13 0 16" fill="none" stroke="C" stroke-width="1.4"/>'),
        ("GitHub", "github.com/abhi5heksah", "REPOS", p["cyan"],
         '<circle cx="-5" cy="-5" r="2.5" fill="C"/><circle cx="5" cy="5" r="2.5" fill="C"/><circle cx="5" cy="-5" r="2.5" fill="C"/><path d="M-5-2.5v5a5 5 0 0 0 5 5h2.5M5-2.5v5" fill="none" stroke="C" stroke-width="1.7"/>'),
        ("LinkedIn", "in/abhi5heksah", "NETWORK", p["blue"],
         '<rect x="-8" y="-8" width="16" height="16" rx="3" fill="none" stroke="C" stroke-width="1.7"/><path d="M-4-1v5M-4-4.5v.5M0 4v-5c0-1.5 4-1.5 4 0v5" fill="none" stroke="C" stroke-width="1.7" stroke-linecap="round"/>'),
        ("Email", "abhisheksah2711@gmail.com", "DIRECT", p["green"],
         '<rect x="-9" y="-6" width="18" height="12" rx="2" fill="none" stroke="C" stroke-width="1.7"/><path d="M-8-5l8 6 8-6" fill="none" stroke="C" stroke-width="1.7" stroke-linecap="round"/>'),
        ("DEV / Hashnode", "@abhi5heksah", "WRITING", p["gold"],
         '<path d="M-7 6l1-4 9-9 3 3-9 9z" fill="none" stroke="C" stroke-width="1.7" stroke-linejoin="round"/><path d="M2-5l3 3" stroke="C" stroke-width="1.7"/>'),
        ("Medium / Linktree", "@abhi5heksah", "PORTAL", p["orange"],
         '<circle cx="0" cy="-5" r="3" fill="none" stroke="C" stroke-width="1.7"/><circle cx="-6" cy="5" r="2.6" fill="none" stroke="C" stroke-width="1.7"/><circle cx="6" cy="5" r="2.6" fill="none" stroke="C" stroke-width="1.7"/><path d="M0-2v3M0 1l-4 2.5M0 1l4 2.5" stroke="C" stroke-width="1.5"/>'),
    ]

    cards = []
    for idx, (title, sub, tag, col, ico_tpl) in enumerate(links):
        r = idx // 2
        c = idx % 2
        x_off = 12 if r == 1 else 0
        x = 548 + x_off + c * 350
        y = 124 + r * 104
        w, h = 328, 86
        cut = 14
        # Beveled chamfered Stark/Chaos Pod path
        pod_d = (
            f"M{x+cut} {y} H{x+w-cut} L{x+w} {y+cut} V{y+h-cut} "
            f"L{x+w-cut} {y+h} H{x+cut} L{x} {y+h-cut} V{y+cut} Z"
        )
        # Left Hex Socket centered at (x+34, y+43)
        hx, hy = x + 34, y + 43
        hex_ico = " ".join(
            f"{hx + 20*math.cos(math.radians(60*k + 30)):.1f},{hy + 20*math.sin(math.radians(60*k + 30)):.1f}"
            for k in range(6)
        )
        ico = ico_tpl.replace("C", col)
        delay = f"{0.25 + idx * 0.08:.2f}s"
        ripple_begin = f"{idx * 1.1:.1f}s"

        cards.append(
            f'<g class="fu" style="animation-delay:{delay}">'
            f'<path d="{pod_d}" fill="{p["tile_fill"]}" stroke="{p["border"]}" stroke-width="1.2"/>'
            # Sequential Chaos Energy Ripple Border
            f'<path d="{pod_d}" fill="none" stroke="{col}" stroke-width="1.8" stroke-opacity="0">'
            f'<animate attributeName="stroke-opacity" values="0;.85;0;0" keyTimes="0;.08;.24;1" dur="6.6s" begin="{ripple_begin}" repeatCount="indefinite"/>'
            f'</path>'
            # Left Accent Notch
            f'<rect x="{x+2}" y="{y+22}" width="3.5" height="{h-44}" rx="1.7" fill="{col}"/>'
            # Hexagon Icon Socket
            f'<polygon points="{hex_ico}" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-opacity=".55" stroke-width="1.4"/>'
            f'<g transform="translate({hx},{hy})">{ico}</g>'
            # Labels & Micro-tag
            f'<text class="sg" x="{x+68}" y="{y+36}" font-size="16" fill="{p["ink"]}">{esc(title)}</text>'
            f'<rect x="{x+w-88}" y="{y+16}" width="54" height="18" rx="9" fill="{col}" fill-opacity=".13" stroke="{col}" stroke-opacity=".4"/>'
            f'<text class="jbb" x="{x+w-61}" y="{y+28}" font-size="7.8" fill="{col}" text-anchor="middle">{esc(tag)}</text>'
            f'<text class="jb" x="{x+68}" y="{y+58}" font-size="11" fill="{p["muted"]}">{esc(sub)}</text>'
            # Animated Double Chevron Arrow
            f'<g class="arrow" transform="translate({x+w-22},{y+54})" style="animation-delay:{idx*0.2:.1f}s">'
            f'<path d="M-6-4l4 4-4 4M0-4l4 4-4 4" fill="none" stroke="{col}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></g>'
            f'</g>'
        )

    # Bottom Availability Telemetry Dock
    chips_bot = [
        ("FULL-STACK & RN", p["cyan"], 566),
        ("CRYPTO & FINTECH", p["pink"], 750),
        ("OPEN-SOURCE COLLABS", p["gold"], 944),
    ]
    bot_svgs = "".join(
        f'<circle cx="{cx}" cy="468" r="4" fill="{col}"/>'
        f'<text class="jbb" x="{cx+12}" y="472" font-size="9.8" fill="{p["muted"]}" letter-spacing="1.1">{esc(lbl)}</text>'
        for lbl, col, cx in chips_bot
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 540" width="1280" height="540" '
        f'role="img" aria-label="Scarlet Witch Chaos Hex Nexus — Assemble the Squad">'
        f'<title>Wanda Chaos Hex Nexus — Let&#39;s Build Something Legendary</title>'
        f'<defs>{base_styles(extra)}{defs_shell}{cn_defs}</defs>'
        f'{rect_shell}'
        f'<circle cx="{pcx}" cy="{pcy}" r="220" fill="url(#cGlow1)" filter="url(#blur60)"/>'
        f'<circle cx="900" cy="270" r="200" fill="url(#cGlow2)" filter="url(#blur60)"/>'
        # Left Wanda Chaos Hex Containment Portal
        f'<g transform="translate({pcx},{pcy})">'
        f'<g class="spin"><polygon points="{hex_pts_outer}" fill="none" stroke="{p["red"]}" stroke-width="1.6" stroke-opacity=".55" stroke-dasharray="18 8"/></g>'
        f'<g class="spin2"><polygon points="{hex_pts_inner}" fill="none" stroke="{p["pink"]}" stroke-width="1.4" stroke-opacity=".48" stroke-dasharray="10 6"/></g>'
        f'<circle cx="0" cy="0" r="192" fill="none" stroke="{p["gold"]}" stroke-width="1.1" stroke-opacity=".32" stroke-dasharray="4 8"/>'
        f'</g>'
        f'<g mask="url(#kmL)"><g mask="url(#kmB)">{wanda_anim}</g></g>'
        f'{"".join(orbit_runes)}'
        f'<rect x="44" y="42" width="194" height="28" rx="14" fill="#0b0d13" fill-opacity=".8" stroke="{p["pink"]}" stroke-opacity=".5"/>'
        f'<circle cx="62" cy="56" r="4" fill="{p["pink"]}"><animate attributeName="opacity" values="1;.25;1" dur="1.5s" repeatCount="indefinite"/></circle>'
        f'<text class="jbb" x="148" y="60" font-size="9.5" fill="{p["pink"]}" text-anchor="middle" letter-spacing="1.2">WANDA &#183; CHAOS NEXUS</text>'
        f'<text class="jb" x="{pcx}" y="502" font-size="10.2" fill="{p["muted"]}" text-anchor="middle" letter-spacing="1.4">MULTIVERSE UPLINK &#183; NOIDA, INDIA (IST)</text>'
        # Chaos Energy Conduit Tendrils to Right Comm Array
        f'{"".join(tendrils)}'
        # Right Header
        f'<text class="jbb" x="548" y="54" font-size="12" fill="{p["pink"]}" letter-spacing="2.1">// ASSEMBLE THE SQUAD &#183; DIRECT UPLINK</text>'
        f'<text class="sg" x="548" y="96" font-size="28" fill="{p["ink"]}">Let&#39;s build something legendary</text>'
        f'<rect x="1034" y="66" width="204" height="28" rx="14" fill="{p["green"]}" fill-opacity=".10" stroke="{p["green"]}" stroke-opacity=".42"/>'
        f'<circle cx="1050" cy="80" r="4" fill="{p["green"]}"><animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></circle>'
        f'<text class="jbb" x="1142" y="84" font-size="9.5" fill="{p["green"]}" text-anchor="middle" letter-spacing="1">SIGNAL LOCKED &#183; OPEN</text>'
        # 6 Beveled Chaos-Nexus Comm Pods
        f'{"".join(cards)}'
        # Bottom Availability Telemetry Dock
        f'<rect x="548" y="440" width="690" height="56" rx="14" fill="{p["tile_fill"]}" stroke="{p["border"]}"/>'
        f'{bot_svgs}'
        f'<text class="jbb" x="1220" y="472" font-size="9.5" fill="{p["cyan"]}" text-anchor="end" letter-spacing="1.1">READY TO SHIP</text>'
        f'</svg>'
    )


def main():
    d = gather()
    panels = {
        "hero": lambda p: build_hero(p, d),
        "avengers-protocol": lambda p: build_protocol(p, d),
        "arsenal-stack": lambda p: build_arsenal(p),
        "shield-id": lambda p: build_shield_id(p, d),
        "squad-domains": lambda p: build_squad_domains(p),
        "benchmarks-roadmap": lambda p: build_benchmarks_roadmap(p),
        "telemetry": lambda p: build_telemetry(p, d),
        "connect": lambda p: build_connect(p),
    }
    for name, fn in panels.items():
        for mode, palette in [("dark", DARK), ("light", LIGHT)]:
            out_path = OUT / f"{name}-{mode}.svg"
            out_path.write_text(fn(palette), encoding="utf-8")
            print(f"wrote {out_path.name} ({out_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
