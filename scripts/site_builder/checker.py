# -*- coding: utf-8 -*-
"""Post-build integrity & quality checker:
- Zero forbidden file/dir leaks & zero broken local links/assets
- Zero code-block syntax placeholder leaks (@@S0@@ / @@<span...>@@)
- Zero broken openZoom() calls & 100% standard clickable figure lightboxes
- Zero orphaned flattened figure captions (图 X-Y outside <figure>)
- Zero duplicate figcaption text (repeated 放大查看 / repeated 图 X-Y)
- Zero numbered subsection X.Y headings wrongly placed at <h2>
- Zero raw **markdown** / raw LaTeX / window.onbeforeunload navigation locks
"""

import os
import re
from bs4 import BeautifulSoup

from .config import ALLOWED_ROOT_PNGS, FORBIDDEN_EXTS, FORBIDDEN_NAMES

_PLACEHOLDER_PAT = re.compile(r"@@(?:<[^>]+>)?[A-Za-z0-9_]+(?:</[^>]+>)?@@")
_ORPHAN_FIG_PAT = re.compile(r"^图\s*\d+[-–—]\d+(?:[-–—]\d+)?\s+\S+")
_BAD_H2_PAT = re.compile(r"^\d+\.\d+\s+")
_DUP_FIG_NUM_PAT = re.compile(r"(图\s*\d+[–-]\d+)\s+\1")
_RAW_MD_BOLD_PAT = re.compile(r"\*\*[^*\n]{2,40}\*\*")
_RAW_LATEX_PAT = re.compile(r"\\(?:frac|sum|mathbb|text|times|approx|le|ge|rightarrow)\b|\$\$")
_SKIP_TOC_PARENT = re.compile(r"\b(next-card|next-part|callout|decision|card|note|after)\b")


def _is_article_page(rel_path):
    """True for the 24 main article pages (not homepage, glossary, monograph index, or tools)."""
    norm = rel_path.replace("\\", "/")
    if norm in ("index.html", "glossary/index.html") or norm.endswith("/tools.html"):
        return False
    if norm.count("/") == 1:
        return any(norm.startswith(p) for p in ("01-", "02-", "03-", "07-", "08-"))
    return norm.endswith("/index.html") and norm.count("/") == 2


def run_checks(out_dir):
    leaks = []
    html_files = []
    for root, dirs, files in os.walk(out_dir):
        for d in dirs:
            if d in ("png", "raw", "FDE-01-revised"):
                leaks.append(os.path.relpath(os.path.join(root, d), out_dir))
        for fn in files:
            rel = os.path.relpath(os.path.join(root, fn), out_dir)
            if (fn.endswith(FORBIDDEN_EXTS) and rel not in ALLOWED_ROOT_PNGS) or fn in FORBIDDEN_NAMES:
                leaks.append(rel)
            if fn.endswith(".html"):
                html_files.append(os.path.join(root, fn))

    broken = []
    qa_errors = []
    total_figs = 0
    zoom_figs = 0

    for hf in sorted(html_files):
        rel = os.path.relpath(hf, out_dir)
        d = os.path.dirname(hf)
        with open(hf, "r", encoding="utf-8") as f:
            s = f.read()

        # 1. Local link & asset integrity
        for attr in ("href", "src"):
            for link in re.findall(rf'{attr}="([^"]+)"', s):
                if link.startswith(("#", "http://", "https://", "mailto:", "javascript:", "data:")):
                    continue
                clean = link.split("#")[0].split("?")[0]
                if not clean:
                    continue
                target = os.path.normpath(os.path.join(d, clean))
                if clean.endswith("/") or os.path.isdir(target):
                    target = os.path.join(target, "index.html")
                if not os.path.exists(target):
                    broken.append((rel, f"{attr}={link}"))

        # 2. Site-wide guardrails (all HTML pages)
        if "window.onbeforeunload" in s:
            qa_errors.append((rel, "forbidden window.onbeforeunload navigation lock"))
        if _PLACEHOLDER_PAT.search(s):
            qa_errors.append((rel, f"code placeholder leak: {_PLACEHOLDER_PAT.findall(s)[:3]}"))
        if "openZoom(" in s:
            qa_errors.append((rel, "broken undefined openZoom() call"))

        # 3. Article-level content & UX guardrails
        if not _is_article_page(rel):
            continue

        soup = BeautifulSoup(s, "html.parser")
        main = soup.find("main") or soup.find("article") or soup.body
        if not main:
            continue

        # 3a. Figure lightbox & figcaption cleanliness
        figs = main.find_all("figure")
        if figs and not soup.find("dialog", id="light"):
            qa_errors.append((rel, "missing <dialog id='light'> for figure zoom"))
        for fig in figs:
            total_figs += 1
            if fig.find("button", class_="view") and fig.find("button", class_="zoom"):
                zoom_figs += 1
            else:
                qa_errors.append((rel, "non-standard <figure> missing button.view/button.zoom"))
            fc = fig.find("figcaption")
            if fc:
                ft = fc.get_text(" ", strip=True)
                if ft.count("放大查看") > 1 or _DUP_FIG_NUM_PAT.search(ft):
                    qa_errors.append((rel, f"duplicate figcaption text: {ft[:60]}"))

        # 3b. Orphaned flattened figure captions
        for el in main.find_all(["p", "div"]):
            if el.find_parent("figure"):
                continue
            if el.name == "div" and el.find(["p", "figure", "table"]):
                continue
            t = el.get_text(" ", strip=True)
            if _ORPHAN_FIG_PAT.match(t) and len(t) < 120:
                qa_errors.append((rel, f"orphaned figure caption (missing SVG?): {t[:60]}"))

        # 3c. Misleveled X.Y <h2> headings
        for h2 in main.find_all("h2"):
            if h2.find_parent(class_=_SKIP_TOC_PARENT) or h2.find_parent("blockquote"):
                continue
            t = h2.get_text(" ", strip=True)
            if _BAD_H2_PAT.match(t):
                qa_errors.append((rel, f"numbered subsection wrongly at <h2>: {t[:50]}"))

        # 3d. Raw Markdown bold or raw LaTeX leaking into prose
        for el in main.find_all(["p", "li", "td"]):
            if el.find_parent(["pre", "code", "math"]) or el.find_parent(class_="code-box"):
                continue
            t = el.get_text(" ", strip=True)
            if _RAW_MD_BOLD_PAT.search(t):
                qa_errors.append((rel, f"raw markdown bold in prose: {t[:60]}"))
            if _RAW_LATEX_PAT.search(t):
                qa_errors.append((rel, f"raw LaTeX in prose: {t[:60]}"))

    print(
        f"Check dist/: HTML pages={len(html_files)} | Leaks={len(leaks)} | "
        f"Broken links/assets={len(broken)} | QA issues={len(qa_errors)} | "
        f"Zoomable figures={zoom_figs}/{total_figs}"
    )
    if leaks:
        print("  LEAKS:", leaks[:10])
    if broken:
        print("  BROKEN:", broken[:10])
    if qa_errors:
        print("  QA ISSUES:")
        for r, msg in qa_errors[:15]:
            print(f"    - {r}: {msg}")
    return len(leaks) == 0 and len(broken) == 0 and len(qa_errors) == 0


