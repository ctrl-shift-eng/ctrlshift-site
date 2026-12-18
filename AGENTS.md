Mode: cse
Workflow: trunk
Visibility: public

# ctrlshift-site

The one-page studio site for Ctrl Shift Engineering, served at https://ctrlshift.engineering. Plan: ctrl-shift-home#25 (`plans/2026-12-11-ctrlshift-site.html` on ctrl-shift-home's `ai-docs` branch).

## Layout

- Site files sit at the repo root: `index.html`, `privacy.html`, `styles/`, `assets/`, `CNAME`, `robots.txt`.
- `brand/` is the untouched `cse-brand` source kit. Copy what the site needs into `assets/` and `styles/`; never edit `brand/` to fit the site. `brand/BRAND.md` is the design rulebook.
- `scripts/check.mjs` is the verification gate.
- GitHub Pages builds with Jekyll; `_config.yml` `exclude` must list every top-level path that is not the site.

## Remotes and deploy

- `origin` is Forgejo (`ctrl-shift-eng/ctrlshift-site`), the primary. Issues and plans live there or on ctrl-shift-home.
- `github` is the public GitHub repo `ctrl-shift-eng/ctrlshift-site`. GitHub Pages serves `main` from the root.
- Push `main` to both remotes. Push the same commits; never force. The hourly forge-github-backup job also pushes Forgejo `main` to GitHub without force, so the two must never diverge.

## Rules

- This is a public repository. It takes intentional releases only. Never start feature work here without explicit maintainer approval, recorded as `Target repo approved by Bryan: ctrl-shift-eng/ctrlshift-site (Forgejo + GitHub, public, <date>)`. Without that record, stop before the first change.
- Plain static HTML and CSS. No JavaScript on the public pages, no bundler, no framework, no CSS preprocessor.
- No third-party requests from the pages: no analytics, no trackers, no Google Fonts, no CDNs. Fonts load from `assets/` or fall back to system stacks. `privacy.html` promises this.
- Never put Bryan's home or street address on a page, in metadata or in a commit. The public location is "Columbus, OH" only.
- No Git LFS. GitHub Pages serves regular Git blobs, not LFS pointers. Every file here stays in plain Git; there is no `.gitattributes` LFS rule, and none may be added.
- Follow `brand/BRAND.md`: the flat five-colour palette, crisp borders, no shadows or gradients, WCAG-AA contrast in light and dark. Dark mode follows `prefers-color-scheme`.
- DNS for ctrlshift.engineering is at Squarespace. Only the web records (apex `A`, `www` `CNAME`) point at GitHub Pages. Never touch the Google Workspace email records (`MX`, SPF and verification `TXT`, `_dmarc`, `google._domainkey`).

## Gate

`npm run gate` (light and full gate are the same; it takes seconds). It serves the repo root on localhost and drives Playwright's Chromium (Chrome for Testing, never Google Chrome.app) over `/` and `/privacy.html`: `CNAME`, `robots.txt`, `_config.yml` `exclude` (covering every non-site top-level tracked path, with no `.nojekyll`), zero `<script>` tags, no failed requests, no console or page errors, no `noindex`, no Liquid markers (`{{`, `{%`), no third-party requests, head assets (icons, `canonical`, `og:url`, absolute `og:image`/`twitter:image` URLs, and `og:image:width`/`height` matching the PNG IHDR), Open Cherry font loading, light/dark SVG switching, no 390px overflow, working internal and `mailto:` links, one `<h1>` and the landmarks, image `alt` and linked-image accessible names, plus an address scan (with matcher self-test) across rendered pages, tracked and untracked files outside `brand/`, and unpushed commit messages. It runs seven viewport/theme passes and writes six screenshots to `.verify/` (gitignored): desktop (1440×900) and mobile (390×844) in light and dark for `/`, plus desktop light and dark for `privacy.html` (mobile light `privacy.html` is checked without saving a screenshot).

Run `npm install` once first. The browser quits when the gate ends, also when it fails.
