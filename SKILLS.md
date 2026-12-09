# 🎯 Engineering Skills & Tech Inventory (December 2026)

> Updated following the **Oct – Dec 2026 engineering sprint** (239+ commits across Ek Jyot Web & Mobile, DailyEarn, ArogyaDesk, Safar-e-90s, and `abhisheksah_wise`).

---

## 🌐 Languages
- **TypeScript (v5 – v7)** ⭐⭐⭐⭐⭐ — Production frontend, NestJS/Express backends, Expo Router
- **JavaScript (ES2024+ / ESM & CJS)** ⭐⭐⭐⭐⭐ — Node.js 22 LTS, Web Audio, Canvas, browser APIs
- **SQL (PostgreSQL 16 / MySQL)** ⭐⭐⭐⭐⭐ — `btree_gist` exclusion constraints, advisory locks, `SELECT ... FOR UPDATE`
- **Python / Go / Dart** ⭐⭐⭐ — Security tooling (Flask/Nmap), SyncHub backend, Flutter UI widgets

---

## 🎨 Web Frontend & Interactive UI
- **Frameworks:** **React 19** (`babel-plugin-react-compiler`), **Next.js 15 & 16** (App Router, Turbopack), **Vite 5 / 8**
- **Styling & Design Systems:** **Tailwind CSS v3 / v4**, **DaisyUI**, **Radix UI**, **ShadCN UI**, Material-UI, Swiper, Hugeicons, Lucide React
- **State, Data & Forms:** **TanStack Query v5**, **TanStack Table v8**, **Zustand 5**, Redux, React Hook Form, **Zod v4**
- **Graphics, Charts & Media:** **Recharts**, **Framer Motion**, **GSAP**, Three.js / React Three Fiber, HTML5 Canvas, **Web Audio API**, **MediaSession API**

---

## 📱 Mobile Engineering (React Native & Expo)
- **Core:** **React Native 0.88**, **Expo SDK 58**, **Expo Router**, React Native Reanimated 4, Worklets
- **Native Capabilities:** `expo-secure-store` (refresh rotation), `expo-notifications` (FCM / APNs / Expo Push), `expo-location`, `expo-image-picker`, `expo-glass-effect`, `@expo/ui`, `@react-native-google-signin/google-signin`, `react-native-webview` (payment callback interception), `@react-native-community/netinfo`
- **Build & Release:** EAS Build profiles (`development`, `preview`, `production`), Hermes, Material 3 Light/Dark theming

---

## ⚙️ Backend, Databases & Real-Time Systems
- **Runtimes & Frameworks:** **Node.js 22 LTS**, **Express 4 / 5**, **NestJS 10**, REST & GraphQL
- **ORMs & Data Engines:** **Prisma 5 / 7** (`@prisma/adapter-pg`, `Prisma.Decimal`), **PostgreSQL 16** (`tstzrange`, `EXCLUDE USING gist`, `pg_advisory_xact_lock`, `SELECT ... FOR UPDATE`), **Redis (`ioredis`)**, MongoDB, MySQL
- **Real-Time & Streaming:** **Socket.IO 4.8**, **Server-Sent Events (`text/event-stream` & NestJS `@Sse()`)**, **Jitsi Meet WebRTC**
- **API Hardening & Observability:** Swagger / OpenAPI 3.0, Helmet (CSP/HSTS), `express-rate-limit` / sliding-window guards, Pino structured JSON logging, zero-PHI recursive log redaction

---

## 🔐 Applied Cryptography, Payments, Storage & OCR
- **Applied Cryptography & Identity:**
  - **AES-256-GCM** envelope encryption with **AAD binding** (`${userId}:${field}`)
  - **HMAC-SHA256 blind indexing** with `crypto.timingSafeEqual`
  - **UIDAI Verhoeff $D_5$** 12-digit Aadhaar checksum validation
  - **RFC 6238 TOTP 2FA** (dependency-free implementation with recovery codes)
- **Payments & Financial Ledgers:**
  - **PayU India Gateway** (SHA-512 forward/reverse hash verification, S2S webhooks, refunds, multi-installment policies)
  - **Razorpay**, Stripe, **Double-Entry Wallet Ledger** (`VendorWallet` + `WalletLedgerEntry`, GST/TDS/commission settlement)
- **Object Storage, OCR & Document Streams:**
  - Self-hosted **MinIO** (S3-compatible dual public/private buckets, `@aws-sdk/client-s3`, presigned URLs, magic-byte MIME validation)
  - **`tesseract.js` v7 + `sharp`** OCR preprocessing & auto-rotation, **Jaro-Winkler / Levenshtein / Token Sort** fuzzy payout matching
  - **`archiver`** streamed ZIP compliance exports with SHA-256 manifests, **`pdfkit`** PDF generation
- **Multi-Channel Notifications:** `web-push` (VAPID), `firebase-admin` (FCM), Expo Push API, Nodemailer

---

## 🧪 Testing, CI/CD & Production DevOps
- **Testing & Linting:** **Jest + Supertest** (217+ tests), **Playwright** E2E (`@playwright/test`), Node native **`node --test`** (70+ contract/security tests), **`oxlint`**
- **Infra & Deployment:** **Docker** (multi-stage builds), **Docker Compose**, **GitHub Actions**, **Coolify**, **Nginx**, **PM2**, Vercel Analytics & Speed Insights

---

## 📊 Focus Distribution

```text
Full Stack Web (Next.js / Node / NestJS):  ████████████████████ 95%
Applied Security, Crypto & FinTech:        ███████████████████░ 90%
Database Concurrency & Architecture:       ██████████████████░░ 88%
Mobile (React Native / Expo SDK 58):       █████████████████░░░ 85%
Testing, CI/CD & Self-Hosted DevOps:       ████████████████░░░░ 80%
```

---

**Last Updated:** December 2026
