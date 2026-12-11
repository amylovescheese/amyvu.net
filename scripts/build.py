"""Static site generator for Amy Vu's architecture portfolio.

Reads data/projects.json and generates:
  - index.html (greeting and project selection menu)
  - projects/<slug>/index.html (one page per project)

Uses only the Python standard library so anyone can rebuild with `python scripts/build.py`.
"""

from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "projects.json"

FONT_LINKS = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    '  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">'
)


def render_head(title: str, description: str, prefix: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(description)}">
  {FONT_LINKS}
  <link rel="stylesheet" href="{prefix}styles.css">
</head>"""


def render_figure_html(
    src: str,
    alt: str,
    prefix: str,
    caption: str = "",
    frame: str = "",
    zoom_caption: str = "",
) -> str:
    media_cls = "plate-media plate-media--paper" if frame == "paper" else "plate-media"
    cap_attr = escape(zoom_caption or caption or alt)
    cap_html = f'\n        <figcaption class="plate-caption">{escape(caption)}</figcaption>' if caption else ""
    return f"""      <figure class="plate-figure">
        <div class="{media_cls}">
          <button type="button" class="zoom-trigger" data-lightbox="{prefix}{escape(src)}" data-caption="{cap_attr}">
            <img src="{prefix}{escape(src)}" alt="{escape(alt)}" loading="lazy">
          </button>
        </div>{cap_html}
      </figure>"""


def render_block(block: dict, prefix: str) -> str:
    btype = block["type"]
    title = block.get("title", "")
    subtitle = block.get("subtitle", "")
    header_html = ""
    if title:
        sub_html = f'<span class="plate-block__subtitle">{escape(subtitle)}</span>' if subtitle else ""
        header_html = f"""      <div class="plate-block__header">
        <h2 class="plate-block__title">{escape(title)}</h2>
        {sub_html}
      </div>\n"""

    block_cls = "plate-block plate-block--narrow" if block.get("maxWidth") == "narrow" else "plate-block"

    if btype == "figure":
        inner = render_figure_html(
            src=block["src"],
            alt=block.get("alt", title),
            prefix=prefix,
            caption=block.get("caption", ""),
            frame=block.get("frame", ""),
            zoom_caption=block.get("title", ""),
        )
    elif btype == "stack":
        items = "\n".join(
            render_figure_html(
                src=item["src"],
                alt=item.get("alt", ""),
                prefix=prefix,
                caption=item.get("caption", ""),
                frame=item.get("frame", block.get("frame", "paper")),
            )
            for item in block["items"]
        )
        inner = f'      <div class="plate-stack">\n{items}\n      </div>'
    elif btype == "grid":
        cols = block.get("cols", 2)
        items = "\n".join(
            render_figure_html(
                src=item["src"],
                alt=item.get("alt", ""),
                prefix=prefix,
                caption=item.get("caption", ""),
                frame=item.get("frame", block.get("frame", "")),
            )
            for item in block["items"]
        )
        inner = f'      <div class="plate-grid plate-grid--{cols}">\n{items}\n      </div>'
    elif btype == "steps":
        cols = block.get("cols", 4)
        cards = []
        for item in block["items"]:
            cards.append(
                f"""        <figure class="step-card">
          <button type="button" class="zoom-trigger" data-lightbox="{prefix}{escape(item['src'])}" data-caption="{escape(item['label'])}">
            <img src="{prefix}{escape(item['src'])}" alt="{escape(item.get('alt', item['label']))}" loading="lazy">
          </button>
          <figcaption class="step-card__label">{escape(item['label'])}</figcaption>
        </figure>"""
            )
        inner = f'      <div class="plate-grid plate-grid--{cols}">\n' + "\n".join(cards) + "\n      </div>"
    else:
        raise ValueError(f"Unsupported block type: {btype}")

    return f'    <section class="{block_cls}">\n{header_html}{inner}\n    </section>'


def build_index(data: dict) -> str:
    site = data["site"]
    projects = data["projects"]
    count_label = f"{len(projects):02d} {'Project' if len(projects) == 1 else 'Projects'}"

    items_html = []
    for p in projects:
        tags = "".join(f'<span class="tag">{escape(s)}</span>' for s in p.get("software", []))
        meta_line = " · ".join(x for x in [p.get("type"), p.get("location"), p.get("year")] if x)
        focus_tag = f'<span class="tag">{escape(p["focus"])}</span>' if p.get("focus") else ""
        items_html.append(
            f"""        <li class="project-item">
          <a class="project-card" href="projects/{escape(p['slug'])}/">
            <div class="project-card__info">
              <div class="project-card__top">
                <span class="project-card__num">{escape(p['number'])}</span>
                <h2 class="project-card__title">{escape(p['title'])}</h2>
              </div>
              <p class="project-card__meta">{escape(meta_line)}</p>
              <div class="project-card__tags">
                {focus_tag}
                {tags}
              </div>
              <span class="project-card__cta">Open project <span class="project-card__cta-arrow" aria-hidden="true">&#8594;</span></span>
            </div>
            <div class="project-card__media">
              <img src="{escape(p['hero']['src'])}" alt="{escape(p['hero']['alt'])}" loading="lazy">
            </div>
          </a>
        </li>"""
        )

    head = render_head(site["title"], site["greeting"], "")
    return f"""{head}
<body>
  <header class="site-header">
    <div class="container site-header__inner">
      <a class="site-brand" href="./">{escape(site['owner'])}</a>
      <div class="site-header__meta">
        <span>{escape(site['eyebrow'])}</span>
        <span>{count_label}</span>
      </div>
    </div>
  </header>

  <main>
    <section class="greeting">
      <div class="container">
        <p class="greeting__eyebrow">{escape(site['eyebrow'])}</p>
        <h1 class="greeting__title">{escape(site['heading'])}</h1>
        <p class="greeting__lead">{escape(site['greeting'])}</p>
      </div>
    </section>

    <section class="menu-section" aria-label="Project selection menu">
      <div class="container">
        <div class="menu-bar">
          <span>Project Index</span>
          <span>Select a work to view</span>
        </div>
        <ul class="project-list">
{chr(10).join(items_html)}
        </ul>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="container site-footer__inner">
      <span>{escape(site['owner'])}</span>
      <span>{escape(site['domain'])}</span>
    </div>
  </footer>
</body>
</html>
"""


def build_project_page(data: dict, index: int) -> str:
    site = data["site"]
    projects = data["projects"]
    p = projects[index]
    prefix = "../../"
    total = len(projects)

    specs = [
        ("Project Type", p.get("type", "")),
        ("Location", p.get("location", "")),
        ("Year Completed", p.get("year", "")),
        ("Subject Name", p.get("subject", "")),
        ("Project Focus", p.get("focus", "")),
        ("Software", ", ".join(p.get("software", []))),
    ]
    specs_html = "\n".join(
        f"""            <div class="spec-row">
              <dt>{escape(label)}</dt>
              <dd>{escape(val)}</dd>
            </div>"""
        for label, val in specs
        if val
    )

    prose_html = "\n".join(f"          <p>{escape(para)}</p>" for para in p.get("description", []))
    blocks_html = "\n".join(render_block(b, prefix) for b in p.get("blocks", []))

    prev_p = projects[index - 1] if index > 0 else None
    next_p = projects[index + 1] if index + 1 < total else None

    prev_html = (
        f"""      <a class="pager-link" href="../{escape(prev_p['slug'])}/">
        <span class="pager-link__dir">&#8592; Previous</span>
        <span class="pager-link__title">{escape(prev_p['number'])} · {escape(prev_p['title'])}</span>
      </a>"""
        if prev_p
        else "      <span></span>"
    )
    next_html = (
        f"""      <a class="pager-link pager-link--next" href="../{escape(next_p['slug'])}/">
        <span class="pager-link__dir">Next &#8594;</span>
        <span class="pager-link__title">{escape(next_p['number'])} · {escape(next_p['title'])}</span>
      </a>"""
        if next_p
        else "      <span></span>"
    )

    page_title = f"{p['number']} {p['title']} — {site['owner']}"
    lead_desc = p["description"][0] if p.get("description") else site["greeting"]
    head = render_head(page_title, lead_desc, prefix)

    return f"""{head}
<body>
  <header class="site-header">
    <div class="container site-header__inner">
      <a class="back-link" href="{prefix}">&#8592; All Projects</a>
      <div class="site-header__meta">
        <span>{escape(site['owner'])}</span>
        <span>{escape(p['number'])} / {total:02d}</span>
      </div>
    </div>
  </header>

  <main>
    <section class="project-hero">
      <div class="container project-hero__grid">
        <div>
          <span class="project-hero__number">{escape(p['number'])}</span>
          <h1 class="project-hero__title">{escape(p['title'])}</h1>
          <dl class="spec-list">
{specs_html}
          </dl>
          <div class="project-prose">
{prose_html}
          </div>
        </div>
        <div class="project-hero__image">
          <button type="button" class="zoom-trigger" data-lightbox="{prefix}{escape(p['hero']['src'])}" data-caption="{escape(p['title'])}">
            <img src="{prefix}{escape(p['hero']['src'])}" alt="{escape(p['hero']['alt'])}">
          </button>
        </div>
      </div>
    </section>

    <div class="container project-body">
{blocks_html}
    </div>
  </main>

  <nav class="project-pager" aria-label="Project navigation">
    <div class="container project-pager__inner">
{prev_html}
      <a class="pager-link--index" href="{prefix}">Project Menu</a>
{next_html}
    </div>
  </nav>

  <footer class="site-footer">
    <div class="container site-footer__inner">
      <span>{escape(site['owner'])}</span>
      <span>{escape(site['domain'])}</span>
    </div>
  </footer>

  <script src="{prefix}app.js"></script>
</body>
</html>
"""


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    (ROOT / "index.html").write_text(build_index(data), encoding="utf-8")
    print("Built index.html")

    for idx, project in enumerate(data["projects"]):
        out_dir = ROOT / "projects" / project["slug"]
        out_dir.mkdir(parents=True, exist_ok=True)
        out_file = out_dir / "index.html"
        out_file.write_text(build_project_page(data, idx), encoding="utf-8")
        print(f"Built {out_file.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
