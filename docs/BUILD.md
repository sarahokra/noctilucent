# Building Noctilucent v0.2.7

Requires Node.js 18 or newer; no npm install is required.

- `src/main.template.js`: reader annotation implementation with two recovery index placeholders.
- `src/data/verified-context.json` and `src/data/verified-spacing.json`: unchanged embedded recovery indexes.
- `src/i18n/`: maintenance references; runtime dictionaries are embedded in the template.
- `scripts/build.mjs`: deterministic build and manifest/package identity check.

Run `npm run build` and `npm run check`. For regression tests, run all `scripts/test-*.cjs` with Node and all `scripts/test-*.py` with Python (Playwright, Chromium, Pillow; set CHROMIUM if needed).

Release assets: `main.js`, `manifest.json`, `styles.css`. Never distribute personal data.json or backups.

Generated main.js SHA-256: `529be02dc5a90e90e699201d2590c59f073b3840eeb7d73a62dcd69bf4689e99`.
