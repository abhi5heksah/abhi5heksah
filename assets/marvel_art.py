"""
Custom pure-SVG vector Marvel character illustrations, emblems & animated effects.
Designed for both dark Stark-HUD and light comic-panel themes.
"""


def avengers_crest(cx, cy, scale=1.0, color="#00e5ff", opacity="0.06"):
    """Giant background Avengers-inspired 'A' emblem + orbital ring."""
    return (
        f'<g transform="translate({cx},{cy}) scale({scale})" opacity="{opacity}">'
        f'<circle cx="0" cy="0" r="118" fill="none" stroke="{color}" stroke-width="10"/>'
        f'<circle cx="0" cy="0" r="98" fill="none" stroke="{color}" stroke-width="2.5" stroke-dasharray="14 8"/>'
        f'<path d="M-44 92 L8 -106 L34 -106 L58 92 L30 92 L22 36 L-18 36 L-28 92 Z '
        f'M-10 12 L18 12 L10 -56 Z" fill="{color}"/>'
        f'<path d="M-66 14 L52 14 L64 28 L-54 28 Z" fill="{color}"/>'
        f'</g>'
    )


def arc_reactor(cx, cy, r=54, p=None, spin=True):
    """Animated Iron Man Mark-85 glowing Arc Reactor."""
    cyan = p["cyan"]
    gold = p["gold"]
    bg = p["card"]
    ring_cls = ' class="spin"' if spin else ""
    ring_rev = ' class="spin2"' if spin else ""
    segs = []
    for i in range(10):
        ang = i * 36
        segs.append(
            f'<rect x="-3.2" y="{-r*0.86:.1f}" width="6.4" height="{r*0.22:.1f}" rx="2" '
            f'fill="{cyan}" opacity="0.92" transform="rotate({ang})"/>'
        )
    return (
        f'<g transform="translate({cx},{cy})">'
        f'<circle cx="0" cy="0" r="{r*1.18:.1f}" fill="{cyan}" fill-opacity="0.08" class="glowpulse"/>'
        f'<circle cx="0" cy="0" r="{r:.1f}" fill="{bg}" stroke="{gold}" stroke-width="2.2" stroke-opacity="0.65"/>'
        f'<g{ring_cls}>{"".join(segs)}</g>'
        f'<circle cx="0" cy="0" r="{r*0.60:.1f}" fill="none" stroke="{cyan}" stroke-width="2" '
        f'stroke-dasharray="10 6"{ring_rev}/>'
        f'<polygon points="0,{-r*0.44:.1f} {r*0.38:.1f},{r*0.26:.1f} {-r*0.38:.1f},{r*0.26:.1f}" '
        f'fill="none" stroke="{cyan}" stroke-width="2.8" stroke-linejoin="round" filter="url(#glow)"/>'
        f'<circle cx="0" cy="0" r="{r*0.17:.1f}" fill="#ffffff" filter="url(#glow)"/>'
        f'<circle cx="0" cy="0" r="{r*0.11:.1f}" fill="{cyan}"/>'
        f'</g>'
    )


def iron_man_hero(cx, cy, scale=1.0, p=None):
    """Detailed vector Iron Man helmet + shoulders + glowing chest arc reactor + HUD rings."""
    red = "#c9252d"
    red_dark = "#7e1218"
    gold = "#f4b942"
    gold_hi = "#ffe38f"
    cyan = p["cyan"]
    ink = p["ink"]
    return (
        f'<g transform="translate({cx},{cy}) scale({scale})">'
        # Outer targeting HUD rings
        f'<circle cx="0" cy="-12" r="196" fill="none" stroke="{cyan}" stroke-width="1.2" stroke-opacity="0.22" stroke-dasharray="18 10 4 10" class="spin2"/>'
        f'<circle cx="0" cy="-12" r="168" fill="none" stroke="{gold}" stroke-width="1.4" stroke-opacity="0.28" stroke-dasharray="46 16" class="spin"/>'
        f'<circle cx="0" cy="-12" r="144" fill="{cyan}" fill-opacity="0.05" class="glowpulse"/>'
        # Shoulders & chest armor
        f'<path d="M-158 188 Q-148 102 -84 74 L-44 62 L44 62 L84 74 Q148 102 158 188 Z" '
        f'fill="{red_dark}" stroke="{gold}" stroke-width="2" stroke-opacity="0.55"/>'
        f'<path d="M-136 188 Q-122 114 -68 88 L-34 76 L34 76 L68 88 Q122 114 136 188 Z" '
        f'fill="{red}"/>'
        # Gold shoulder pauldrons & collar plates
        f'<path d="M-132 132 Q-105 92 -56 80 L-44 102 Q-88 114 -112 146 Z" fill="{gold}" opacity="0.9"/>'
        f'<path d="M132 132 Q105 92 56 80 L44 102 Q88 114 112 146 Z" fill="{gold}" opacity="0.9"/>'
        f'<path d="M-56 76 L0 98 L56 76 L40 58 L-40 58 Z" fill="{red_dark}" stroke="{gold}" stroke-width="1.5"/>'
        # Chest Arc Reactor
        f'{arc_reactor(0, 140, r=32, p=p, spin=True)}'
        # Neck tech ribs
        f'<path d="M-34 52 L34 52 L28 74 L-28 74 Z" fill="#1b2234" stroke="{cyan}" stroke-width="1" stroke-opacity="0.45"/>'
        f'<line x1="-26" y1="60" x2="26" y2="60" stroke="{cyan}" stroke-width="1.4" stroke-opacity="0.4"/>'
        f'<line x1="-22" y1="67" x2="22" y2="67" stroke="{cyan}" stroke-width="1.4" stroke-opacity="0.4"/>'
        # Helmet base (crimson dome)
        f'<path d="M0 -138 C58 -138 92 -94 92 -38 C92 14 70 48 40 64 L0 74 L-40 64 C-70 48 -92 14 -92 -38 C-92 -94 -58 -138 0 -138 Z" '
        f'fill="{red}" stroke="{gold}" stroke-width="2" stroke-opacity="0.65"/>'
        # Side ear pods
        f'<rect x="-98" y="-42" width="12" height="44" rx="5" fill="{gold}" stroke="{red_dark}" stroke-width="1.5"/>'
        f'<rect x="86" y="-42" width="12" height="44" rx="5" fill="{gold}" stroke="{red_dark}" stroke-width="1.5"/>'
        # Helmet shading ridge
        f'<path d="M-34 -130 L-18 -84 L18 -84 L34 -130" fill="none" stroke="{red_dark}" stroke-width="3"/>'
        # Gold faceplate mask
        f'<path d="M-56 -96 L-24 -106 L-12 -82 L12 -82 L24 -106 L56 -96 L68 -48 L56 -6 L62 18 L34 52 L0 64 L-34 52 L-62 18 L-56 -6 L-68 -48 Z" '
        f'fill="{gold}" stroke="{gold_hi}" stroke-width="1.5"/>'
        # Faceplate contour lines
        f'<path d="M-56 -44 L-32 -54 L-12 -46 M56 -44 L32 -54 L12 -46" fill="none" stroke="{red_dark}" stroke-width="2.2" stroke-linecap="round"/>'
        f'<path d="M-44 12 L-22 24 L22 24 L44 12" fill="none" stroke="{red_dark}" stroke-width="2.2" stroke-linecap="round"/>'
        f'<path d="M-24 38 L24 38 L16 48 L-16 48 Z" fill="{red_dark}" opacity="0.85"/>'
        # Glowing cyan eyes
        f'<path d="M-50 -36 L-16 -26 L-20 -16 L-48 -24 Z" fill="#ffffff" stroke="{cyan}" stroke-width="2" filter="url(#glow)"/>'
        f'<path d="M50 -36 L16 -26 L20 -16 L48 -24 Z" fill="#ffffff" stroke="{cyan}" stroke-width="2" filter="url(#glow)"/>'
        # Forehead HUD dot
        f'<circle cx="0" cy="-64" r="3" fill="{cyan}" opacity="0.85"><animate attributeName="opacity" values="0.3;1;0.3" dur="2.2s" repeatCount="indefinite"/></circle>'
        # Subtle HUD callout ticks around helmet
        f'<path d="M-126 -72 L-108 -72 L-96 -58" fill="none" stroke="{cyan}" stroke-width="1.4" stroke-opacity="0.65"/>'
        f'<circle cx="-130" cy="-72" r="3" fill="{cyan}"/>'
        f'<path d="M126 -42 L108 -42 L98 -32" fill="none" stroke="{gold}" stroke-width="1.4" stroke-opacity="0.65"/>'
        f'<circle cx="130" cy="-42" r="3" fill="{gold}"/>'
        f'</g>'
    )


def captain_shield(cx, cy, r=54, p=None):
    """Captain America Vibranium Shield with star & subtle sheen."""
    red = "#e2383f"
    silver = "#e6ebf5"
    blue = "#1d5fd6"
    return (
        f'<g transform="translate({cx},{cy})">'
        f'<circle cx="0" cy="0" r="{r}" fill="{red}" stroke="#ffffff" stroke-opacity="0.25" stroke-width="1.5"/>'
        f'<circle cx="0" cy="0" r="{r*0.78:.1f}" fill="{silver}"/>'
        f'<circle cx="0" cy="0" r="{r*0.56:.1f}" fill="{red}"/>'
        f'<circle cx="0" cy="0" r="{r*0.35:.1f}" fill="{blue}"/>'
        f'<polygon points="0,{-r*0.30:.1f} {r*0.09:.1f},{-r*0.09:.1f} {r*0.30:.1f},{-r*0.09:.1f} '
        f'{r*0.13:.1f},{r*0.05:.1f} {r*0.19:.1f},{r*0.26:.1f} 0,{r*0.13:.1f} '
        f'{-r*0.19:.1f},{r*0.26:.1f} {-r*0.13:.1f},{r*0.05:.1f} {-r*0.30:.1f},{-r*0.09:.1f} {-r*0.09:.1f},{-r*0.09:.1f}" '
        f'fill="#ffffff"/>'
        f'<path d="M{-r*0.7:.1f} {-r*0.5:.1f} A{r*0.86:.1f} {r*0.86:.1f} 0 0 1 {r*0.65:.1f} {-r*0.55:.1f}" '
        f'fill="none" stroke="#ffffff" stroke-width="2.5" stroke-opacity="0.35" stroke-linecap="round"/>'
        f'</g>'
    )


def thor_mjolnir(cx, cy, scale=1.0, p=None):
    """Thor's Mjolnir hammer with crackling electric blue lightning arcs."""
    cyan = p["cyan"]
    blue = p["blue"]
    return (
        f'<g transform="translate({cx},{cy}) scale({scale})">'
        # Lightning aura
        f'<path d="M-56 -32 L-34 -12 L-46 -4 L-24 14" fill="none" stroke="{cyan}" stroke-width="2.2" stroke-linecap="round" filter="url(#glow)">'
        f'<animate attributeName="opacity" values="0.2;1;0.3;0.9;0.2" dur="2.4s" repeatCount="indefinite"/></path>'
        f'<path d="M56 -24 L36 -6 L48 4 L28 20" fill="none" stroke="{blue}" stroke-width="2.2" stroke-linecap="round" filter="url(#glow)">'
        f'<animate attributeName="opacity" values="0.9;0.2;1;0.4;0.9" dur="2.1s" repeatCount="indefinite"/></path>'
        # Handle
        f'<rect x="-6" y="16" width="12" height="58" rx="4" fill="#6d4c3d" stroke="#b98b68" stroke-width="1.2"/>'
        f'<path d="M-6 28 L6 32 M-6 40 L6 44 M-6 52 L6 56" stroke="#3b261d" stroke-width="2"/>'
        f'<circle cx="0" cy="78" r="8" fill="#8b95a8" stroke="#cbd5e1" stroke-width="1.4"/>'
        # Hammer head
        f'<path d="M-42 -26 L42 -26 L48 -18 L48 12 L42 20 L-42 20 L-48 12 L-48 -18 Z" '
        f'fill="#64748b" stroke="#cbd5e1" stroke-width="2"/>'
        f'<rect x="-34" y="-18" width="68" height="30" rx="4" fill="#94a3b8" fill-opacity="0.35"/>'
        # Norse rune engraving glow
        f'<path d="M-20 -10 L-8 0 L-20 10 M20 -10 L8 0 L20 10 M0 -12 L0 12" '
        f'fill="none" stroke="{cyan}" stroke-width="1.8" stroke-opacity="0.85" filter="url(#glow)"/>'
        f'</g>'
    )


def hulk_gamma(cx, cy, scale=1.0, p=None):
    """Hulk's Gamma emerald fist crest with radiating shockwave rings."""
    green = p["green"]
    return (
        f'<g transform="translate({cx},{cy}) scale({scale})">'
        f'<circle cx="0" cy="0" r="56" fill="{green}" fill-opacity="0.10" stroke="{green}" stroke-opacity="0.45" stroke-width="1.6"/>'
        f'<circle cx="0" cy="0" r="44" fill="none" stroke="{green}" stroke-opacity="0.6" stroke-width="1.5" stroke-dasharray="8 6" class="spin"/>'
        # Stylized clenched fist
        f'<path d="M-24 28 L-26 -2 C-26 -14 -16 -22 -4 -22 L14 -22 C24 -22 30 -14 30 -2 L28 24 L18 32 L-18 32 Z" '
        f'fill="#1f8a4c" stroke="{green}" stroke-width="2"/>'
        # Knuckles
        f'<path d="M-22 -6 Q-14 -16 -6 -6 Q2 -16 10 -6 Q18 -16 26 -6" fill="none" stroke="#9ef5c0" stroke-width="2.2" stroke-linecap="round"/>'
        f'<path d="M-12 6 L12 6 L16 18 L-10 18 Z" fill="#146334" stroke="{green}" stroke-width="1.5"/>'
        f'</g>'
    )


def rocket_crest(cx, cy, scale=1.0, p=None):
    """Rocket Raccoon tactical visor + dual-blaster emblem."""
    orange = p["orange"]
    gold = p["gold"]
    cyan = p["cyan"]
    return (
        f'<g transform="translate({cx},{cy}) scale({scale})">'
        f'<circle cx="0" cy="0" r="52" fill="{orange}" fill-opacity="0.10" stroke="{orange}" stroke-opacity="0.45" stroke-width="1.6"/>'
        # Ears & mask silhouette
        f'<path d="M-32 -14 L-38 -42 L-14 -24 L14 -24 L38 -42 L32 -14 C36 8 24 28 0 34 C-24 28 -36 8 -32 -14 Z" '
        f'fill="#3b2d26" stroke="{orange}" stroke-width="2"/>'
        # Bandit stripe
        f'<path d="M-28 -8 L-10 -2 L-8 10 L-24 6 Z M28 -8 L10 -2 L8 10 L24 6 Z" fill="#1a1412"/>'
        # Tactical visor / glowing eyes
        f'<circle cx="-15" cy="1" r="5" fill="{gold}" filter="url(#glow)"/>'
        f'<circle cx="15" cy="1" r="5" fill="{gold}" filter="url(#glow)"/>'
        f'<path d="M-6 14 L6 14 L0 22 Z" fill="{cyan}"/>'
        f'</g>'
    )


def wanda_chaos(cx, cy, scale=1.0, p=None):
    """Scarlet Witch (Wanda) glowing crimson-magenta crown & chaos hex spheres."""
    pink = p["pink"]
    red = "#e2383f"
    return (
        f'<g transform="translate({cx},{cy}) scale({scale})">'
        # Rotating hex rune ring
        f'<g class="spin">'
        f'<polygon points="0,-64 55,-32 55,32 0,64 -55,32 -55,-32" fill="none" stroke="{pink}" stroke-width="1.6" stroke-opacity="0.55"/>'
        f'<polygon points="0,-52 45,-26 45,26 0,52 -45,26 -45,-26" fill="none" stroke="{red}" stroke-width="1.4" stroke-dasharray="8 6"/>'
        f'</g>'
        # Scarlet Witch tiara crown
        f'<path d="M-34 8 L-28 -26 L-12 -10 L0 -42 L12 -10 L28 -26 L34 8 L18 2 L0 16 L-18 2 Z" '
        f'fill="{red}" stroke="#ff8cb8" stroke-width="2" filter="url(#glow)"/>'
        # Orbiting chaos orbs
        f'<circle cx="-42" cy="18" r="7" fill="{pink}" filter="url(#glow)"><animate attributeName="cy" values="18;10;18" dur="3s" repeatCount="indefinite"/></circle>'
        f'<circle cx="42" cy="-14" r="6" fill="{red}" filter="url(#glow)"><animate attributeName="cy" values="-14;-6;-14" dur="2.6s" repeatCount="indefinite"/></circle>'
        f'</g>'
    )


def strange_mandala(cx, cy, r=66, p=None):
    """Doctor Strange Eldritch Time-Stone golden mandala."""
    gold = p["gold"]
    green = p["green"]
    return (
        f'<g transform="translate({cx},{cy})">'
        f'<g class="spin">'
        f'<circle cx="0" cy="0" r="{r}" fill="none" stroke="{gold}" stroke-width="1.8" stroke-opacity="0.7" stroke-dasharray="14 6"/>'
        f'<rect x="{-r*0.64:.1f}" y="{-r*0.64:.1f}" width="{r*1.28:.1f}" height="{r*1.28:.1f}" '
        f'fill="none" stroke="{gold}" stroke-width="1.5" stroke-opacity="0.65"/>'
        f'<rect x="{-r*0.64:.1f}" y="{-r*0.64:.1f}" width="{r*1.28:.1f}" height="{r*1.28:.1f}" '
        f'fill="none" stroke="{gold}" stroke-width="1.5" stroke-opacity="0.65" transform="rotate(45)"/>'
        f'</g>'
        f'<g class="spin2">'
        f'<circle cx="0" cy="0" r="{r*0.42:.1f}" fill="none" stroke="{green}" stroke-width="1.8" stroke-dasharray="6 4"/>'
        f'</g>'
        f'<ellipse cx="0" cy="0" rx="{r*0.24:.1f}" ry="{r*0.14:.1f}" fill="{green}" fill-opacity="0.25" stroke="{gold}" stroke-width="1.6"/>'
        f'<circle cx="0" cy="0" r="{r*0.10:.1f}" fill="{green}" filter="url(#glow)"/>'
        f'</g>'
    )


def stark_repulsor_gauntlet(cx, cy, scale=1.0, p=None):
    """Iron Man gauntlet aiming repulsor blast toward the right (for Tech Arsenal)."""
    cyan = p["cyan"]
    gold = p["gold"]
    red = "#c9252d"
    return (
        f'<g transform="translate({cx},{cy}) scale({scale})">'
        # Forearm armor
        f'<path d="M-190 54 L-74 28 L-48 -24 L18 -36 L44 -14 L38 28 L-6 46 L-150 96 Z" '
        f'fill="{red}" stroke="{gold}" stroke-width="2"/>'
        f'<path d="M-124 44 L-64 28 L-44 -10 L-8 -18 L-24 22 L-96 58 Z" fill="{gold}" opacity="0.9"/>'
        # Open palm & fingers
        f'<path d="M18 -36 L58 -68 L74 -58 L40 -22 Z" fill="{gold}" stroke="{red}" stroke-width="1.4"/>'
        f'<path d="M36 -20 L84 -42 L92 -28 L46 -6 Z" fill="{red}" stroke="{gold}" stroke-width="1.4"/>'
        f'<path d="M40 -2 L90 -10 L92 6 L42 12 Z" fill="{gold}" stroke="{red}" stroke-width="1.4"/>'
        f'<path d="M34 16 L78 22 L74 36 L28 28 Z" fill="{red}" stroke="{gold}" stroke-width="1.4"/>'
        # Repulsor core flare
        f'<circle cx="52" cy="0" r="24" fill="{cyan}" fill-opacity="0.35" filter="url(#glow)" class="beam"/>'
        f'<circle cx="52" cy="0" r="13" fill="#ffffff" filter="url(#glow)"/>'
        f'<circle cx="52" cy="0" r="7" fill="{cyan}"/>'
        f'</g>'
    )


def squad_montage(cx, cy, p=None):
    """Unified Avengers Squad composition: Cap Shield + Mjolnir + Hulk Gamma + Rocket + Wanda."""
    return (
        f'<g transform="translate({cx},{cy})">'
        f'{avengers_crest(0, 0, scale=1.45, color=p["cyan"], opacity="0.08")}'
        f'<g class="float">{captain_shield(-92, -62, r=58, p=p)}</g>'
        f'<g class="float" style="animation-delay:.8s">{thor_mjolnir(92, -64, scale=1.08, p=p)}</g>'
        f'<g class="float" style="animation-delay:1.4s">{hulk_gamma(-86, 86, scale=0.95, p=p)}</g>'
        f'<g class="float" style="animation-delay:2.0s">{wanda_chaos(94, 86, scale=0.92, p=p)}</g>'
        f'<g class="float" style="animation-delay:2.6s">{rocket_crest(0, 12, scale=0.95, p=p)}</g>'
        f'</g>'
    )
