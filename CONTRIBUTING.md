# Contributing to My Projects

Thank you for your interest in contributing to any of my public repositories!

## 🎯 Getting Started

1. **Fork the repository** on GitHub.
2. **Clone your fork** locally.
3. **Create a feature branch** (e.g., `feat/totp-recovery-codes`, `fix/minio-mime-check`).
4. **Make your changes** with clear tests and documentation.
5. **Commit** using Conventional Commits.
6. **Open a Pull Request** describing what changed and why.

## 📝 Commit Convention

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```text
type(scope): concise description

Optional body explaining context and trade-offs.
```

### Common Types
- `feat`: New feature or capability
- `fix`: Bug fix
- `docs`: Documentation updates
- `refactor`: Code cleanup without behavior change
- `perf`: Performance improvement
- `test`: Adding or updating Jest / Playwright / `node --test` suites
- `chore`: Build, CI, or dependency maintenance

### Examples
```text
feat(auth): add RFC 6238 TOTP recovery code rotation
fix(storage): reject spoofed MIME extensions via magic-byte check
docs(readme): update PostgreSQL btree_gist setup instructions
```

## ✅ Pull Request Checklist

- [ ] Code matches the repository's TypeScript / ESLint / `oxlint` rules
- [ ] Tests are added or updated (`jest`, `playwright`, or `node --test`)
- [ ] Relevant docs / README sections are updated
- [ ] No `.env` files, credentials, or database dumps are included

## 🚀 Areas Welcome for Contributions

1. **Frontend & Accessibility:** React / Next.js UI improvements and WCAG 2.2 AA compliance
2. **Mobile (Expo / RN):** Cross-platform performance and native UI polish
3. **Backend & Data Integrity:** PostgreSQL query optimization, validation, and error handling
4. **Testing & CI:** Unit, integration, and Playwright E2E coverage
5. **Documentation:** Clear setup guides, architecture notes, and examples

## 📧 Questions?
Open an issue or reach out at [abhisheksah2711@gmail.com](mailto:abhisheksah2711@gmail.com).
