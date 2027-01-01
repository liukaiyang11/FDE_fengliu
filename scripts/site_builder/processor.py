# -*- coding: utf-8 -*-
"""Article HTML processing: SVG externalization, internal link rewriting, asset copy & shell injection."""

import base64
import hashlib
import html
import os
import posixpath
import re
import shutil

from .config import ROOT, rel_href, strip_tags

def extract_h2_headings(html_text):
    items = []
    for m in re.finditer(r'<h2\b([^>]*)>(.*?)</h2>', html_text, re.S | re.I):
        attrs, inner = m.group(1), m.group(2)
        id_m = re.search(r'id=["\']([^"\']+)["\']', attrs)
        title = strip_tags(inner)
        if id_m and title:
            items.append((id_m.group(1), title))
    return items


def externalize_base64_svgs(html_text, svg_src_dir):
    """Replace embedded data:image/svg+xml;base64,... with external svg/<file>.svg + lazy loading
    using exact SHA-256 content matching so zero figures can mismatch or break."""
    if not os.path.isdir(svg_src_dir):
        return html_text, 0
    hash_map = {}
    for fn in os.listdir(svg_src_dir):
        if fn.endswith(".svg"):
            with open(os.path.join(svg_src_dir, fn), "rb") as f:
                data = f.read()
            hash_map[hashlib.sha256(data).hexdigest()] = fn
            hash_map[hashlib.sha256(data.strip()).hexdigest()] = fn

    replaced = 0

    def repl(m):
        nonlocal replaced
        b64_str = m.group(1)
        try:
            raw = base64.b64decode(b64_str)
            h1 = hashlib.sha256(raw).hexdigest()
            h2 = hashlib.sha256(raw.strip()).hexdigest()
            fn = hash_map.get(h1) or hash_map.get(h2)
            if fn:
                replaced += 1
                return f'src="svg/{fn}" decoding="async"'
        except Exception:
            pass
        return m.group(0)

    out = re.sub(r'src="data:image/svg\+xml;base64,([A-Za-z0-9+/=]+)"', repl, html_text)
    return out, replaced



def rewrite_internal_links(html_text, current_slug, catalog):
    """Rewrite legacy relative links inside all monograph overviews and parts to Clean URLs."""
    out = html_text
    for vol in catalog["volumes"]:
        if vol.get("type") != "monograph" or not vol.get("parts"):
            continue
        vid = vol["id"]
        parts = vol["parts"]
        # For monograph overview page
        if current_slug == vol["slug"]:
            for idx, p in enumerate(parts, 1):
                sub_dir = posixpath.basename(p["slug"])
                out = out.replace(f'href="{vid}-P{idx}/{vid}-P{idx}.html"', f'href="./{sub_dir}/"')
                out = out.replace(f'href="{vid}-P{idx}/{vid}-P{idx}.md"', f'href="./{sub_dir}/article.md"')
                out = out.replace(f'href="{vid}-P{idx}/交付与验收说明.md"', f'href="./{sub_dir}/交付与验收说明.md"')
        # For monograph part pages
        elif current_slug.startswith(vol["slug"] + "/"):
            out = out.replace('href="../index.html"', 'href="../"')
            for idx, p in enumerate(parts, 1):
                sub_dir = posixpath.basename(p["slug"])
                out = out.replace(f'href="../{vid}-P{idx}/{vid}-P{idx}.html"', f'href="../{sub_dir}/"')
    return out


def inject_into_page(src_html, current_slug, seo_head, shell_css, topbar_html, footer_html, search_dlg_html, pager_html=""):
    root_prefix = rel_href(current_slug, "")
    shell_js_src = rel_href(current_slug, "", "site-shell.js")

    out = re.sub(r"<html\b([^>]*)>", lambda m: f'<html{m.group(1)} data-root="{root_prefix}">', src_html, count=1, flags=re.I)
    if "</head>" in out:
        umami_tag = '<script defer src="https://cloud.umami.is/script.js" data-website-id="4739bb56-d008-425f-abae-aae7c1d1e5f0"></script>'
        out = out.replace("</head>", f"\n{seo_head}\n{shell_css}\n{umami_tag}\n</head>", 1)
    if re.search(r"<header\b[^>]*>.*?</header>", out, flags=re.S | re.I):
        out = re.sub(r"<header\b[^>]*>.*?</header>", lambda _: topbar_html.strip(), out, count=1, flags=re.S | re.I)
    else:
        out = re.sub(r"(<body[^>]*>)", r"\1\n" + topbar_html, out, count=1, flags=re.I)

    # Pre-apply fl-has-toc on <body> at build time to prevent desktop CLS when site-shell.js boots
    if 'id="fl-toc-open"' in topbar_html and re.search(r"<body\b", out, flags=re.I):
        def _add_toc_cls(m):
            tag = m.group(0)
            if re.search(r'\bclass="([^"]*)"', tag, flags=re.I):
                return re.sub(r'\bclass="([^"]*)"', lambda cm: f'class="{cm.group(1)} fl-has-toc"', tag, count=1, flags=re.I)
            return tag[:-1] + ' class="fl-has-toc">'
        out = re.sub(r"<body\b[^>]*>", _add_toc_cls, out, count=1, flags=re.I)

    # Guard legacy standalone-header bindings (#toc / #reading) removed when unified topbar is injected
    out = out.replace("$('toc').onclick=", "if($('toc'))$('toc').onclick=")
    out = out.replace("$('toc').setAttribute(", "if($('toc'))$('toc').setAttribute(")
    out = out.replace("put('toc',", "if($('toc'))put('toc',")
    out = out.replace("$('reading').style.", "if($('reading'))$('reading').style.")
    out = re.sub(r"<footer\b[^>]*>.*?</footer>", "", out, flags=re.S | re.I)
    if pager_html:
        if re.search(r"</article>", out, flags=re.I):
            out = re.sub(r"</article>", lambda _: f"\n{pager_html}\n</article>", out, count=1, flags=re.I)
        elif re.search(r"</main>", out, flags=re.I):
            out = re.sub(r"</main>", lambda _: f"\n{pager_html}\n</main>", out, count=1, flags=re.I)
    if "</body>" in out:
        out = out.replace(
            "</body>",
            f'\n{footer_html}\n{search_dlg_html}\n<script src="{html.escape(shell_js_src)}"></script>\n</body>',
            1,
        )
    return out


def copy_clean_leaf_assets(src_dir, dst_dir, md_src_rel=None):
    """Copy svg/*.svg, clean article.md, and 交付与验收说明.md into Clean URL leaf directory."""
    os.makedirs(dst_dir, exist_ok=True)
    svg_src = os.path.join(src_dir, "svg")
    if not os.path.isdir(svg_src):
        svg_src = os.path.join(src_dir, "figures")
    if os.path.isdir(svg_src):
        shutil.copytree(svg_src, os.path.join(dst_dir, "svg"), dirs_exist_ok=True)
    if md_src_rel:
        md_abs = os.path.join(ROOT, md_src_rel)
        if os.path.exists(md_abs):
            shutil.copy2(md_abs, os.path.join(dst_dir, "article.md"))
    qa_doc = os.path.join(src_dir, "交付与验收说明.md")
    if os.path.exists(qa_doc):
        shutil.copy2(qa_doc, os.path.join(dst_dir, "交付与验收说明.md"))


