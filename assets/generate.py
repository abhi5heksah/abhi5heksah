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
# 1. HERO BANNER (1280 x 560) — Real Animated Iron Man Mark-50 Suit-Up + HUD
# ---------------------------------------------------------------------------
def build_hero(p, d):
    extra = (
        ".role{opacity:0;animation:role 13.2s cubic-bezier(.2,.8,.2,1) infinite}\n"
        "@keyframes role{0%{opacity:0;transform:translateY(14px)}3.5%{opacity:1;transform:translateY(0)}"
        "21%{opacity:1;transform:translateY(0)}24%{opacity:0;transform:translateY(-14px)}100%{opacity:0;transform:translateY(-14px)}}\n"
        ".chakra{animation:rise 5s ease-in-out infinite}\n"
        "@keyframes rise{0%{transform:translateY(0);opacity:0}18%{opacity:.85}80%{opacity:.5}100%{transform:translateY(-110px);opacity:0}}\n"
        "@media (prefers-reduced-motion:reduce){.role-extra{display:none!important}}\n"
    )
    defs_shell, rect_shell = panel_shell(1280, 560, p, "h", "cyan", "red")
    # Video placement: 360x508 uncropped portrait on right (x=864..1224, y=26..534)
    vx, vy, vw, vh = 864, 26, 360, 508
    hero_defs = (
        f'<linearGradient id="nameG" x1="0" y1="0" x2="1" y2="0" gradientUnits="objectBoundingBox">'
        f'<stop offset="0" stop-color="{p["cyan"]}"/><stop offset=".5" stop-color="{p["gold"]}"/>'
        f'<stop offset="1" stop-color="{p["red"]}"/>'
        f'<animateTransform attributeName="gradientTransform" type="translate" values="-.25 0;.25 0;-.25 0" dur="7s" repeatCount="indefinite"/>'
        f'</linearGradient>'
        f'<linearGradient id="vfadeL" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="#000"/><stop offset=".14" stop-color="#fff"/><stop offset=".88" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
        f'<linearGradient id="vfadeB" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#000"/><stop offset=".02" stop-color="#fff"/><stop offset=".88" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
        f'<mask id="vmaskL" maskUnits="userSpaceOnUse" x="{vx}" y="{vy}" width="{vw}" height="{vh}">'
        f'<rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="url(#vfadeL)"/></mask>'
        f'<mask id="vmaskB" maskUnits="userSpaceOnUse" x="{vx}" y="{vy}" width="{vw}" height="{vh}">'
        f'<rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="url(#vfadeB)"/></mask>'
        f'<radialGradient id="auraC"><stop offset="0" stop-color="{p["cyan"]}" stop-opacity=".24"/><stop offset="1" stop-color="{p["cyan"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="auraR"><stop offset="0" stop-color="{p["red"]}" stop-opacity=".22"/><stop offset="1" stop-color="{p["red"]}" stop-opacity="0"/></radialGradient>'
        f'<clipPath id="cardClip"><rect width="1280" height="560" rx="24"/></clipPath>'
    )
    roles = [
        ("Full Stack &amp; React Native Architect", p["cyan"], "0s", ""),
        ("Next.js &amp; Expo Mobile Builder", p["gold"], "3.3s", " role-extra"),
        ("Zero-Plaintext Crypto &amp; FinTech", p["red"], "6.6s", " role-extra"),
        ("PostgreSQL Concurrency Engineer", p["green"], "9.9s", " role-extra"),
    ]
    role_svg = "".join(
        f'<g class="role{extra_cls}" style="animation-delay:{delay}">'
        f'<rect x="52" y="236" width="8" height="24" rx="4" fill="{col}"/>'
        f'<text class="sg" x="72" y="255" font-size="22" fill="{p["ink"]}">{label}</text>'
        f'</g>'
        for label, col, delay, extra_cls in roles
    )

    stats = [
        (str(d["public_repos"]), "PUBLIC REPOS", p["cyan"]),
        (d["prod_commits_display"], "COMMITS (LIVE)" if d["contributions_year"] else "PROD COMMITS", p["gold"]),
        (str(len(facts.FLAGSHIPS)), "FLAGSHIPS", p["red"]),
        ("OPEN TO", "COLLAB", p["green"]),
    ]
    pills = []
    px = 52
    for val, lbl, col in stats:
        w = 138 if len(val) <= 4 else 150
        pills.append(
            f'<g class="fu" style="animation-delay:.7s">'
            f'<rect x="{px}" y="388" width="{w}" height="68" rx="14" fill="{p["tile_fill"]}" stroke="{p["border"]}"/>'
            f'<rect x="{px+14}" y="400" width="22" height="3" rx="1.5" fill="{col}"/>'
            f'<text class="sg" x="{px+14}" y="430" font-size="22" fill="{p["ink"]}">{val}</text>'
            f'<text class="jb" x="{px+14}" y="446" font-size="9.5" fill="{p["muted"]}" letter-spacing="1.3">{lbl}</text>'
            f'</g>'
        )
        px += w + 14

    particles = "".join(
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col}" class="chakra" style="animation-delay:{dl}"/>'
        for cx, cy, r, col, dl in [
            (850, 470, 2.5, p["cyan"], "0s"),
            (920, 490, 3.0, p["gold"], "1.1s"),
            (1160, 460, 2.2, p["cyan"], "2.3s"),
            (1200, 440, 2.8, p["red"], "0.7s"),
            (980, 495, 2.0, p["gold"], "3.1s"),
        ]
    )

    video_block = frame_sequence_svg(MEDIA["hero_im"], vx, vy, vw, vh, preserve="xMidYMid meet")

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 560" width="1280" height="560" '
        f'role="img" aria-label="Abhishek Kumar Sah — Stark HUD Hero">'
        f'<title>Abhishek Kumar Sah — Full Stack &amp; React Native Developer</title>'
        f'<defs>{base_styles(extra)}{defs_shell}{hero_defs}</defs>'
        f'<g clip-path="url(#cardClip)">'
        f'{rect_shell}'
        f'<g filter="url(#blur60)">'
        f'<circle cx="240" cy="140" r="190" fill="url(#auraR)"/>'
        f'<circle cx="1044" cy="280" r="220" fill="url(#auraC)"/>'
        f'</g>'
        f'{marvel_art.avengers_crest(310, 320, scale=1.55, color=p["cyan"], opacity="0.045")}'
        # Real Animated Mark-50 Iron Man Suit-Up Video Sequence (Uncropped Full Head + Suit)
        f'<g mask="url(#vmaskL)"><g mask="url(#vmaskB)">{video_block}</g></g>'
        # JARVIS Holographic Targeting Reticle Overlaid Around Iron Man
        f'<g opacity="0.48">'
        f'<circle cx="1044" cy="280" r="210" fill="none" stroke="{p["cyan"]}" stroke-width="1" stroke-dasharray="16 10 4 10" class="spin2"/>'
        f'<circle cx="1044" cy="280" r="184" fill="none" stroke="{p["gold"]}" stroke-width="1.2" stroke-dasharray="36 22" class="spin"/>'
        f'</g>'
        f'{particles}'
        # Top Stark-OS Terminal Pill
        f'<g class="fi">'
        f'<rect x="52" y="38" width="520" height="36" rx="10" fill="{p["tile_fill"]}" stroke="{p["border"]}"/>'
        f'<circle cx="72" cy="56" r="5" fill="{p["red"]}"/>'
        f'<circle cx="90" cy="56" r="5" fill="{p["gold"]}"/>'
        f'<circle cx="108" cy="56" r="5" fill="{p["green"]}"/>'
        f'<text class="jb" x="128" y="60" font-size="12" fill="{p["muted"]}">jarvis@stark-tower:~$ assemble --profile abhi5heksah</text>'
        f'<rect x="514" y="48" width="7" height="15" fill="{p["cyan"]}" class="blink"/>'
        f'</g>'
        # Top-Right MARK-50 LIVE indicator
        f'<g class="fi">'
        f'<rect x="1032" y="38" width="196" height="32" rx="16" fill="{p["card"]}" fill-opacity=".82" stroke="{p["cyan"]}" stroke-opacity=".48"/>'
        f'<circle cx="1050" cy="54" r="4.5" fill="{p["green"]}"><animate attributeName="opacity" values="1;.25;1" dur="1.7s" repeatCount="indefinite"/></circle>'
        f'<text class="jbb" x="1064" y="58" font-size="10.2" fill="{p["cyan"]}" letter-spacing="1.2">MARK-50 &#183; JARVIS</text>'
        f'</g>'
        # Left Typography (Clean separation from right video & clean vertical rhythm)
        f'<text class="sgm fu" x="52" y="128" font-size="22" fill="{p["muted"]}" style="animation-delay:.15s">Hi, I&#39;m</text>'
        f'<text class="sg fu" x="52" y="188" font-size="48" fill="url(#nameG)" letter-spacing="-0.8" style="animation-delay:.25s">Abhishek Kumar Sah</text>'
        f'{role_svg}'
        f'<text class="sgm fu" x="52" y="308" font-size="16" fill="{p["muted"]}" style="animation-delay:.45s">Architecting multi-portal Next.js platforms, Expo React Native apps &amp;</text>'
        f'<text class="sgm fu" x="52" y="334" font-size="16" fill="{p["muted"]}" style="animation-delay:.5s">zero-plaintext FinTech &amp; HealthTech systems &#8212; built to survive load.</text>'
        f'{"".join(pills)}'
        f'<text class="jb fi" x="52" y="504" font-size="11.5" fill="{p["faint"]}" letter-spacing="1.3" style="animation-delay:.9s">'
        f'<tspan fill="{p["gold"]}">STARK PROTOCOL &#183;</tspan> &#8220;I don&#39;t just ship UI. I armor the entire stack.&#8221;</text>'
        f'</g></svg>'
    )


# ---------------------------------------------------------------------------
# 2. MY AVENGERS PROTOCOL (1280 x 520) — Real Animated Cap + Mjolnir Lightning
# ---------------------------------------------------------------------------
def build_protocol(p, d):
    defs_shell, rect_shell = panel_shell(1280, 520, p, "ap", "red", "cyan")
    vx, vy, vw, vh = 28, 114, 520, 292
    proto_defs = (
        f'<linearGradient id="artF" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="#000"/><stop offset=".06" stop-color="#fff"/><stop offset=".84" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
        f'<linearGradient id="artFB" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#000"/><stop offset=".05" stop-color="#fff"/><stop offset=".94" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
        f'<mask id="amL" maskUnits="userSpaceOnUse" x="{vx}" y="{vy}" width="{vw}" height="{vh}">'
        f'<rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" rx="16" fill="url(#artF)"/></mask>'
        f'<mask id="amB" maskUnits="userSpaceOnUse" x="{vx}" y="{vy}" width="{vw}" height="{vh}">'
        f'<rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" rx="16" fill="url(#artFB)"/></mask>'
        f'<radialGradient id="warmP"><stop offset="0" stop-color="{p["blue"]}" stop-opacity=".28"/><stop offset="1" stop-color="{p["blue"]}" stop-opacity="0"/></radialGradient>'
    )
    pillar_svgs = []
    py = 176
    for i, pil in enumerate(facts.HERO_PILLARS):
        col = p[pil["accent"]]
        delay = f"{0.45 + i * 0.16:.2f}s"
        if pil["hero"] == "IRON MAN":
            ico = f'<circle cx="0" cy="0" r="10" fill="none" stroke="{col}" stroke-width="2"/><polygon points="0,-6 5,4 -5,4" fill="{col}"/>'
        elif pil["hero"] == "CAPTAIN AMERICA":
            ico = f'<circle cx="0" cy="0" r="10" fill="none" stroke="{col}" stroke-width="2"/><circle cx="0" cy="0" r="5" fill="none" stroke="{col}" stroke-width="1.6"/><circle cx="0" cy="0" r="2" fill="{col}"/>'
        else:
            ico = f'<rect x="-9" y="-8" width="18" height="16" rx="3" fill="none" stroke="{col}" stroke-width="2"/><path d="M-4 0h8M0-4v8" stroke="{col}" stroke-width="2" stroke-linecap="round"/>'

        pillar_svgs.append(
            f'<g class="fl" style="animation-delay:{delay}">'
            f'<rect x="576" y="{py}" width="44" height="44" rx="12" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-opacity=".4"/>'
            f'<g transform="translate(598,{py+22})">{ico}</g>'
            f'<text class="jbb" x="636" y="{py+13}" font-size="10.2" fill="{col}" letter-spacing="1.4">{esc(pil["hero"])} &#183; {esc(pil["codename"])}</text>'
            f'<text class="sg" x="636" y="{py+32}" font-size="17" fill="{p["ink"]}">{esc(pil["title"])}</text>'
            f'<text class="jb" x="636" y="{py+52}" font-size="11.8" fill="{p["muted"]}">{esc(pil["desc"])}</text>'
            f'</g>'
        )
        py += 86

    cap_anim = frame_sequence_svg(MEDIA["protocol_cap"], 28, 114, 520, 292, preserve="xMidYMid meet")

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 520" width="1280" height="520" '
        f'role="img" aria-label="My Avengers Protocol">'
        f'<title>My Avengers Protocol — How I Engineer</title>'
        f'<defs>{base_styles()}{defs_shell}{proto_defs}</defs>'
        f'{rect_shell}'
        f'<circle cx="290" cy="270" r="230" fill="url(#warmP)" filter="url(#blur60)"/>'
        # Left Real Animated Cap + Mjolnir Lightning Sequence (Uncropped 16:9 HUD Viewport)
        f'<rect x="28" y="108" width="520" height="304" rx="18" fill="{p["tile_fill"]}" stroke="{p["cyan"]}" stroke-opacity=".3"/>'
        f'<g mask="url(#amL)"><g mask="url(#amB)">{cap_anim}</g></g>'
        f'<rect x="46" y="70" width="184" height="26" rx="13" fill="#0b0d13" fill-opacity=".75" stroke="{p["cyan"]}" stroke-opacity=".45"/>'
        f'<text class="jbb" x="138" y="87" font-size="9.5" fill="{p["cyan"]}" text-anchor="middle" letter-spacing="1.2">CAPTAIN &#215; MJOLNIR</text>'
        f'<text class="jb" x="288" y="446" font-size="10.5" fill="{p["muted"]}" text-anchor="middle" letter-spacing="1.5">SECURITY SHIELD &#215; REAL-TIME THUNDER</text>'
        # Right Editorial Stack
        f'<g class="fu" style="animation-delay:.15s">'
        f'<text class="jbb" x="576" y="64" font-size="12" fill="{p["red"]}" letter-spacing="2.1">// MY AVENGERS PROTOCOL</text>'
        f'<text class="sg" x="576" y="106" font-size="29" fill="{p["ink"]}" letter-spacing="-.4">Assemble systems that never break</text>'
        f'<text class="sgm" x="576" y="138" font-size="14.5" fill="{p["muted"]}">Full Stack &amp; React Native Dev @ Nerditia by day &#8212; high-integrity builder by night.</text>'
        f'</g>'
        f'{"".join(pillar_svgs)}'
        f'<line x1="576" y1="452" x2="1220" y2="452" stroke="{p["border"]}" stroke-width="1"/>'
        f'<text class="jb fi" x="576" y="482" font-size="12" fill="{p["muted"]}" style="animation-delay:.9s">'
        f'<tspan fill="{p["gold"]}">&#9670;</tspan> {d["public_repos"]} PUBLIC REPOS &#183; {d["prod_commits_display"]} COMMITS &#183; {d["followers"]} FOLLOWERS</text>'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# 3. INFINITY TECH ARSENAL (1280 x 500) — Real Animated Iron Man Repulsor Beam
# ---------------------------------------------------------------------------
def build_arsenal(p):
    extra = (
        ".chip{animation:pop .55s cubic-bezier(.2,.8,.3,1.25) both}\n"
        "@keyframes pop{0%{opacity:0;transform:translateX(-18px) scale(.84)}70%{opacity:1;transform:translateX(2px) scale(1.03)}100%{opacity:1;transform:translateX(0) scale(1)}}\n"
        ".beam{animation:flick 4.5s ease-in-out infinite}\n"
        "@keyframes flick{0%,100%{opacity:.52}18%{opacity:.78}32%{opacity:.44}55%{opacity:.82}75%{opacity:.56}}\n"
        ".dust{animation:drift 7s linear infinite}\n"
        "@keyframes drift{0%{transform:translate(0,0);opacity:0}18%{opacity:.75}85%{opacity:.5}100%{transform:translate(46px,-26px);opacity:0}}\n"
    )
    defs_shell, rect_shell = panel_shell(1280, 500, p, "ar", "gold", "cyan")
    ar_defs = (
        f'<linearGradient id="beamG" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="#ffe9b0" stop-opacity=".85"/>'
        f'<stop offset=".22" stop-color="{p["cyan"]}" stop-opacity=".30"/>'
        f'<stop offset="1" stop-color="{p["cyan"]}" stop-opacity=".02"/></linearGradient>'
        f'<linearGradient id="artM_L" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="#000"/><stop offset=".06" stop-color="#fff"/><stop offset=".78" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
        f'<linearGradient id="artM_B" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#000"/><stop offset=".06" stop-color="#fff"/><stop offset=".94" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
        f'<mask id="arMaskL" maskUnits="userSpaceOnUse" x="24" y="160" width="420" height="174">'
        f'<rect x="24" y="160" width="420" height="174" fill="url(#artM_L)"/></mask>'
        f'<mask id="arMaskB" maskUnits="userSpaceOnUse" x="24" y="160" width="420" height="174">'
        f'<rect x="24" y="160" width="420" height="174" fill="url(#artM_B)"/></mask>'
        f'<radialGradient id="repCore"><stop offset="0" stop-color="#fff6d8" stop-opacity=".95"/>'
        f'<stop offset=".35" stop-color="{p["cyan"]}" stop-opacity=".5"/><stop offset="1" stop-color="{p["cyan"]}" stop-opacity="0"/></radialGradient>'
        f'<filter id="softb" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="16"/></filter>'
    )

    chips = []
    cols = 3
    start_x = 468
    start_y = 148
    cw, ch, gx, gy = 244, 46, 16, 12
    for idx, (tech, hero, acc) in enumerate(facts.TECH_ARSENAL):
        r = idx // cols
        c = idx % cols
        x = start_x + c * (cw + gx)
        y = start_y + r * (ch + gy)
        col = p[acc]
        delay = f"{0.25 + idx * 0.045:.2f}s"
        chips.append(
            f'<g class="chip" style="animation-delay:{delay}">'
            f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="12" fill="{p["card"]}" fill-opacity=".86" stroke="{col}" stroke-opacity=".48" stroke-width="1.3"/>'
            f'<circle cx="{x+18}" cy="{y+23}" r="4.5" fill="{col}"/>'
            f'<text class="sg" x="{x+32}" y="{y+28}" font-size="14" fill="{p["ink"]}">{esc(tech)}</text>'
            f'<text class="jb" x="{x+cw-12}" y="{y+27}" font-size="9" fill="{p["muted"]}" text-anchor="end" letter-spacing="0.8">{esc(hero)}</text>'
            f'</g>'
        )

    dust = "".join(
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{p["cyan"]}" class="dust" style="animation-delay:{dl}"/>'
        for cx, cy, r, dl in [
            (380, 240, 2.2, "0s"),
            (440, 200, 1.8, "1.2s"),
            (520, 310, 2.5, "2.4s"),
            (680, 180, 2.0, "0.6s"),
            (840, 360, 2.2, "3.1s"),
        ]
    )

    im_blast = frame_sequence_svg(MEDIA["arsenal_im"], 24, 160, 420, 174, preserve="xMidYMid meet")

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 500" width="1280" height="500" '
        f'role="img" aria-label="Infinity Tech Arsenal">'
        f'<title>Infinity Tech Arsenal — Production Stack</title>'
        f'<defs>{base_styles(extra)}{defs_shell}{ar_defs}</defs>'
        f'{rect_shell}'
        # Repulsor beam cone shooting from Iron Man's palm across the chips
        f'<g class="beam">'
        f'<path d="M352 246 L1254 58 L1254 452 Z" fill="url(#beamG)"/>'
        f'<path d="M352 246 L1254 128 L1254 378 Z" fill="url(#beamG)" opacity=".55" filter="url(#softb)"/>'
        f'</g>'
        # Real Animated Iron Man Repulsor Blast Sequence on Left (Uncropped Wide Frame)
        f'<rect x="24" y="154" width="420" height="186" rx="16" fill="{p["tile_fill"]}" stroke="{p["gold"]}" stroke-opacity=".3"/>'
        f'<g mask="url(#arMaskL)"><g mask="url(#arMaskB)">{im_blast}</g></g>'
        f'<circle cx="352" cy="246" r="54" fill="url(#repCore)" class="beam"/>'
        f'{dust}'
        # Header
        f'<g class="fu" style="animation-delay:.12s">'
        f'<text class="jbb" x="468" y="62" font-size="12" fill="{p["gold"]}" letter-spacing="2.1">// INFINITY TECH ARSENAL</text>'
        f'<text class="sg" x="468" y="104" font-size="28" fill="{p["ink"]}" letter-spacing="-.4">Tools I armor production with</text>'
        f'<rect x="1032" y="74" width="196" height="30" rx="15" fill="{p["cyan"]}" fill-opacity=".1" stroke="{p["cyan"]}" stroke-opacity=".4"/>'
        f'<text class="jbb" x="1130" y="93" font-size="10.2" fill="{p["cyan"]}" text-anchor="middle" letter-spacing="1.1">18 SYSTEMS MASTERED</text>'
        f'</g>'
        f'{"".join(chips)}'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# 4. SWINGING S.H.I.E.L.D. ID (REAL GITHUB PHOTO!) + LIVE DASHBOARD (1280 x 620)
# ---------------------------------------------------------------------------
def build_shield_id(p, d):
    extra = (
        ".swing{transform-box:view-box;transform-origin:212px -40px;"
        "animation:drop 2.2s cubic-bezier(.3,1,.5,1) both, sway 6.4s ease-in-out 2.2s infinite}\n"
        "@keyframes drop{0%{transform:translateY(-640px)}24%{transform:translateY(0) rotate(0deg)}"
        "44%{transform:rotate(3.0deg)}64%{transform:rotate(-2.0deg)}82%{transform:rotate(1.0deg)}100%{transform:rotate(0deg)}}\n"
        "@keyframes sway{0%,100%{transform:rotate(-1.6deg)}50%{transform:rotate(1.6deg)}}\n"
        ".foil{animation:foil 6.5s ease-in-out infinite}\n"
        "@keyframes foil{0%{transform:translateX(-330px)}55%,100%{transform:translateX(370px)}}\n"
        ".scan{animation:scan 3.4s ease-in-out infinite}\n"
        "@keyframes scan{0%,100%{transform:translateY(0px);opacity:.85}50%{transform:translateY(164px);opacity:.35}}\n"
    )
    defs_shell, rect_shell = panel_shell(1280, 620, p, "sid", "cyan", "red")

    tiles = [
        (str(d["public_repos"]), "PUBLIC REPOS", p["cyan"]),
        (d["prod_commits_display"], "YEAR CONTRIBUTIONS" if d["contributions_year"] else "PROD COMMITS", p["gold"]),
        (str(len(facts.FLAGSHIPS)), "FLAGSHIP SYSTEMS", p["red"]),
        (str(d["followers"]), "FOLLOWERS", p["green"]),
    ]
    tile_svgs = []
    tx = 420.0
    for idx, (val, lbl, col) in enumerate(tiles):
        delay = f"{0.45 + idx * 0.1:.2f}s"
        tile_svgs.append(
            f'<g class="fu" style="animation-delay:{delay}">'
            f'<rect x="{tx:.1f}" y="132" width="194" height="94" rx="15" fill="{p["tile_fill"]}" stroke="{p["border"]}"/>'
            f'<rect x="{tx+18:.1f}" y="146" width="22" height="3" rx="1.5" fill="{col}"/>'
            f'<circle cx="{tx+168:.1f}" cy="158" r="12" fill="{col}" fill-opacity=".14"/>'
            f'<circle cx="{tx+168:.1f}" cy="158" r="5" fill="{col}"/>'
            f'<text class="sg" x="{tx+18:.1f}" y="194" font-size="32" fill="{p["ink"]}">{esc(val)}</text>'
            f'<text class="jb" x="{tx+18:.1f}" y="214" font-size="9.8" fill="{p["muted"]}" letter-spacing="1.4">{lbl}</text>'
            f'</g>'
        )
        tx += 208.5

    mission_repo_map = {
        "Ek Jyot Monorepo": "EKJYOT",
        "Safar-e-90s": "safar",
        "ArogyaDesk": "ArogyaDesk",
        "abhisheksah_portfolio": "abhisheksah_portfolio",
        "DailyEarn": "Dailyearn_web",
        "Ek Jyot Mobile": "Ek_Jyot_Mobile",
    }
    missions = []
    for m in facts.TOP_MISSIONS:
        rkey = mission_repo_map.get(m["name"])
        live_c = d["mission_commits"].get(rkey)
        missions.append({**m, "commits": live_c if live_c else m["commits"]})

    max_c = max(m["commits"] for m in missions)
    bars = []
    by = 304
    for idx, m in enumerate(missions):
        col = p[m["accent"]]
        bw = (m["commits"] / max_c) * 190.0
        dur = f"{1.2 + idx * 0.15:.2f}s"
        bars.append(
            f'<text class="jb" x="442" y="{by}" font-size="11.5" fill="{p["ink"]}">{esc(m["name"])}</text>'
            f'<text class="jb" x="442" y="{by+13}" font-size="9.2" fill="{p["muted"]}">{esc(m["hero"])} &#183; {esc(m["note"])}</text>'
            f'<rect x="618" y="{by-9}" width="190" height="14" rx="7" fill="{p["bar_bg"]}"/>'
            f'<rect x="618" y="{by-9}" width="{bw:.1f}" height="14" rx="7" fill="{col}">'
            f'<animate attributeName="width" values="0;{bw:.1f}" dur="{dur}" fill="freeze" calcMode="spline" keySplines=".2 .8 .2 1"/>'
            f'</rect>'
            f'<text class="jbb" x="{626 + bw:.1f}" y="{by+2}" font-size="11.5" fill="{p["ink"]}">{m["commits"]}</text>'
        )
        by += 44

    squad_rows = []
    sy = 306
    for hero, domain, acc in [
        ("Iron Man", "Ek Jyot · Full Stack", "cyan"),
        ("Wanda", "Safar-e-90s · Audio UI", "pink"),
        ("Hulk", "ArogyaDesk · GiST DB", "green"),
        ("Dr. Strange", "3D Portfolio · Groq AI", "gold"),
        ("Capt. America", "DailyEarn · AES-GCM", "red"),
        ("Rocket", "Ek Jyot Mobile · Expo", "orange"),
    ]:
        col = p[acc]
        squad_rows.append(
            f'<circle cx="922" cy="{sy-4}" r="4.5" fill="{col}"/>'
            f'<text class="jbb" x="936" y="{sy}" font-size="11.5" fill="{p["ink"]}">{esc(hero)}</text>'
            f'<text class="jb" x="1220" y="{sy}" font-size="10.5" fill="{p["muted"]}" text-anchor="end">{esc(domain)}</text>'
        )
        sy += 42

    live_label = f"LIVE &#183; {NOW.strftime('%b %d, %Y').upper()}" if d["live"] else "VERIFIED &#183; DEC 2026"
    avatar_uri = f"data:image/jpeg;base64,{MEDIA['avatar_b64']}"

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 620" width="1280" height="620" '
        f'role="img" aria-label="S.H.I.E.L.D. ID Card with Real Photo and Avengers Mission Dashboard">'
        f'<title>S.H.I.E.L.D. Clearance Card &amp; Avengers Mission Dashboard</title>'
        f'<defs>{base_styles(extra)}{defs_shell}'
        f'<linearGradient id="strapG" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="#7c1920"/><stop offset=".5" stop-color="#e2383f"/><stop offset="1" stop-color="#7c1920"/></linearGradient>'
        f'<linearGradient id="idbg" x1="0" y1="0" x2=".7" y2="1">'
        f'<stop offset="0" stop-color="#1b2236"/><stop offset=".55" stop-color="#141824"/><stop offset="1" stop-color="#1e1714"/></linearGradient>'
        f'<linearGradient id="metal" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#e3e7ef"/><stop offset=".45" stop-color="#9aa1b2"/><stop offset="1" stop-color="#cbd5e1"/></linearGradient>'
        f'<linearGradient id="foilG" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{p["cyan"]}" stop-opacity="0"/><stop offset=".4" stop-color="{p["cyan"]}" stop-opacity=".14"/>'
        f'<stop offset=".5" stop-color="#ffffff" stop-opacity=".22"/><stop offset=".6" stop-color="{p["gold"]}" stop-opacity=".14"/>'
        f'<stop offset="1" stop-color="{p["gold"]}" stop-opacity="0"/></linearGradient>'
        f'<clipPath id="idClip"><rect x="56" y="148" width="312" height="432" rx="20"/></clipPath>'
        f'<clipPath id="photoClip"><rect x="130" y="198" width="164" height="178" rx="16"/></clipPath>'
        f'<filter id="shadow" x="-30%" y="-30%" width="160%" height="160%">'
        f'<feDropShadow dx="0" dy="14" stdDeviation="16" flood-color="#000" flood-opacity="{p["shadow_op"]}"/></filter>'
        f'</defs>'
        f'{rect_shell}'
        # Dashboard Header
        f'<g class="fu" style="animation-delay:.12s">'
        f'<text class="jbb" x="420" y="54" font-size="12" fill="{p["cyan"]}" letter-spacing="2.1">// AVENGERS MISSION DASHBOARD</text>'
        f'<text class="sg" x="420" y="96" font-size="28" fill="{p["ink"]}" letter-spacing="-.4">Stats from the field</text>'
        f'<g transform="translate(1046,72)">'
        f'<rect x="0" y="-19" width="194" height="28" rx="14" fill="{p["green"]}" fill-opacity=".1" stroke="{p["green"]}" stroke-opacity=".4"/>'
        f'<circle cx="16" cy="-5" r="4" fill="{p["green"]}"><animate attributeName="opacity" values="1;.2;1" dur="1.6s" repeatCount="indefinite"/></circle>'
        f'<text class="jbb" x="28" y="-1" font-size="9.6" fill="{p["green"]}" letter-spacing="1.1">{live_label}</text>'
        f'</g></g>'
        f'{"".join(tile_svgs)}'
        # Top Missions Chart Box
        f'<g class="fu" style="animation-delay:.8s">'
        f'<rect x="420" y="246" width="458" height="316" rx="16" fill="{p["tile_fill"]}" stroke="{p["border"]}"/>'
        f'<text class="jbb" x="442" y="274" font-size="10.5" fill="{p["muted"]}" letter-spacing="1.7">TOP MISSIONS &#183; VERIFIED COMMITS</text>'
        f'{"".join(bars)}'
        f'</g>'
        # Squad Roster Box
        f'<g class="fu" style="animation-delay:.95s">'
        f'<rect x="896" y="246" width="344" height="316" rx="16" fill="{p["tile_fill"]}" stroke="{p["border"]}"/>'
        f'<text class="jbb" x="918" y="274" font-size="10.5" fill="{p["muted"]}" letter-spacing="1.7">AVENGERS SQUAD ASSIGNMENTS</text>'
        f'{"".join(squad_rows)}'
        f'</g>'
        # Swinging Lanyard ID Badge (Left) with Abhishek's REAL GitHub Profile Photo
        f'<g class="swing">'
        f'<path d="M188 -44 L198 134 L226 134 L236 -44 Z" fill="url(#strapG)"/>'
        f'<text class="jbb" x="212" y="64" font-size="8.5" fill="#ffd9a0" text-anchor="middle" letter-spacing="1.4" transform="rotate(-90 212 64)">STARK &#183; LEVEL 10</text>'
        f'<rect x="194" y="128" width="36" height="24" rx="6" fill="url(#metal)" stroke="#64748b" stroke-width="1.2"/>'
        f'<circle cx="212" cy="140" r="4" fill="#1e293b"/>'
        f'<g filter="url(#shadow)">'
        f'<rect x="56" y="148" width="312" height="432" rx="20" fill="url(#idbg)" stroke="{p["cyan"]}" stroke-opacity=".6" stroke-width="1.6"/>'
        f'</g>'
        f'<g clip-path="url(#idClip)">'
        f'<text class="jbb" x="78" y="180" font-size="9.5" fill="#00e5ff" letter-spacing="1.8">S.H.I.E.L.D. / STARK ID</text>'
        f'<text class="jbb" x="346" y="180" font-size="9.5" fill="#ffb52e" text-anchor="end">LVL-10</text>'
        # Real GitHub Profile Photo inside Biometric Scanner Frame
        f'<g clip-path="url(#photoClip)">'
        f'<image x="130" y="198" width="164" height="178" href="{avatar_uri}" preserveAspectRatio="xMidYMid slice"/>'
        f'<rect x="130" y="200" width="164" height="3" fill="#00e5ff" opacity="0.7" class="scan"/>'
        f'</g>'
        f'<rect x="130" y="198" width="164" height="178" rx="16" fill="none" stroke="#00e5ff" stroke-opacity=".75" stroke-width="1.6"/>'
        # Corner reticles around photo
        f'<path d="M138 214v-8h8M278 206h8v8M138 360v8h8M278 368h8v-8" fill="none" stroke="#ffb52e" stroke-width="2"/>'
        # Mini verified green dot
        f'<circle cx="282" cy="364" r="7" fill="#141824"/><circle cx="282" cy="364" r="4.5" fill="#2fd48a"/>'
        # Identity Text
        f'<text class="sg" x="212" y="408" font-size="20" fill="#eef1f7" text-anchor="middle">Abhishek Kumar Sah</text>'
        f'<text class="jb" x="212" y="430" font-size="12" fill="#00e5ff" text-anchor="middle">@abhi5heksah</text>'
        f'<rect x="86" y="446" width="252" height="28" rx="8" fill="#ffffff" fill-opacity=".06" stroke="#ffffff" stroke-opacity=".14"/>'
        f'<text class="jbb" x="212" y="464" font-size="10.2" fill="#ffd23f" text-anchor="middle" letter-spacing="1.2">FULL STACK &amp; RN ARCHITECT</text>'
        f'<text class="jb" x="212" y="498" font-size="11" fill="#94a3b8" text-anchor="middle">NERDITIA &#183; NOIDA, INDIA</text>'
        f'<text class="jb" x="212" y="520" font-size="10.5" fill="#cbd5e1" text-anchor="middle">NEXT &#183; EXPO &#183; NESTJS &#183; POSTGRES</text>'
        f'<rect x="96" y="538" width="232" height="18" rx="4" fill="#ffffff" fill-opacity=".08"/>'
        f'<path d="M110 542v10M116 542v10M124 542v10M130 542v10M142 542v10M150 542v10M162 542v10M170 542v10M184 542v10M194 542v10M208 542v10M220 542v10M232 542v10M244 542v10M256 542v10M268 542v10M280 542v10M294 542v10M306 542v10" stroke="#94a3b8" stroke-width="2"/>'
        f'<rect class="foil" x="56" y="148" width="140" height="432" fill="url(#foilG)"/>'
        f'</g></g></svg>'
    )


# ---------------------------------------------------------------------------
# 5. SQUAD DOMAIN RADAR & PRODUCTION ARCHITECTURE (1280 x 520)
# ---------------------------------------------------------------------------
def build_squad_domains(p):
    defs_shell, rect_shell = panel_shell(1280, 520, p, "sd", "blue", "green")
    rcx, rcy, rr = 300, 292, 146
    scores = [0.96, 0.90, 0.92, 0.94, 0.88]
    rings = []
    for frac in [0.25, 0.5, 0.75, 1.0]:
        pts = []
        for i in range(5):
            ang = -math.pi / 2 + i * 2 * math.pi / 5
            pts.append(f"{rcx + rr*frac*math.cos(ang):.1f},{rcy + rr*frac*math.sin(ang):.1f}")
        rings.append(f'<polygon points="{" ".join(pts)}" fill="none" stroke="{p["border"]}" stroke-width="1.2"/>')

    axes, poly_pts, labels = [], [], []
    for i, ((dom, hero, acc), sc) in enumerate(zip(facts.DOMAINS, scores)):
        ang = -math.pi / 2 + i * 2 * math.pi / 5
        ax = rcx + rr * math.cos(ang)
        ay = rcy + rr * math.sin(ang)
        axes.append(f'<line x1="{rcx}" y1="{rcy}" x2="{ax:.1f}" y2="{ay:.1f}" stroke="{p["border"]}" stroke-width="1.2"/>')
        px = rcx + rr * sc * math.cos(ang)
        py = rcy + rr * sc * math.sin(ang)
        poly_pts.append(f"{px:.1f},{py:.1f}")
        lx = rcx + (rr + 36) * math.cos(ang)
        ly = rcy + (rr + 28) * math.sin(ang)
        anc = "middle" if abs(math.cos(ang)) < 0.25 else ("start" if math.cos(ang) > 0 else "end")
        col = p[acc]
        labels.append(
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="{col}" stroke="{p["card"]}" stroke-width="1.5"/>'
            f'<text class="jbb" x="{lx:.1f}" y="{ly:.1f}" font-size="10.5" fill="{col}" text-anchor="{anc}">{esc(hero)}</text>'
            f'<text class="jb" x="{lx:.1f}" y="{ly+14:.1f}" font-size="9.5" fill="{p["muted"]}" text-anchor="{anc}">{esc(dom.split(" ")[0].upper())}</text>'
        )

    tiers = [
        ("LAYER 01 · CLIENTS & MEDIA", "IRON MAN & WANDA", "cyan",
         "Next.js (React Compiler) · Expo (42 RN screens) · Three.js R3F · Web Audio Synth"),
        ("LAYER 02 · API, REAL-TIME & AUTH", "THOR & ROCKET", "blue",
         "NestJS (18 modules) · Express (28 modules) · Socket.IO · @Sse() Streams · Jitsi WebRTC"),
        ("LAYER 03 · DATA, CRYPTO & LEDGER", "HULK & CAPTAIN", "green",
         "PostgreSQL (btree_gist, advisory locks) · Redis · MinIO S3 · AES-256-GCM AAD · PayU SHA-512"),
    ]
    tier_svgs = []
    ty = 148
    for idx, (title, squad, acc, desc) in enumerate(tiers):
        col = p[acc]
        tier_svgs.append(
            f'<rect x="636" y="{ty}" width="596" height="96" rx="14" fill="{p["tile_fill"]}" stroke="{col}" stroke-opacity=".42"/>'
            f'<rect x="636" y="{ty}" width="6" height="96" rx="3" fill="{col}"/>'
            f'<text class="jbb" x="656" y="{ty+26}" font-size="10.5" fill="{col}" letter-spacing="1.4">{esc(title)}</text>'
            f'<text class="jbb" x="1212" y="{ty+26}" font-size="10" fill="{p["muted"]}" text-anchor="end">{esc(squad)}</text>'
            f'<text class="sgm" x="656" y="{ty+56}" font-size="13.5" fill="{p["ink"]}">{esc(desc[:74])}</text>'
            f'<text class="jb" x="656" y="{ty+76}" font-size="11.5" fill="{p["muted"]}">{esc(desc[74:].lstrip(" ·")) if len(desc) > 74 else "Zero-plaintext security · Double-entry reconciliation · CI/CD verified"}</text>'
        )
        if idx < 2:
            tier_svgs.append(
                f'<path d="M934 {ty+96}v22M928 {ty+112}l6 6 6-6" fill="none" stroke="{p["gold"]}" stroke-width="2" stroke-linecap="round"/>'
            )
        ty += 118

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 520" width="1280" height="520" '
        f'role="img" aria-label="Squad Domain Radar and Production Architecture">'
        f'<title>Squad Domain Radar &amp; Production Systems Architecture</title>'
        f'<defs>{base_styles()}{defs_shell}</defs>'
        f'{rect_shell}'
        f'<text class="jbb" x="48" y="54" font-size="12" fill="{p["blue"]}" letter-spacing="2.1">// SQUAD DOMAIN RADAR</text>'
        f'<text class="sg" x="48" y="92" font-size="25" fill="{p["ink"]}">5 Engineering Domains</text>'
        f'{"".join(rings)}{"".join(axes)}'
        f'<polygon points="{" ".join(poly_pts)}" fill="{p["cyan"]}" fill-opacity=".20" stroke="{p["cyan"]}" stroke-width="2.4"/>'
        f'{"".join(labels)}'
        f'<text class="jbb" x="636" y="54" font-size="12" fill="{p["green"]}" letter-spacing="2.1">// STARK PRODUCTION ARCHITECTURE</text>'
        f'<text class="sg" x="636" y="92" font-size="25" fill="{p["ink"]}">End-to-End System Stack</text>'
        f'{"".join(tier_svgs)}'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# 6. VERIFIED BENCHMARKS & TIME-STONE ROADMAP (1280 x 540)
# ---------------------------------------------------------------------------
def build_benchmarks_roadmap(p):
    defs_shell, rect_shell = panel_shell(1280, 540, p, "br", "green", "gold")

    b_cards = []
    by = 132
    for b in facts.BENCHMARKS:
        col = p[b["accent"]]
        bw = b["bar"] * 220
        b_cards.append(
            f'<rect x="48" y="{by}" width="570" height="84" rx="14" fill="{p["tile_fill"]}" stroke="{p["border"]}"/>'
            f'<rect x="48" y="{by}" width="5" height="84" rx="2.5" fill="{col}"/>'
            f'<text class="jbb" x="68" y="{by+24}" font-size="10" fill="{col}" letter-spacing="1.2">{esc(b["hero"])} &#183; {esc(b["repo"])}</text>'
            f'<text class="sg" x="68" y="{by+50}" font-size="22" fill="{p["ink"]}">{esc(b["value"])}</text>'
            f'<text class="jb" x="68" y="{by+70}" font-size="11" fill="{p["muted"]}">{esc(b["detail"])}</text>'
            f'<rect x="378" y="{by+40}" width="220" height="8" rx="4" fill="{p["bar_bg"]}"/>'
            f'<rect x="378" y="{by+40}" width="{bw:.1f}" height="8" rx="4" fill="{col}"/>'
        )
        by += 96

    r_cards = []
    ry = 132
    for rm in facts.ROADMAP_DEADLINES:
        col = p[rm["accent"]]
        dt = datetime.strptime(rm["date"], "%Y-%m-%d").replace(tzinfo=timezone.utc)
        days_left = max(0, (dt - NOW).days)
        badge = f"T-{days_left}d" if days_left < 400 else f"{rm['date'][:7]}"
        r_cards.append(
            f'<rect x="656" y="{ry}" width="576" height="84" rx="14" fill="{p["tile_fill"]}" stroke="{p["border"]}"/>'
            f'<circle cx="682" cy="{ry+42}" r="14" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-opacity=".5"/>'
            f'<circle cx="682" cy="{ry+42}" r="5" fill="{col}"/>'
            f'<text class="sg" x="712" y="{ry+36}" font-size="17" fill="{p["ink"]}">{esc(rm["label"])}</text>'
            f'<text class="jb" x="712" y="{ry+58}" font-size="11.5" fill="{p["muted"]}">{esc(rm["note"])}</text>'
            f'<rect x="1126" y="{ry+26}" width="88" height="28" rx="14" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-opacity=".45"/>'
            f'<text class="jbb" x="1170" y="{ry+44}" font-size="10.5" fill="{col}" text-anchor="middle">{esc(badge)}</text>'
        )
        ry += 96

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 540" width="1280" height="540" '
        f'role="img" aria-label="Verified Benchmarks and Time-Stone Roadmap">'
        f'<title>Verified Benchmarks &amp; Doctor Strange Time-Stone Roadmap</title>'
        f'<defs>{base_styles()}{defs_shell}</defs>'
        f'{rect_shell}'
        f'<g opacity=".14">{marvel_art.strange_mandala(1170, 90, r=68, p=p)}</g>'
        f'<text class="jbb" x="48" y="54" font-size="12" fill="{p["green"]}" letter-spacing="2.1">// VERIFIED BENCHMARKS</text>'
        f'<text class="sg" x="48" y="92" font-size="25" fill="{p["ink"]}">Battle-Tested Metrics</text>'
        f'{"".join(b_cards)}'
        f'<text class="jbb" x="656" y="54" font-size="12" fill="{p["gold"]}" letter-spacing="2.1">// TIME-STONE ROADMAP</text>'
        f'<text class="sg" x="656" y="92" font-size="25" fill="{p["ink"]}">2027 &#8211; 2030 Trajectory</text>'
        f'{"".join(r_cards)}'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# 7. LIVE TELEMETRY, LANGUAGE MIX TREEMAP & JOURNEY TIMELINE (1280 x 560)
# ---------------------------------------------------------------------------
def _squarify(sizes, x, y, dx, dy):
    rects = []
    total = sum(s for _, s in sizes) or 1
    rem_x, rem_y, rem_dx, rem_dy = x, y, dx, dy
    rem_total = total
    for idx, (label, sz) in enumerate(sizes):
        if idx == len(sizes) - 1:
            rects.append((label, sz, rem_x, rem_y, rem_dx, rem_dy))
            break
        frac = sz / rem_total
        if rem_dx >= rem_dy:
            w = rem_dx * frac
            rects.append((label, sz, rem_x, rem_y, w, rem_dy))
            rem_x += w
            rem_dx -= w
        else:
            h = rem_dy * frac
            rects.append((label, sz, rem_x, rem_y, rem_dx, h))
            rem_y += h
            rem_dy -= h
        rem_total -= sz
    return rects


def build_telemetry(p, d):
    defs_shell, rect_shell = panel_shell(1280, 560, p, "tm", "cyan", "pink")

    items = sorted(d["lang_bytes"].items(), key=lambda kv: kv[1], reverse=True)[:7]
    total_b = sum(v for _, v in items) or 1
    rects = _squarify(items, 748, 114, 484, 198)
    tree_svgs = []
    for lang, sz, rx, ry, rw, rh in rects:
        col = facts.LANG_COLORS.get(lang, p["cyan"])
        pct = (sz / total_b) * 100
        tree_svgs.append(
            f'<rect x="{rx+2:.1f}" y="{ry+2:.1f}" width="{max(rw-4, 4):.1f}" height="{max(rh-4, 4):.1f}" '
            f'rx="8" fill="{col}" fill-opacity=".22" stroke="{col}" stroke-opacity=".75" stroke-width="1.3"/>'
        )
        if rw > 62 and rh > 38:
            tree_svgs.append(
                f'<text class="sg" x="{rx+12:.1f}" y="{ry+26:.1f}" font-size="13" fill="{p["ink"]}">{esc(lang)}</text>'
                f'<text class="jb" x="{rx+12:.1f}" y="{ry+43:.1f}" font-size="10.5" fill="{p["muted"]}">{pct:.1f}%</text>'
            )

    tele_items = [
        next(f for f in facts.FLAGSHIPS if f["name"] == n)
        for n in (
            "EKJYOT",
            "ArogyaDesk",
            "Dailyearn_web",
            "parlour_booking_system",
            "compli_sec",
            "rest_graphql_tanstack_api_integration_with_expressjs",
        )
    ]
    tele_rows = []
    ty = 122
    for f in tele_items:
        name = f["name"]
        disp = f.get("display", name)
        if d["accessible"].get(name):
            age = rel_age(d["lastcommit"].get(name))
            ci = d["ci"].get(name) or "ACTIVE"
            badge_col = p["green"] if ci == "success" else p["cyan"]
            status_txt = f"LIVE · {age}"
        else:
            badge_col = p["gold"] if f.get("org") else p["pink"]
            status_txt = f.get("status_note", "VERIFIED")
        tele_rows.append(
            f'<rect x="48" y="{ty}" width="668" height="30" rx="8" fill="{p["tile_fill"]}" stroke="{p["border"]}"/>'
            f'<circle cx="64" cy="{ty+15}" r="4" fill="{badge_col}"/>'
            f'<text class="jbb" x="78" y="{ty+19}" font-size="11.5" fill="{p["ink"]}">{esc(disp)}</text>'
            f'<text class="jb" x="280" y="{ty+19}" font-size="10.5" fill="{p["muted"]}">{esc(f["hero"])} &#183; {esc(f["lang"])}</text>'
            f'<text class="jbb" x="700" y="{ty+19}" font-size="10" fill="{badge_col}" text-anchor="end">{esc(status_txt)}</text>'
        )
        ty += 34

    nodes = []
    nx = 104
    step = 178
    nodes.append(f'<line x1="104" y1="436" x2="{104 + step * (len(facts.JOURNEY_MILES)-1)}" y2="436" stroke="{p["border"]}" stroke-width="2.5"/>')
    for idx, m in enumerate(facts.JOURNEY_MILES):
        col = p[m["accent"]]
        above = idx % 2 == 0
        ly = 398 if above else 468
        sy = 414 if above else 484
        nodes.append(
            f'<circle cx="{nx}" cy="436" r="8" fill="{p["card"]}" stroke="{col}" stroke-width="3"/>'
            f'<text class="jbb" x="{nx}" y="{ly}" font-size="11.5" fill="{p["ink"]}" text-anchor="middle">{esc(m["label"])}</text>'
            f'<text class="jb" x="{nx}" y="{sy}" font-size="9.5" fill="{p["muted"]}" text-anchor="middle">{esc(m["date"])} &#183; {esc(m["sub"])}</text>'
        )
        nx += step

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 560" width="1280" height="560" '
        f'role="img" aria-label="Live Telemetry, Language Mix and Journey">'
        f'<title>Live GitHub Telemetry, Language Mix &amp; Engineering Journey</title>'
        f'<defs>{base_styles()}{defs_shell}</defs>'
        f'{rect_shell}'
        f'<text class="jbb" x="48" y="54" font-size="12" fill="{p["cyan"]}" letter-spacing="2.1">// SYSTEM STATUS TELEMETRY</text>'
        f'<text class="sg" x="48" y="90" font-size="24" fill="{p["ink"]}">Flagship &amp; Live Repo Status</text>'
        f'{"".join(tele_rows)}'
        f'<text class="jbb" x="748" y="54" font-size="12" fill="{p["pink"]}" letter-spacing="2.1">// LANGUAGE MIX TREEMAP</text>'
        f'<text class="sg" x="748" y="90" font-size="24" fill="{p["ink"]}">Public Codebase Composition</text>'
        f'{"".join(tree_svgs)}'
        f'<line x1="48" y1="344" x2="1232" y2="344" stroke="{p["border"]}" stroke-width="1"/>'
        f'<text class="jbb" x="48" y="372" font-size="11.5" fill="{p["gold"]}" letter-spacing="2.0">// ENGINEERING TIMELINE &#183; 2020 TO 2026</text>'
        f'{"".join(nodes)}'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# 8. ASSEMBLE THE SQUAD / LET'S CONNECT (1280 x 440) — Real Animated Wanda Chaos
# ---------------------------------------------------------------------------
def build_connect(p):
    extra = (
        ".arrow{animation:nudge 1.9s ease-in-out infinite}\n"
        "@keyframes nudge{0%,100%{transform:translateX(0)}50%{transform:translateX(5px)}}\n"
    )
    defs_shell, rect_shell = panel_shell(1280, 440, p, "cn", "pink", "gold")
    wx, wy, ww, wh = 113, 24, 350, 392
    cn_defs = (
        f'<linearGradient id="kf" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="#000"/><stop offset=".10" stop-color="#fff"/><stop offset=".90" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
        f'<linearGradient id="kfb" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#000"/><stop offset=".02" stop-color="#fff"/><stop offset=".92" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
        f'<mask id="kmL" maskUnits="userSpaceOnUse" x="{wx}" y="{wy}" width="{ww}" height="{wh}">'
        f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="18" fill="url(#kf)"/></mask>'
        f'<mask id="kmB" maskUnits="userSpaceOnUse" x="{wx}" y="{wy}" width="{ww}" height="{wh}">'
        f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="18" fill="url(#kfb)"/></mask>'
        f'<radialGradient id="cGlow1"><stop offset="0" stop-color="{p["red"]}" stop-opacity=".26"/><stop offset="1" stop-color="{p["red"]}" stop-opacity="0"/></radialGradient>'
    )

    links = [
        ("Portfolio", "abhi5heksah.in", p["pink"]),
        ("GitHub", "github.com/abhi5heksah", p["cyan"]),
        ("LinkedIn", "in/abhi5heksah", p["blue"]),
        ("Email", "abhisheksah2711@gmail.com", p["green"]),
        ("DEV / Hashnode", "@abhi5heksah", p["gold"]),
        ("Medium / Linktree", "@abhi5heksah", p["orange"]),
    ]
    cards = []
    for idx, (title, sub, col) in enumerate(links):
        r = idx // 2
        c = idx % 2
        x = 610 + c * 316
        y = 136 + r * 78
        delay = f"{0.3 + idx * 0.08:.2f}s"
        cards.append(
            f'<g class="fu" style="animation-delay:{delay}">'
            f'<rect x="{x}" y="{y}" width="300" height="66" rx="14" fill="{p["tile_fill"]}" stroke="{p["border"]}"/>'
            f'<rect x="{x+14}" y="{y+15}" width="36" height="36" rx="10" fill="{col}" fill-opacity=".16" stroke="{col}" stroke-opacity=".45"/>'
            f'<circle cx="{x+32}" cy="{y+33}" r="6" fill="{col}"/>'
            f'<text class="sg" x="{x+64}" y="{y+30}" font-size="15.5" fill="{p["ink"]}">{esc(title)}</text>'
            f'<text class="jb" x="{x+64}" y="{y+48}" font-size="11" fill="{p["muted"]}">{esc(sub)}</text>'
            f'<g class="arrow" transform="translate({x+278},{y+33})">'
            f'<path d="M-5 0h10M1-4l4 4-4 4" fill="none" stroke="{col}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></g>'
            f'</g>'
        )

    wanda_anim = frame_sequence_svg(MEDIA["connect_wanda"], 113, 24, 350, 392, preserve="xMidYMid meet")

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 440" width="1280" height="440" '
        f'role="img" aria-label="Assemble the Squad — Lets Connect">'
        f'<title>Avengers Assemble — Let&#39;s Connect</title>'
        f'<defs>{base_styles(extra)}{defs_shell}{cn_defs}</defs>'
        f'{rect_shell}'
        f'<circle cx="288" cy="220" r="210" fill="url(#cGlow1)" filter="url(#blur60)"/>'
        # Left Real Animated Scarlet Witch Chaos Magic + Eldritch Mandala Ring
        f'<g mask="url(#kmL)"><g mask="url(#kmB)">{wanda_anim}</g></g>'
        f'<g opacity=".36">{marvel_art.strange_mandala(288, 220, r=154, p=p)}</g>'
        f'<rect x="46" y="56" width="186" height="26" rx="13" fill="#0b0d13" fill-opacity=".75" stroke="{p["pink"]}" stroke-opacity=".5"/>'
        f'<text class="jbb" x="139" y="73" font-size="9.5" fill="{p["pink"]}" text-anchor="middle" letter-spacing="1.2">WANDA &#183; CHAOS PORTAL</text>'
        # Right Connect Cards
        f'<text class="jbb" x="610" y="58" font-size="12" fill="{p["pink"]}" letter-spacing="2.1">// ASSEMBLE THE SQUAD</text>'
        f'<text class="sg" x="610" y="98" font-size="28" fill="{p["ink"]}">Let&#39;s build something legendary</text>'
        f'{"".join(cards)}'
        f'<text class="jb" x="610" y="402" font-size="11.5" fill="{p["muted"]}">'
        f'<tspan fill="{p["gold"]}">&#9670;</tspan> Open to full-stack / RN builds, architecture reviews &amp; open-source collabs &#183; Noida, India</text>'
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
