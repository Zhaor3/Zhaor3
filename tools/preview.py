#!/usr/bin/env python3
"""Writes preview.html: README.md rendered by GitHub's own Markdown API.

    python tools/preview.py
    python -m http.server 3220          then open http://localhost:3220/preview.html

Needs the GitHub CLI (gh). The page follows the light or dark setting of the
browser, as the profile page does. preview.html is not committed.
"""

import html
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CSS = """
:root { color-scheme: light dark; --bg:#fff; --fg:#1f2328; --muted:#59636e; --border:#d1d9e0;
        --soft:#f6f8fa; --link:#0969da; --chip:#818b981f; }
@media (prefers-color-scheme: dark) {
  :root { --bg:#0d1117; --fg:#f0f6fc; --muted:#9198a1; --border:#3d444d; --soft:#151b23;
          --link:#4493f8; --chip:#656c7633; } }
body { margin:0; background:var(--bg); color:var(--fg); font:16px/1.5 -apple-system,BlinkMacSystemFont,
       "Segoe UI","Noto Sans",Helvetica,Arial,sans-serif; }
.note { background:var(--soft); border-bottom:1px solid var(--border); color:var(--muted);
        font-size:13px; padding:8px 16px; text-align:center; }
.box { max-width:846px; margin:24px auto; padding:24px; border:1px solid var(--border); border-radius:6px; }
.name { font:12px ui-monospace,SFMono-Regular,Consolas,monospace; color:var(--muted); margin-bottom:16px; }
a { color:var(--link); text-decoration:none; } a:hover { text-decoration:underline; }
h1,h2,h3 { margin:24px 0 16px; font-weight:600; line-height:1.25; }
h1 { font-size:2em; } h2 { font-size:1.5em; } h3 { font-size:1.25em; }
h1,h2 { padding-bottom:.3em; border-bottom:1px solid var(--border); }
div[align=center] h1 { border-bottom:0; }
p,ul,table,blockquote { margin:0 0 16px; } ul { padding-left:2em; } li+li { margin-top:.25em; }
img { max-width:100%; height:auto; box-sizing:border-box; }
hr { height:.25em; margin:24px 0; background:var(--border); border:0; }
code { padding:.2em .4em; font:85% ui-monospace,SFMono-Regular,Consolas,monospace; background:var(--chip);
       border-radius:6px; }
blockquote { padding:0 1em; color:var(--muted); border-left:.25em solid var(--border); }
table { border-collapse:collapse; display:block; width:max-content; max-width:100%; overflow:auto; }
th,td { padding:6px 13px; border:1px solid var(--border); } tr:nth-child(2n) { background:var(--soft); }
"""


def main():
    body = subprocess.run(
        # mode=markdown renders as a README does (mode=gfm would turn every line break into <br>)
        ["gh", "api", "markdown", "-f", "mode=markdown", "-F", "text=@README.md"],
        cwd=ROOT, check=True, capture_output=True, text=True, encoding="utf-8").stdout
    # GitHub wraps each image in a link and swaps the light and dark <picture> sources with its
    # own script. Without that script the browser only swaps them when <img> is a direct child.
    body = re.sub(r"(<picture>.*?)<a [^>]*>(<img [^>]*>)</a>(.*?</picture>)", r"\1\2\3", body, flags=re.S)
    page = (f'<!doctype html><html lang="en"><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>Profile README preview</title><style>{CSS}</style>"
            f'<div class="note">Local preview of {html.escape("README.md")}. Nothing here is published.</div>'
            f'<div class="box"><div class="name">Zhaor3 / README.md</div>{body}</div></html>')
    (ROOT / "preview.html").write_text(page, encoding="utf-8", newline="\n")
    print("wrote preview.html")


if __name__ == "__main__":
    main()
