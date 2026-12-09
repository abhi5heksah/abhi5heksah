"""
Verified, hand-curated facts for the profile dashboard.
Updated December 2026 from verified engineering logs & GitHub repositories.
"""

OWNER = "abhi5heksah"
NAME = "Abhishek Kumar Sah"
TAGLINE = "Full Stack & React Native Developer @ Nerditia"
SUBLINE = "Multi-portal Next.js systems, Expo mobile apps & high-integrity FinTech/HealthTech."

# ---------------------------------------------------------------------------
# The flagship portfolio.
# Public repos are queried live from the GitHub REST API.
# Private / org case studies carry verified metadata without mocking live API telemetry.
# ---------------------------------------------------------------------------
FLAGSHIPS = [
    # Full Stack Development
    dict(
        name="ArogyaDesk",
        domain="Full Stack Development",
        lang="TypeScript",
        tag="v1.0",
        private=True,
        status_note="DEC 2026 · 45 COMMITS",
        blurb="Healthcare EMR & telehealth: Next.js 15, NestJS 10, PostgreSQL GiST, SSE, Jitsi WebRTC & RFC 6238 TOTP 2FA.",
    ),
    dict(
        name="EKJYOT",
        owner="codemathub",
        display="Ek Jyot Monorepo",
        domain="Full Stack Development",
        lang="TypeScript",
        tag="NERDITIA",
        private=True,
        org=True,
        status_note="DEC 2026 · 89 COMMITS",
        blurb="Faith-tech marketplace monorepo: Next.js 16, Express 5, Prisma 7, MinIO S3 & PayU double-entry wallet.",
    ),
    dict(
        name="Dailyearn_web",
        owner="codemathub",
        display="DailyEarn Platform",
        domain="Full Stack Development",
        lang="JavaScript",
        tag="NERDITIA",
        private=True,
        org=True,
        status_note="NOV 2026 · 33 COMMITS",
        blurb="Survey & KYC platform: AES-256-GCM AAD encryption, HMAC blind indexing, Tesseract OCR & atomic payouts.",
    ),
    dict(
        name="parlour_booking_system",
        display="parlour_booking_system",
        domain="Full Stack Development",
        lang="TypeScript",
        tag="v1.0.0",
        private=False,
        blurb="Full-stack parlour booking system with dynamic discount management and Google SSO authentication.",
    ),

    # Frontend & UI
    dict(
        name="safar",
        display="Safar-e-90s (safar)",
        domain="Frontend & UI",
        lang="TypeScript",
        tag="v1.0",
        private=True,
        status_note="DEC 2026 · 52 COMMITS",
        blurb="90s Indian highway radio & cassette player: React 19, Vite 8, Web Audio API synth, Canvas & MediaSession.",
    ),
    dict(
        name="abhisheksah_portfolio",
        domain="Frontend & UI",
        lang="TypeScript",
        tag="LIVE",
        private=True,
        status_note="NOV 2026 · 43 COMMITS",
        blurb="Interactive 3D developer portfolio with Next.js 16, React Three Fiber, Framer Motion & Groq AI assistant.",
    ),

    # Backend & APIs
    dict(
        name="SyncHub",
        domain="Backend & APIs",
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
        lang="TypeScript",
        tag=None,
        private=False,
        blurb="Backend API architecture integrating REST and GraphQL with Express.js and TanStack Query.",
    ),

    # Security
    dict(
        name="compli_sec",
        domain="Security",
        lang="Python",
        tag="v0.1.0",
        private=False,
        blurb="Automated security & vulnerability scanning platform built with Next.js, Python, Nmap & Nikto.",
    ),
    dict(
        name="Accessibitity-Tool-",
        domain="Security",
        lang="HTML",
        tag="WCAG",
        private=False,
        blurb="WCAG 2.2 AA accessibility compliance architecture, audit checklist & implementation guide.",
    ),

    # Mobile Development
    dict(
        name="Ek_Jyot_Mobile",
        owner="codemathub",
        display="Ek Jyot Mobile",
        domain="Mobile Development",
        lang="TypeScript",
        tag="NERDITIA",
        private=True,
        org=True,
        status_note="DEC 2026 · 20 COMMITS",
        blurb="Expo SDK 58 / RN 0.88 app: 42 screens, SecureStore, PayU WebView checkout, GPS & Expo Push.",
    ),
    dict(
        name="BP_Mobile_apps",
        domain="Mobile Development",
        lang="TypeScript",
        tag=None,
        private=True,
        status_note="2026 · EXPO",
        blurb="Cross-platform React Native companion app with service browsing, booking & Reanimated UI.",
    ),
]

DOMAINS = [
    "Full Stack Development",
    "Frontend & UI",
    "Backend & APIs",
    "Security",
    "Mobile Development",
]

# ---------------------------------------------------------------------------
# Verified engineering benchmarks across flagship systems.
# ---------------------------------------------------------------------------
BENCHMARKS = [
    dict(
        repo="ArogyaDesk",
        metric="TEST & CI SUITE",
        value="217 TESTS",
        detail="8 Jest/Supertest suites + Playwright E2E + GitHub Actions CI",
        env="NestJS 10 · PostgreSQL 16 · Dec 2026",
        source="ArogyaDesk CI · Jest + Playwright",
        bar=0.96,
    ),
    dict(
        repo="Ek Jyot Monorepo",
        metric="SYSTEM SCALE",
        value="28 MODULES",
        detail="61 test suites · 30+ Prisma migrations · MinIO S3 + PayU",
        env="Next.js 16 · Express 5 · Prisma 7.8",
        source="Nerditia Production · Dec 2026",
        bar=0.92,
    ),
    dict(
        repo="DailyEarn",
        metric="ZERO-PLAINTEXT KYC",
        value="AES-256-GCM",
        detail="AAD binding + HMAC blind index + Verhoeff D5 + Tesseract OCR",
        env="Express 4 · PostgreSQL · Sharp",
        source="Nerditia Production · Nov 2026",
        bar=0.98,
    ),
    dict(
        repo="Safar-e-90s",
        metric="MEDIA & AUDIO",
        value="792 TRACKS",
        detail="Procedural Web Audio synth · MediaSession lock-screen · Vite 8",
        env="React 19.3 · TypeScript 7 · Tailwind v4",
        source="abhi5heksah/safar · Dec 2026",
        bar=0.90,
    ),
]

# ---------------------------------------------------------------------------
# Engineering Roadmap Deadlines (Forward-looking 2027–2030)
# ---------------------------------------------------------------------------
PQC_DEADLINES = [
    dict(
        date="2027-03-01",
        label="Open-Source Kits",
        note="Release Expo UI primitives, TOTP 2FA & MinIO S3 starter kits",
    ),
    dict(
        date="2027-09-01",
        label="Cloud & AWS SAA",
        note="Master Kubernetes, Terraform & AWS Solutions Architect",
    ),
    dict(
        date="2028-06-01",
        label="Distributed Scale",
        note="High-throughput Go/Node microservices & DevSecOps CI",
    ),
    dict(
        date="2030-01-01",
        label="Systems Architect",
        note="Lead enterprise multi-region web & mobile platforms",
    ),
]

# GitHub linguist colors
LANG_COLORS = {
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "Python": "#3572A5",
    "Dart": "#00B4AB",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "Go": "#00ADD8",
    "Java": "#b07219",
    "Shell": "#89e051",
}

# ===========================================================================
# Verified Professional Background
# ===========================================================================

JOURNEY_ERAS = [
    dict(
        key="2020",
        label="FOUNDATIONS",
        accent="cyan",
        note="B.Tech CS begins — software engineering foundations",
    ),
    dict(
        key="2022",
        label="FIRST BUILDS",
        accent="blue",
        note="Mastering HTML, CSS, JavaScript, and responsive interfaces",
    ),
    dict(
        key="2024",
        label="MERN STACK",
        accent="purple",
        note="React, Node.js, SQL/NoSQL certifications & Codesquadz internship",
    ),
    dict(
        key="2025",
        label="BUILD & SHIP",
        accent="orange",
        note="Hackathons, CompliSec, Parlour System & RnR Consulting",
    ),
    dict(
        key="2026",
        label="PRODUCTION SCALE",
        accent="red",
        note="Nerditia: Ek Jyot, DailyEarn, ArogyaDesk, Safar-e-90s & Expo",
    ),
]

JOURNEY_MILES = [
    dict(date="2020-09", label="B.Tech CS", sub="Gandhi Engg College", lane="down", accent="cyan"),
    dict(date="2022-11", label="First UIs", sub="HTML / CSS / JS", lane="up", accent="blue"),
    dict(date="2024-03", label="Web Dev Cert", sub="Internshala MERN", lane="down", accent="purple"),
    dict(date="2024-05", label="SQL Cert", sub="HackerRank SQL", lane="down", accent="purple"),
    dict(date="2024-11", label="Codesquadz", sub="MERN Stack Intern", lane="up", accent="orange"),
    dict(date="2025-04", label="RnR Consulting", sub="Full Stack Dev", lane="down", accent="orange"),
    dict(date="2025-07", label="CompliSec", sub="Yukti Sangam 2025", lane="up", accent="orange"),
    dict(date="2026-06", label="React Native", sub="Mobile Companion", lane="up", accent="red"),
    dict(date="2026-10", label="Nerditia", sub="Full Stack & RN Dev", lane="down", accent="red"),
    dict(date="2026-10", label="DailyEarn", sub="AES-GCM + OCR KYC", lane="up", accent="red"),
    dict(date="2026-11", label="ArogyaDesk", sub="EMR, GiST & WebRTC", lane="down", accent="red"),
    dict(date="2026-12", label="Ek Jyot", sub="Monorepo + Expo 58", lane="up", accent="red"),
]

PUBLICATIONS = dict(
    counts=[
        ("2+", "YEARS", "Production Experience"),
        ("282+", "COMMITS", "Private & Prod Systems"),
        ("15+", "SHIPPED", "Web & Mobile Systems"),
    ],
    venues=[
        "Full Stack cum React Native Dev @ Nerditia, Noida (Oct 2026 – Present)",
        "Full Stack Developer @ RnR Consulting Pvt Ltd (Apr 2025 – Oct 2026)",
        "MERN Stack Developer Intern @ Codesquadz, Noida (Nov 2024 – Apr 2025)",
        "Yukti Sangam Hackathon 2025 (CompliSec) · Certs: Internshala, HackerRank SQL",
    ],
)

IMPACT = [
    ("AES-256", "Zero-Plaintext KYC", "GCM + AAD, HMAC blind index, Verhoeff D5 & Tesseract OCR"),
    ("GiST+Lock", "DB Concurrency", "PostgreSQL btree_gist, advisory locks & Decimal ledger"),
    ("PayU+S3", "FinTech & Storage", "SHA-512 multi-installments, double-entry wallet & MinIO"),
    ("Expo 58", "RN 0.88 Mobile", "42 screens, SecureStore, PayU WebView & Push alerts"),
]

EARLIER = []

# Verified commit & scale telemetry for private/org repositories (from oct-dec.txt)
PRIVATE_ACTIVITY = [
    dict(
        name="Ek Jyot Monorepo",
        scope="NERDITIA",
        commits=89,
        period="Oct 29 – Dec 7, 2026",
        scale="28 modules · 61 tests · MinIO S3 · PayU Wallet",
        accent="blue",
    ),
    dict(
        name="Safar-e-90s (safar)",
        scope="PERSONAL",
        commits=52,
        period="Nov 24 – Dec 2, 2026",
        scale="React 19.3 · Vite 8 · Web Audio · 792 tracks",
        accent="yellow",
    ),
    dict(
        name="ArogyaDesk",
        scope="PERSONAL",
        commits=45,
        period="Nov 26 – Dec 4, 2026",
        scale="18 NestJS modules · 217 Jest + Playwright · WebRTC",
        accent="green",
    ),
    dict(
        name="abhisheksah_portfolio",
        scope="PERSONAL",
        commits=43,
        period="Updated Nov 2026",
        scale="Next.js 16.3 · React Three Fiber · Groq AI",
        accent="purple",
    ),
    dict(
        name="DailyEarn",
        scope="NERDITIA",
        commits=33,
        period="Oct 21 – Nov 6, 2026",
        scale="AES-256-GCM AAD · Blind Index · Tesseract OCR",
        accent="orange",
    ),
    dict(
        name="Ek Jyot Mobile",
        scope="NERDITIA",
        commits=20,
        period="Dec 3 – Dec 7, 2026",
        scale="Expo SDK 58 · RN 0.88 · 42 screens · Push + GPS",
        accent="cyan",
    ),
]

CAREER_LINE = "Full Stack & React Native Developer @ Nerditia (Noida) · B.Tech CS, 2020–24"
