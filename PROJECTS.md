# 🚀 Featured Projects & Case Studies

A detailed breakdown of my flagship full-stack, mobile, and systems engineering work — covering both **personal flagship projects** (`abhi5heksah`) and **production architectural case studies** built at **Nerditia** (`codemathub` org).

---

## 1. 🩺 ArogyaDesk — Clinical EMR & Telehealth Platform
**Timeline:** Nov – Dec 2026 | **Commits:** 45 | **Ownership:** Personal Flagship (`abhi5heksah/ArogyaDesk`)

An autonomous, multi-role healthcare appointment, electronic medical records (EMR), and WebRTC telehealth platform engineered for database-level concurrency and zero-PHI security.

- **Stack:** Next.js 15.5 (App Router + Turbopack), React 19, NestJS 10, Prisma 5.22, PostgreSQL 16 (`btree_gist`), Redis (`ioredis`), TanStack Query & Table, Radix UI, GSAP, Swagger/OpenAPI 3, Jest + Supertest, Playwright.
- **Scale:** 18 NestJS backend modules · 33 Prisma models · 20 migrations · 82 Next.js routes · **217 Jest tests (8 suites)** + Playwright E2E + GitHub Actions CI.
- **Key Engineering Highlights:**
  - **DB-Level Concurrency & Financial Math:** PostgreSQL `tstzrange` `EXCLUDE USING gist` (`btree_gist`) constraints preventing double-booked appointments and doctor shifts; `pg_advisory_xact_lock` for race-free daily queue tokens; `Prisma.Decimal` / `BillingMath` arithmetic for zero rounding drift.
  - **4-Role Clinical Portals:** Doctor Portal (7-tab EMR modal, SOAP notes, ICD-10 diagnostic search, allergy cross-checks), Patient Portal (4h cancellation/refund rules, PHR vitals, QR Rx verification `/verify/rx/[id]`, DPDP export & erasure), Receptionist POS Desk, and Admin Governance (credential gate, feature flag killswitch, PHI audit explorer).
  - **Realtime & Hardened Auth:** NestJS `@Sse()` live appointment queues & encrypted doctor-patient chat, Jitsi Meet WebRTC rooms gated to `[T-15m, T+60m]`, dependency-free **RFC 6238 TOTP 2FA** (`totp.util.ts`) with recovery codes, sliding-window rate limiter, Helmet CSP/HSTS, and zero-PHI recursive log redaction.

---

## 2. 🪔 Ek Jyot — Faith-Tech Marketplace Monorepo
**Timeline:** Oct – Dec 2026 | **Commits:** 89 | **Ownership:** Nerditia (`codemathub/EKJYOT` · Production Case Study)

A multi-portal marketplace connecting devotees, pandits, and vendors, engineered with self-hosted object storage, PayU multi-installment settlements, and a double-entry vendor wallet.

- **Stack:** Next.js 16.4, React 19.2 (`babel-plugin-react-compiler`), Tailwind CSS v4, Express 5.2, Prisma 7.8 (`@prisma/adapter-pg`), PostgreSQL, Socket.IO 4.8, TanStack Query v5, TanStack Table v8, Recharts, Zustand, Zod v4, Docker, Nginx, Coolify, PM2.
- **Scale:** 28 backend feature modules · 61 test files (20 backend, 31 admin, 6 frontend, 4 shared UI) · 30+ Prisma migrations.
- **Key Engineering Highlights:**
  - **Self-Hosted MinIO S3 Storage:** Dual-bucket isolation (`ekjyot-public` vs `ekjyot-private`), magic-byte MIME validation (JPEG, PNG, WebP, PDF, MP4, WebM), path-traversal sanitization, 15-min presigned URLs, native Node.js object migrator with SHA-256 manifest verification.
  - **PayU Payment & Double-Entry Wallet:** `payuAdapter.js` with SHA-512 forward/reverse hash verification (`crypto.timingSafeEqual`), S2S webhooks, versioned `PaymentPolicy` multi-installment schedules, 2-way service completion settlement (`REQUESTED` → `USER_CONFIRMED` with Commission/GST/TDS), and `VendorWallet` + `WalletLedgerEntry` reconciliation.
  - **Discovery, RBAC & Multi-Channel Ops:** City/state-ranked `/explore` hub, 4 promotional vendor tiers (Diamond/Platinum/Gold/Silver), cookie auth with session rotation, origin-authoritative `detectPortal` + `moduleGuard`/`permissionGuard`, SSE stream tickets, and hybrid `web-push` VAPID + FCM + Expo Push notifications.

---

## 3. 📱 Ek Jyot Mobile — Cross-Platform Expo App
**Timeline:** Dec 2026 | **Commits:** 20 | **Ownership:** Nerditia (`codemathub/Ek_Jyot_Mobile` · Production Case Study)

The native iOS/Android companion app for Ek Jyot supporting dual Devotee and Vendor/Artist Partner workflows.

- **Stack:** Expo SDK 58 (`~58.1.1`), React Native `0.88.1`, React `19.3.0`, Expo Router, TypeScript `~6.0.3`, Zustand 5, TanStack Query v5, React Hook Form + Zod v4, Reanimated 4.7, `expo-glass-effect`, `@expo/ui`.
- **Scale:** 42 Expo Router screens · 21 reusable native components · EAS `development` / `preview` / `production` build profiles.
- **Key Engineering Highlights:**
  - **Dual-Role Experience:** Devotee lookbook home with dynamic ritual themes, Explore, Sacred Festival Calendar, Bookings & Installments, plus Vendor workspace (`vendor-services`, `vendor-wallet`, `kyc`, `subscriptions`, `reviews`).
  - **Native Security & Checkout:** Token persistence in `expo-secure-store` with Bearer refresh rotation, Google Sign-In, `react-native-webview` PayU checkout callback interception, `expo-location` GPS city detection, `expo-notifications`, `@react-native-community/netinfo` offline handling, and Material 3 light/dark themes.

---

## 4. 🔐 DailyEarn — Survey, OCR KYC & Secure Payout Platform
**Timeline:** Oct – Nov 2026 | **Commits:** 33 | **Ownership:** Nerditia (`codemathub/Dailyearn_web` · Production Case Study)

A rewards and survey platform built around zero-plaintext KYC cryptography, automated document OCR, and race-free bank/UPI payouts.

- **Stack:** Node.js (ESM), Express 4.21, PostgreSQL (`pg`), Redis (`ioredis`), `@aws-sdk/client-s3` (MinIO/S3), `tesseract.js` v7, `sharp`, `pdfkit`, `archiver`, Pino, React 18, Vite 5, Tailwind CSS + DaisyUI, TanStack Query v5.
- **Scale:** 16 backend modules · 7 scheduled background workers · 19 backend test suites.
- **Key Engineering Highlights:**
  - **Zero-Plaintext Cryptographic KYC (`crypto.js`):** **AES-256-GCM** envelope encryption (`v1:{iv}:{authTag}:{ciphertext}`) with **AAD binding** (`${userId}:${field}`), **HMAC-SHA256 blind indexing** (`timingSafeEqual`) for duplicate Aadhaar/PAN/bank detection without decrypting, and **UIDAI Verhoeff $D_5$** checksum validation.
  - **OCR & Fuzzy Payout Verification:** Automated Aadhaar/PAN extraction via `tesseract.js` + `sharp` preprocessing; bank penny-drop / UPI VPA composite name matching (**Jaro-Winkler**, **Levenshtein**, **Token Sort**); atomic PostgreSQL redemptions using `SELECT ... FOR UPDATE` + idempotency keys.
  - **Workers & Compliance:** SSE real-time badge updates, 7 background workers (`waveScheduler`, `purgeSweeper`, `exportWorker`, etc.), streamed ZIP exports (`archiver` + SHA-256 `manifest.csv`), and `pdfkit` compliance PDFs.

---

## 5. 📻 Safar-e-90s (`safar`) — 90s Highway Radio & Cassette Player
**Timeline:** Nov – Dec 2026 | **Commits:** 52 | **Ownership:** Personal (`abhi5heksah/safar`)

An atmospheric, nostalgic 90s Indian highway radio and cassette deck web experience linked to `abhi5heksah.in`.

- **Stack:** React 19.3, TypeScript ~7.0.2, Vite 8.3, Tailwind CSS v4.3, `oxlint`, Lucide React, `canvas-confetti`, Vercel Analytics & Speed Insights.
- **Key Engineering Highlights:**
  - **4 Atmospheric Visual Modes:** Synced Highway Windshield video + HTML5 Canvas road/rain scene, T-Series Gold dual-spool Cassette Deck with animated VU meters & 7-band equalizer, Highway Dhaba (Jainagar NH-105) view, and DD National CRT TV mode.
  - **Procedural Web Audio Engine (`soundEffects.ts`):** Synthesizes Indian bus air pressure horn, diesel engine idle vibration, rain ambiance, and mechanical cassette clicks directly via Web Audio API without audio asset files.
  - **Lock-Screen MediaSession Integration (`backgroundAudio.ts`):** Full MediaSession API (`play`, `pause`, `previoustrack`, `nexttrack`, `seekto`, position sync) paired with YouTube IFrame error auto-skip and a curated **792-track catalog**.

---

## 6. 🌐 Personal 3D Portfolio (`abhisheksah_portfolio`)
**Timeline:** Updated Nov 2026 | **Commits:** 43 | **Ownership:** Personal (`abhi5heksah/abhisheksah_portfolio`) · [abhi5heksah.in](https://abhi5heksah.in/)

Interactive 3D developer portfolio featuring React Three Fiber / Three.js scenes, Framer Motion choreography, Groq AI career assistant, and live resume/case-study modals.

---

## 7. ❄️ `@abhi5heksah/snoweffect` — Published Zero-Dependency npm Package
**Published:** Dec 2026 | **npm:** [`@abhi5heksah/snoweffect`](https://www.npmjs.com/package/@abhi5heksah/snoweffect) | **Repo:** [`abhi5heksah/snoweffect`](https://github.com/abhi5heksah/snoweffect) | **Demo:** [shikhardemo.netlify.app](https://shikhardemo.netlify.app)

- **Install:** `npm i @abhi5heksah/snoweffect`
- **Engineering Highlights:** Dual ESM/CJS + TypeScript declarations (`dist/index.mjs`, `dist/index.cjs`, `dist/index.d.ts`), HTML5 Canvas animation loop with `startSnow()`, `stop()`, `start()`, `destroy()`, `target` container scoping, `prefers-reduced-motion` support, `pointer-events: none`, SSR-safe across Next.js, React, Vue, Svelte, and CDN (`unpkg`), MIT licensed.

---

## 8. 🛡️ CompliSec & Earlier Flagships (2025 – H1 2026)
- **CompliSec (`compli_sec`):** Automated network & web vulnerability scanner built with Python, Flask, Next.js, PostgreSQL, Nmap, OpenVAS, and Nikto during **Yukti Sangam Hackathon 2025**.
- **Parlour Booking System (`parlour_booking_system`):** Full-stack TypeScript/MERN booking platform with Google SSO, dynamic discount rules, and React Native companion (`BP_Mobile_apps`).
- **SyncHub:** Real-time team messaging & voice/video backend built with Go, TypeScript, and PostgreSQL.
- **WCAG 2.2 AA Accessibility Toolkit (`Accessibitity-Tool-`):** Structured WCAG 2.2 AA compliance documentation, architecture, and implementation checklists.
