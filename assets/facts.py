"""
Verified, hand-curated engineering facts + Marvel Squad theme mapping
for @abhi5heksah's self-hosted GitHub profile dashboard.
"""

OWNER = "abhi5heksah"
NAME = "Abhishek Kumar Sah"
HANDLE = "@abhi5heksah"
TAGLINE = "Full Stack & React Native Developer @ Nerditia"
SUBLINE = "Multi-portal Next.js systems, Expo mobile apps & high-integrity FinTech/HealthTech."
LOCATION = "Noida, India"
PORTFOLIO_URL = "https://abhi5heksah.in"
EMAIL = "abhisheksah2711@gmail.com"
LINKEDIN_URL = "https://linkedin.com/in/abhi5heksah"
DEV_URL = "https://dev.to/abhi5heksah"
HASHNODE_URL = "https://hashnode.com/@abhi5heksah"
MEDIUM_URL = "https://medium.com/@abhi5heksah"
LINKTREE_URL = "https://linktr.ee/abhi5heksah"

# ---------------------------------------------------------------------------
# Marvel Character Squad Mapping (Character -> Engineering Superpower)
# ---------------------------------------------------------------------------
HERO_PILLARS = [
    dict(
        hero="IRON MAN",
        codename="MARK-85 FULL STACK",
        accent="cyan",
        title="Multi-Portal Web & Mobile Architecture",
        desc="Next.js, React, Expo & React Native systems shipped to production",
    ),
    dict(
        hero="CAPTAIN AMERICA",
        codename="VIBRANIUM CRYPTO SHIELD",
        accent="red",
        title="Zero-Plaintext Security & Auth",
        desc="AES-256-GCM (AAD), HMAC blind indexing, UIDAI Verhoeff & TOTP 2FA",
    ),
    dict(
        hero="HULK",
        codename="GAMMA DB CONCURRENCY",
        accent="green",
        title="Unbreakable Data & Ledger Integrity",
        desc="PostgreSQL btree_gist exclusions, advisory locks, FOR UPDATE & PayU ledgers",
    ),
]

TECH_ARSENAL = [
    # (name, hero_tag, accent)
    ("TypeScript", "IRON MAN", "cyan"),
    ("Next.js", "IRON MAN", "cyan"),
    ("React", "IRON MAN", "cyan"),
    ("React Native", "ROCKET", "orange"),
    ("Expo", "ROCKET", "orange"),
    ("NestJS", "THOR", "blue"),
    ("Express", "THOR", "blue"),
    ("PostgreSQL", "HULK", "green"),
    ("Prisma", "HULK", "green"),
    ("Redis", "THOR", "blue"),
    ("MinIO S3", "ROCKET", "orange"),
    ("AES-256-GCM", "CAPTAIN", "red"),
    ("PayU Ledger", "CAPTAIN", "red"),
    ("Tailwind CSS", "WANDA", "pink"),
    ("Three.js / R3F", "WANDA", "pink"),
    ("Web Audio", "WANDA", "pink"),
    ("Docker / CI", "STRANGE", "gold"),
    ("Groq / AI", "STRANGE", "gold"),
]

# ---------------------------------------------------------------------------
# Flagship portfolio (public repos queried live + private/org verified telemetry)
# ---------------------------------------------------------------------------
FLAGSHIPS = [
    dict(
        name="EKJYOT",
        owner="codemathub",
        display="Ek Jyot Monorepo",
        domain="Full Stack Development",
        hero="Iron Man",
        lang="TypeScript",
        tag="NERDITIA",
        private=True,
        org=True,
        commits=89,
        status_note="DEC 2026 · 89 COMMITS",
        blurb="Faith-tech marketplace monorepo: Next.js, Express, Prisma, MinIO S3 & PayU double-entry wallet.",
    ),
    dict(
        name="safar",
        display="Safar-e-90s",
        domain="Frontend & UI",
        hero="Wanda",
        lang="TypeScript",
        tag="LIVE",
        private=True,
        commits=52,
        status_note="DEC 2026 · 52 COMMITS",
        blurb="90s Indian highway radio & cassette player: React, Vite, Web Audio API synth, Canvas & MediaSession.",
    ),
    dict(
        name="ArogyaDesk",
        display="ArogyaDesk",
        domain="Full Stack Development",
        hero="Hulk",
        lang="TypeScript",
        tag="FLAGSHIP",
        private=True,
        commits=45,
        status_note="DEC 2026 · 45 COMMITS",
        blurb="Healthcare EMR & telehealth: Next.js, NestJS, PostgreSQL GiST, SSE, Jitsi WebRTC & TOTP 2FA.",
    ),
    dict(
        name="abhisheksah_portfolio",
        display="abhisheksah_portfolio",
        domain="Frontend & UI",
        hero="Doctor Strange",
        lang="TypeScript",
        tag="LIVE",
        private=True,
        commits=43,
        status_note="NOV 2026 · 43 COMMITS",
        blurb="Interactive 3D developer portfolio with Next.js, React Three Fiber, Framer Motion & Groq AI assistant.",
    ),
    dict(
        name="Dailyearn_web",
        owner="codemathub",
        display="DailyEarn Platform",
        domain="Security",
        hero="Captain America",
        lang="JavaScript",
        tag="NERDITIA",
        private=True,
        org=True,
        commits=33,
        status_note="NOV 2026 · 33 COMMITS",
        blurb="Survey & KYC platform: AES-256-GCM AAD encryption, HMAC blind indexing, Tesseract OCR & atomic payouts.",
    ),
    dict(
        name="Ek_Jyot_Mobile",
        owner="codemathub",
        display="Ek Jyot Mobile",
        domain="Mobile Development",
        hero="Rocket",
        lang="TypeScript",
        tag="NERDITIA",
        private=True,
        org=True,
        commits=20,
        status_note="DEC 2026 · 20 COMMITS",
        blurb="Expo & React Native app: 42 screens, SecureStore, PayU WebView checkout, GPS & Expo Push.",
    ),
    dict(
        name="snoweffect",
        display="@abhi5heksah/snoweffect",
        domain="Frontend & UI",
        hero="Thor",
        lang="TypeScript",
        tag="NPM",
        private=False,
        blurb="Zero-dependency Canvas snow effect npm package: startSnow(), SSR-safe, ESM/CJS/TS & reduced-motion.",
    ),
    dict(
        name="parlour_booking_system",
        display="parlour_booking_system",
        domain="Full Stack Development",
        hero="Iron Man",
        lang="TypeScript",
        tag="OSS",
        private=False,
        blurb="Full-stack parlour booking system with dynamic discount management and Google SSO authentication.",
    ),
    dict(
        name="SyncHub",
        display="SyncHub",
        domain="Backend & APIs",
        hero="Thor",
        lang="Go",
        tag=None,
        private=True,
        status_note="2026 · GO + TS",
        blurb="Real-time team communication backend with instant messaging, voice/video calling & file sharing.",
    ),
    dict(
        name="rest_graphql_tanstack_api_integration_with_expressjs",
        display="rest_graphql_expressjs",
        domain="Backend & APIs",
        hero="Thor",
        lang="TypeScript",
        tag=None,
        private=False,
        blurb="Backend API architecture integrating REST and GraphQL with Express.js and TanStack Query.",
    ),
    dict(
        name="compli_sec",
        display="compli_sec",
        domain="Security",
        hero="Captain America",
        lang="Python",
        tag="OSS",
        private=False,
        blurb="Automated security & vulnerability scanning platform built with Next.js, Python, Nmap & Nikto.",
    ),
    dict(
        name="Accessibitity-Tool-",
        display="Accessibitity-Tool-",
        domain="Security",
        hero="Captain America",
        lang="HTML",
        tag="WCAG",
        private=False,
        blurb="WCAG accessibility compliance architecture, audit checklist & implementation guide.",
    ),
    dict(
        name="BP_Mobile_apps",
        display="BP_Mobile_apps",
        domain="Mobile Development",
        hero="Rocket",
        lang="TypeScript",
        tag=None,
        private=True,
        status_note="2026 · EXPO",
        blurb="Cross-platform React Native companion app with service browsing, booking & Reanimated UI.",
    ),
]

DOMAINS = [
    ("Full Stack Development", "IRON MAN", "cyan"),
    ("Frontend & UI", "WANDA", "pink"),
    ("Backend & APIs", "THOR", "blue"),
    ("Security", "CAPTAIN AMERICA", "red"),
    ("Mobile Development", "ROCKET", "orange"),
]

# Top missions bar chart (verified commits across production/flagship systems)
TOP_MISSIONS = [
    dict(name="Ek Jyot Monorepo", hero="Iron Man", commits=89, accent="cyan", note="28 modules · MinIO + PayU"),
    dict(name="Safar-e-90s", hero="Wanda", commits=52, accent="pink", note="Web Audio · 792 tracks"),
    dict(name="ArogyaDesk", hero="Hulk", commits=45, accent="green", note="217 tests · GiST + WebRTC"),
    dict(name="abhisheksah_portfolio", hero="Dr. Strange", commits=43, accent="gold", note="R3F 3D · Groq AI"),
    dict(name="DailyEarn", hero="Capt. America", commits=33, accent="red", note="AES-256-GCM · OCR KYC"),
    dict(name="Ek Jyot Mobile", hero="Rocket", commits=20, accent="orange", note="Expo · 42 screens"),
    dict(name="@abhi5heksah/snoweffect", hero="Thor", commits=3, accent="blue", note="npm OSS · Zero-Dep Canvas"),
]

# ---------------------------------------------------------------------------
# Verified engineering benchmarks
# ---------------------------------------------------------------------------
BENCHMARKS = [
    dict(
        repo="ArogyaDesk",
        hero="HULK · CONCURRENCY",
        metric="TEST & CI SUITE",
        value="217 TESTS",
        detail="Jest/Supertest suites + Playwright E2E + GitHub Actions CI",
        accent="green",
        bar=0.96,
    ),
    dict(
        repo="Ek Jyot Monorepo",
        hero="IRON MAN · ARCHITECTURE",
        metric="SYSTEM SCALE",
        value="28 MODULES",
        detail="61 test suites · Prisma migrations · MinIO S3 + PayU",
        accent="cyan",
        bar=0.92,
    ),
    dict(
        repo="DailyEarn",
        hero="CAPTAIN AMERICA · SHIELD",
        metric="ZERO-PLAINTEXT KYC",
        value="AES-256-GCM",
        detail="AAD binding + HMAC blind index + Verhoeff check + Tesseract OCR",
        accent="red",
        bar=0.98,
    ),
    dict(
        repo="Safar-e-90s",
        hero="WANDA · REALITY UI",
        metric="MEDIA & AUDIO",
        value="792 TRACKS",
        detail="Procedural Web Audio synth · MediaSession lock-screen · Vite",
        accent="pink",
        bar=0.90,
    ),
]

# ---------------------------------------------------------------------------
# Doctor Strange Time-Stone Forward Roadmap (2027–2030)
# ---------------------------------------------------------------------------
ROADMAP_DEADLINES = [
    dict(
        date="2027-03-01",
        label="Open-Source Kits",
        note="Release Expo UI primitives, TOTP 2FA & MinIO S3 starter kits",
        accent="cyan",
    ),
    dict(
        date="2027-09-01",
        label="Cloud & AWS SAA",
        note="Master Kubernetes, Terraform & AWS Solutions Architect",
        accent="gold",
    ),
    dict(
        date="2028-06-01",
        label="Distributed Scale",
        note="High-throughput Go/Node microservices & DevSecOps CI gates",
        accent="blue",
    ),
    dict(
        date="2030-01-01",
        label="Systems Architect",
        note="Lead enterprise multi-region web & mobile platforms",
        accent="green",
    ),
]

LANG_COLORS = {
    "TypeScript": "#3178c6",
    "JavaScript": "#f1e05a",
    "Python": "#3572A5",
    "Dart": "#00B4AB",
    "HTML": "#e34c26",
    "CSS": "#a855f7",
    "Go": "#00ADD8",
    "Java": "#b07219",
    "Shell": "#89e051",
}

JOURNEY_MILES = [
    dict(date="2020-09", label="B.Tech CS", sub="Gandhi Engg College", accent="cyan"),
    dict(date="2024-03", label="MERN & SQL", sub="Internshala · HackerRank", accent="blue"),
    dict(date="2024-11", label="Codesquadz", sub="MERN Stack Intern", accent="orange"),
    dict(date="2025-04", label="RnR Consulting", sub="Full Stack Dev", accent="pink"),
    dict(date="2025-07", label="CompliSec", sub="Yukti Sangam 2025", accent="red"),
    dict(date="2026-10", label="Nerditia", sub="Full Stack & RN Dev", accent="gold"),
    dict(date="2026-12", label="Ek Jyot · Arogya", sub="282+ Prod Commits", accent="green"),
]

PRIVATE_COMMITS_TOTAL = 282
