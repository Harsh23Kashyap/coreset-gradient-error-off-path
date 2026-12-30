# website

Static site for this study, built with Vite. Every number on it comes from `claims.json` or `claims-allow.txt`, through `build/project_data.py`.

Live site: https://harsh23kashyap.github.io/coreset-gradient-error-off-path/

- Install and build: `npm ci && npm run build` (writes `dist/`; needs the dataset in the shared cache for its hash check).
- Check: `npm run check` compares `dist/data.json` with `claims.json` and the validated block files.
- Preview: `npm run preview` (binds 127.0.0.1).
- Export check: `python3 -B tools/check_export.py <exported file>` from this folder's parent.
- Base path: `SITE_BASE` at build time, default `./`.

Design notes: `UI-SPEC.md`, `UNSLOP_REVIEW.md`, `palette.json`, `design-entry.json`.
