# 📝 Engineering Notes & Writing

Channels where I publish technical deep-dives, architecture notes, and lessons learned from production systems.

---

## 🔗 Writing Platforms

- **DEV Community:** [dev.to/abhi5heksah](https://dev.to/abhi5heksah)
- **Hashnode:** [hashnode.com/@abhi5heksah](https://hashnode.com/@abhi5heksah)
- **Medium:** [medium.com/@abhi5heksah](https://medium.com/@abhi5heksah)
- **Portfolio & Case Studies:** [abhi5heksah.in](https://abhi5heksah.in/)

---

## 🛠️ Core Technical Topics (From Oct – Dec 2026 Production Work)

### 1. Applied Cryptography & Zero-Plaintext KYC in Node.js
- Envelope encryption with **AES-256-GCM** and **Associated Authenticated Data (AAD)** to prevent ciphertext transplant attacks.
- **HMAC-SHA256 blind indexing** (`crypto.timingSafeEqual`) for duplicate detection without decrypting PII.
- **UIDAI Verhoeff $D_5$** checksum validation paired with `tesseract.js` + `sharp` OCR preprocessing.

### 2. Database-Level Concurrency in PostgreSQL 16
- Using **`btree_gist`** and `tstzrange` `EXCLUDE USING gist` constraints to eliminate double-booked clinical appointments and shifts at the database layer.
- Race-free sequential queue tokens with **`pg_advisory_xact_lock`** and atomic payouts via **`SELECT ... FOR UPDATE`** + idempotency keys.

### 3. Self-Hosted MinIO S3 Migration & Security Hardening
- Dual-bucket isolation (public vs private presigned assets), magic-byte MIME sniffing, collision-resistant object keys, and SHA-256 verified migrations.

### 4. Financial Ledgers & PayU Multi-Installment Settlement
- SHA-512 forward/reverse hash verification, S2S webhook idempotency, Commission/GST/TDS calculations, and double-entry `VendorWallet` ledger reconciliation.

### 5. Cross-Platform Mobile & Browser Media APIs
- Dual-role **Expo SDK 58 / React Native 0.88** apps with `expo-secure-store`, PayU WebView callback interception, and hybrid Web Push + FCM + Expo notifications.
- Procedural sound synthesis with **Web Audio API** and lock-screen playback via **MediaSession API** (`Safar-e-90s`).
