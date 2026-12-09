<!--
  Profile README — self-hosted live dashboard.
  Every visual below is a custom SVG generated from live GitHub API data by
  assets/generate.py and committed to this repo (assets/*.svg), refreshed daily
  by .github/workflows/profile-assets.yml. Nothing here depends on a third-party
  image host at view time. Dark/light variants are served via <picture>.
  Motion is SMIL (served verbatim by GitHub); every animation is additive and
  degrades cleanly to a static frame.
-->

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="./assets/boot-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/boot-light.svg">
  <img alt="Terminal boot log" src="./assets/boot-dark.svg" width="850">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="./assets/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/hero-light.svg">
  <img alt="Header for Abhishek Kumar Sah, Full Stack and React Native Developer" src="./assets/hero-dark.svg" width="850">
</picture>

<br/>

[![Portfolio](https://img.shields.io/badge/Portfolio-abhi5heksah.in-ff2e88?style=for-the-badge&logo=vercel&logoColor=white)](https://abhi5heksah.in/)
[![Role](https://img.shields.io/badge/Nerditia-Full_Stack_%26_RN_Dev-3178c6?style=for-the-badge)](https://linkedin.com/in/abhi5heksah)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-abhi5heksah-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://linkedin.com/in/abhi5heksah)
[![Email](https://img.shields.io/badge/Email-abhisheksah2711%40gmail.com-1fbf5a?style=for-the-badge&logo=gmail&logoColor=white)](mailto:abhisheksah2711@gmail.com)

</div>

---

## ▌ WHOAMI

```yaml
developer: Abhishek Kumar Sah (@abhi5heksah)
current_role: Full Stack cum React Native Developer @ Nerditia (Noida, India) · Oct 2026 – Present
previous_role: Full Stack Developer @ RnR Consulting Pvt Ltd · Apr 2025 – Oct 2026
education: B.Tech in Computer Science & Engineering, Gandhi Engineering College (2020 – 2024)
focus: Multi-Portal Next.js · React 19 · Expo / React Native · PostgreSQL Concurrency · FinTech & Applied Crypto
```

I architect and ship **production multi-portal web platforms**, **cross-platform Expo / React Native mobile apps**, and **high-integrity financial, clinical, and cryptographic systems** — moving cleanly from PostgreSQL schema locks and S3 object pipelines to React 19 compilers and Web Audio interfaces.

- 🚀 **Recent Output (Oct – Dec 2026):** **239+ commits** across **5 active full-stack & mobile systems** (`Ek Jyot Web & Mobile`, `DailyEarn`, `ArogyaDesk`, `Safar-e-90s`) plus updates to `abhisheksah_wise`.
- 🔐 **Systems Depth:** AES-256-GCM envelope encryption (AAD), HMAC-SHA256 blind indexing, UIDAI Verhoeff $D_5$, RFC 6238 TOTP 2FA, PostgreSQL `btree_gist` exclusion constraints, `SELECT ... FOR UPDATE`, PayU SHA-512 double-entry ledgers, and self-hosted MinIO S3.
- 🧭 **Explore Docs:** [Projects Deep-Dive](./PROJECTS.md) · [Skills Matrix](./SKILLS.md) · [Roadmap](./ROADMAP.md) · [Certifications](./CERTIFICATIONS.md) · [Writing](./BLOG.md) · [Open Source](./OPEN_SOURCE.md) · [FAQs](./FAQS.md) · [Contact](./CONTACT.md)

---

## ▌ ENGINEERING SPOTLIGHT (OCT – DEC 2026)

> **239+ commits** shipped between October and December 2026 (**282 total commits** across my active private & company systems). Source code for company/private repositories remains private, while architecture, scale, and deliverables are documented below.

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="./assets/private-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/private-light.svg">
  <img alt="Verified commit counts and scale across private and Nerditia repositories" src="./assets/private-dark.svg" width="850">
</picture>

</div>

| System | Commits | Scope & Visibility | Stack | Key Engineering Highlights |
| :--- | :---: | :--- | :--- | :--- |
| **Ek Jyot Monorepo** | **89** | **Nerditia** (Private · Case Study) | Next.js 16.4, React 19.2, Express 5.2, Prisma 7.8, PostgreSQL, MinIO | 28 backend modules, 61 test suites, dual-bucket MinIO S3 with magic-byte sniffing, PayU SHA-512 multi-installment & double-entry `VendorWallet` ledger, `/explore` city ranking, Coolify/Nginx/PM2. |
| **Safar-e-90s (`safar`)** | **52** | **Personal** (Private Flagship) | React 19.3, TypeScript 7, Vite 8.3, Tailwind v4.3, `oxlint` | 4 atmospheric modes (Highway Windshield, Gold Cassette Deck, Dhaba, CRT TV), Web Audio API procedural sound synthesis, MediaSession lock-screen controls, 792-track catalog. |
| **ArogyaDesk** | **45** | **Personal** (Private Flagship) | Next.js 15.5, React 19, NestJS 10, Prisma 5.22, PostgreSQL 16, Redis | 18 NestJS modules, 33 Prisma models, `btree_gist` `EXCLUDE` constraints, `pg_advisory_xact_lock`, `Prisma.Decimal` math, 4-role portals, `@Sse()` streams, Jitsi WebRTC, RFC 6238 TOTP 2FA, **217 Jest tests + Playwright E2E**. |
| **abhisheksah_wise** | **43** | **Personal** (Private · Live) | Next.js 16.3, React 19.2, R3F / Three.js, Framer Motion, Groq AI | Personal 3D developer portfolio ([abhi5heksah.in](https://abhi5heksah.in/)) with AI career assistant, interactive resume modal, and case studies. |
| **DailyEarn** | **33** | **Nerditia** (Private · Case Study) | Express 4.21, PostgreSQL, React 18, Vite 5, Tailwind + DaisyUI | Zero-plaintext AES-256-GCM (AAD) KYC encryption, HMAC-SHA256 blind indexing, Verhoeff $D_5$ checksum, `tesseract.js` v7 + `sharp` OCR, fuzzy payout matching, `FOR UPDATE` redemptions, 7 background workers. |
| **Ek Jyot Mobile** | **20** | **Nerditia** (Private · Case Study) | Expo SDK 58, React Native 0.88.1, Expo Router, Zustand 5, Zod v4 | 42 screens & 21 components for Devotee + Vendor roles, `expo-secure-store` refresh rotation, PayU WebView checkout, `expo-glass-effect`, GPS & Expo Push. |

<details>
<summary><b>🔍 Expand Architectural Breakdowns (Ek Jyot · DailyEarn · ArogyaDesk · Safar-e-90s)</b></summary>

<br/>

1. **Ek Jyot — Faith-Tech Marketplace Monorepo & Mobile App (89 + 20 commits)**
   - **Portals & Shared UI:** User/Vendor Next.js 16.4 portal (`babel-plugin-react-compiler`, Tailwind v4), Admin Ops portal (TanStack Query v5, TanStack Table v8, Recharts, Zustand, Framer Motion), and shared `packages/ui` design system.
   - **Self-Hosted MinIO S3 Migration:** Dual public/private buckets, magic-byte MIME validation (JPEG/PNG/WebP/PDF/MP4/WebM), path-traversal sanitization, 15-min presigned URLs, native Node.js object migrator with SHA-256 manifest checks.
   - **PayU & Double-Entry Ledger:** SHA-512 forward/reverse hash verification (`crypto.timingSafeEqual`), S2S webhooks, versioned `PaymentPolicy` multi-installment schedules, 2-way settlement (`Commission`, `GST`, `TDS`), `VendorWallet` + `WalletLedgerEntry` reconciliation, and hourly overdue/expiry scheduler.
   - **Mobile Companion (`Expo SDK 58 / RN 0.88.1`):** 42 Expo Router screens, `expo-secure-store` tokens, PayU `react-native-webview` callback interception, `expo-location`, `expo-notifications`, Material 3 light/dark themes, and EAS profiles.

2. **DailyEarn — Survey, OCR KYC & Payout Platform (33 commits)**
   - **Applied Cryptography (`crypto.js`):** AES-256-GCM envelope encryption (`v1:{iv}:{authTag}:{ciphertext}`) with AAD binding (`${userId}:${field}`), HMAC-SHA256 blind indexing (`timingSafeEqual`), and UIDAI Verhoeff $D_5$ Aadhaar validation.
   - **OCR & Fuzzy Payout Matching:** `tesseract.js` v7 + `sharp` preprocessing & auto-rotation, Jaro-Winkler + Levenshtein + Token Sort composite name matching for penny-drop/UPI payouts, and atomic `SELECT ... FOR UPDATE` redemptions with idempotency keys.
   - **Automation & Exports:** SSE live badges, 7 scheduled workers (`waveScheduler`, `purgeSweeper`, `exportWorker`, etc.), streamed ZIP exports (`archiver` + SHA-256 manifest) and `pdfkit` reports.

3. **ArogyaDesk — Clinical EMR & Telehealth Platform (45 commits)**
   - **Concurrency & Financial Precision:** PostgreSQL `tstzrange` `EXCLUDE USING gist` (`btree_gist`) preventing overlapping appointments/shifts at DB level, `pg_advisory_xact_lock` race-free queue tokens, and `Prisma.Decimal` billing math.
   - **4-Role Clinical Suite & Security:** Doctor (7-tab EMR, SOAP notes, ICD-10 search), Patient (PHR vitals, QR Rx verification `/verify/rx/[id]`, DPDP erasure), Receptionist POS, and Admin governance; `@Sse()` live queue + encrypted chat, Jitsi WebRTC T-15m..T+60m gated rooms, RFC 6238 TOTP 2FA, zero-PHI recursive log redaction, **217 Jest tests + Playwright E2E**.

4. **Safar-e-90s (`safar`) — Interactive 90s Highway Radio (52 commits)**
   - **Media & Synthesis:** Procedural Web Audio API sound engine (`soundEffects.ts`: air horn, diesel idle, rain ambiance, cassette clicks), full **MediaSession API** lock-screen controls paired with YouTube IFrame auto-skip, HTML5 Canvas road/rain visuals, and 792-track catalog.

</details>

---

## ▌ PRODUCTION SYSTEMS ARCHITECTURE

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="./assets/arch-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/arch-light.svg">
  <img alt="Production systems architecture and engineering capabilities" src="./assets/arch-dark.svg" width="850">
</picture>

</div>

---

## ▌ LIVE SYSTEM STATUS

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="./assets/status-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/status-light.svg">
  <img alt="Live system-status board" src="./assets/status-dark.svg" width="850">
</picture>

</div>

> Regenerated daily from the live GitHub REST API — public repositories display real CI verdict, release tag, and commit age; private/org platforms display verified engineering milestones without mocked telemetry.

---

## ▌ PORTFOLIO MAP

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="./assets/domains-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/domains-light.svg">
  <img alt="Radar chart mapping flagship systems across five engineering domains" src="./assets/domains-dark.svg" width="850">
</picture>

</div>

### 🌐 Full Stack Development

| System / Repo | Stack | Scope | What it does |
|------|-------|:-------:|--------------|
| **ArogyaDesk** `🔒 private` | Next.js 15, NestJS 10, PostgreSQL 16 | `v1.0` | Clinical EMR, `btree_gist` scheduling, Jitsi WebRTC telehealth, `@Sse()` streams & RFC 6238 TOTP 2FA (217 Jest tests + Playwright). |
| **Ek Jyot Monorepo** `🏢 Nerditia` | Next.js 16, Express 5, Prisma 7, MinIO | `ORG` | Faith-tech multi-portal marketplace with dual-bucket S3 storage, PayU SHA-512 multi-installments & double-entry `VendorWallet`. |
| **DailyEarn** `🏢 Nerditia` | Express 4, PostgreSQL, React 18, DaisyUI | `ORG` | Survey & rewards platform with AES-256-GCM (AAD) KYC encryption, blind indexing, Tesseract OCR & atomic payouts. |
| **parlour_booking_system** | TypeScript, React, Node.js, MongoDB | `v1.0.0` | Parlour booking system with online service scheduling, dynamic discount engine, and Google SSO authentication. |

### 🎨 Frontend & Interactive UI

| System / Repo | Stack | Scope | What it does |
|------|-------|:-------:|--------------|
| **Safar-e-90s (`safar`)** `🔒 private` | React 19.3, Vite 8.3, Tailwind v4, TS 7 | `v1.0` | Nostalgic 90s Indian highway radio & cassette player with Web Audio API procedural sound synthesis & MediaSession lock-screen playback. |
| **abhisheksah_wise** `🔒 private` | Next.js 16.3, R3F, Framer Motion, Groq | `LIVE` | Interactive 3D personal portfolio ([abhi5heksah.in](https://abhi5heksah.in/)) with AI assistant, resume modal & engineering case studies. |

### 📱 Mobile Development

| System / Repo | Stack | Scope | What it does |
|------|-------|:-------:|--------------|
| **Ek Jyot Mobile** `🏢 Nerditia` | Expo SDK 58, React Native 0.88, TS 6 | `ORG` | 42-screen dual-role (Devotee + Vendor) mobile app with `expo-secure-store`, PayU WebView checkout, GPS & Expo Push. |
| **BP_Mobile_apps** `🔒 private` | React Native, TypeScript, Expo | — | Cross-platform mobile companion app featuring service browsing, appointment booking & Reanimated 60fps transitions. |

### ⚙️ Backend, APIs & Security

| System / Repo | Stack | Scope | What it does |
|------|-------|:-------:|--------------|
| **SyncHub** `🔒 private` | Go, TypeScript, PostgreSQL | — | Real-time team communication backend supporting instant messaging, voice/video calling, and file sharing. |
| **rest_graphql_tanstack_api_integration_with_expressjs** | TypeScript, Express, GraphQL | — | Backend architecture integrating REST and GraphQL endpoints with TanStack Query workflows. |
| **compli_sec** | Python, Flask, Next.js, Nmap, Nikto | `v0.1.0` | Automated security & vulnerability scanning platform built during Yukti Sangam Hackathon 2025. |
| **Accessibitity-Tool-** | Documentation, WCAG 2.2 AA | `WCAG` | Comprehensive WCAG 2.2 AA accessibility compliance architecture, audit rules & implementation checklist. |

---

## ▌ ACTIVITY PULSE

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="./assets/pulse-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/pulse-light.svg">
  <img alt="Heatmap of commits across public repositories" src="./assets/pulse-dark.svg" width="850">
</picture>

</div>

## ▌ THE JOURNEY

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="./assets/timeline-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/timeline-light.svg">
  <img alt="Multi-year engineering timeline 2020 to 2026" src="./assets/timeline-dark.svg" width="850">
</picture>

</div>

---

## ▌ EXPERIENCE & IMPACT

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="./assets/research-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/research-light.svg">
  <img alt="Engineering experience and shipped impact panel" src="./assets/research-dark.svg" width="850">
</picture>

</div>

---

## ▌ VERIFIED BENCHMARKS

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="./assets/benchmarks-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/benchmarks-light.svg">
  <img alt="Four verified engineering benchmarks" src="./assets/benchmarks-dark.svg" width="850">
</picture>

</div>

---

## ▌ ROADMAP & DEADLINES

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="./assets/pqc-clock-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/pqc-clock-light.svg">
  <img alt="Engineering roadmap goals and target deadlines" src="./assets/pqc-clock-dark.svg" width="850">
</picture>

</div>

---

## ▌ LANGUAGE MIX

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="./assets/langmix-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/langmix-light.svg">
  <img alt="Treemap of public codebase composition" src="./assets/langmix-dark.svg" width="850">
</picture>

</div>

---

## ▌ CONTRIBUTION GRAPH

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="https://raw.githubusercontent.com/abhi5heksah/abhi5heksah/output/github-contribution-grid-snake-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/abhi5heksah/abhi5heksah/output/github-contribution-grid-snake.svg">
  <img alt="Animated snake eating through my live GitHub contribution graph" src="https://raw.githubusercontent.com/abhi5heksah/abhi5heksah/output/github-contribution-grid-snake-dark.svg">
</picture>

</div>

---

## ▌ CONNECT WITH ME

🔗 **Portfolio** — [https://abhi5heksah.in](https://abhi5heksah.in/)  
📧 **Email** — [abhisheksah2711@gmail.com](mailto:abhisheksah2711@gmail.com)  
💻 **GitHub** — [https://github.com/abhi5heksah](https://github.com/abhi5heksah)  
💼 **LinkedIn** — [https://linkedin.com/in/abhi5heksah](https://linkedin.com/in/abhi5heksah)  
📝 **DEV Community** — [https://dev.to/abhi5heksah](https://dev.to/abhi5heksah)  
📚 **Hashnode** — [https://hashnode.com/@abhi5heksah](https://hashnode.com/@abhi5heksah)  
✍️ **Medium** — [https://medium.com/@abhi5heksah](https://medium.com/@abhi5heksah)  
🌳 **Linktree** — [https://linktr.ee/abhi5heksah](https://linktr.ee/abhi5heksah)

---

<div align="center">
<b>This whole page is a program.</b>
Custom SVG instruments, built from live GitHub data by <a href="./assets/generate.py"><code>assets/generate.py</code></a>, committed to this repo, and refreshed every day by a GitHub Action — plus the animated contribution snake regenerated daily by <a href="./.github/workflows/main.yml">its workflow</a>. No third-party stats cards. No mocked numbers.

<sub>◆ self-hosted ◆ live-sourced ◆ dark/light aware ◆ animated ◆ zero third-party image hosts</sub>

</div>
