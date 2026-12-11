# Amy Vu — Architecture Portfolio (`amyvu.net`)

Static portfolio site generated from `data/projects.json` with zero external build dependencies, ready for GitHub Pages.

## Structure

- `data/projects.json` — Single source of truth for the greeting menu and all projects.
- `scripts/build.py` — Generates `index.html` and `projects/<slug>/index.html` using Python's standard library.
- `styles.css` & `app.js` — Minimal editorial styling and keyboard-accessible drawing lightbox.
- `assets/projects/<slug>/` — Extracted, web-optimized renders, plans, sections, and model photography.
- `CNAME` — Custom domain configuration (`amyvu.net`) for GitHub Pages.
- `.github/workflows/deploy.yml` — Rebuilds and deploys the static site automatically on every push to `main`.

## Preview Locally

```powershell
python scripts/build.py
python -m http.server 8000
```

Then open `http://localhost:8000`.

## Adding a New Project Later

1. Put the project's images in `assets/projects/<new-slug>/`.
2. Add a new entry to the `"projects"` array in `data/projects.json` (following the format of `01`–`03`, using `"figure"`, `"grid"`, `"stack"`, or `"steps"` blocks).
3. Run `python scripts/build.py` to regenerate `index.html` and `projects/<new-slug>/index.html` (or push to `main` and let GitHub Actions rebuild automatically).

## GitHub Pages & Custom Domain (`amyvu.net`)

1. Push this repository to GitHub on the `main` branch (`PDF/` is gitignored because the source PDF is over GitHub's 100 MB file limit).
2. In the GitHub repository, open **Settings → Pages** and set **Source** to **GitHub Actions**.
3. At your DNS provider for `amyvu.net`, configure:
   - Four apex `A` records for `@` (`amyvu.net`) pointing to:
     - `185.199.108.153`
     - `185.199.109.153`
     - `185.199.110.153`
     - `185.199.111.153`
   - A `CNAME` record for `www` pointing to `<your-github-username>.github.io`.
4. Once DNS resolves, enable **Enforce HTTPS** in **Settings → Pages**.
