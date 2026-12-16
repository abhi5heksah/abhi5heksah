#!/usr/bin/env python3
"""
Generates animated Dark & Light Stark Arcade Showcase Banner SVGs
(`assets/stark-arcade-dark.svg` and `assets/stark-arcade-light.svg`)
highlighting the two instant-play games in `arcade/index.html`.
"""
import sys
from pathlib import Path

ASSETS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ASSETS_DIR))
import fonts  # noqa: E402

DARK = dict(
    bg="#0b0d13",
    panel_top="#151926",
    panel_bot="#0e111a",
    card="#171b28",
    tile="#1d2233",
    slot="#0c0f18",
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
)

LIGHT = dict(
    bg="#f4f6fb",
    panel_top="#ffffff",
    panel_bot="#edf2fa",
    card="#ffffff",
    tile="#f7f9fe",
    slot="#e8eef8",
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
)


def build_svg(p, mode):
    W, H = 1200, 420
    pid = f"sa{mode[0]}"
    dot_fill = "#ffffff" if p is DARK else "#0f172a"

    # Connect-4 preview cells (mini 7x5 sample board inside right card)
    sample = [
        [0, 0, 0, 0, 0, 0, 0],
        [0, 0, 2, 1, 0, 0, 0],
        [0, 1, 2, 1, 2, 0, 0],
        [0, 2, 1, 2, 1, 2, 0],
        [1, 1, 1, 1, 2, 1, 2],
    ]
    gx, gy = 652, 174
    cw, ch = 36, 30
    c4_cells = []
    for r in range(5):
        for c in range(7):
            cx = gx + c * cw + cw / 2
            cy = gy + r * ch + ch / 2
            v = sample[r][c]
            c4_cells.append(f'<circle cx="{cx}" cy="{cy}" r="11" fill="{p["slot"]}" stroke="{p["border"]}" stroke-width="1"/>')
            if v == 1:
                c4_cells.append(f'<circle cx="{cx}" cy="{cy}" r="9.2" fill="{p["cyan"]}" stroke="{p["blue"]}" stroke-width="1"/>')
            elif v == 2:
                c4_cells.append(f'<circle cx="{cx}" cy="{cy}" r="9.2" fill="{p["gold"]}" stroke="{p["red"]}" stroke-width="1"/>')

    # Winning 4-in-a-row laser on bottom row (cols 0..3)
    y_win = gy + 4 * ch + ch / 2
    x_w1 = gx + 0 * cw + cw / 2
    x_w2 = gx + 3 * cw + cw / 2
    c4_cells.append(
        f'<line x1="{x_w1}" y1="{y_win}" x2="{x_w2}" y2="{y_win}" stroke="{p["green"]}" '
        f'stroke-width="3" stroke-linecap="round">'
        f'<animate attributeName="opacity" values="1;0.35;1" dur="1.4s" repeatCount="indefinite"/></line>'
    )

    style = (
        f"<style>{fonts.FONT_CSS}\n"
        "text{font-family:'JBM',ui-monospace,Menlo,Consolas,monospace}\n"
        ".sg{font-family:'SG','Segoe UI',Helvetica,Arial,sans-serif;font-weight:700}\n"
        ".jb{font-family:'JBM',ui-monospace,Menlo,Consolas,monospace}\n"
        ".jbb{font-family:'JBMB',ui-monospace,Menlo,Consolas,monospace;font-weight:700}\n"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" '
        f'role="img" aria-label="Stark Arcade Instant Browser Games Banner">'
        f'<defs>'
        f'<linearGradient id="{pid}p" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{p["panel_top"]}"/><stop offset="1" stop-color="{p["panel_bot"]}"/></linearGradient>'
        f'<linearGradient id="{pid}e" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{p["cyan"]}" stop-opacity=".7"/>'
        f'<stop offset=".5" stop-color="{p["border"]}"/>'
        f'<stop offset="1" stop-color="{p["gold"]}" stop-opacity=".65"/></linearGradient>'
        f'<pattern id="{pid}d" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<circle cx="12" cy="12" r=".9" fill="{dot_fill}" fill-opacity="{p["dot_opacity"]}"/></pattern>'
        f'</defs>'
        f'{style}'
        # Shell
        f'<rect width="{W}" height="{H}" rx="24" fill="url(#{pid}p)"/>'
        f'<rect width="{W}" height="{H}" rx="24" fill="url(#{pid}d)"/>'
        f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="23.25" fill="none" stroke="url(#{pid}e)" stroke-width="1.5"/>'
        f'<g fill="none" stroke="{p["cyan"]}" stroke-width="1.8" stroke-opacity="0.55" stroke-linecap="square">'
        f'<path d="M14 34V14H34"/><path d="M{W-34} 14H{W-14}V34"/>'
        f'<path d="M14 {H-34}V{H-14}H34"/><path d="M{W-34} {H-14}H{W-14}V{H-34}"/>'
        f'</g>'
        # Header
        f'<rect x="28" y="22" width="1144" height="44" rx="12" fill="{p["card"]}" stroke="{p["border"]}" stroke-width="1"/>'
        f'<circle cx="48" cy="44" r="5" fill="{p["green"]}">'
        f'<animate attributeName="opacity" values="1;0.3;1" dur="1.4s" repeatCount="indefinite"/></circle>'
        f'<text class="sg" x="62" y="49" font-size="14.5" fill="{p["ink"]}">STARK ARCADE // 2-IN-1 INSTANT BROWSER GAMES</text>'
        f'<rect x="780" y="30" width="376" height="28" rx="8" fill="{p["tile"]}" stroke="{p["cyan"]}" stroke-opacity="0.7" stroke-width="1"/>'
        f'<text class="jbb" x="968" y="48" font-size="10.2" fill="{p["cyan"]}" text-anchor="middle">CLICK TO PLAY INSTANTLY · ZERO FORMS</text>'
        # Left Card: Game 01 Shooter
        f'<rect x="28" y="82" width="560" height="262" rx="16" fill="{p["card"]}" stroke="{p["cyan"]}" stroke-opacity="0.4" stroke-width="1.2"/>'
        f'<text class="jbb" x="50" y="110" font-size="10.5" fill="{p["cyan"]}" letter-spacing="1.2">GAME 01 // 60FPS HTML5 CANVAS</text>'
        f'<text class="sg" x="50" y="136" font-size="19" fill="{p["ink"]}">Avengers: Ultron Swarm</text>'
        f'<text class="jb" x="50" y="156" font-size="10.5" fill="{p["muted"]}">Pilot Iron Man, Thor, Cap or Wanda · Defeat Thanos every 5 waves</text>'
        # Animated Mini Arena
        f'<rect x="50" y="172" width="240" height="152" rx="12" fill="{p["bg"]}" stroke="{p["border"]}" stroke-width="1"/>'
        # Ultron drones
        f'<polygon points="96,204 84,186 108,186" fill="{p["red"]}"/>'
        f'<polygon points="146,204 134,186 158,186" fill="{p["orange"]}"/>'
        f'<polygon points="196,204 184,186 208,186" fill="{p["red"]}"/>'
        f'<polygon points="244,204 232,186 256,186" fill="{p["orange"]}"/>'
        # Moving repulsor shots
        f'<circle cx="170" cy="246" r="3.5" fill="{p["cyan"]}">'
        f'<animate attributeName="cy" values="282;196" dur="0.9s" repeatCount="indefinite"/></circle>'
        f'<circle cx="170" cy="264" r="3.5" fill="{p["cyan"]}">'
        f'<animate attributeName="cy" values="282;196" dur="0.9s" begin="0.45s" repeatCount="indefinite"/></circle>'
        # Flying Hero Jet
        f'<g><animateTransform attributeName="transform" type="translate" values="-28,0;28,0;-28,0" dur="3.4s" repeatCount="indefinite"/>'
        f'<polygon points="170,282 186,306 170,300 154,306" fill="{p["cyan"]}"/>'
        f'<circle cx="170" cy="296" r="3.5" fill="#ffffff"/></g>'
        # Hero pills
        f'<rect x="308" y="172" width="258" height="32" rx="8" fill="{p["tile"]}" stroke="{p["border"]}" stroke-width="1"/>'
        f'<text class="jbb" x="322" y="192" font-size="10.2" fill="{p["cyan"]}">IRON MAN · [Q] Unibeam Laser</text>'
        f'<rect x="308" y="212" width="258" height="32" rx="8" fill="{p["tile"]}" stroke="{p["border"]}" stroke-width="1"/>'
        f'<text class="jbb" x="322" y="232" font-size="10.2" fill="{p["blue"]}">THOR · [Q] Bifrost Lightning</text>'
        f'<rect x="308" y="252" width="258" height="32" rx="8" fill="{p["tile"]}" stroke="{p["border"]}" stroke-width="1"/>'
        f'<text class="jbb" x="322" y="272" font-size="10.2" fill="{p["red"]}">CAPT. AMERICA · Ricochet Shield</text>'
        f'<rect x="308" y="292" width="258" height="32" rx="8" fill="{p["tile"]}" stroke="{p["border"]}" stroke-width="1"/>'
        f'<text class="jbb" x="322" y="312" font-size="10.2" fill="{p["pink"]}">SCARLET WITCH · Time Slow Nova</text>'
        # Right Card: Game 02 Instant Connect-4
        f'<rect x="612" y="82" width="560" height="262" rx="16" fill="{p["card"]}" stroke="{p["gold"]}" stroke-opacity="0.45" stroke-width="1.2"/>'
        f'<text class="jbb" x="634" y="110" font-size="10.5" fill="{p["gold"]}" letter-spacing="1.2">GAME 02 // 4-PLY MINIMAX AI</text>'
        f'<text class="sg" x="634" y="136" font-size="19" fill="{p["ink"]}">Avengers vs Thanos Connect-4</text>'
        f'<text class="jb" x="634" y="156" font-size="10.5" fill="{p["muted"]}">1-click instant drops in browser · Beat Thanos Gauntlet AI</text>'
        f'<rect x="642" y="168" width="272" height="162" rx="12" fill="{p["bg"]}" stroke="{p["border"]}" stroke-width="1"/>'
        + "".join(c4_cells) +
        f'<rect x="932" y="172" width="218" height="72" rx="10" fill="{p["tile"]}" stroke="{p["border"]}" stroke-width="1"/>'
        f'<text class="jbb" x="946" y="196" font-size="10.2" fill="{p["cyan"]}">INSTANT 1-CLICK TURNS</text>'
        f'<text class="jb" x="946" y="214" font-size="9.6" fill="{p["ink"]}">Zero page reloads</text>'
        f'<text class="jb" x="946" y="230" font-size="9.6" fill="{p["ink"]}">Audio SFX &amp; scoreboards</text>'
        f'<rect x="932" y="256" width="218" height="72" rx="10" fill="{p["tile"]}" stroke="{p["green"]}" stroke-opacity="0.45" stroke-width="1"/>'
        f'<text class="jbb" x="946" y="280" font-size="10.2" fill="{p["green"]}">CONTROLS READY</text>'
        f'<text class="jb" x="946" y="298" font-size="9.6" fill="{p["ink"]}">Mouse · Keyboard · Mobile</text>'
        f'<text class="jb" x="946" y="314" font-size="9.6" fill="{p["muted"]}">Switch games in 1 click</text>'
        # Bottom Full-Width CTA Bar
        f'<rect x="28" y="358" width="1144" height="40" rx="12" fill="{p["tile"]}" stroke="{p["cyan"]}" stroke-opacity="0.65" stroke-width="1.2"/>'
        f'<text class="jbb" x="600" y="382" font-size="12" fill="{p["cyan"]}" text-anchor="middle">'
        f'CLICK ANYWHERE ON THIS CARD TO LAUNCH STARK ARCADE IN YOUR BROWSER →</text>'
        f'</svg>'
    )


def main():
    (ASSETS_DIR / "stark-arcade-dark.svg").write_text(build_svg(DARK, "dark"), encoding="utf-8")
    (ASSETS_DIR / "stark-arcade-light.svg").write_text(build_svg(LIGHT, "light"), encoding="utf-8")
    print("Rendered stark-arcade-dark.svg and stark-arcade-light.svg")


if __name__ == "__main__":
    main()
