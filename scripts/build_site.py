#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static Site & SEO/GEO Builder for 风柳骑士 (Fengliu) · FDE_fengliu.

Features:
  - Clean semantic directory URLs (dist/<slug>/index.html, zero .html suffixes)
  - Automatic Base64 SVG -> external svg/<file>.svg + loading="lazy" slimming (75-85% HTML reduction)
  - Dedicated /glossary/ page with DefinedTermSet JSON-LD & live filtering
  - Scheme A (Editorial Index) homepage, single-layer light/dark sticky header, ⌘K search, 3-col footer
  - Silent SEO & GEO: og-cover.png, canonical, link alternate llms.txt, JSON-LD, robots.txt,
    sitemap.xml, llms.txt, llms-full.txt (synced to repo root on --sync-root)
"""

import argparse
import base64
import datetime
import hashlib
import html
import json
import os
import posixpath
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO_SVG = '<svg viewBox="0 0 40 40" width="26" height="26" aria-hidden="true"><path fill="currentColor" d="M1 4H38L32 12H9ZM9 16H30L24 24H17Z"/><path fill="var(--o)" d="M17 28H32L24 38Z"/></svg>'
GH_ICON = '<svg width="15" height="15" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>'
ICO_SEARCH = '<svg class="fl-ico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'
ICO_MOON = '<svg class="fl-ico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>'
ICO_SUN = '<svg class="fl-ico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>'
ICO_SPARK = '<svg class="fl-ico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m12 3-1.9 5.8a2 2 0 0 1-1.3 1.3L3 12l5.8 1.9a2 2 0 0 1 1.3 1.3L12 21l1.9-5.8a2 2 0 0 1 1.3-1.3L21 12l-5.8-1.9a2 2 0 0 1-1.3-1.3Z"/></svg>'
ICO_COPY = '<svg class="fl-ico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>'
ICO_LINK = '<svg class="fl-ico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>'
ICO_TERM = '<svg class="fl-ico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/></svg>'
ICO_BOOK = '<svg class="fl-ico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20"/></svg>'
ICO_PIN = '<svg class="fl-ico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="12" y1="17" x2="12" y2="22"/><path d="M5 17h14v-1.76a2 2 0 0 0-1.11-1.79l-1.78-.9A2 2 0 0 1 15 10.76V6h1a2 2 0 0 0 0-4H8a2 2 0 0 0 0 4h1v4.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24Z"/></svg>'

FORBIDDEN_EXTS = (".zip", ".png")
FORBIDDEN_NAMES = {"原始粘贴文本.txt", "原始文稿.md", ".DS_Store"}
ALLOWED_ROOT_PNGS = {"og-cover.png"}

THEME_INIT_SCRIPT = (
    "<script>(function(){try{var t=localStorage.getItem('fengliu-theme');"
    "if(!t&&matchMedia('(prefers-color-scheme:dark)').matches)t='dark';"
    "if(t==='dark')document.documentElement.setAttribute('data-theme','dark');"
    "}catch(e){}})();</script>"
)


def page_dir_from_slug(slug):
    """Return posix directory path ('' for root, '01-why-fde' for slug)."""
    return slug.strip("/") if slug else ""


def rel_href(from_slug, to_slug, file_name=""):
    """Compute clean relative URL between directory slugs (always trailing slash for directories)."""
    from_dir = page_dir_from_slug(from_slug) or "."
    to_dir = page_dir_from_slug(to_slug) or "."
    if file_name:
        target = posixpath.join(to_dir, file_name) if to_dir != "." else file_name
        return posixpath.relpath(target, from_dir)
    if from_dir == to_dir:
        return "./"
    rp = posixpath.relpath(to_dir, from_dir)
    return "./" if rp == "." else rp.rstrip("/") + "/"


def abs_url(site_url, slug="", file_name=""):
    if not site_url:
        return ""
    base = site_url.rstrip("/") + "/"
    d = page_dir_from_slug(slug)
    if file_name:
        return base + (f"{d}/{file_name}" if d else file_name)
    return base + (f"{d}/" if d else "")


def strip_tags(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s)).strip()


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


def build_seo_head(catalog, slug, title, desc, page_type="TechArticle", site_url="", breadcrumbs=None, include_glossary_ld=False):
    site = catalog["site"]
    fav_href = rel_href(slug, "", "favicon.svg")
    canon = abs_url(site_url, slug)
    og_img = abs_url(site_url, "", "og-cover.png")
    llms_url = abs_url(site_url, "", "llms.txt")
    llms_full_url = abs_url(site_url, "", "llms-full.txt")

    tags = [
        THEME_INIT_SCRIPT,
        f'<link rel="icon" type="image/svg+xml" href="{html.escape(fav_href)}">',
        f'<meta name="description" content="{html.escape(desc)}">',
        f'<meta name="keywords" content="{html.escape(site.get("keywords", ""))}">',
        f'<meta name="author" content="{html.escape(site["author"])}">',
        '<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">',
        f'<meta property="og:site_name" content="{html.escape(site["name"])}">',
        '<meta property="og:locale" content="zh_CN">',
        f'<meta property="og:type" content="{"website" if page_type == "WebSite" else "article"}">',
        f'<meta property="og:title" content="{html.escape(title)}">',
        f'<meta property="og:description" content="{html.escape(desc)}">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{html.escape(title)}">',
        f'<meta name="twitter:description" content="{html.escape(desc)}">',
    ]
    if canon:
        tags.append(f'<link rel="canonical" href="{html.escape(canon)}">')
        tags.append(f'<meta property="og:url" content="{html.escape(canon)}">')
    if og_img:
        tags.append(f'<meta property="og:image" content="{html.escape(og_img)}">')
        tags.append(f'<meta name="twitter:image" content="{html.escape(og_img)}">')
    if llms_url:
        tags.append(f'<link rel="alternate" type="text/markdown" title="LLMs Index (llms.txt)" href="{html.escape(llms_url)}">')
    if llms_full_url:
        tags.append(f'<link rel="alternate" type="text/markdown" title="Full Markdown Corpus (llms-full.txt)" href="{html.escape(llms_full_url)}">')

    today = datetime.date.today().isoformat()
    graph = []
    if page_type == "WebSite":
        obj = {
            "@type": "WebSite",
            "name": site["name"],
            "description": desc,
            "inLanguage": site["language"],
            "author": {
                "@type": "Person",
                "name": site["author"],
                "sameAs": [site["github_url"], site["zhihu_url"]],
            },
        }
        if canon:
            obj["url"] = canon
        graph.append(obj)
    else:
        obj = {
            "@type": page_type,
            "headline": title,
            "description": desc,
            "inLanguage": site["language"],
            "dateModified": today,
            "author": {
                "@type": "Person",
                "name": site["author"],
                "sameAs": [site["github_url"], site["zhihu_url"]],
            },
            "isPartOf": {"@type": "Book", "name": site["headline"]},
        }
        if canon:
            obj["url"] = canon
        graph.append(obj)

    if breadcrumbs:
        bc_items = []
        for pos, (bname, bslug) in enumerate(breadcrumbs, 1):
            item = {"@type": "ListItem", "position": pos, "name": bname}
            babs = abs_url(site_url, bslug)
            if babs:
                item["item"] = babs
            bc_items.append(item)
        graph.append({"@type": "BreadcrumbList", "itemListElement": bc_items})

    if include_glossary_ld and catalog.get("glossary_terms"):
        graph.append({
            "@type": "DefinedTermSet",
            "name": "FDE 企业级 AI 交付实战核心术语词典",
            "url": abs_url(site_url, "glossary") or "glossary/",
            "hasDefinedTerm": [
                {
                    "@type": "DefinedTerm",
                    "name": t["term"],
                    "description": t["desc"],
                    "url": (abs_url(site_url, "glossary") or "glossary/") + f"#term-{t['id']}",
                }
                for t in catalog["glossary_terms"]
            ],
        })

    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    tags.append(f'<script type="application/ld+json">{ld}</script>')
    return "\n".join(tags)


def build_shared_footer(catalog, current_slug):
    site = catalog["site"]
    today = datetime.date.today().isoformat()
    home_href = rel_href(current_slug, "")
    llms_href = ("" if home_href == "./" else home_href) + "llms.txt"

    col_a, col_b = [], []
    for v in catalog["volumes"]:
        if v["status"] != "published":
            continue
        href = rel_href(current_slug, v["slug"])
        badge = f"（{v['badge']}）" if v.get("badge") else ""
        item = f'<li><a href="{html.escape(href)}"><span class="fl-f-num">{v["num"]}</span><span>{html.escape(v["short"])}{badge}</span></a></li>'
        if int(v["num"]) <= 4:
            col_a.append(item)
        else:
            col_b.append(item)

    sister_links = [
        f'<li><a href="{html.escape(s["url"])}" target="_blank" rel="noopener">{html.escape(s["title"])} ↗</a></li>'
        for s in site.get("sister_sites", [])
    ]

    return f"""
<footer class="fl-footer" role="contentinfo">
  <div class="fl-f-in">
    <div class="fl-f-grid">
      <div class="fl-f-brand-col">
        <div class="fl-f-brand">{LOGO_SVG}<span>{html.escape(site['brand'])} · Knowledge Visualization</span></div>
        <p class="fl-f-desc"><strong>{html.escape(site['headline'])}</strong> 是一部开放式交互知识可视化工程专著，支持离线阅读、矢量缩放与 AI 伴学。</p>
        <div class="fl-f-social">
          <a href="{html.escape(site['github_url'])}" target="_blank" rel="noopener">{GH_ICON}<span>GitHub 仓库</span></a>
          <a href="{html.escape(site['zhihu_url'])}" target="_blank" rel="noopener">知乎主页 ↗</a>
        </div>
      </div>
      <div class="fl-f-col">
        <h4>基础与本体（01–04）</h4>
        <ul>{"".join(col_a)}</ul>
      </div>
      <div class="fl-f-col">
        <h4>架构与交付（05–08）</h4>
        <ul>{"".join(col_b)}</ul>
      </div>
      <div class="fl-f-col">
        <h4>工具与共建</h4>
        <ul>
          <li><a href="{html.escape(rel_href(current_slug, "glossary"))}">核心术语词典（Glossary）</a></li>
          <li><a href="{html.escape(llms_href)}" target="_blank" rel="noopener">AI 伴学索引（llms.txt）↗</a></li>
          {"".join(sister_links)}
          <li><a href="{html.escape(site['github_url'])}/issues" target="_blank" rel="noopener">提交勘误与建议 ↗</a></li>
        </ul>
      </div>
    </div>
    <div class="fl-f-bot">
      <span>© 2026 {html.escape(site['author'])} · Knowledge Visualization</span>
      <span><span id="busuanzi_container_site_uv" style="display:none">访客 <b id="busuanzi_value_site_uv">-</b> · 阅读 <b id="busuanzi_value_site_pv">-</b> · </span>最近更新：{today} · <a href="#top">返回顶部 ↑</a></span>
    </div>
  </div>
</footer>
"""


def build_search_modal_html():
    return """
<dialog class="fl-search-dlg" id="fl-search-dlg" aria-label="全站检索">
  <div class="fl-s-head">
    <span class="fl-s-ico" aria-hidden="true">''' + ICO_SEARCH + '''</span>
    <input id="fl-s-input" type="search" placeholder="搜索 FDE 01–04 篇目、分册、章节标题或核心术语（如 Ontology / MCP / ROI）..." autocomplete="off">
    <kbd>ESC</kbd>
    <button type="button" id="fl-s-close" aria-label="关闭检索">×</button>
  </div>
  <div class="fl-s-list" id="fl-s-list"></div>
  <div class="fl-s-foot">
    <span>↑↓ 选择 · Enter 跳转 · Esc 关闭</span>
    <span id="fl-s-count"></span>
  </div>
</dialog>
"""


def build_shared_shell_css(is_homepage=False):
    extra_article_overrides = ""
    if not is_homepage:
        extra_article_overrides = """
:root{--surface:#FAF9F6;scroll-padding-top:78px}
[data-theme="dark"]{--n:#E8E6DF;--p:#0F141B;--o:#E8824D;--g:#98A4B3;--line:rgba(232,230,223,.15);--wash:rgba(232,230,223,.05);--surface:#161E28;color-scheme:dark}
[data-theme="dark"] figure img{filter:brightness(.92) contrast(1.03);border-radius:3px}
[data-theme="dark"] .code-box{background:#141B24;border-color:rgba(232,230,223,.16);color:#E8E6DF}
[data-theme="dark"] .code-head{background:#1B2533;border-bottom-color:rgba(232,230,223,.14)}
[data-theme="dark"] .code-title,[data-theme="dark"] .code-copy{color:#E8E6DF}
[data-theme="dark"] .code-lang{color:#0F141B}
[data-theme="dark"] .code-box .tk-ty{color:#E8E6DF}
[data-theme="dark"] .code-box .tk-str{color:#E8E6DFCC}
[data-theme="dark"] .tool button,[data-theme="dark"] .bar button,[data-theme="dark"] th,[data-theme="dark"] .decision{color:#0F141B}
[data-theme="dark"] .decision b,[data-theme="dark"] .decision small,[data-theme="dark"] .decision div{color:#0F141B}
[data-theme="dark"] .view{background:#161E28}
.wrap,.layout{width:min(1440px,94vw)!important;margin-left:auto!important;margin-right:auto!important}
/* Upgraded 3-level slide-out TOC drawer + 3-mode fluid width + ultra-wide precision grid */
:root{--fl-col-w:940px;--fl-prose-w:820px;--mx:50vw;--my:40vh}
html[data-width="wide"]{--fl-col-w:1180px;--fl-prose-w:1020px}
html[data-width="full"]{--fl-col-w:1420px;--fl-prose-w:1240px}
body.fl-has-toc .layout{display:block!important;max-width:var(--fl-col-w)!important;transition:max-width .24s cubic-bezier(.16,1,.3,1),margin-left .2s ease-out}
body.fl-has-toc .layout>aside{display:none!important}
body.fl-has-toc main{max-width:var(--fl-col-w);margin:0 auto;transition:max-width .24s cubic-bezier(.16,1,.3,1)}
body.fl-has-toc main>p,body.fl-has-toc main>ul,body.fl-has-toc main>ol,body.fl-has-toc main>blockquote,
body.fl-has-toc article>p,body.fl-has-toc article>ul,body.fl-has-toc article>ol,body.fl-has-toc article>blockquote{max-width:var(--fl-prose-w);transition:max-width .24s ease}
@media(min-width:1280px){
  body.fl-has-toc.fl-toc-pinned .layout{
    max-width:min(var(--fl-col-w),calc(100vw - 376px))!important;
    margin-left:max(348px,calc(316px + (100vw - 316px - min(var(--fl-col-w),calc(100vw - 376px))) / 2))!important;
    margin-right:auto!important;
    padding-left:0!important;
  }
  body.fl-has-toc.fl-toc-pinned .fl-footer{
    margin-left:316px!important;
    width:auto!important;
    transition:margin-left .18s ease-out;
  }
}
@media(min-width:1440px){
  body.fl-has-toc{
    overflow-x:clip;
    background-image:
      radial-gradient(540px circle at var(--mx) var(--my), rgba(217,108,55,.065), transparent 65%),
      radial-gradient(rgba(23,43,58,.115) 1px, transparent 1px);
    background-size:100% 100%, 24px 24px;
    background-attachment:fixed;
  }
  html[data-theme="dark"] body.fl-has-toc{
    background-image:
      radial-gradient(540px circle at var(--mx) var(--my), rgba(232,130,77,.085), transparent 65%),
      radial-gradient(rgba(232,230,223,.095) 1px, transparent 1px);
  }
  body.fl-has-toc:before{
    content:"";
    position:fixed;
    inset:0;
    z-index:-2;
    pointer-events:none;
    background:
      radial-gradient(460px circle at 14% 34%, rgba(217,108,55,.085), transparent 68%),
      radial-gradient(520px circle at 88% 28%, rgba(217,108,55,.075), transparent 68%),
      radial-gradient(560px circle at 86% 74%, rgba(23,43,58,.07), transparent 68%);
    animation:flBreath 18s ease-in-out infinite alternate;
  }
  html[data-theme="dark"] body.fl-has-toc:before{
    background:
      radial-gradient(460px circle at 14% 34%, rgba(232,130,77,.10), transparent 68%),
      radial-gradient(520px circle at 88% 28%, rgba(232,130,77,.09), transparent 68%),
      radial-gradient(560px circle at 86% 74%, rgba(152,164,179,.08), transparent 68%);
  }
  body.fl-has-toc .layout{
    position:relative;
    background:transparent;
    padding:0 44px 48px!important;
    box-shadow:none;
  }
  body.fl-has-toc .layout:before{
    content:"";
    position:absolute;
    top:0;bottom:0;left:-120px;right:-120px;
    z-index:-1;
    pointer-events:none;
    background:linear-gradient(90deg, transparent 0px, var(--p) 128px, var(--p) calc(100% - 128px), transparent 100%);
  }
}
@keyframes flBreath{
  0%{transform:translate3d(0,0,0) scale(1);opacity:.85}
  100%{transform:translate3d(0,-18px,0) scale(1.04);opacity:1}
}
/* Scroll Reveal Motion */
.fl-rev{opacity:0;transform:translateY(14px);transition:opacity .38s cubic-bezier(.16,1,.3,1),transform .38s cubic-bezier(.16,1,.3,1)}
.fl-rev.in{opacity:1;transform:none}
@media(prefers-reduced-motion:reduce){.fl-rev{opacity:1;transform:none;transition:none}body.fl-has-toc:before{animation:none}}
@media print{.fl-hdr,.fl-footer,.fl-search-dlg,#fl-toc-drawer,#fl-toc-backdrop,#fl-toc-tab,.fl-sec-act,#fl-toast,.fl-dock{display:none!important}}
"""
    return f"""
<style id="fl-shell-css">
{extra_article_overrides}
header.fl-hdr{{position:sticky;top:0;z-index:30;background:var(--p);color:var(--n);border-bottom:1px solid var(--line);font:500 13.5px/1 "PingFang SC","Microsoft YaHei",sans-serif}}
header.fl-hdr>div.fl-hdr-in{{width:min(1440px,95%);margin:auto;height:60px;display:flex;align-items:center;justify-content:space-between;gap:12px}}
.fl-home{{display:inline-flex;align-items:center;gap:9px;color:var(--n);font-weight:700;text-decoration:none;white-space:nowrap;flex:none;font-size:17px}}
.fl-home:hover{{color:var(--o)}}
.fl-badge{{font:700 11px "PingFang SC",sans-serif;padding:3px 7px;border-radius:3px;background:var(--wash);border:1px solid var(--line);color:var(--g);letter-spacing:.4px}}
.fl-nav{{display:flex;align-items:center;gap:2px;min-width:0;flex:0 1 auto}}
.fl-link{{display:inline-flex;align-items:center;height:60px;padding:0 9px;color:var(--g);text-decoration:none;border-bottom:2.5px solid transparent;white-space:nowrap;background:none;border-top:0;border-left:0;border-right:0;font:inherit;cursor:pointer}}
.fl-link:hover,.fl-link.on{{color:var(--n);border-bottom-color:var(--o)}}
.fl-link.on{{font-weight:700}}
.fl-soon{{padding:0 6px;color:var(--g);opacity:.38;font:600 12px Arial;cursor:default}}
.fl-dd{{position:relative}}
.fl-menu{{display:none;position:absolute;left:0;top:60px;min-width:296px;background:var(--surface,#FAF9F6);border:1px solid var(--line);box-shadow:0 12px 30px #00000024;padding:6px 0;z-index:50;border-radius:0 0 6px 6px}}
.fl-dd:hover .fl-menu,.fl-dd.open .fl-menu{{display:block}}
.fl-menu a{{display:flex;align-items:baseline;gap:10px;padding:9px 14px;color:var(--n);text-decoration:none;font-size:13.5px;line-height:1.45;border-left:3px solid transparent}}
.fl-menu a:hover,.fl-menu a.on{{background:var(--wash);color:var(--n);border-left-color:var(--o)}}
.fl-menu a strong{{color:var(--o);font:700 12px ui-monospace,Menlo,monospace;white-space:nowrap}}
.fl-actions{{display:flex;align-items:center;gap:7px;flex:none}}
.fl-btn{{display:inline-flex;align-items:center;gap:6px;height:32px;padding:0 10px;border-radius:5px;border:1px solid var(--line);background:var(--wash);color:var(--n);font:500 12.5px "PingFang SC",sans-serif;text-decoration:none;cursor:pointer;white-space:nowrap}}
.fl-btn:hover{{border-color:var(--o);color:var(--o)}}
.fl-btn kbd{{font:600 11px Arial;color:var(--g);padding:1px 4px;border:1px solid var(--line);border-radius:3px}}
.fl-btn.ico{{padding:0 9px;font-size:14px}}
.fl-star-cnt{{font:700 11.5px Arial;color:var(--o)}}
.fl-mob-btn{{display:none}}
.fl-mob-menu{{display:none;background:var(--surface,#FAF9F6);border-top:1px solid var(--line);padding:8px 4%}}
.fl-mob-menu.open{{display:block}}
.fl-mob-menu a{{display:block;padding:9px 10px;color:var(--n);text-decoration:none;border-bottom:1px solid var(--line);font-size:14px}}
.fl-mob-menu a.sub{{padding-left:24px;font-size:13px;color:var(--g)}}
.fl-mob-menu a.on{{color:var(--o);font-weight:700}}
header.fl-hdr #toc{{display:none}}
header.fl-hdr #reading{{height:2.5px;background:var(--o);position:absolute;bottom:-1px;left:0;width:0;pointer-events:none;box-shadow:0 0 8px rgba(217,108,55,.55)}}
.fl-left-grp{{display:inline-flex;align-items:center;gap:10px;flex:none}}
.fl-toc-btn{{display:inline-flex;align-items:center;gap:5px;height:30px;padding:0 9px;border-radius:4px;border:1px solid var(--o);background:rgba(217,108,55,.11);color:var(--o);font:700 12.5px "PingFang SC",sans-serif;cursor:pointer;white-space:nowrap}}
.fl-toc-btn:hover,.fl-toc-btn[aria-expanded="true"]{{background:var(--o);color:#fff}}
.fl-toc-btn kbd{{font:600 10.5px Arial;opacity:.75;border:1px solid currentColor;border-radius:3px;padding:0 3px;margin-left:2px}}

/* Floating left-edge handle */
#fl-toc-tab{{position:fixed;left:0;top:50%;transform:translateY(-50%);z-index:35;background:var(--surface,#FAF9F6);color:var(--n);border:1px solid var(--line);border-left:3px solid var(--o);border-radius:0 6px 6px 0;padding:10px 6px;font:600 12px/1.2 "PingFang SC",sans-serif;writing-mode:vertical-rl;letter-spacing:2px;cursor:pointer;box-shadow:2px 4px 14px rgba(0,0,0,.08);transition:transform .16s ease,border-color .15s ease}}
#fl-toc-tab:hover{{color:var(--o);transform:translateY(-50%) translateX(2px)}}
body.fl-toc-open #fl-toc-tab,body.fl-toc-pinned #fl-toc-tab{{opacity:0;pointer-events:none}}

/* Left Slide-out 3-Level TOC Drawer */
#fl-toc-backdrop{{position:fixed;inset:0;top:60px;background:rgba(15,20,27,.36);z-index:40;opacity:0;pointer-events:none;transition:opacity .18s ease}}
body.fl-toc-open #fl-toc-backdrop{{opacity:1;pointer-events:auto}}
body.fl-toc-pinned #fl-toc-backdrop{{display:none}}
#fl-toc-drawer{{position:fixed;top:60px;left:0;bottom:0;width:min(316px,86vw);z-index:45;background:var(--surface,#FAF9F6);color:var(--n);border-right:2px solid var(--o);box-shadow:8px 0 30px rgba(0,0,0,.14);transform:translateX(-104%);transition:transform .18s ease-out;display:flex;flex-direction:column;font-family:"PingFang SC","Microsoft YaHei",sans-serif}}
body.fl-toc-open #fl-toc-drawer,body.fl-toc-pinned #fl-toc-drawer{{transform:translateX(0)}}
body.fl-toc-pinned #fl-toc-drawer{{box-shadow:none;border-right:1px solid var(--line)}}
.fl-td-head{{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:12px 14px 10px;border-bottom:1px solid var(--line)}}
.fl-td-head strong{{font-size:13.5px;letter-spacing:.6px;color:var(--n)}}
.fl-td-acts{{display:flex;gap:5px}}
.fl-td-acts button{{height:25px;padding:0 8px;font:500 11.5px "PingFang SC",sans-serif;border:1px solid var(--line);border-radius:4px;background:var(--p);color:var(--g);cursor:pointer}}
.fl-td-acts button:hover,.fl-td-acts button.on{{border-color:var(--o);color:var(--o)}}
.fl-td-search{{padding:9px 14px 6px}}
.fl-td-search input{{width:100%;height:30px;padding:0 10px;border:1px solid var(--line);border-radius:4px;background:var(--p);color:var(--n);font:12.5px "PingFang SC",sans-serif;outline:none}}
.fl-td-search input:focus{{border-color:var(--o)}}
.fl-td-meta{{display:flex;justify-content:space-between;align-items:center;padding:3px 14px 8px;font-size:11.5px;color:var(--g);border-bottom:1px solid var(--line)}}
.fl-td-meta button{{background:none;border:0;color:var(--o);font:600 11.5px "PingFang SC",sans-serif;cursor:pointer;padding:0}}
.fl-td-tree{{flex:1;overflow-y:auto;padding:8px 10px 18px;scrollbar-width:thin}}
.fl-t-ch{{margin-bottom:4px}}
.fl-t-row{{display:flex;align-items:flex-start;gap:4px;border-radius:4px}}
.fl-t-tog{{flex:none;width:20px;height:24px;border:0;background:none;color:var(--g);cursor:pointer;font-size:11px;display:inline-flex;align-items:center;justify-content:center;padding:0}}
.fl-t-tog:hover{{color:var(--o)}}
.fl-t-tog.empty{{visibility:hidden;pointer-events:none}}
.fl-t-a{{flex:1;min-width:0;display:block;padding:4px 6px 4px 2px;text-decoration:none;color:var(--n);line-height:1.45;border-radius:4px;font-size:13px;word-break:break-word}}
.fl-t-a:hover{{color:var(--o)}}
.fl-t-a.l2{{font-weight:700}}
.fl-t-a.l2 .fl-t-num{{color:var(--o);font:700 11.5px ui-monospace,Menlo,monospace;margin-right:6px}}
.fl-t-a.l3{{font-size:12.5px;color:var(--g);font-weight:500}}
.fl-t-a.l4{{font-size:12px;color:var(--g);padding-left:4px}}
.fl-t-a.l4:before{{content:"·";margin-right:6px;color:var(--o);font-weight:900}}
.fl-t-row.act{{background:rgba(217,108,55,.11)}}
.fl-t-row.act .fl-t-a{{color:var(--o);font-weight:700}}
.fl-t-kids{{margin-left:10px;padding-left:8px;border-left:1.5px solid var(--line);display:none}}
.fl-t-ch.open>.fl-t-kids,.fl-t-sec.open>.fl-t-kids{{display:block}}
.fl-td-foot{{padding:10px 14px;border-top:1px solid var(--line);background:var(--wash)}}
.fl-td-foot-title{{font-size:11.5px;font-weight:700;color:var(--g);margin-bottom:7px;letter-spacing:.6px}}
.fl-td-tools{{display:flex;flex-wrap:wrap;gap:6px}}
.fl-td-tools a,.fl-td-tools button{{flex:1 1 auto;text-align:center;padding:5px 8px;border-radius:4px;font:600 12px "PingFang SC",sans-serif;text-decoration:none;border:1px solid var(--line);background:var(--p);color:var(--n);cursor:pointer}}
.fl-td-tools a:hover,.fl-td-tools button:hover{{border-color:var(--o);color:var(--o)}}
.fl-td-tools .fl-td-ai{{border-color:var(--o);color:var(--o)}}
@media(max-width:1279px){{.fl-td-pin{{display:none!important}}}}

/* Floating bottom-right dock: Width Switcher + Ask AI FAB */
.fl-dock{{position:fixed;right:24px;bottom:24px;z-index:55;display:inline-flex;align-items:center;gap:8px}}
.fl-width-sw{{display:none;align-items:center;gap:2px;height:38px;padding:3px;border-radius:999px;border:1px solid var(--line);background:var(--surface,#FAF9F6);box-shadow:0 6px 20px rgba(23,43,58,.12);opacity:.78;transition:opacity .15s ease}}
.fl-width-sw:hover{{opacity:1}}
@media(min-width:1280px){{body.fl-has-toc .fl-width-sw{{display:inline-flex}}}}
.fl-width-sw button{{height:30px;padding:0 10px;border:0;border-radius:999px;background:transparent;color:var(--g);font:600 11.5px "PingFang SC",sans-serif;cursor:pointer;transition:background .15s ease,color .15s ease}}
.fl-width-sw button:hover{{color:var(--n)}}
.fl-width-sw button.on{{background:var(--o);color:#fff}}
.fl-ai-dd{{position:relative}}
.fl-ai-btn{{height:40px!important;padding:0 16px!important;border-radius:999px!important;border:1.5px solid var(--o)!important;background:var(--n)!important;color:var(--p)!important;font:700 13.5px "PingFang SC",sans-serif!important;box-shadow:0 8px 24px rgba(23,43,58,.24);transition:transform .15s ease,background .15s ease}}
.fl-ai-btn:hover,.fl-ai-dd.open .fl-ai-btn{{background:var(--o)!important;color:#fff!important;transform:translateY(-1px)}}
.fl-ai-btn:active{{transform:scale(.97)}}
[data-theme="dark"] .fl-ai-btn{{background:var(--o)!important;color:#0F141B!important;box-shadow:0 8px 24px rgba(0,0,0,.45)}}
.fl-ai-menu{{display:none;position:absolute;right:0;bottom:50px;width:min(348px,92vw);background:var(--surface,#FAF9F6);color:var(--n);border:1px solid var(--line);border-top:3px solid var(--o);border-radius:8px;box-shadow:0 16px 44px rgba(0,0,0,.24);z-index:60;overflow:hidden;text-align:left}}
.fl-ai-dd.open .fl-ai-menu{{display:block}}
.fl-ai-hd{{background:var(--n);color:var(--p);padding:10px 14px;font:700 13px "PingFang SC",sans-serif;display:flex;justify-content:space-between;align-items:center}}
[data-theme="dark"] .fl-ai-hd{{background:#1B2533;color:#F2F0E9}}
.fl-ai-sec{{padding:10px 12px;border-bottom:1px solid var(--line)}}
.fl-ai-sec:last-child{{border-bottom:0}}
.fl-ai-lbl{{font:700 11px "PingFang SC",sans-serif;color:var(--o);letter-spacing:.5px;margin-bottom:7px;display:block}}
.fl-ai-item{{width:100%;display:block;text-align:left;padding:8px 10px;margin-bottom:5px;border:1px solid var(--line);border-radius:4px;background:var(--p);color:var(--n);cursor:pointer;text-decoration:none;font-family:"PingFang SC",sans-serif}}
.fl-ai-item:last-child{{margin-bottom:0}}
.fl-ai-item:hover{{border-color:var(--o);background:var(--wash)}}
.fl-ico{{display:inline-block;vertical-align:-2px;flex:none}}
.fl-ai-item b{{display:flex;align-items:center;gap:6px;font-size:12.5px;color:var(--n)}}
.fl-ai-item small{{display:block;font-size:11px;color:var(--g);margin-top:2px}}
.fl-ai-2col{{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:6px}}
.fl-ai-launch{{display:block;text-align:center;padding:7px 8px;border-radius:4px;font:600 12px "PingFang SC",sans-serif;text-decoration:none;color:#fff!important;background:var(--n)}}
.fl-ai-launch.claude{{background:var(--o)}}
.fl-ai-launch:hover{{opacity:.88}}
[data-theme="dark"] .fl-ai-launch{{background:#223042;color:#F2F0E9!important}}
[data-theme="dark"] .fl-ai-launch.claude{{background:var(--o);color:#0F141B!important}}
.fl-ai-3col{{display:grid;grid-template-columns:repeat(3,1fr);gap:5px}}
.fl-ai-pill{{padding:6px 4px;border:1px solid var(--line);border-radius:4px;background:var(--p);color:var(--n);font:600 11.5px "PingFang SC",sans-serif;cursor:pointer;text-align:center}}
.fl-ai-pill:hover{{border-color:var(--o);color:var(--o)}}
.fl-ai-links{{display:flex;gap:12px;font-size:12px;margin-top:4px}}
.fl-ai-links a{{color:var(--o);font-weight:600;text-decoration:none}}
.fl-ai-links a:hover{{text-decoration:underline}}

/* Subtle H2 hover copy/ask actions */
.fl-sec-act{{display:inline-flex;gap:5px;margin-left:10px;vertical-align:middle;opacity:0;transition:opacity .15s ease;font-weight:500}}
h2:hover .fl-sec-act,h2:focus-within .fl-sec-act{{opacity:1}}
.fl-sec-act button{{height:24px;padding:0 7px;border:1px solid var(--line);border-radius:4px;background:var(--surface,#FAF9F6);color:var(--g);font:500 11.5px "PingFang SC",sans-serif;cursor:pointer}}
.fl-sec-act button:hover{{border-color:var(--o);color:var(--o)}}

/* Toast notification */
#fl-toast{{position:fixed;bottom:24px;left:50%;transform:translateX(-50%) translateY(16px);z-index:99;background:var(--n);color:var(--p);padding:9px 18px;border-radius:6px;font:600 13px "PingFang SC",sans-serif;box-shadow:0 10px 28px rgba(0,0,0,.24);opacity:0;pointer-events:none;transition:opacity .18s ease,transform .18s ease}}
#fl-toast.show{{opacity:1;transform:translateX(-50%) translateY(0)}}
[data-theme="dark"] #fl-toast{{background:var(--o);color:#0F141B}}

.fl-search-dlg{{width:min(680px,94vw);max-height:80dvh;padding:0;border:1px solid var(--line);border-radius:8px;background:var(--surface,#FAF9F6);color:var(--n);box-shadow:0 24px 60px #00000048;overflow:hidden}}
.fl-search-dlg::backdrop{{background:#0F141BBA;backdrop-filter:blur(3px)}}
.fl-s-head{{display:flex;align-items:center;gap:10px;padding:12px 16px;border-bottom:1px solid var(--line)}}
.fl-s-ico{{font-size:16px;opacity:.75}}
.fl-s-head input{{flex:1;min-width:0;border:0;outline:0;background:transparent;color:var(--n);font:15.5px/1.4 "PingFang SC",sans-serif}}
.fl-s-head kbd{{font:600 11px Arial;color:var(--g);border:1px solid var(--line);padding:2px 6px;border-radius:3px}}
#fl-s-close{{font-size:22px;line-height:1;color:var(--g);padding:0 4px;cursor:pointer;background:none;border:0}}
#fl-s-close:hover{{color:var(--o)}}
.fl-s-list{{max-height:54dvh;overflow:auto;padding:6px 0}}
.fl-s-item{{display:grid;grid-template-columns:68px 1fr;gap:10px;align-items:baseline;padding:10px 16px;text-decoration:none;color:var(--n);border-left:3px solid transparent}}
.fl-s-item:hover,.fl-s-item.sel{{background:var(--wash);border-left-color:var(--o)}}
.fl-s-tag{{font:700 11.5px ui-monospace,Menlo,monospace;color:var(--o)}}
.fl-s-t{{font-weight:600;font-size:14.5px;display:block}}
.fl-s-sub{{font-size:12.5px;color:var(--g);display:block;margin-top:2px}}
.fl-s-empty{{padding:28px 18px;text-align:center;color:var(--g);font-size:14px}}
.fl-s-foot{{display:flex;justify-content:space-between;padding:9px 16px;border-top:1px solid var(--line);font-size:12px;color:var(--g);background:var(--wash)}}

footer.fl-footer{{display:block!important;margin:64px 0 0!important;padding:0!important;border-top:2px solid var(--n)!important;background:var(--wash)!important;color:var(--n)!important;font:14px/1.7 "PingFang SC","Microsoft YaHei",sans-serif!important;text-align:left!important}}
.fl-f-in{{width:min(1360px,93%);margin:0 auto;padding:44px 0 28px}}
.fl-f-grid{{display:grid!important;grid-template-columns:1.35fr 1fr 1fr 0.95fr!important;gap:36px!important;padding-bottom:30px;border-bottom:1px solid var(--line);align-items:start}}
.fl-f-brand{{display:flex;align-items:center;gap:10px;font-weight:700;font-size:16.5px;margin-bottom:12px;color:var(--n)}}
.fl-f-desc{{margin:0 0 18px!important;color:var(--g)!important;font-size:13.5px!important;line-height:1.75!important;max-width:340px!important}}
.fl-f-social{{display:flex;flex-wrap:wrap;gap:8px}}
.fl-f-social a{{display:inline-flex;align-items:center;gap:6px;padding:6px 12px;border:1px solid var(--line);background:var(--p);color:var(--n);font-size:12.5px;font-weight:600;border-radius:4px;text-decoration:none}}
.fl-f-social a:hover{{border-color:var(--o);color:var(--o)}}
.fl-f-col{{min-width:0;text-align:left!important}}
.fl-f-col h4{{margin:0 0 14px!important;padding:0!important;border:0!important;font-size:13px!important;letter-spacing:.8px;color:var(--n)!important;font-weight:700!important}}
.fl-f-col ul{{display:block!important;list-style:none!important;margin:0!important;padding:0!important}}
.fl-f-col li{{display:block!important;margin:0 0 9px!important;padding:0!important;line-height:1.5!important;text-align:left!important}}
.fl-f-col a{{display:inline-flex!important;align-items:baseline;gap:8px;color:var(--g)!important;text-decoration:none!important;border:0!important;font-size:13.5px!important}}
.fl-f-col a:hover{{color:var(--o)!important}}
.fl-f-num{{font:700 11.5px ui-monospace,Menlo,monospace;color:var(--o);flex:none}}
.fl-f-bot{{padding-top:18px;display:flex!important;justify-content:space-between!important;align-items:center;flex-wrap:wrap;gap:10px;font-size:12.5px;color:var(--g)}}
.fl-f-bot a{{color:var(--n);font-weight:600;text-decoration:none;border:0}}
.fl-f-bot a:hover{{color:var(--o)}}

@media(max-width:1360px){{
  header.fl-hdr>div.fl-hdr-in{{gap:8px}}
  .fl-badge{{display:none}}
  .fl-link{{padding:0 6px;font-size:12.5px}}
  .fl-btn .lbl{{display:none}}
  .fl-ai-btn .lbl{{display:inline!important}}
  .fl-btn{{padding:0 8px}}
}}
@media(max-width:1080px){{
  .fl-nav{{display:none}}
  .fl-mob-btn{{display:inline-flex}}
  .fl-btn .lbl,.fl-btn kbd{{display:none}}
  .fl-ai-btn .lbl{{display:inline!important}}
  .fl-f-grid{{grid-template-columns:1fr 1fr!important;gap:24px!important}}
}}
@media(max-width:640px){{
  header.fl-hdr>div.fl-hdr-in{{height:56px;gap:4px;width:96%}}
  .fl-home{{font-size:15px;gap:6px}}
  .fl-badge,.fl-star-cnt,a.fl-btn[href*="github.com"]{{display:none}}
  .fl-actions{{gap:4px}}
  .fl-btn{{padding:0 7px;height:30px;font-size:12px}}
  .fl-toc-mob{{display:inline-flex!important}}
  #fl-toc-tab{{display:none}}
  .fl-dock{{right:14px;bottom:16px}}
  .fl-ai-btn{{height:36px!important;padding:0 12px!important;font-size:12.5px!important}}
  .fl-f-grid{{grid-template-columns:1fr!important;gap:20px!important}}
}}
.fl-toc-mob{{display:none}}
</style>
"""


def build_series_topbar_html(catalog, current_slug, active_vol_id, active_part_code=None, has_article_toc=False):
    site = catalog["site"]
    home_href = rel_href(current_slug, "")
    nav_items = []
    mob_items = [f'<a href="{html.escape(home_href)}">全系列首页（01–08）</a>']

    for v in catalog["volumes"]:
        vid = v["id"]
        num = v["num"]
        is_act = (vid == active_vol_id)
        if v["status"] != "published":
            nav_items.append(f'<span class="fl-soon" title="{html.escape(v["title"])}（筹备中）">{num}</span>')
            continue

        href = rel_href(current_slug, v["slug"])
        if v.get("parts"):
            part_links = []
            mob_items.append(f'<a href="{html.escape(href)}"><strong>{num} · {html.escape(v["short"])}（总览）</strong></a>')
            for p in v["parts"]:
                phref = rel_href(current_slug, p["slug"])
                pon = "on" if (is_act and active_part_code == p["code"]) else ""
                part_links.append(
                    f'<a href="{html.escape(phref)}" class="{pon}"><strong>{p["code"]}</strong><span>{html.escape(p["title"])}</span></a>'
                )
                mob_items.append(f'<a class="sub {pon}" href="{html.escape(phref)}">{p["code"]} {html.escape(p["title"])}</a>')
            nav_items.append(
                f'<div class="fl-dd {"on" if is_act else ""}">'
                f'<a class="fl-link fl-dd-btn {"on" if is_act else ""}" href="{html.escape(href)}" title="{html.escape(v["title"])}">{num} {html.escape(v["short"])} ▾</a>'
                f'<div class="fl-menu">{"".join(part_links)}</div>'
                f'</div>'
            )
        else:
            nav_items.append(
                f'<a class="fl-link {"on" if is_act else ""}" href="{html.escape(href)}" title="{html.escape(v["title"])}">{num} {html.escape(v["short"])}</a>'
            )
            mob_items.append(f'<a class="{"on" if is_act else ""}" href="{html.escape(href)}">{num} · {html.escape(v["short"])}</a>')

    gl_href = rel_href(current_slug, "glossary")
    mob_items.append(f'<a class="{"on" if active_vol_id == "glossary" else ""}" href="{html.escape(gl_href)}">核心术语词典</a>')
    toc_mob_btn = '<button type="button" id="fl-toc-open" class="fl-btn fl-toc-mob" aria-expanded="false" title="章节目录">☰ 目录</button>' if has_article_toc else ""
    reading_bar = '<i id="reading"></i>' if has_article_toc else ""

    llms_href = ("" if home_href == "./" else home_href) + "llms.txt"
    llms_full_href = ("" if home_href == "./" else home_href) + "llms-full.txt"
    if has_article_toc:
        ai_menu_html = f"""
      <div class="fl-ai-dd" id="fl-ai-dd">
        <button type="button" class="fl-btn fl-ai-btn" id="fl-ai-btn" aria-expanded="false" title="用 ChatGPT / Claude / Codex 学习本篇">{ICO_SPARK}<span class="lbl">用 AI 学</span> ▴</button>
        <div class="fl-ai-menu" id="fl-ai-menu" role="menu">
          <div class="fl-ai-hd"><span style="display:inline-flex;align-items:center;gap:6px">{ICO_SPARK}用 AI 学习本篇</span><span style="font-size:11px;opacity:.75">AI-Native</span></div>
          <div class="fl-ai-sec">
            <span class="fl-ai-lbl">01 · 喂给任意 AI（纯文本省 90% Token）</span>
            <button type="button" class="fl-ai-item" data-ai-act="copy-md"><b>{ICO_COPY}复制本篇干净 Markdown 全文</b><small>直接粘贴给 ChatGPT / Claude / DeepSeek</small></button>
            <button type="button" class="fl-ai-item" data-ai-act="copy-md-url"><b>{ICO_LINK}复制本篇 .md 直链（article.md）</b><small>供联网 AI / Codex / Cursor 直接抓取</small></button>
          </div>
          <div class="fl-ai-sec">
            <span class="fl-ai-lbl">02 · 一键带「FDE 导师提示词」启动学习</span>
            <div class="fl-ai-2col">
              <a class="fl-ai-launch" href="#" data-ai-act="open-chatgpt" target="_blank" rel="noopener">ChatGPT 中学 ↗</a>
              <a class="fl-ai-launch claude" href="#" data-ai-act="open-claude" target="_blank" rel="noopener">Claude 中学 ↗</a>
            </div>
            <button type="button" class="fl-ai-item" data-ai-act="copy-codex"><b>{ICO_TERM}复制 Codex / Claude Code 学习指令</b><small>带本篇 .md 直链与仓库实战代码路径</small></button>
          </div>
          <div class="fl-ai-sec">
            <span class="fl-ai-lbl">03 · 伴学提示词模式（复制即用）</span>
            <div class="fl-ai-3col">
              <button type="button" class="fl-ai-pill" data-ai-act="prompt-socratic">苏格拉底考我</button>
              <button type="button" class="fl-ai-pill" data-ai-act="prompt-project">套用到我项目</button>
              <button type="button" class="fl-ai-pill" data-ai-act="prompt-interview">架构追问</button>
            </div>
          </div>
          <div class="fl-ai-sec">
            <span class="fl-ai-lbl">04 · 整本导入 NotebookLM / 长上下文 AI</span>
            <div class="fl-ai-links">
              <a href="{html.escape(llms_href)}" target="_blank" rel="noopener">llms.txt（目录索引）↗</a>
              <a href="{html.escape(llms_full_href)}" target="_blank" rel="noopener">llms-full.txt（全八卷合集）↗</a>
            </div>
          </div>
        </div>
      </div>"""
    else:
        ai_menu_html = f"""
      <div class="fl-ai-dd" id="fl-ai-dd">
        <button type="button" class="fl-btn fl-ai-btn" id="fl-ai-btn" aria-expanded="false" title="将全套 FDE 专著导入 AI 学习">{ICO_SPARK}<span class="lbl">用 AI 学</span> ▴</button>
        <div class="fl-ai-menu" id="fl-ai-menu" role="menu">
          <div class="fl-ai-hd"><span style="display:inline-flex;align-items:center;gap:6px">{ICO_SPARK}AI 时代学 FDE（全八卷）</span><span style="font-size:11px;opacity:.75">AI-Native</span></div>
          <div class="fl-ai-sec">
            <span class="fl-ai-lbl">整本喂给 NotebookLM / ChatGPT / Codex</span>
            <button type="button" class="fl-ai-item" data-ai-act="copy-llms-url"><b>{ICO_LINK}复制全站 llms.txt 索引直链</b><small>包含八卷 24 篇精确 Markdown 地址</small></button>
            <button type="button" class="fl-ai-item" data-ai-act="copy-llms-full-url"><b>{ICO_BOOK}复制全站 llms-full.txt 合集直链</b><small>适合 NotebookLM / Gemini 长上下文一次性导入</small></button>
            <button type="button" class="fl-ai-item" data-ai-act="copy-codex-site"><b>{ICO_TERM}复制 Codex / Claude Code 全库伴学指令</b><small>让 AI 结合源码与实战模板带你逐卷演练</small></button>
          </div>
          <div class="fl-ai-sec">
            <div class="fl-ai-links">
              <a href="{html.escape(llms_href)}" target="_blank" rel="noopener">打开 llms.txt ↗</a>
              <a href="{html.escape(llms_full_href)}" target="_blank" rel="noopener">打开 llms-full.txt ↗</a>
            </div>
          </div>
        </div>
      </div>"""

    width_sw_html = (
        '<div class="fl-width-sw" id="fl-width-sw" role="group" aria-label="正文版宽切换（快捷键 W）" title="切换正文阅读宽度（快捷键 W）">'
        '<button type="button" data-w="std" class="on">标准</button>'
        '<button type="button" data-w="wide">宽幅</button>'
        '<button type="button" data-w="full">全宽</button>'
        '</div>'
    ) if has_article_toc else ""

    return f"""
<header class="fl-hdr" role="banner">
  <div class="fl-hdr-in">
    <a class="fl-home" href="{html.escape(home_href)}">{LOGO_SVG}<span>{html.escape(site['brand'])}</span><span class="fl-badge">{html.escape(site.get('badge', 'FDE 专著'))}</span></a>
    <div class="fl-nav" role="navigation" aria-label="FDE 全系列导航">{"".join(nav_items)}</div>
    <div class="fl-actions">
      <button type="button" class="fl-btn" id="fl-open-search" aria-label="全站检索">{ICO_SEARCH}<span class="lbl">检索</span><kbd>⌘K</kbd></button>
      <button type="button" class="fl-btn ico" id="fl-theme-btn" aria-label="切换亮暗主题" title="切换暗色护眼模式">{ICO_MOON}</button>
      <a class="fl-btn" href="{html.escape(site['github_url'])}" target="_blank" rel="noopener" title="在 GitHub 上给本项目点个 Star">{GH_ICON}<span class="lbl">Star</span><span class="fl-star-cnt" id="fl-gh-stars"></span></a>
      <button type="button" class="fl-btn fl-mob-btn" id="fl-mob-btn" aria-expanded="false">篇目 ▾</button>
      {toc_mob_btn}
    </div>
  </div>
  <div class="fl-mob-menu" id="fl-mob-menu">{"".join(mob_items)}</div>
  {reading_bar}
</header>
<div class="fl-dock">{width_sw_html}{ai_menu_html}</div>
"""


def build_site_shell_js(catalog, search_index):
    repo = catalog["site"]["github_repo"]
    idx_json = json.dumps(search_index, ensure_ascii=False)
    return f"""/* 风柳骑士 · FDE_fengliu Unified Shell Script */
(function(){{
  const SEARCH_INDEX = {idx_json};
  const REPO = {json.dumps(repo)};
  const rootPrefix = document.documentElement.getAttribute('data-root') || './';

  const ICO_SUN = {json.dumps(ICO_SUN)};
  const ICO_MOON = {json.dumps(ICO_MOON)};
  const ICO_PIN = {json.dumps(ICO_PIN)};
  const ICO_COPY = {json.dumps(ICO_COPY)};
  const ICO_SPARK = {json.dumps(ICO_SPARK)};
  const tBtn = document.getElementById('fl-theme-btn');
  function applyTheme(theme){{
    if(theme === 'dark'){{
      document.documentElement.setAttribute('data-theme','dark');
      if(tBtn){{ tBtn.innerHTML=ICO_SUN; tBtn.title='切换亮色暖纸模式'; tBtn.setAttribute('aria-pressed','true'); }}
    }} else {{
      document.documentElement.removeAttribute('data-theme');
      if(tBtn){{ tBtn.innerHTML=ICO_MOON; tBtn.title='切换暗色护眼模式'; tBtn.setAttribute('aria-pressed','false'); }}
    }}
  }}
  applyTheme(document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light');
  if(tBtn){{
    tBtn.onclick = () => {{
      const next = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      try{{ localStorage.setItem('fengliu-theme', next); }}catch(e){{}}
      applyTheme(next);
    }};
  }}

  const mobBtn = document.getElementById('fl-mob-btn'), mobMenu = document.getElementById('fl-mob-menu');
  if(mobBtn && mobMenu){{
    mobBtn.onclick = () => {{
      const o = mobMenu.classList.toggle('open');
      mobBtn.setAttribute('aria-expanded', String(o));
      mobBtn.textContent = o ? '收起 ▴' : '篇目 ▾';
    }};
  }}
  /* Desktop dropdowns open on CSS :hover and click directly to the monograph overview */
  document.addEventListener('click', () => {{
    document.querySelectorAll('.fl-dd.open').forEach(d => d.classList.remove('open'));
  }});

  const starEl = document.getElementById('fl-gh-stars');
  if(starEl && location.protocol.startsWith('http')){{
    const ck = 'fl-stars-' + REPO;
    try{{
      const cached = JSON.parse(sessionStorage.getItem(ck) || 'null');
      if(cached && Date.now() - cached.t < 600000){{ starEl.textContent = cached.v; }}
      else {{
        fetch('https://api.github.com/repos/' + REPO)
          .then(r => r.ok ? r.json() : null)
          .then(d => {{
            if(d && typeof d.stargazers_count === 'number'){{
              starEl.textContent = d.stargazers_count;
              try{{ sessionStorage.setItem(ck, JSON.stringify({{t:Date.now(), v:d.stargazers_count}})); }}catch(e){{}}
            }}
          }}).catch(()=>{{}});
      }}
    }}catch(e){{}}
  }}

  const dlg = document.getElementById('fl-search-dlg');
  const openBtn = document.getElementById('fl-open-search');
  const closeBtn = document.getElementById('fl-s-close');
  const inp = document.getElementById('fl-s-input');
  const listEl = document.getElementById('fl-s-list');
  const cntEl = document.getElementById('fl-s-count');
  let selIdx = 0, curRows = [];

  function resolveHref(p){{ return rootPrefix + p; }}
  function escHtml(s){{ return String(s).replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c])); }}

  function renderResults(q){{
    const kw = (q || '').trim().toLowerCase();
    const parts = kw ? kw.split(/\\s+/) : [];
    curRows = !parts.length
      ? SEARCH_INDEX.slice(0, 14)
      : SEARCH_INDEX.filter(it => {{
          const hay = (it.tag + ' ' + it.title + ' ' + (it.sub || '')).toLowerCase();
          return parts.every(p => hay.includes(p));
        }}).slice(0, 24);
    selIdx = 0;
    if(cntEl) cntEl.textContent = curRows.length + ' 条结果';
    if(!curRows.length){{
      listEl.innerHTML = '<div class="fl-s-empty">未找到匹配条目，换个关键词试试（如 Ontology / MCP / 成熟度 / ROI）</div>';
      return;
    }}
    listEl.innerHTML = curRows.map((it, idx) =>
      `<a class="fl-s-item ${{idx===0?'sel':''}}" href="${{escHtml(resolveHref(it.url))}}" data-i="${{idx}}">` +
      `<span class="fl-s-tag">${{escHtml(it.tag)}}</span>` +
      `<span><span class="fl-s-t">${{escHtml(it.title)}}</span>` +
      `${{it.sub ? `<span class="fl-s-sub">${{escHtml(it.sub)}}</span>` : ''}}</span></a>`
    ).join('');
  }}

  function openSearch(){{
    if(!dlg) return;
    if(!dlg.open) dlg.showModal();
    inp.value = '';
    renderResults('');
    setTimeout(() => inp.focus(), 10);
  }}
  if(openBtn) openBtn.onclick = openSearch;
  if(closeBtn) closeBtn.onclick = () => dlg && dlg.close();
  if(dlg) dlg.addEventListener('click', e => {{ if(e.target === dlg) dlg.close(); }});
  if(inp){{
    inp.oninput = () => renderResults(inp.value);
    inp.onkeydown = e => {{
      if(e.key === 'ArrowDown'){{ e.preventDefault(); selIdx = Math.min(selIdx + 1, Math.max(0, curRows.length - 1)); }}
      else if(e.key === 'ArrowUp'){{ e.preventDefault(); selIdx = Math.max(selIdx - 1, 0); }}
      else if(e.key === 'Enter' && curRows[selIdx]){{ e.preventDefault(); location.href = resolveHref(curRows[selIdx].url); return; }}
      else return;
      listEl.querySelectorAll('.fl-s-item').forEach((el, i) => {{
        el.classList.toggle('sel', i === selIdx);
        if(i === selIdx) el.scrollIntoView({{block:'nearest'}});
      }});
    }};
  }}
  document.addEventListener('keydown', e => {{
    if((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k'){{
      e.preventDefault();
      if(dlg && dlg.open) dlg.close(); else openSearch();
    }}
  }});

  if(location.protocol.startsWith('http') && document.getElementById('busuanzi_container_site_uv')){{
    const s = document.createElement('script');
    s.async = true;
    s.src = 'https://busuanzi.ibruce.info/busuanzi/2.3/busuanzi.pure.mini.js';
    document.head.appendChild(s);
  }}

  /* === Toast helper === */
  let toastEl = null, toastTimer = null;
  function showToast(msg){{
    if(!toastEl){{
      toastEl = document.createElement('div');
      toastEl.id = 'fl-toast';
      toastEl.setAttribute('role', 'status');
      document.body.appendChild(toastEl);
    }}
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove('show'), 2600);
  }}
  async function copyText(txt, okMsg){{
    try{{
      await navigator.clipboard.writeText(txt);
      showToast(okMsg || '已复制到剪贴板');
    }}catch(e){{
      const ta = document.createElement('textarea');
      ta.value = txt; ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select();
      try{{ document.execCommand('copy'); showToast(okMsg || '已复制到剪贴板'); }}
      catch(_){{ showToast('复制失败，请手动复制'); }}
      ta.remove();
    }}
  }}

  /* === AI-Native Learning Panel === */
  const SITE_BASE = 'https://liukaiyang11.github.io/FDE_fengliu/';
  const pageTitle = (document.querySelector('h1') && document.querySelector('h1').textContent.trim()) || document.title;
  function currentMdUrl(){{
    if(location.protocol.startsWith('http')){{
      const u = new URL('article.md', location.href.endsWith('/') ? location.href : location.href + '/');
      return u.href;
    }}
    return SITE_BASE + 'llms.txt';
  }}
  function siteFileUrl(fn){{
    if(location.protocol.startsWith('http')) return new URL(rootPrefix + fn, location.href).href;
    return SITE_BASE + fn;
  }}
  function makeTutorPrompt(mode){{
    const mdUrl = currentMdUrl();
    if(mode === 'socratic'){{
      return `请先阅读我提供的 FDE 实战教材《${{pageTitle}}》（纯 Markdown 原文：${{mdUrl}} ）。\\n\\n请扮演资深 FDE（前线部署工程师）导师，不要一次性总结全文，而是用「苏格拉底式提问」分 5 轮考我：每轮提出一个来自真实企业现场的场景难题，等我作答后再点评我的盲区、给出工程级改进建议，并进入下一题。现在请出第 1 题。`;
    }}
    if(mode === 'project'){{
      return `请先阅读 FDE 实战教材《${{pageTitle}}》（纯 Markdown 原文：${{mdUrl}} ）。\\n\\n请作为 FDE 架构顾问，先向我询问 3 个关于我当前企业 AI 项目的背景问题（系统现状、核心痛点、交付约束），然后严格按照这篇教材的方法论，帮我输出一份可落地的现场诊断表与首期行动清单。`;
    }}
    if(mode === 'interview'){{
      return `请先阅读 FDE 实战教材《${{pageTitle}}》（纯 Markdown 原文：${{mdUrl}} ）。\\n\\n请扮演企业 CTO / 技术总监，围绕这篇教材的核心难点对我进行架构压力追问（包含边界条件、故障回滚、权限安全或成本算账）。每次只问 1 个尖锐问题，根据我的回答继续深挖，最后给我打分并指出遗漏点。`;
    }}
    return `请阅读 FDE 实战教材《${{pageTitle}}》（${{mdUrl}} ），作为资深 FDE 导师带我系统掌握本篇核心工程方法论，并先用 3 个直击现场痛点的问题检验我的理解。`;
  }}

  const aiDd = document.getElementById('fl-ai-dd');
  const aiBtn = document.getElementById('fl-ai-btn');
  if(aiBtn && aiDd){{
    aiBtn.addEventListener('click', e => {{
      e.stopPropagation();
      const open = aiDd.classList.toggle('open');
      aiBtn.setAttribute('aria-expanded', String(open));
    }});
    document.addEventListener('click', e => {{
      if(!aiDd.contains(e.target)){{
        aiDd.classList.remove('open');
        aiBtn.setAttribute('aria-expanded', 'false');
      }}
    }});
    aiDd.addEventListener('click', async e => {{
      const el = e.target.closest('[data-ai-act]');
      if(!el) return;
      const act = el.getAttribute('data-ai-act');
      if(act === 'open-chatgpt'){{
        el.href = 'https://chatgpt.com/?q=' + encodeURIComponent(makeTutorPrompt('socratic'));
        return;
      }}
      if(act === 'open-claude'){{
        el.href = 'https://claude.ai/new?q=' + encodeURIComponent(makeTutorPrompt('socratic'));
        return;
      }}
      e.preventDefault();
      if(act === 'copy-md'){{
        try{{
          const r = await fetch('./article.md');
          if(!r.ok) throw new Error('HTTP ' + r.status);
          const md = await r.text();
          await copyText(md, '已复制本篇完整 Markdown（' + md.length + ' 字）');
        }}catch(_){{
          const mainEl = document.querySelector('main') || document.querySelector('article') || document.body;
          await copyText(mainEl.innerText, '已复制本篇纯文本内容');
        }}
      }}else if(act === 'copy-md-url'){{
        await copyText(currentMdUrl(), '已复制本篇 .md 直链');
      }}else if(act === 'copy-codex'){{
        const cmd = `请读取这篇 FDE 实战教材（${{currentMdUrl()}}），并参考开源仓库 https://github.com/${{REPO}} 中对应卷的 field/、toolkit/、lab/ 实战模板，帮我拆解本篇的工程落地步骤，并用我的实际业务场景带我演练一遍。`;
        await copyText(cmd, '已复制 Codex / Claude Code 学习指令');
      }}else if(act === 'prompt-socratic'){{
        await copyText(makeTutorPrompt('socratic'), '已复制「苏格拉底考我」伴学提示词');
      }}else if(act === 'prompt-project'){{
        await copyText(makeTutorPrompt('project'), '已复制「套用到我项目」诊断提示词');
      }}else if(act === 'prompt-interview'){{
        await copyText(makeTutorPrompt('interview'), '已复制「架构追问」演练提示词');
      }}else if(act === 'copy-llms-url'){{
        await copyText(siteFileUrl('llms.txt'), '已复制全站 llms.txt 索引直链');
      }}else if(act === 'copy-llms-full-url'){{
        await copyText(siteFileUrl('llms-full.txt'), '已复制全站 llms-full.txt 合集直链');
      }}else if(act === 'copy-codex-site'){{
        const cmd = `请读取《FDE 企业级 AI 交付实战》全系列索引（${{siteFileUrl('llms.txt')}}），仓库地址 https://github.com/${{REPO}} 。请先根据我的背景帮我定制一份八卷学习路径，再从最贴合我工作的一卷开始带我实战演练。`;
        await copyText(cmd, '已复制 Codex / Claude Code 全库伴学指令');
      }}
      aiDd.classList.remove('open');
      aiBtn.setAttribute('aria-expanded', 'false');
    }});
  }}

  /* === 3-Level Slide-Out TOC Drawer + H2 Section Copy === */
  const tocOpenBtn = document.getElementById('fl-toc-open');
  const articleRoot = document.querySelector('main article') || document.querySelector('main') || document.querySelector('article');
  if(tocOpenBtn && articleRoot){{
    document.body.classList.add('fl-has-toc');
    const rawHeads = [...articleRoot.querySelectorAll('h2, h3, h4')].filter(h =>
      !h.closest('.hero, .tool, .lab, .calc, #sim, #timeout, #lab, #gpu-calc, #eval-lab, #calculator, .fl-footer, aside')
    );

    // Ensure unique IDs & build 3-level tree: ch(h2) -> sec(h3) -> sub(h4)
    const tree = [];
    let curCh = null, curSec = null, autoId = 0, c2 = 0, c3 = 0, c4 = 0;
    const allNodes = [];

    rawHeads.forEach(h => {{
      const tag = h.tagName.toLowerCase();
      if(!h.id){{ autoId++; h.id = 'fl-sec-' + autoId; }}
      const text = h.textContent.replace(/\\s+/g, ' ').trim();
      if(!text) return;
      if(tag === 'h2'){{
        c2++;
        curCh = {{ id: h.id, text, level: 2, num: String(c2).padStart(2,'0'), el: h, kids: [] }};
        curSec = null;
        tree.push(curCh);
        allNodes.push(curCh);
      }}else if(tag === 'h3'){{
        c3++;
        const node = {{ id: h.id, text, level: 3, el: h, kids: [] }};
        if(!curCh){{ curCh = {{ id: h.id, text, level: 2, num: '01', el: h, kids: [] }}; tree.push(curCh); allNodes.push(curCh); }}
        else{{ curCh.kids.push(node); allNodes.push(node); }}
        curSec = node;
      }}else if(tag === 'h4'){{
        c4++;
        const node = {{ id: h.id, text, level: 4, el: h, kids: [] }};
        if(curSec){{ curSec.kids.push(node); allNodes.push(node); }}
        else if(curCh){{ curCh.kids.push(node); allNodes.push(node); }}
      }}
    }});

    // Add subtle hover copy/ask actions to each H2
    tree.forEach((ch, idx) => {{
      const nextH2 = tree[idx + 1] ? tree[idx + 1].el : null;
      const bar = document.createElement('span');
      bar.className = 'fl-sec-act';
      bar.innerHTML = `<button type="button" data-sa="copy">${{ICO_COPY}} 本节</button><button type="button" data-sa="ask">${{ICO_SPARK}} 问 AI</button>`;
      bar.addEventListener('click', e => {{
        const b = e.target.closest('button[data-sa]');
        if(!b) return;
        e.preventDefault(); e.stopPropagation();
        let buf = [ch.text];
        let sib = ch.el.nextElementSibling;
        while(sib && sib !== nextH2){{
          if(!sib.matches('script,style')){{
            const t = sib.innerText && sib.innerText.trim();
            if(t) buf.push(t);
          }}
          sib = sib.nextElementSibling;
        }}
        const secText = buf.join('\\n\\n');
        if(b.getAttribute('data-sa') === 'copy'){{
          copyText(secText, '已复制本节纯文本（' + secText.length + ' 字）');
        }}else{{
          const p = `以下是《${{pageTitle}}》中的一节内容（${{ch.text}}），请作为资深 FDE 导师帮我提炼核心工程要点，并给我出 2 道结合企业现场的追问题检验理解：\\n\\n` + secText;
          copyText(p, '已复制「本节 + 问 AI 提示词」，直接粘贴给任意 AI');
        }}
      }});
      ch.el.appendChild(bar);
    }});

    // Migrate legacy quick tool links from hidden <aside>
    const quickLinks = [...document.querySelectorAll('aside .quick a')].map(a =>
      `<a href="${{escHtml(a.getAttribute('href') || '#')}}">${{escHtml(a.textContent.trim())}}</a>`
    );

    // Build Drawer DOM
    const backdrop = document.createElement('div');
    backdrop.id = 'fl-toc-backdrop';
    const tabBtn = document.createElement('button');
    tabBtn.id = 'fl-toc-tab';
    tabBtn.type = 'button';
    tabBtn.textContent = '☰ 章节目录';
    tabBtn.title = '展开三级章节目录（快捷键 [ ）';

    const drawer = document.createElement('aside');
    drawer.id = 'fl-toc-drawer';
    drawer.setAttribute('aria-label', '三级章节目录');

    function renderTreeHtml(){{
      return tree.map((ch, ci) => {{
        const hasKids = ch.kids.length > 0;
        const kidsHtml = hasKids ? `<div class="fl-t-kids">${{ch.kids.map(sec => {{
          const hasSub = sec.kids && sec.kids.length > 0;
          const subHtml = hasSub ? `<div class="fl-t-kids">${{sec.kids.map(sub =>
            `<div class="fl-t-row" data-id="${{escHtml(sub.id)}}"><span class="fl-t-tog empty">·</span><a class="fl-t-a l4" href="#${{escHtml(sub.id)}}">${{escHtml(sub.text)}}</a></div>`
          ).join('')}}</div>` : '';
          return `<div class="fl-t-sec open" data-sec="${{escHtml(sec.id)}}"><div class="fl-t-row" data-id="${{escHtml(sec.id)}}"><button type="button" class="fl-t-tog ${{hasSub?'':'empty'}}" aria-label="展开/折叠">${{hasSub?'▾':''}}</button><a class="fl-t-a l3" href="#${{escHtml(sec.id)}}">${{escHtml(sec.text)}}</a></div>${{subHtml}}</div>`;
        }}).join('')}}</div>` : '';
        return `<div class="fl-t-ch ${{ci===0?'open':''}}" data-ch="${{escHtml(ch.id)}}"><div class="fl-t-row" data-id="${{escHtml(ch.id)}}"><button type="button" class="fl-t-tog ${{hasKids?'':'empty'}}" aria-label="展开/折叠">${{hasKids?(ci===0?'▾':'▸'):''}}</button><a class="fl-t-a l2" href="#${{escHtml(ch.id)}}"><span class="fl-t-num">${{ch.num}}</span>${{escHtml(ch.text)}}</a></div>${{kidsHtml}}</div>`;
      }}).join('');
    }}

    const statsText = `共 ${{c2}} 章` + (c3 ? ` · ${{c3}} 节` : '') + (c4 ? ` · ${{c4}} 小节` : '');
    drawer.innerHTML =
      `<div class="fl-td-head"><strong>章节大纲 · 三级目录</strong><div class="fl-td-acts"><button type="button" class="fl-td-pin" id="fl-td-pin" title="大屏固定侧栏">${{ICO_PIN}} 固定</button><button type="button" id="fl-td-close">收起 ✕</button></div></div>` +
      `<div class="fl-td-search"><input type="search" id="fl-td-filter" placeholder="筛选章节关键词…" aria-label="筛选章节"></div>` +
      `<div class="fl-td-meta"><span>${{statsText}}</span><button type="button" id="fl-td-expall">全部展开</button></div>` +
      `<div class="fl-td-tree" id="fl-td-tree">${{renderTreeHtml()}}</div>` +
      `<div class="fl-td-foot"><div class="fl-td-foot-title">本章实战与伴学</div><div class="fl-td-tools">${{quickLinks.join('')}}<button type="button" class="fl-td-ai" id="fl-td-copymd">${{ICO_COPY}} 复制本章 MD</button></div></div>`;

    document.body.appendChild(backdrop);
    document.body.appendChild(tabBtn);
    document.body.appendChild(drawer);

    const pinBtn = document.getElementById('fl-td-pin');
    const closeTocBtn = document.getElementById('fl-td-close');
    const filterInp = document.getElementById('fl-td-filter');
    const expAllBtn = document.getElementById('fl-td-expall');
    const treeWrap = document.getElementById('fl-td-tree');
    const copyMdFoot = document.getElementById('fl-td-copymd');

    function setOpen(open){{
      document.body.classList.toggle('fl-toc-open', open);
      tocOpenBtn.setAttribute('aria-expanded', String(open || document.body.classList.contains('fl-toc-pinned')));
    }}
    function setPin(pin){{
      const canPin = window.innerWidth >= 1280;
      const on = pin && canPin;
      document.body.classList.toggle('fl-toc-pinned', on);
      if(on) document.body.classList.remove('fl-toc-open');
      if(pinBtn){{ pinBtn.classList.toggle('on', on); pinBtn.innerHTML = ICO_PIN + (on ? ' 已固定' : ' 固定'); }}
      tocOpenBtn.setAttribute('aria-expanded', String(on || document.body.classList.contains('fl-toc-open')));
      try{{ localStorage.setItem('fl_toc_pin', on ? '1' : '0'); }}catch(e){{}}
    }}

    // Default to pinned on wide screens (>= 1280px) unless user explicitly closed it
    try{{
      const savedPin = localStorage.getItem('fl_toc_pin');
      if(savedPin !== '0' && window.innerWidth >= 1280) setPin(true);
    }}catch(e){{
      if(window.innerWidth >= 1280) setPin(true);
    }}

    tocOpenBtn.onclick = () => {{
      if(document.body.classList.contains('fl-toc-pinned')){{ setPin(false); setOpen(false); }}
      else setOpen(!document.body.classList.contains('fl-toc-open'));
    }};
    tabBtn.onclick = () => setOpen(true);
    backdrop.onclick = () => setOpen(false);
    closeTocBtn.onclick = () => {{ setPin(false); setOpen(false); }};
    if(pinBtn) pinBtn.onclick = () => setPin(!document.body.classList.contains('fl-toc-pinned'));
    if(copyMdFoot) copyMdFoot.onclick = () => {{
      const btn = document.querySelector('[data-ai-act="copy-md"]');
      if(btn) btn.click();
    }};

    // Toggle individual chapters/sections
    treeWrap.addEventListener('click', e => {{
      const tog = e.target.closest('.fl-t-tog');
      if(tog && !tog.classList.contains('empty')){{
        const box = tog.closest('.fl-t-sec, .fl-t-ch');
        if(box){{
          const isOpen = box.classList.toggle('open');
          tog.textContent = isOpen ? '▾' : '▸';
        }}
        return;
      }}
      const link = e.target.closest('a.fl-t-a');
      if(link && !document.body.classList.contains('fl-toc-pinned')){{
        setOpen(false);
      }}
    }});

    // Expand / Collapse all
    let allExp = false;
    expAllBtn.onclick = () => {{
      allExp = !allExp;
      treeWrap.querySelectorAll('.fl-t-ch, .fl-t-sec').forEach(box => {{
        box.classList.toggle('open', allExp);
        const t = box.querySelector(':scope > .fl-t-row > .fl-t-tog');
        if(t && !t.classList.contains('empty')) t.textContent = allExp ? '▾' : '▸';
      }});
      expAllBtn.textContent = allExp ? '全部折叠' : '全部展开';
    }};

    // Filter headings inside TOC
    filterInp.oninput = () => {{
      const q = filterInp.value.trim().toLowerCase();
      if(!q){{
        treeWrap.querySelectorAll('.fl-t-ch, .fl-t-sec, .fl-t-row').forEach(el => el.style.display = '');
        return;
      }}
      treeWrap.querySelectorAll('.fl-t-ch').forEach(ch => {{
        let chMatch = false;
        ch.querySelectorAll('.fl-t-row').forEach(row => {{
          const hit = row.textContent.toLowerCase().includes(q);
          row.style.display = hit ? '' : 'none';
          if(hit) chMatch = true;
        }});
        ch.style.display = chMatch ? '' : 'none';
        if(chMatch){{
          ch.classList.add('open');
          ch.querySelectorAll('.fl-t-sec').forEach(s => s.classList.add('open'));
        }}
      }});
    }};

    // Scroll spy: highlight active heading & auto-expand its chapter
    const rowById = new Map();
    treeWrap.querySelectorAll('.fl-t-row[data-id]').forEach(r => rowById.set(r.getAttribute('data-id'), r));
    let activeId = null;
    function setActive(id){{
      if(!id || id === activeId) return;
      activeId = id;
      treeWrap.querySelectorAll('.fl-t-row.act').forEach(r => r.classList.remove('act'));
      const row = rowById.get(id);
      if(!row) return;
      row.classList.add('act');
      const ch = row.closest('.fl-t-ch');
      if(ch && !ch.classList.contains('open')){{
        ch.classList.add('open');
        const t = ch.querySelector(':scope > .fl-t-row > .fl-t-tog');
        if(t && !t.classList.contains('empty')) t.textContent = '▾';
      }}
      const sec = row.closest('.fl-t-sec');
      if(sec && !sec.classList.contains('open')){{
        sec.classList.add('open');
        const t = sec.querySelector(':scope > .fl-t-row > .fl-t-tog');
        if(t && !t.classList.contains('empty')) t.textContent = '▾';
      }}
      row.scrollIntoView({{ block: 'nearest' }});
    }}
    if('IntersectionObserver' in window && allNodes.length){{
      const io = new IntersectionObserver(entries => {{
        const vis = entries.filter(e => e.isIntersecting).sort((a,b) => a.boundingClientRect.top - b.boundingClientRect.top);
        if(vis.length) setActive(vis[0].target.id);
      }}, {{ rootMargin: '-72px 0px -70% 0px', threshold: 0 }});
      allNodes.forEach(n => io.observe(n.el));
    }}

    // Keyboard shortcuts: '[' toggles drawer, 'Esc' closes drawer, 'w' cycles reading width
    const widthSw = document.getElementById('fl-width-sw');
    const W_ORDER = ['std', 'wide', 'full'];
    const W_LABEL = {{ std: '标准（940px）', wide: '宽幅（1180px）', full: '全宽（1420px）' }};
    function applyWidth(mode, notify){{
      if(!W_ORDER.includes(mode)) mode = 'std';
      if(mode === 'std') document.documentElement.removeAttribute('data-width');
      else document.documentElement.setAttribute('data-width', mode);
      if(widthSw) widthSw.querySelectorAll('button[data-w]').forEach(b => b.classList.toggle('on', b.getAttribute('data-w') === mode));
      try{{ localStorage.setItem('fl_width_mode', mode); }}catch(e){{}}
      if(notify) showToast('版宽已切换：' + W_LABEL[mode]);
    }}
    try{{ applyWidth(localStorage.getItem('fl_width_mode') || 'std', false); }}catch(e){{}}
    if(widthSw){{
      widthSw.addEventListener('click', e => {{
        const b = e.target.closest('button[data-w]');
        if(b) applyWidth(b.getAttribute('data-w'), true);
      }});
    }}

    // Subtle pointer ambient glow on wide screens (>= 1440px)
    if(window.matchMedia && window.matchMedia('(min-width: 1440px)').matches && !window.matchMedia('(prefers-reduced-motion: reduce)').matches){{
      let raf = 0, px = 0, py = 0;
      document.addEventListener('mousemove', e => {{
        px = e.clientX; py = e.clientY;
        if(!raf){{
          raf = requestAnimationFrame(() => {{
            document.documentElement.style.setProperty('--mx', px + 'px');
            document.documentElement.style.setProperty('--my', py + 'px');
            raf = 0;
          }});
        }}
      }}, {{ passive: true }});
    }}

    // Scroll Reveal motion for figures, quotes, code boxes, and interactive labs
    if('IntersectionObserver' in window && !window.matchMedia('(prefers-reduced-motion: reduce)').matches){{
      const revEls = [...articleRoot.querySelectorAll('figure, blockquote, .code-box, .tool, section.lab, section.calc, #timeout, #sim, #lab, #gpu-calc, #eval-lab, #calculator')];
      const vh = window.innerHeight || 900;
      const revIO = new IntersectionObserver(entries => {{
        entries.forEach(en => {{
          if(en.isIntersecting){{ en.target.classList.add('in'); revIO.unobserve(en.target); }}
        }});
      }}, {{ rootMargin: '0px 0px -40px 0px', threshold: 0.04 }});
      revEls.forEach(el => {{
        const r = el.getBoundingClientRect();
        if(r.top < vh * 0.92){{ el.classList.add('in'); }}
        else {{ el.classList.add('fl-rev'); revIO.observe(el); }}
      }});
    }}

    document.addEventListener('keydown', e => {{
      if(e.target && /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) return;
      if(e.key === '[' && !e.metaKey && !e.ctrlKey && !e.altKey){{
        e.preventDefault();
        tocOpenBtn.click();
      }}else if((e.key === 'w' || e.key === 'W') && !e.metaKey && !e.ctrlKey && !e.altKey && widthSw){{
        e.preventDefault();
        const cur = document.documentElement.getAttribute('data-width') || 'std';
        const next = W_ORDER[(W_ORDER.indexOf(cur) + 1) % W_ORDER.length];
        applyWidth(next, true);
      }}else if(e.key === 'Escape' && document.body.classList.contains('fl-toc-open')){{
        setOpen(false);
      }}
    }});
  }}
}})();
"""


def extract_md_chapters(md_rel):
    """Extract top-level chapter headings (第 X 章...) from a part's Markdown file."""
    p = os.path.join(ROOT, md_rel)
    if not os.path.exists(p):
        return []
    txt = open(p, "r", encoding="utf-8", errors="ignore").read()
    chs = []
    for m in re.finditer(r'^#{1,2}\s+(第\s*\d+\s*章[^\n]*)', txt, re.M):
        clean = re.sub(r'\s+', ' ', m.group(1)).strip()
        if clean not in chs:
            chs.append(clean)
    return chs[:5]


def render_monograph_page(catalog, vol, site_url=""):
    """Render unified Flagship Monograph Overview page for FDE-04 / FDE-05 / FDE-06."""
    site = catalog["site"]
    vslug = vol["slug"]
    parts = vol["parts"]
    num = vol["num"]
    first_href = rel_href(vslug, parts[0]["slug"])

    seo_head = build_seo_head(
        catalog, vslug, f"{vol['title']} · 核心深度专刊", vol["summary"],
        page_type="Book", site_url=site_url,
        breadcrumbs=[("首页", ""), (f"{num} {vol['short']}", vslug)],
    )
    shell_css = build_shared_shell_css(is_homepage=False)
    topbar = build_series_topbar_html(catalog, vslug, vol["id"], None, has_article_toc=False)
    footer = build_shared_footer(catalog, vslug)
    search_dlg = build_search_modal_html()

    # Stepper nodes + Part cards
    stepper_nodes = []
    cards_html = []
    for idx, p in enumerate(parts):
        phref = rel_href(vslug, p["slug"])
        chs = extract_md_chapters(p["md"])
        ch_lis = "".join(f"<li>{html.escape(c)}</li>" for c in chs) if chs else f"<li>{html.escape(p['chapters'])} · 核心体系与工程实战</li>"
        short_label = re.split(r'[—（(：:·]', p["title"])[0].strip()
        if len(short_label) > 8:
            short_label = short_label[:7] + "…"
        stepper_nodes.append(
            f'<a class="mg-step" href="#part-{idx+1}" data-part="{idx+1}">'
            f'<span class="mg-dot"></span>'
            f'<span class="mg-st-code">P{idx+1}</span>'
            f'<span class="mg-st-lbl">{html.escape(short_label)}</span>'
            f'</a>'
        )
        cards_html.append(
            f'<a class="mg-card" id="part-{idx+1}" data-part="{idx+1}" href="{html.escape(phref)}" style="--d:{idx*45}ms">'
            f'<div class="mg-c-top">'
            f'<span class="mg-c-badge">{html.escape(p["part_label"])} · {html.escape(p["chapters"])}</span>'
            f'<span class="mg-c-code">{html.escape(p["code"])}</span>'
            f'</div>'
            f'<h2>{html.escape(p["title"])}</h2>'
            f'<ul class="mg-c-list">{ch_lis}</ul>'
            f'<div class="mg-c-foot">'
            f'<span>{p.get("svg_count", 0)} 张四色规范 SVG</span>'
            f'<span class="mg-c-go">进入阅读 <i>→</i></span>'
            f'</div>'
            f'</a>'
        )

    part_cnt = len(parts)
    ch_cnt = vol.get("chapter_count", 0)
    svg_cnt = vol.get("svg_count", 0)
    tool_cnt = vol.get("tool_count", 0)

    return f"""<!doctype html>
<html lang="zh-CN" data-root="{html.escape(rel_href(vslug, ''))}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{seo_head}
{THEME_INIT_SCRIPT}
<style>
*{{box-sizing:border-box}}
:root{{--n:#172B3A;--p:#F5F4EF;--o:#D96C37;--g:#56616C;--line:#172b3a24;--wash:#172b3a08;--surface:#FAF9F6}}
[data-theme="dark"]{{--n:#E8E6DF;--p:#0F141B;--o:#E8824D;--g:#98A4B3;--line:rgba(232,230,223,.15);--wash:rgba(232,230,223,.05);--surface:#141B24;color-scheme:dark}}
html{{scroll-behavior:smooth}}
body{{margin:0;background:var(--p);color:var(--n);font:16px/1.75 "PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}}
.mg-hero-wrap{{border-bottom:1px solid var(--line);background-image:radial-gradient(rgba(23,43,58,.10) 1px,transparent 1px);background-size:24px 24px}}
[data-theme="dark"] .mg-hero-wrap{{background-image:radial-gradient(rgba(232,230,223,.09) 1px,transparent 1px)}}
.mg-in{{width:min(1320px,93%);margin:0 auto}}
.mg-hero{{padding:54px 0 42px}}
.mg-kicker-row{{display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin-bottom:18px}}
.mg-pill{{display:inline-flex;align-items:center;gap:8px;padding:4px 12px;border-radius:4px;background:var(--o);color:#fff;font:700 12px/1.4 ui-monospace,Menlo,"PingFang SC",monospace;letter-spacing:.9px}}
[data-theme="dark"] .mg-pill{{color:#0F141B}}
.mg-note{{font-size:13.5px;color:var(--g);font-weight:500}}
.mg-hero h1{{margin:0 0 16px;font-family:"Songti SC",STSong,"Noto Serif CJK SC",serif;font-size:clamp(30px,3.4vw,44px);line-height:1.28;letter-spacing:-.02em;font-weight:900;max-width:980px}}
.mg-sum{{margin:0 0 28px;font-size:16.5px;color:var(--g);line-height:1.8;max-width:860px}}
.mg-bar{{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:16px}}
.mg-kpis{{display:grid;grid-template-columns:repeat(4,minmax(126px,1fr));gap:12px}}
.mg-kpi{{background:var(--surface);border:1px solid var(--line);border-radius:6px;padding:12px 16px;font-variant-numeric:tabular-nums}}
.mg-kpi strong{{display:block;font-size:22px;line-height:1.2;color:var(--n);font-weight:800}}
.mg-kpi.hl strong{{color:var(--o)}}
.mg-kpi span{{font-size:12px;color:var(--g)}}
.mg-cta{{display:inline-flex;align-items:center;gap:8px;padding:13px 24px;border-radius:6px;background:var(--n);color:var(--p);font:700 14.5px "PingFang SC",sans-serif;text-decoration:none;transition:background .15s ease,transform .15s ease}}
.mg-cta:hover{{background:var(--o);color:#fff;transform:translateY(-1px)}}
.mg-cta:active{{transform:scale(.98)}}
[data-theme="dark"] .mg-cta{{background:var(--o);color:#0F141B}}
[data-theme="dark"] .mg-cta:hover{{opacity:.9}}

/* Interactive Reading Path Stepper */
.mg-path-sec{{padding:28px 0 12px}}
.mg-sec-lbl{{font:700 12px "PingFang SC",sans-serif;letter-spacing:1.2px;color:var(--g);text-transform:uppercase;margin-bottom:16px;display:flex;justify-content:space-between;align-items:center}}
.mg-stepper{{position:relative;display:grid;grid-template-columns:repeat({part_cnt},1fr);gap:8px;padding:10px 0 6px}}
.mg-stepper:before{{content:"";position:absolute;left:4%;right:4%;top:17px;height:2px;background:var(--line);z-index:0}}
.mg-step{{position:relative;z-index:1;display:flex;flex-direction:column;align-items:center;text-align:center;text-decoration:none;gap:5px;padding:0 4px}}
.mg-dot{{width:14px;height:14px;border-radius:50%;background:var(--p);border:2.5px solid var(--n);transition:transform .16s ease,background .16s ease,border-color .16s ease}}
.mg-step:hover .mg-dot,.mg-step.on .mg-dot{{background:var(--o);border-color:var(--o);transform:scale(1.25)}}
.mg-st-code{{font:700 11.5px ui-monospace,Menlo,monospace;color:var(--o)}}
.mg-st-lbl{{font-size:12.5px;color:var(--g);font-weight:500;line-height:1.35}}
.mg-step:hover .mg-st-lbl,.mg-step.on .mg-st-lbl{{color:var(--n);font-weight:700}}

/* Refined Part Cards Grid */
.mg-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;padding:20px 0 36px}}
.mg-card{{position:relative;display:flex;flex-direction:column;background:var(--surface);border:1px solid var(--line);border-radius:8px;padding:22px 22px 18px;text-decoration:none;color:var(--n);overflow:hidden;opacity:0;transform:translateY(14px);animation:mgIn .42s cubic-bezier(.16,1,.3,1) var(--d,0ms) forwards;transition:transform .2s cubic-bezier(.16,1,.3,1),border-color .2s ease,box-shadow .2s ease}}
.mg-card:before{{content:"";position:absolute;top:0;left:0;right:0;height:3.5px;background:var(--o);transform:scaleX(0);transform-origin:left;transition:transform .24s cubic-bezier(.16,1,.3,1)}}
.mg-card:hover,.mg-card.lit{{transform:translateY(-4px);border-color:var(--o);box-shadow:0 14px 32px rgba(23,43,58,.10)}}
[data-theme="dark"] .mg-card:hover,[data-theme="dark"] .mg-card.lit{{box-shadow:0 14px 32px rgba(0,0,0,.38)}}
.mg-card:hover:before,.mg-card.lit:before{{transform:scaleX(1)}}
.mg-c-top{{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:12px}}
.mg-c-badge{{font:700 11.5px ui-monospace,Menlo,"PingFang SC",monospace;padding:3px 9px;border-radius:4px;background:var(--wash);color:var(--n);border:1px solid var(--line)}}
.mg-card:hover .mg-c-badge,.mg-card.lit .mg-c-badge{{background:rgba(217,108,55,.12);color:var(--o);border-color:rgba(217,108,55,.35)}}
.mg-c-code{{font:700 12.5px ui-monospace,Menlo,monospace;color:var(--o)}}
.mg-card h2{{margin:0 0 12px;font-size:18.5px;line-height:1.42;font-weight:800;color:var(--n)}}
.mg-c-list{{margin:0 0 18px;padding-left:1.15em;font-size:13.5px;color:var(--g);line-height:1.7;flex:1}}
.mg-c-list li{{margin:3px 0}}
.mg-c-foot{{display:flex;justify-content:space-between;align-items:center;padding-top:12px;border-top:1px solid var(--line);font-size:12.5px;color:var(--g)}}
.mg-c-go{{font-weight:700;color:var(--n);display:inline-flex;align-items:center;gap:4px}}
.mg-c-go i{{font-style:normal;transition:transform .16s ease}}
.mg-card:hover .mg-c-go,.mg-card.lit .mg-c-go{{color:var(--o)}}
.mg-card:hover .mg-c-go i,.mg-card.lit .mg-c-go i{{transform:translateX(4px)}}

@keyframes mgIn{{to{{opacity:1;transform:none}}}}
@media(prefers-reduced-motion:reduce){{.mg-card{{opacity:1;transform:none;animation:none}}}}
@media(max-width:1080px){{.mg-grid{{grid-template-columns:repeat(2,1fr)}}.mg-stepper{{grid-template-columns:repeat(3,1fr);gap:14px}}.mg-stepper:before{{display:none}}}}
@media(max-width:680px){{.mg-grid{{grid-template-columns:1fr}}.mg-kpis{{grid-template-columns:repeat(2,1fr)}}.mg-hero{{padding:34px 0 28px}}}}
</style>
{shell_css}
</head>
<body id="top">
{topbar}
<section class="mg-hero-wrap">
  <div class="mg-in mg-hero">
    <div class="mg-kicker-row">
      <span class="mg-pill">核心深度专刊 · MONOGRAPH {num}</span>
      <span class="mg-note">全系列三大独立拆册核心卷之一 · 共 {part_cnt} 册 {ch_cnt} 章，建议按序精读</span>
    </div>
    <h1>{html.escape(vol['title'])}</h1>
    <p class="mg-sum">{html.escape(vol['summary'])}</p>
    <div class="mg-bar">
      <div class="mg-kpis">
        <div class="mg-kpi hl"><strong data-count="{part_cnt}">{part_cnt:02d} 册</strong><span>独立分册完结</span></div>
        <div class="mg-kpi"><strong data-count="{ch_cnt}">{ch_cnt} 章</strong><span>系统工程脉络</span></div>
        <div class="mg-kpi"><strong data-count="{svg_cnt}">{svg_cnt} 张</strong><span>四色矢量架构图</span></div>
        <div class="mg-kpi"><strong data-count="{tool_cnt}">{tool_cnt} 套</strong><span>离线交互实验/工具</span></div>
      </div>
      <a class="mg-cta" href="{html.escape(first_href)}">从第一册开始读 →</a>
    </div>
  </div>
</section>

<main class="mg-in">
  <section class="mg-path-sec" aria-label="本专刊学习路线图">
    <div class="mg-sec-lbl"><span>本专刊学习路线图 · READING PATH</span><span>悬停节点联动定位下方分册</span></div>
    <div class="mg-stepper">{"".join(stepper_nodes)}</div>
  </section>

  <section class="mg-grid" aria-label="分册列表">
    {"".join(cards_html)}
  </section>
</main>

{footer}
{search_dlg}
<script src="{html.escape(rel_href(vslug, ''))}site-shell.js" defer></script>
<script>
(function(){{
  const steps = document.querySelectorAll('.mg-step');
  const cards = document.querySelectorAll('.mg-card');
  steps.forEach(st => {{
    const id = st.getAttribute('data-part');
    const card = document.querySelector('.mg-card[data-part="' + id + '"]');
    st.addEventListener('mouseenter', () => {{
      steps.forEach(s => s.classList.remove('on'));
      cards.forEach(c => c.classList.remove('lit'));
      st.classList.add('on');
      if(card) card.classList.add('lit');
    }});
    st.addEventListener('mouseleave', () => {{
      st.classList.remove('on');
      if(card) card.classList.remove('lit');
    }});
  }});
}})();
</script>
</body>
</html>
"""


def render_homepage(catalog, site_url=""):
    site = catalog["site"]
    vols = catalog["volumes"]
    pub_count = sum(1 for v in vols if v["status"] == "published")
    total_count = len(vols)
    total_svgs = sum(v.get("svg_count", 0) for v in vols if v["status"] == "published")
    total_tools = sum(v.get("tool_count", 0) for v in vols if v["status"] == "published")
    p4_parts = next((len(v["parts"]) for v in vols if v["id"] == "FDE-04"), 6)

    seo_head = build_seo_head(
        catalog, "", site["name"], site["description"],
        page_type="WebSite", site_url=site_url, include_glossary_ld=True,
    )
    shell_css = build_shared_shell_css(is_homepage=True)
    topbar = build_series_topbar_html(catalog, "", active_vol_id=None)
    footer = build_shared_footer(catalog, "")
    search_dlg = build_search_modal_html()

    rows_html = []
    for v in vols:
        num = v["num"]
        if v["status"] != "published":
            rows_html.append(
                f'<li class="vol-row soon"><div class="vol-main">'
                f'<span class="vol-num">{num}</span>'
                f'<div><h3 class="vol-title">{html.escape(v["title"])}<span class="vol-tag draft">筹备中</span></h3>'
                f'<p class="vol-desc">{html.escape(v["summary"])}</p></div>'
                f'<div class="vol-meta">待发布</div>'
                f'<span class="vol-act muted">—</span>'
                f'</div></li>'
            )
            continue

        vhref = rel_href("", v["slug"])
        if v.get("parts"):
            sub_items = [
                f'<a class="sub-item" href="{html.escape(rel_href("", p["slug"]))}">'
                f'<span class="sn">{html.escape(p["code"])}</span>'
                f'<span class="st">{html.escape(p["title"])}</span>'
                f'<span class="sm">{html.escape(p["chapters"])} · {p["svg_count"]} 图</span>'
                f'</a>'
                for p in v["parts"]
            ]
            lab = v.get("lab")
            lab_html = ""
            if lab:
                lab_act = (
                    f'<a href="{html.escape(lab["url"])}" target="_blank" rel="noopener">查看仓库 ↗</a>'
                    if lab.get("url")
                    else '<span class="lab-soon">开源仓库整理中</span>'
                )
                lab_html = (
                    f'<div class="lab-strip" id="lab">'
                    f'<div><code>LAB · {html.escape(lab["name"])}</code> &nbsp;<span>{html.escape(lab["desc"])}</span></div>'
                    f'{lab_act}'
                    f'</div>'
                )
            rows_html.append(
                f'<li class="vol-row live featured">'
                f'<div class="vol-main">'
                f'<span class="vol-num">{num}</span>'
                f'<div>'
                f'<h3 class="vol-title"><a href="{html.escape(vhref)}">{html.escape(v["title"])}</a>'
                f'<span class="vol-tag">{html.escape(v.get("badge", "专刊"))}</span></h3>'
                f'<p class="vol-desc">{html.escape(v["summary"])}</p>'
                f'</div>'
                f'<div class="vol-meta"><b>{len(v["parts"])} 分册 · {v.get("chapter_count", 18)} 章</b><br>{v["svg_count"]} 幅矢量图 · {v["tool_count"]} 个实验</div>'
                f'<button class="vol-act" id="toggle-{v["id"]}" type="button" aria-expanded="true">收起分册 ↑</button>'
                f'</div>'
                f'<div class="sub-drawer" id="drawer-{v["id"]}">'
                f'<div class="sub-bar">'
                f'<span>第四篇内置 {len(v["parts"])} 个独立分册与 1 个配套实战工程</span>'
                f'<a href="{html.escape(vhref)}">进入第四篇专刊总览页 ↗</a>'
                f'</div>'
                f'<div class="sub-grid">{"".join(sub_items)}</div>'
                f'{lab_html}'
                f'</div>'
                f'</li>'
            )
        else:
            rows_html.append(
                f'<li class="vol-row live">'
                f'<a class="vol-main" href="{html.escape(vhref)}">'
                f'<span class="vol-num">{num}</span>'
                f'<div><h3 class="vol-title">{html.escape(v["title"])}</h3>'
                f'<p class="vol-desc">{html.escape(v["summary"])}</p></div>'
                f'<div class="vol-meta"><b>单篇长文</b><br>{v["svg_count"]} 幅矢量图 · {v["tool_count"]} 个工具</div>'
                f'<span class="vol-act">阅读全文 →</span>'
                f'</a>'
                f'</li>'
            )

    return f"""<!doctype html>
<html lang="{site['language']}" data-root="./">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(site['name'])}</title>
{seo_head}
<style>
*{{box-sizing:border-box}}
:root{{
  --n:#172B3A;--p:#F5F4EF;--o:#D96C37;--g:#56616C;--surface:#FAF9F6;--line:#172b3a2b;--wash:#172b3a08;
  --serif:"Songti SC",STSong,"Noto Serif CJK SC",Georgia,serif;
  --sans:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",-apple-system,sans-serif;
  --mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
  color-scheme:light;
}}
[data-theme="dark"]{{
  --n:#E8E6DF;--p:#0F141B;--o:#E8824D;--g:#98A4B3;--surface:#161E28;--line:rgba(232,230,223,.15);--wash:rgba(232,230,223,.05);
  color-scheme:dark;
}}
body{{margin:0;background:var(--p);color:var(--n);font:16px/1.75 var(--sans);font-variant-numeric:tabular-nums;-webkit-font-smoothing:antialiased}}
a{{color:inherit;text-decoration:none}}
button{{font:inherit;color:inherit;background:none;border:0;cursor:pointer;padding:0}}
.wrap{{width:min(1320px,93%);margin:auto}}
.masthead{{padding:60px 0 38px;border-bottom:2px solid var(--n)}}
.kicker{{display:inline-flex;align-items:center;gap:12px;font:700 13px Arial;letter-spacing:2.2px;color:var(--n);text-transform:uppercase}}
.kicker:before{{content:"";width:32px;height:3px;background:var(--o)}}
.masthead h1{{font:900 clamp(34px,4.4vw,54px)/1.24 var(--serif);letter-spacing:-.02em;margin:18px 0 16px;max-width:860px}}
.masthead .lead{{font-size:18px;color:var(--g);max-width:760px;margin:0;line-height:1.82}}
.ledger{{display:grid;grid-template-columns:repeat(4,1fr);border-bottom:1px solid var(--line);padding:22px 0}}
.ledger div{{padding-right:18px}}
.ledger div+div{{border-left:1px solid var(--line);padding-left:24px}}
.ledger strong{{display:block;font:700 28px/1.2 Arial;color:var(--n)}}
.ledger strong i{{font-style:normal;color:var(--o)}}
.ledger span{{font-size:13px;color:var(--g)}}
.sec-head{{display:flex;justify-content:space-between;align-items:baseline;margin:46px 0 12px;padding-bottom:10px;border-bottom:2px solid var(--n)}}
.sec-head h2{{margin:0;font:700 14px var(--sans);letter-spacing:2px;color:var(--n)}}
.sec-head small{{font-size:13px;color:var(--g)}}
.vol-list{{list-style:none;margin:0;padding:0}}
.vol-row{{border-bottom:1px solid var(--line);transition:background .15s}}
.vol-main{{display:grid;grid-template-columns:72px 1fr 216px 96px;gap:18px;align-items:baseline;padding:24px 10px}}
.vol-row.live:hover{{background:var(--wash)}}
.vol-num{{font:700 22px/1 Arial;color:var(--n)}}
.vol-row.featured .vol-num{{color:var(--o)}}
.vol-row.soon .vol-num,.vol-row.soon .vol-title{{color:var(--g);opacity:.65}}
.vol-title{{font:700 21px/1.4 var(--serif);margin:0 0 6px}}
.vol-title a:hover{{color:var(--o)}}
.vol-desc{{margin:0;font-size:14.5px;color:var(--g);line-height:1.68}}
.vol-meta{{font-size:13px;color:var(--g);text-align:right;line-height:1.7}}
.vol-meta b{{color:var(--n);font-weight:600}}
.vol-act{{text-align:right;font-size:14px;font-weight:650;color:var(--n)}}
.vol-act.muted{{color:var(--g)}}
.vol-row.live .vol-act:hover{{color:var(--o)}}
.vol-tag{{display:inline-block;font:700 11px Arial;letter-spacing:.8px;padding:2px 7px;margin-left:10px;vertical-align:middle;border-radius:2px;background:var(--o);color:#F5F4EF}}
.vol-tag.draft{{background:transparent;border:1px solid var(--line);color:var(--g)}}
.sub-drawer{{padding:0 10px 26px 90px}}
.sub-bar{{display:flex;justify-content:space-between;align-items:center;padding:10px 0 12px;border-top:1px dashed var(--line);font-size:13px;color:var(--g);gap:12px;flex-wrap:wrap}}
.sub-bar a{{color:var(--o);font-weight:650;border-bottom:1px solid var(--o)}}
.sub-grid{{display:grid;grid-template-columns:1fr 1fr;gap:0 40px}}
.sub-item{{display:grid;grid-template-columns:52px 1fr auto;gap:10px;align-items:baseline;padding:11px 0;border-bottom:1px solid var(--line);font-size:14.5px}}
.sub-item:hover .st{{color:var(--o)}}
.sub-item .sn{{font:700 12.5px var(--mono);color:var(--o)}}
.sub-item .st{{font-weight:600;color:var(--n)}}
.sub-item .sm{{font-size:12.5px;color:var(--g);white-space:nowrap}}
.lab-strip{{margin-top:16px;padding:13px 16px;background:#172B3A;color:#F5F4EF;display:flex;justify-content:space-between;align-items:center;gap:16px;font-size:14px;flex-wrap:wrap;border-radius:4px}}
[data-theme="dark"] .lab-strip{{background:#161E28;border:1px solid rgba(232,230,223,.14)}}
.lab-strip code{{font-family:var(--mono);color:#E8824D;font-weight:700}}
.lab-strip span{{opacity:.9}}
.lab-strip a{{color:#F5F4EF;border-bottom:1px solid #E8824D;font-weight:600;white-space:nowrap}}
.lab-soon{{font-size:12.5px;opacity:.75}}
@media(max-width:900px){{
  .vol-main{{grid-template-columns:48px 1fr;gap:8px 14px}}
  .vol-meta,.vol-act{{text-align:left;grid-column:2}}
  .sub-drawer{{padding-left:14px}}
  .sub-grid{{grid-template-columns:1fr}}
  .ledger{{grid-template-columns:repeat(2,1fr);gap:16px}}
  .ledger div+div{{border-left:0;padding-left:0}}
}}
</style>
{shell_css}
<script defer src="https://cloud.umami.is/script.js" data-website-id="4739bb56-d008-425f-abae-aae7c1d1e5f0"></script>
</head>
<body id="top">
{topbar}
<main class="wrap">
  <section class="masthead">
    <div class="kicker">{html.escape(site['series_kicker'])}</div>
    <h1>{html.escape(site['headline'])}</h1>
    <p class="lead">{html.escape(site['description'])}</p>
  </section>

  <section class="ledger" aria-label="系列阅读概览">
    <div><strong>0{pub_count}<i>/0{total_count}</i></strong><span>已发布篇目（含 3 部多册专刊，共 24 篇）</span></div>
    <div><strong>{total_svgs}<i>+</i></strong><span>四色规范知识可视化矢量图</span></div>
    <div><strong>{total_tools}</strong><span>可运行交互实验与实战评估台</span></div>
    <div><strong>100<i>%</i></strong><span>支持离线阅读与矢量高清缩放</span></div>
  </section>

  <div class="sec-head" id="volumes">
    <h2>全系列卷目索引 · INDEX OF VOLUMES</h2>
    <small>按企业 AI 交付生命周期编排 · 点击篇章直接阅读</small>
  </div>

  <ol class="vol-list">
    {"".join(rows_html)}
  </ol>
</main>
{footer}
{search_dlg}
<script>
document.querySelectorAll('[id^="toggle-"]').forEach(btn=>{{
  const vid=btn.id.replace('toggle-','');
  const dr=document.getElementById('drawer-'+vid);
  if(!dr) return;
  const cnt=dr.querySelectorAll('.part-item').length||dr.querySelectorAll('a').length;
  btn.onclick=()=>{{
    const open=dr.style.display!=='none';
    dr.style.display=open?'none':'block';
    btn.textContent=open?'展开分册 ↓':'收起分册 ↑';
    btn.setAttribute('aria-expanded',String(!open));
  }};
}});
</script>
<script src="site-shell.js"></script>
</body>
</html>
"""


def render_glossary_page(catalog, site_url=""):
    site = catalog["site"]
    terms = catalog.get("glossary_terms", [])
    seo_head = build_seo_head(
        catalog,
        "glossary",
        f"核心术语词典（Glossary） · {site['headline']}",
        "FDE 企业级 AI 交付实战核心术语定义词典：系统梳理 FDE、Ontology、Object/Link/Action、SoR、MDM、Semantic Layer、RAG、MCP、Skills、Agent Harness 与 Golden Dataset 等关键工程概念。",
        page_type="TechArticle",
        site_url=site_url,
        breadcrumbs=[("首页", ""), ("核心术语词典", "glossary")],
        include_glossary_ld=True,
    )
    shell_css = build_shared_shell_css(is_homepage=True)
    topbar = build_series_topbar_html(catalog, "glossary", active_vol_id="glossary")
    footer = build_shared_footer(catalog, "glossary")
    search_dlg = build_search_modal_html()

    cats = ["全部"] + list(dict.fromkeys(t.get("category", "核心概念") for t in terms))
    cat_btns = "".join(
        f'<button type="button" class="g-cat {"on" if i==0 else ""}" data-cat="{html.escape(c)}">{html.escape(c)}</button>'
        for i, c in enumerate(cats)
    )
    items_html = []
    for t in terms:
        src_href = rel_href("glossary", t["source_slug"])
        items_html.append(
            f'<article class="g-item" id="term-{html.escape(t["id"])}" data-cat="{html.escape(t.get("category", ""))}">'
            f'<div class="g-head"><h2>{html.escape(t["term"])}</h2><span class="g-tag">{html.escape(t.get("category", ""))}</span></div>'
            f'<p>{html.escape(t["desc"])}</p>'
            f'<div class="g-meta"><span>溯源章节：<a href="{html.escape(src_href)}">{html.escape(t["source_label"])} →</a></span>'
            f'<a class="g-anchor" href="#term-{html.escape(t["id"])}">#term-{html.escape(t["id"])}</a></div>'
            f'</article>'
        )

    return f"""<!doctype html>
<html lang="{site['language']}" data-root="../">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>核心术语词典（Glossary） · {html.escape(site['name'])}</title>
{seo_head}
<style>
*{{box-sizing:border-box}}
:root{{
  --n:#172B3A;--p:#F5F4EF;--o:#D96C37;--g:#56616C;--surface:#FAF9F6;--line:#172b3a2b;--wash:#172b3a08;
  --serif:"Songti SC",STSong,"Noto Serif CJK SC",Georgia,serif;
  --sans:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",-apple-system,sans-serif;
  --mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
  color-scheme:light;
}}
[data-theme="dark"]{{
  --n:#E8E6DF;--p:#0F141B;--o:#E8824D;--g:#98A4B3;--surface:#161E28;--line:rgba(232,230,223,.15);--wash:rgba(232,230,223,.05);
  color-scheme:dark;
}}
body{{margin:0;background:var(--p);color:var(--n);font:16px/1.75 var(--sans);-webkit-font-smoothing:antialiased}}
a{{color:inherit;text-decoration:none}}
.wrap{{width:min(1180px,93%);margin:auto}}
.g-hero{{padding:54px 0 30px;border-bottom:2px solid var(--n)}}
.g-kicker{{display:inline-flex;align-items:center;gap:12px;font:700 13px Arial;letter-spacing:2px;color:var(--n)}}
.g-kicker:before{{content:"";width:32px;height:3px;background:var(--o)}}
.g-hero h1{{font:900 clamp(30px,3.8vw,44px)/1.28 var(--serif);margin:16px 0 12px}}
.g-hero p{{margin:0;color:var(--g);font-size:16.5px;max-width:720px}}
.g-controls{{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;padding:20px 0;border-bottom:1px solid var(--line)}}
.g-cats{{display:flex;flex-wrap:wrap;gap:6px}}
.g-cat{{padding:5px 12px;border:1px solid var(--line);background:var(--wash);color:var(--g);font-size:13px;border-radius:4px;cursor:pointer}}
.g-cat.on,.g-cat:hover{{border-color:var(--o);background:var(--o);color:#F5F4EF}}
.g-filter{{padding:7px 12px;border:1px solid var(--line);background:var(--surface);color:var(--n);font-size:14px;border-radius:4px;min-width:240px}}
.g-item{{padding:22px 0;border-bottom:1px solid var(--line)}}
.g-head{{display:flex;align-items:baseline;justify-content:space-between;gap:12px;flex-wrap:wrap}}
.g-head h2{{margin:0;font:700 21px/1.4 var(--serif)}}
.g-tag{{font:600 12px var(--sans);color:var(--o);padding:2px 8px;border:1px solid var(--o);border-radius:3px}}
.g-item p{{margin:10px 0 12px;color:var(--n);font-size:15.5px;line-height:1.8}}
.g-meta{{display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px;font-size:13px;color:var(--g)}}
.g-meta a{{color:var(--n);border-bottom:1px solid var(--o);font-weight:600}}
.g-meta a:hover{{color:var(--o)}}
.g-anchor{{font-family:var(--mono);font-size:12px;color:var(--g)!important;border-bottom:0!important}}
</style>
{shell_css}
<script defer src="https://cloud.umami.is/script.js" data-website-id="4739bb56-d008-425f-abae-aae7c1d1e5f0"></script>
</head>
<body id="top">
{topbar}
<main class="wrap">
  <section class="g-hero">
    <div class="g-kicker">FDE GLOSSARY · 核心术语词典</div>
    <h1>FDE 企业级 AI 交付实战 · 核心术语定义</h1>
    <p>集中梳理全系列贯穿的 {len(terms)} 个关键工程概念，支持按主题筛选、关键词定位与原章节溯源阅读。</p>
  </section>
  <div class="g-controls">
    <div class="g-cats" id="g-cats">{cat_btns}</div>
    <input class="g-filter" id="g-filter" type="search" placeholder="筛选术语或解释...">
  </div>
  <section id="g-list">{"".join(items_html)}</section>
</main>
{footer}
{search_dlg}
<script>
let activeCat = '全部';
const filterEl = document.getElementById('g-filter');
function applyGlossaryFilter(){{
  const q = (filterEl.value || '').trim().toLowerCase();
  document.querySelectorAll('#g-list .g-item').forEach(el => {{
    const okCat = activeCat === '全部' || el.dataset.cat === activeCat;
    const okQ = !q || el.textContent.toLowerCase().includes(q);
    el.style.display = (okCat && okQ) ? '' : 'none';
  }});
}}
document.getElementById('g-cats').onclick = e => {{
  const b = e.target.closest('.g-cat');
  if(!b) return;
  activeCat = b.dataset.cat;
  document.querySelectorAll('.g-cat').forEach(x => x.classList.toggle('on', x === b));
  applyGlossaryFilter();
}};
filterEl.oninput = applyGlossaryFilter;
</script>
<script src="../site-shell.js"></script>
</body>
</html>
"""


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


def inject_into_page(src_html, current_slug, seo_head, shell_css, topbar_html, footer_html, search_dlg_html):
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
    out = re.sub(r"<footer\b[^>]*>.*?</footer>", "", out, flags=re.S | re.I)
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


def build_seo_geo_files(catalog, out_dir, published_slugs, site_url, sync_root=False):
    site = catalog["site"]
    today = datetime.date.today().isoformat()

    # 1. robots.txt
    robots_lines = [
        f"# Robots & AI Crawler Policy for {site_url or 'FDE_fengliu'}",
        "User-agent: *",
        "Allow: /",
        "",
        "User-agent: GPTBot",
        "Allow: /",
        "",
        "User-agent: OAI-SearchBot",
        "Allow: /",
        "",
        "User-agent: ChatGPT-User",
        "Allow: /",
        "",
        "User-agent: PerplexityBot",
        "Allow: /",
        "",
        "User-agent: ClaudeBot",
        "Allow: /",
        "",
        "User-agent: Google-Extended",
        "Allow: /",
    ]
    if site_url:
        robots_lines.extend(["", f"Sitemap: {abs_url(site_url, '', 'sitemap.xml')}"])
    robots_txt = "\n".join(robots_lines) + "\n"

    # 2. sitemap.xml
    url_nodes = []
    for slug, prio in published_slugs:
        loc = abs_url(site_url, slug) if site_url else (f"{slug}/" if slug else "./")
        url_nodes.append(
            f"  <url>\n    <loc>{html.escape(loc)}</loc>\n    <lastmod>{today}</lastmod>\n    <priority>{prio}</priority>\n  </url>"
        )
    sitemap_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(url_nodes)
        + "\n</urlset>\n"
    )

    # 3. llms.txt & llms-full.txt
    llms = [
        f"# {site['headline']}（FDE Engineering Series）",
        "",
        f"> {site['description']}",
        "",
        f"- Website: {site_url or 'https://liukaiyang11.github.io/FDE_fengliu/'}",
        f"- Repository: {site['github_url']}",
        f"- Author / Brand: {site['author']} · Knowledge Visualization ({site['zhihu_url']})",
        "- Access: Open-access technical monograph & interactive visualizations",
        f"- Updated: {today}",
        "",
        "## Core Topics",
        "- Forward Deployed Engineer (FDE) role, AI value chain, enterprise procurement, ROI & business diagnosis",
        "- Enterprise Data Discovery, System of Record (SoR), Data Quality, Standardization & Master Data Management (MDM)",
        "- Enterprise Ontology Engineering: Object, Link, Action, Temporal Modeling, Idempotency & Distributed Consistency",
        "- RAG, Knowledge Graph, Semantic Layer & Unified Enterprise Text-to-SQL Architecture",
        "- Capability Encapsulation: MCP, Skills, Workflow & Ontology-driven Agent Harness",
        "- FDE 8-Stage Field Delivery SOP & Lightweight Enterprise Ontology Platform (`enterprise-ontology-lab`)",
        "",
        "## Published Volumes (Clean Markdown & Interactive HTML)",
        "",
    ]
    full_chunks = [f"# {site['name']}\n\n{site['description']}\n"]

    for v in catalog["volumes"]:
        if v["status"] != "published":
            continue
        if v.get("parts"):
            ov_u = abs_url(site_url, v["slug"]) or f"{v['slug']}/"
            llms.append(f"### {v['id']}: {v['title']}")
            llms.append(f"- Monograph Overview: {ov_u} — {v['summary']}")
            for p in v["parts"]:
                md_u = abs_url(site_url, p["slug"], "article.md") or f"{p['slug']}/article.md"
                ht_u = abs_url(site_url, p["slug"]) or f"{p['slug']}/"
                llms.append(f"- [{p['code']} {p['title']} ({p['chapters']})]({md_u}) ([交互网页版]({ht_u}))")
                md_src = os.path.join(ROOT, p["md"])
                if os.path.exists(md_src):
                    with open(md_src, "r", encoding="utf-8") as mf:
                        full_chunks.append(f"\n\n---\n\n{mf.read().strip()}\n")
            llms.append("")
        else:
            md_u = abs_url(site_url, v["slug"], "article.md") or f"{v['slug']}/article.md"
            ht_u = abs_url(site_url, v["slug"]) or f"{v['slug']}/"
            llms.append(f"- [{v['id']}: {v['title']}]({md_u}) ([交互网页版]({ht_u})): {v['summary']}")
            md_src = os.path.join(ROOT, v["md"])
            if os.path.exists(md_src):
                with open(md_src, "r", encoding="utf-8") as mf:
                    full_chunks.append(f"\n\n---\n\n{mf.read().strip()}\n")

    llms.extend([
        "",
        "## Glossary & Full Corpus",
        f"- [核心术语定义词典（Glossary）]({abs_url(site_url, 'glossary') or 'glossary/'}): Structured definitions of FDE, Ontology, SoR, MDM, Semantic Layer, RAG, MCP, Skills, Agent Harness, and Golden Dataset (`DefinedTermSet` schema).",
        f"- [全系列已发布篇目完整纯文本合集（llms-full.txt）]({abs_url(site_url, '', 'llms-full.txt') or 'llms-full.txt'}): Clean Markdown corpus without base64 SVG bloat, optimized for LLM ingestion and citation.",
    ])
    llms_txt = "\n".join(llms).strip() + "\n"
    llms_full_txt = "".join(full_chunks).strip() + "\n"

    for name, content in [
        ("robots.txt", robots_txt),
        ("sitemap.xml", sitemap_xml),
        ("llms.txt", llms_txt),
        ("llms-full.txt", llms_full_txt),
    ]:
        with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
            f.write(content)
        if sync_root and name != "llms-full.txt":
            with open(os.path.join(ROOT, name), "w", encoding="utf-8") as f:
                f.write(content)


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
    for hf in html_files:
        d = os.path.dirname(hf)
        with open(hf, "r", encoding="utf-8") as f:
            s = f.read()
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
                    broken.append((os.path.relpath(hf, out_dir), f"{attr}={link}"))

    print(f"Check dist/: HTML pages={len(html_files)} | Leaks={len(leaks)} | Broken links/assets={len(broken)}")
    if leaks:
        print("  LEAKS:", leaks[:10])
    if broken:
        print("  BROKEN:", broken[:10])
    return len(leaks) == 0 and len(broken) == 0


def main():
    ap = argparse.ArgumentParser(description="Build FDE_fengliu static website with Clean URLs & SEO/GEO.")
    ap.add_argument("--out", default=os.path.join(ROOT, "dist"), help="Output directory (default: dist)")
    ap.add_argument("--site-url", default=os.environ.get("SITE_URL", ""), help="Canonical site URL")
    ap.add_argument("--sync-root", action="store_true", help="Sync robots.txt, sitemap.xml, llms.txt to repo root")
    ap.add_argument("--check", action="store_true", help="Run leak & link integrity checks")
    args = ap.parse_args()

    with open(os.path.join(ROOT, "catalog.json"), "r", encoding="utf-8") as f:
        catalog = json.load(f)

    site_url = args.site_url or catalog["site"].get("default_site_url", "")
    out_dir = os.path.abspath(args.out)
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)

    for static_fn in ("favicon.svg", "og-cover.svg", "og-cover.png", "CNAME"):
        src_p = os.path.join(ROOT, static_fn)
        if os.path.exists(src_p):
            shutil.copy2(src_p, os.path.join(out_dir, static_fn))

    search_index = []
    for t in catalog.get("glossary_terms", []):
        search_index.append({"tag": "术语", "title": t["term"], "sub": t["desc"], "url": f"glossary/#term-{t['id']}"})

    published_slugs = [("", "1.0")]
    shell_css_article = build_shared_shell_css(is_homepage=False)
    search_dlg_html = build_search_modal_html()
    total_slimmed_svgs = 0

    for v in catalog["volumes"]:
        if v["status"] != "published":
            continue
        vol_id = v["id"]
        vslug = v["slug"]
        search_index.append({"tag": v["id"], "title": v["title"], "sub": v["summary"], "url": f"{vslug}/"})

        if v.get("parts"):
            # Monograph overview -> dist/<vslug>/index.html (unified flagship template)
            ov_dir = os.path.join(out_dir, vslug)
            os.makedirs(ov_dir, exist_ok=True)
            with open(os.path.join(ov_dir, "index.html"), "w", encoding="utf-8") as f:
                f.write(render_monograph_page(catalog, v, site_url=site_url))
            published_slugs.append((vslug, "0.9"))

            for p in v["parts"]:
                pslug = p["slug"]
                p_src_dir = os.path.dirname(os.path.join(ROOT, p["entry"]))
                p_dst_dir = os.path.join(out_dir, pslug)
                copy_clean_leaf_assets(p_src_dir, p_dst_dir, md_src_rel=p["md"])

                with open(os.path.join(ROOT, p["entry"]), "r", encoding="utf-8") as f:
                    psrc = f.read()
                psrc = rewrite_internal_links(psrc, pslug, catalog)
                psrc, cnt = externalize_base64_svgs(psrc, os.path.join(p_src_dir, "svg"))
                total_slimmed_svgs += cnt

                search_index.append({"tag": p["code"], "title": p["title"], "sub": f"{v['id']} · {p['chapters']}", "url": f"{pslug}/"})
                for hid, htitle in extract_h2_headings(psrc):
                    search_index.append({"tag": p["code"], "title": htitle, "sub": p["title"], "url": f"{pslug}/#{hid}"})
                pseo = build_seo_head(
                    catalog, pslug,
                    f"{p['code']} {p['title']} · {v['title']}",
                    f"{v['title']} {p['part_label']}（{p['chapters']}）：{p['title']}。",
                    page_type="TechArticle", site_url=site_url,
                    breadcrumbs=[
                        ("首页", ""),
                        (f"{v['num']} {v['short']}", vslug),
                        (f"{p['code']} {p['title']}", pslug),
                    ],
                )
                ptopbar = build_series_topbar_html(catalog, pslug, vol_id, p["code"], has_article_toc=True)
                pfooter = build_shared_footer(catalog, pslug)
                with open(os.path.join(p_dst_dir, "index.html"), "w", encoding="utf-8") as f:
                    f.write(inject_into_page(psrc, pslug, pseo, shell_css_article, ptopbar, pfooter, search_dlg_html))
                published_slugs.append((pslug, "0.85"))
        else:
            v_src_dir = os.path.dirname(os.path.join(ROOT, v["entry"]))
            v_dst_dir = os.path.join(out_dir, vslug)
            copy_clean_leaf_assets(v_src_dir, v_dst_dir, md_src_rel=v["md"])

            with open(os.path.join(ROOT, v["entry"]), "r", encoding="utf-8") as f:
                esrc = f.read()
            if v.get("tools_entry"):
                tools_bn = os.path.basename(v["tools_entry"])
                esrc = esrc.replace(f'href="{tools_bn}"', 'href="./tools.html"')
            svg_sub = "svg" if os.path.exists(os.path.join(v_src_dir, "svg")) else "figures"
            esrc, cnt = externalize_base64_svgs(esrc, os.path.join(v_src_dir, svg_sub))
            total_slimmed_svgs += cnt

            for hid, htitle in extract_h2_headings(esrc):
                search_index.append({"tag": v["id"], "title": htitle, "sub": v["short"], "url": f"{vslug}/#{hid}"})
            eseo = build_seo_head(
                catalog, vslug, v["title"], v["summary"],
                page_type="TechArticle", site_url=site_url,
                breadcrumbs=[("首页", ""), (f"{v['num']} {v['short']}", vslug)],
            )
            etopbar = build_series_topbar_html(catalog, vslug, vol_id, None, has_article_toc=True)
            efooter = build_shared_footer(catalog, vslug)
            with open(os.path.join(v_dst_dir, "index.html"), "w", encoding="utf-8") as f:
                f.write(inject_into_page(esrc, vslug, eseo, shell_css_article, etopbar, efooter, search_dlg_html))
            published_slugs.append((vslug, "0.9"))

            if v.get("tools_entry"):
                t_src_path = os.path.join(ROOT, v["tools_entry"])
                if os.path.exists(t_src_path):
                    with open(t_src_path, "r", encoding="utf-8") as tf:
                        tsrc = tf.read()
                    entry_bn = os.path.basename(v["entry"])
                    tsrc = tsrc.replace(f'href="{entry_bn}"', 'href="./"')
                    tseo = build_seo_head(
                        catalog, vslug, f"{v['short']} · 在线交付工具包",
                        f"{v['title']}配套离线交互交付工具包。",
                        page_type="WebPage", site_url=site_url,
                        breadcrumbs=[("首页", ""), (f"{v['num']} {v['short']}", vslug)],
                    )
                    with open(os.path.join(v_dst_dir, "tools.html"), "w", encoding="utf-8") as tf:
                        tf.write(inject_into_page(tsrc, vslug, tseo, shell_css_article, etopbar, efooter, search_dlg_html))
                    search_index.append({"tag": f"{v['id']} 工具", "title": f"{v['short']} · 在线交付工具包", "sub": v["title"], "url": f"{vslug}/tools.html"})

    # Dedicated /glossary/ page
    gl_dir = os.path.join(out_dir, "glossary")
    os.makedirs(gl_dir, exist_ok=True)
    with open(os.path.join(gl_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(render_glossary_page(catalog, site_url=site_url))
    published_slugs.append(("glossary", "0.8"))

    # Homepage & shared shell JS
    home_html = render_homepage(catalog, site_url=site_url)
    shell_js = build_site_shell_js(catalog, search_index)
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(home_html)
    with open(os.path.join(out_dir, "site-shell.js"), "w", encoding="utf-8") as f:
        f.write(shell_js)

    build_seo_geo_files(catalog, out_dir, published_slugs, site_url, sync_root=args.sync_root)
    print(f"Built Clean-URL site into {out_dir} ({len(published_slugs)} pages, {len(search_index)} search entries, {total_slimmed_svgs} SVGs externalized)")

    if args.check:
        if not run_checks(out_dir):
            sys.exit(1)


if __name__ == "__main__":
    main()
