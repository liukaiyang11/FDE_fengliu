#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static Site & Silent SEO/GEO Builder for 风柳骑士 (Fengliu) · FDE_fengliu.

Implements docs/SITE_SPEC.md:
  - Scheme A (Editorial Index) homepage with zero cards & zero AI/crawler UI clutter
  - Unified Light/Dark theme system synced across all pages via localStorage['fengliu-theme']
  - Unified sticky top series bar with volume switcher, ⌘K search, theme toggle, GitHub Star
  - Offline-ready ⌘K site-wide search modal (volumes, parts, H2 headings, glossary terms)
  - Unified 3-column editorial footer (GitHub, Zhihu, sister site JEV_fengliu, silent Busuanzi UV/PV)
  - Silent SEO & GEO infrastructure: canonical, robots, link alternate llms.txt, og-cover.svg,
    JSON-LD (WebSite/Book/TechArticle/BreadcrumbList/DefinedTermSet), robots.txt, sitemap.xml,
    llms.txt, llms-full.txt
  - Strict exclusion of png/, raw/, *.zip, 原始粘贴文本.txt, 原始文稿.md, FDE-01-revised/
"""

import argparse
import datetime
import html
import json
import os
import posixpath
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO_SVG = '<svg viewBox="0 0 40 40" width="26" height="26" aria-hidden="true"><path fill="currentColor" d="M1 4H38L32 12H9ZM9 16H30L24 24H17Z"/><path fill="var(--o)" d="M17 28H32L24 38Z"/></svg>'
LOGO_SVG_SM = '<svg viewBox="0 0 40 40" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M1 4H38L32 12H9ZM9 16H30L24 24H17Z"/><path fill="var(--o)" d="M17 28H32L24 38Z"/></svg>'
GH_ICON = '<svg width="15" height="15" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>'

FORBIDDEN_EXTS = (".zip", ".png")
FORBIDDEN_NAMES = {"原始粘贴文本.txt", "原始文稿.md", ".DS_Store"}

THEME_INIT_SCRIPT = (
    "<script>(function(){try{var t=localStorage.getItem('fengliu-theme');"
    "if(!t&&matchMedia('(prefers-color-scheme:dark)').matches)t='dark';"
    "if(t==='dark')document.documentElement.setAttribute('data-theme','dark');"
    "}catch(e){}})();</script>"
)


def rel_url(from_page_rel, target_rel):
    from_dir = posixpath.dirname(from_page_rel) or "."
    return posixpath.relpath(target_rel, from_dir)


def abs_url(site_url, rel_path):
    if not site_url:
        return ""
    base = site_url.rstrip("/") + "/"
    if rel_path in ("", "index.html"):
        return base
    return base + rel_path.lstrip("/")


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


def build_seo_head(catalog, page_rel, title, desc, page_type="TechArticle", site_url="", breadcrumbs=None, include_glossary_ld=False):
    site = catalog["site"]
    fav_href = rel_url(page_rel, "favicon.svg")
    canon = abs_url(site_url, page_rel)
    og_img = abs_url(site_url, "og-cover.svg")
    llms_url = abs_url(site_url, "llms.txt")
    llms_full_url = abs_url(site_url, "llms-full.txt")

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
        for pos, (bname, brel) in enumerate(breadcrumbs, 1):
            item = {"@type": "ListItem", "position": pos, "name": bname}
            babs = abs_url(site_url, brel)
            if babs:
                item["item"] = babs
            bc_items.append(item)
        graph.append({"@type": "BreadcrumbList", "itemListElement": bc_items})

    if include_glossary_ld and catalog.get("glossary_terms"):
        graph.append({
            "@type": "DefinedTermSet",
            "name": "FDE 企业级 AI 交付实战核心术语集",
            "hasDefinedTerm": [
                {"@type": "DefinedTerm", "name": t["term"], "description": t["desc"]}
                for t in catalog["glossary_terms"]
            ],
        })

    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    tags.append(f'<script type="application/ld+json">{ld}</script>')
    return "\n".join(tags)


def build_shared_footer(catalog, current_rel):
    """Unified 3-column editorial footer (strictly zero AI/crawler UI links)."""
    site = catalog["site"]
    today = datetime.date.today().isoformat()

    vol_links = []
    for v in catalog["volumes"]:
        if v["status"] == "published":
            href = rel_url(current_rel, v["entry"])
            suffix = "（六册专刊）" if v.get("parts") else ""
            vol_links.append(f'<li><a href="{html.escape(href)}">{v["num"]} · {html.escape(v["short"])}{suffix}</a></li>')

    sister_links = []
    for s in site.get("sister_sites", []):
        sister_links.append(
            f'<li><a href="{html.escape(s["url"])}" target="_blank" rel="noopener">{html.escape(s["title"])} ↗</a></li>'
        )

    return f"""
<footer class="fl-footer" role="contentinfo">
  <div class="fl-f-in">
    <div class="fl-f-grid">
      <div>
        <div class="fl-f-brand">{LOGO_SVG}<span>{html.escape(site['brand'])} · Knowledge Visualization</span></div>
        <p class="fl-f-desc"><strong>{html.escape(site['headline'])}</strong> 是一个完全开放的交互式知识可视化工程专著，欢迎自由阅读、离线收藏与开源共建。</p>
        <div class="fl-f-social">
          <a href="{html.escape(site['github_url'])}" target="_blank" rel="noopener">{GH_ICON}<span>GitHub 开源仓库</span></a>
          <a href="{html.escape(site['zhihu_url'])}" target="_blank" rel="noopener">知乎主页（风柳骑士）↗</a>
        </div>
      </div>
      <div class="fl-f-col">
        <h4>已发布卷目</h4>
        <ul>{"".join(vol_links)}</ul>
      </div>
      <div class="fl-f-col">
        <h4>开源共建与兄弟专著</h4>
        <ul>
          <li><a href="{html.escape(site['github_url'])}" target="_blank" rel="noopener">给本项目点个 Star ★</a></li>
          <li><a href="{html.escape(site['github_url'])}/issues" target="_blank" rel="noopener">提交勘误与建议（Issues）↗</a></li>
          {"".join(sister_links)}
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
    <span class="fl-s-ico" aria-hidden="true">🔍</span>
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
    """Unified dark/light theme tokens, SINGLE-LAYER light/dark header, search modal, and 3-column footer CSS."""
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
aside nav{top:82px!important;max-height:calc(100dvh - 102px)!important}
@media(max-width:1020px){body>aside{top:61px!important}}
@media(max-width:640px){body>aside{top:57px!important}}
@media print{.fl-hdr,.fl-footer,.fl-search-dlg{display:none!important}}
"""
    return f"""
<style id="fl-shell-css">
{extra_article_overrides}
header.fl-hdr{{position:sticky;top:0;z-index:30;background:var(--p);color:var(--n);border-bottom:1px solid var(--line);font:500 13.5px/1 "PingFang SC","Microsoft YaHei",sans-serif}}
header.fl-hdr>div.fl-hdr-in{{width:min(1140px,93%);margin:auto;height:60px;display:flex;align-items:center;justify-content:space-between;gap:12px}}
.fl-home{{display:inline-flex;align-items:center;gap:9px;color:var(--n);font-weight:700;text-decoration:none;white-space:nowrap;flex:none;font-size:17px}}
.fl-home:hover{{color:var(--o)}}
.fl-badge{{font:700 11px "PingFang SC",sans-serif;padding:3px 7px;border-radius:3px;background:var(--wash);border:1px solid var(--line);color:var(--g);letter-spacing:.4px}}
.fl-nav{{display:flex;align-items:center;gap:2px;min-width:0}}
.fl-link{{display:inline-flex;align-items:center;height:60px;padding:0 10px;color:var(--g);text-decoration:none;border-bottom:2.5px solid transparent;white-space:nowrap;background:none;border-top:0;border-left:0;border-right:0;font:inherit;cursor:pointer}}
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
header.fl-hdr #reading{{height:2.5px;background:var(--o);position:absolute;bottom:-1px;left:0;width:0;pointer-events:none}}

/* ⌘K Search Dialog */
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

/* Unified 3-column Brand Footer */
.fl-footer{{margin-top:56px;border-top:2px solid var(--n);background:var(--wash);color:var(--n);font:14px/1.75 "PingFang SC","Microsoft YaHei",sans-serif}}
.fl-f-in{{width:min(1140px,93%);margin:auto;padding:42px 0 28px}}
.fl-f-grid{{display:grid;grid-template-columns:1.5fr 1fr 1fr;gap:36px;padding-bottom:28px;border-bottom:1px solid var(--line)}}
.fl-f-brand{{display:flex;align-items:center;gap:10px;font-weight:700;font-size:17px;margin-bottom:12px}}
.fl-f-desc{{margin:0 0 16px;color:var(--g);font-size:14px;line-height:1.75;max-width:420px}}
.fl-f-social{{display:flex;flex-wrap:wrap;gap:10px}}
.fl-f-social a{{display:inline-flex;align-items:center;gap:6px;padding:6px 12px;border:1px solid var(--line);background:var(--p);color:var(--n);font-size:13px;font-weight:600;border-radius:4px;text-decoration:none}}
.fl-f-social a:hover{{border-color:var(--o);color:var(--o)}}
.fl-f-col h4{{margin:0 0 12px;font-size:13.5px;letter-spacing:1.2px;color:var(--n);font-weight:700}}
.fl-f-col ul{{list-style:none;margin:0;padding:0}}
.fl-f-col li{{margin:6px 0}}
.fl-f-col a{{color:var(--g);text-decoration:none;border:0}}
.fl-f-col a:hover{{color:var(--o)}}
.fl-f-bot{{padding-top:18px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px;font-size:13px;color:var(--g)}}
.fl-f-bot a{{color:var(--n);font-weight:600;text-decoration:none;border:0}}
.fl-f-bot a:hover{{color:var(--o)}}

@media(max-width:1020px){{
  .fl-nav{{display:none}}
  .fl-mob-btn{{display:inline-flex}}
  header.fl-hdr #toc{{display:inline-flex}}
  .fl-btn .lbl,.fl-btn kbd{{display:none}}
  .fl-f-grid{{grid-template-columns:1fr;gap:24px}}
}}
@media(max-width:640px){{
  header.fl-hdr>div.fl-hdr-in{{height:56px;gap:6px}}
  .fl-home{{font-size:15.5px;gap:6px}}
  .fl-badge,.fl-star-cnt{{display:none}}
  .fl-actions{{gap:5px}}
  .fl-btn{{padding:0 7px;height:30px;font-size:12px}}
}}
</style>
"""


def build_series_topbar_html(catalog, current_rel, active_vol_id, active_part_code=None, has_article_toc=False):
    site = catalog["site"]
    home_href = rel_url(current_rel, "index.html")
    nav_items = []
    mob_items = [f'<a href="{html.escape(home_href)}">全系列首页（01–08）</a>']

    for v in catalog["volumes"]:
        vid = v["id"]
        num = v["num"]
        is_act = (vid == active_vol_id)
        if v["status"] != "published":
            nav_items.append(f'<span class="fl-soon" title="{html.escape(v["title"])}（筹备中）">{num}</span>')
            continue

        href = rel_url(current_rel, v["entry"])
        if v.get("parts"):
            part_links = [
                f'<a href="{html.escape(href)}" class="{"on" if is_act and not active_part_code else ""}"><strong>{num} · 专刊总览</strong><span>全六册入口</span></a>'
            ]
            mob_items.append(f'<a href="{html.escape(href)}"><strong>{num} · {html.escape(v["short"])}（总览）</strong></a>')
            for p in v["parts"]:
                phref = rel_url(current_rel, p["entry"])
                pon = "on" if (is_act and active_part_code == p["code"]) else ""
                part_links.append(
                    f'<a href="{html.escape(phref)}" class="{pon}"><strong>{p["code"]}</strong><span>{html.escape(p["title"])}</span></a>'
                )
                mob_items.append(f'<a class="sub {pon}" href="{html.escape(phref)}">{p["code"]} {html.escape(p["title"])}</a>')
            nav_items.append(
                f'<div class="fl-dd {"on" if is_act else ""}">'
                f'<button type="button" class="fl-link fl-dd-btn {"on" if is_act else ""}" aria-expanded="false">{num} {html.escape(v["short"])} ▾</button>'
                f'<div class="fl-menu">{"".join(part_links)}</div>'
                f'</div>'
            )
        else:
            nav_items.append(
                f'<a class="fl-link {"on" if is_act else ""}" href="{html.escape(href)}" title="{html.escape(v["title"])}">{num} {html.escape(v["short"])}</a>'
            )
            mob_items.append(f'<a class="{"on" if is_act else ""}" href="{html.escape(href)}">{num} · {html.escape(v["short"])}</a>')

    toc_btn = '<button type="button" id="toc" class="fl-btn" aria-expanded="false">目录 ☰</button>' if has_article_toc else ""
    reading_bar = '<i id="reading"></i>' if has_article_toc else ""

    return f"""
<header class="fl-hdr" role="banner">
  <div class="fl-hdr-in">
    <a class="fl-home" href="{html.escape(home_href)}">{LOGO_SVG}<span>{html.escape(site['brand'])}</span><span class="fl-badge">{html.escape(site.get('badge', 'FDE 专著'))}</span></a>
    <div class="fl-nav" role="navigation" aria-label="FDE 全系列导航">{"".join(nav_items)}</div>
    <div class="fl-actions">
      <button type="button" class="fl-btn" id="fl-open-search" aria-label="全站检索"><span aria-hidden="true">🔍</span><span class="lbl">检索</span><kbd>⌘K</kbd></button>
      <button type="button" class="fl-btn ico" id="fl-theme-btn" aria-label="切换亮暗主题" title="切换暗色护眼模式">🌙</button>
      <a class="fl-btn" href="{html.escape(site['github_url'])}" target="_blank" rel="noopener" title="在 GitHub 上给本项目点个 Star">{GH_ICON}<span class="lbl">Star</span><span class="fl-star-cnt" id="fl-gh-stars">★</span></a>
      <button type="button" class="fl-btn fl-mob-btn" id="fl-mob-btn" aria-expanded="false">篇目 ▾</button>
      {toc_btn}
    </div>
  </div>
  <div class="fl-mob-menu" id="fl-mob-menu">{"".join(mob_items)}</div>
  {reading_bar}
</header>
"""


def build_site_shell_js(catalog, search_index):
    """Generate shared site-shell.js (theme toggle, ⌘K search, GitHub Star count, mobile switcher, Busuanzi)."""
    repo = catalog["site"]["github_repo"]
    idx_json = json.dumps(search_index, ensure_ascii=False)
    return f"""/* 风柳骑士 · FDE_fengliu Unified Shell Script */
(function(){{
  const SEARCH_INDEX = {idx_json};
  const REPO = {json.dumps(repo)};
  const rootPrefix = document.documentElement.getAttribute('data-root') || './';

  // 1. Light / Dark Theme Toggle
  const tBtn = document.getElementById('fl-theme-btn');
  function applyTheme(theme){{
    if(theme === 'dark'){{
      document.documentElement.setAttribute('data-theme','dark');
      if(tBtn){{ tBtn.textContent='☀️'; tBtn.title='切换亮色暖纸模式'; tBtn.setAttribute('aria-pressed','true'); }}
    }} else {{
      document.documentElement.removeAttribute('data-theme');
      if(tBtn){{ tBtn.textContent='🌙'; tBtn.title='切换暗色护眼模式'; tBtn.setAttribute('aria-pressed','false'); }}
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

  // 2. Mobile Nav & Monograph Dropdown
  const mobBtn = document.getElementById('fl-mob-btn'), mobMenu = document.getElementById('fl-mob-menu');
  if(mobBtn && mobMenu){{
    mobBtn.onclick = () => {{
      const o = mobMenu.classList.toggle('open');
      mobBtn.setAttribute('aria-expanded', String(o));
      mobBtn.textContent = o ? '收起 ▴' : '篇目 ▾';
    }};
  }}
  document.querySelectorAll('.fl-dd-btn').forEach(b => {{
    b.onclick = e => {{
      e.stopPropagation();
      const dd = b.closest('.fl-dd');
      const o = dd.classList.toggle('open');
      b.setAttribute('aria-expanded', String(o));
    }};
  }});
  document.addEventListener('click', () => {{
    document.querySelectorAll('.fl-dd.open').forEach(d => d.classList.remove('open'));
  }});

  // 3. GitHub Star Count (cached 10min, silent fallback to ★)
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

  // 4. ⌘K / Ctrl+K Site-wide Search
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

  // 5. Silent Busuanzi UV/PV counter (only over http/https; stays hidden if blocked)
  if(location.protocol.startsWith('http') && document.getElementById('busuanzi_container_site_uv')){{
    const s = document.createElement('script');
    s.async = true;
    s.src = 'https://busuanzi.ibruce.info/busuanzi/2.3/busuanzi.pure.mini.js';
    document.head.appendChild(s);
  }}
}})();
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
        catalog,
        "index.html",
        site["name"],
        site["description"],
        page_type="WebSite",
        site_url=site_url,
        include_glossary_ld=True,
    )
    shell_css = build_shared_shell_css(is_homepage=True)
    topbar = build_series_topbar_html(catalog, "index.html", active_vol_id=None)
    footer = build_shared_footer(catalog, "index.html")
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

        if v.get("parts"):
            sub_items = []
            for p in v["parts"]:
                sub_items.append(
                    f'<a class="sub-item" href="{html.escape(p["entry"])}">'
                    f'<span class="sn">{html.escape(p["code"])}</span>'
                    f'<span class="st">{html.escape(p["title"])}</span>'
                    f'<span class="sm">{html.escape(p["chapters"])} · {p["svg_count"]} 图</span>'
                    f'</a>'
                )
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
                f'<h3 class="vol-title"><a href="{html.escape(v["entry"])}">{html.escape(v["title"])}</a>'
                f'<span class="vol-tag">{html.escape(v.get("badge", "专刊"))}</span></h3>'
                f'<p class="vol-desc">{html.escape(v["summary"])}</p>'
                f'</div>'
                f'<div class="vol-meta"><b>{len(v["parts"])} 分册 · {v.get("chapter_count", 18)} 章</b><br>{v["svg_count"]} 幅矢量图 · {v["tool_count"]} 个实验</div>'
                f'<button class="vol-act" id="toggle-{v["id"]}" type="button" aria-expanded="true">收起分册 ↑</button>'
                f'</div>'
                f'<div class="sub-drawer" id="drawer-{v["id"]}">'
                f'<div class="sub-bar">'
                f'<span>第四篇内置 {len(v["parts"])} 个独立分册与 1 个配套实战工程</span>'
                f'<a href="{html.escape(v["entry"])}">进入第四篇专刊总览页 ↗</a>'
                f'</div>'
                f'<div class="sub-grid">{"".join(sub_items)}</div>'
                f'{lab_html}'
                f'</div>'
                f'</li>'
            )
        else:
            rows_html.append(
                f'<li class="vol-row live">'
                f'<a class="vol-main" href="{html.escape(v["entry"])}">'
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
  --n:#172B3A;
  --p:#F5F4EF;
  --o:#D96C37;
  --g:#56616C;
  --surface:#FAF9F6;
  --line:#172b3a2b;
  --wash:#172b3a08;
  --serif:"Songti SC",STSong,"Noto Serif CJK SC",Georgia,serif;
  --sans:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",-apple-system,sans-serif;
  --mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
  color-scheme:light;
}}
[data-theme="dark"]{{
  --n:#E8E6DF;
  --p:#0F141B;
  --o:#E8824D;
  --g:#98A4B3;
  --surface:#161E28;
  --line:rgba(232,230,223,.15);
  --wash:rgba(232,230,223,.05);
  color-scheme:dark;
}}
body{{margin:0;background:var(--p);color:var(--n);font:16px/1.75 var(--sans);font-variant-numeric:tabular-nums;-webkit-font-smoothing:antialiased}}
a{{color:inherit;text-decoration:none}}
button{{font:inherit;color:inherit;background:none;border:0;cursor:pointer;padding:0}}
.wrap{{width:min(1080px,90%);margin:auto}}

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
    <div><strong>0{pub_count}<i>/0{total_count}</i></strong><span>已发布篇目（第四篇含 {p4_parts} 分册）</span></div>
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
const btn=document.getElementById('toggle-FDE-04'), dr=document.getElementById('drawer-FDE-04');
if(btn&&dr){{
  btn.onclick=()=>{{
    const open=dr.style.display!=='none';
    dr.style.display=open?'none':'block';
    btn.textContent=open?'展开 6 册 ↓':'收起分册 ↑';
    btn.setAttribute('aria-expanded',String(!open));
  }};
}}
</script>
<script src="site-shell.js"></script>
</body>
</html>
"""


def inject_into_page(src_html, page_rel, seo_head, shell_css, topbar_html, footer_html, search_dlg_html):
    depth = page_rel.count("/")
    root_prefix = "../" * depth if depth > 0 else "./"
    shell_js_src = rel_url(page_rel, "site-shell.js")

    out = re.sub(r"<html\b([^>]*)>", lambda m: f'<html{m.group(1)} data-root="{root_prefix}">', src_html, count=1, flags=re.I)
    if "</head>" in out:
        out = out.replace("</head>", f"\n{seo_head}\n{shell_css}\n</head>", 1)
    # Replace original <header>...</header> with unified single-layer header (no double-stacked bars!)
    if re.search(r"<header\b[^>]*>.*?</header>", out, flags=re.S | re.I):
        out = re.sub(r"<header\b[^>]*>.*?</header>", lambda _: topbar_html.strip(), out, count=1, flags=re.S | re.I)
    else:
        out = re.sub(r"(<body[^>]*>)", r"\1\n" + topbar_html, out, count=1, flags=re.I)
    # Remove legacy simple <footer> inside page if present, replaced by unified 3-column brand footer
    out = re.sub(r"<footer\b[^>]*>.*?</footer>", "", out, flags=re.S | re.I)
    if "</body>" in out:
        out = out.replace(
            "</body>",
            f'\n{footer_html}\n{search_dlg_html}\n<script src="{html.escape(shell_js_src)}"></script>\n</body>',
            1,
        )
    return out


def copy_clean_volume_assets(src_dir, dst_dir):
    for root, dirs, files in os.walk(src_dir):
        dirs[:] = [d for d in dirs if d not in ("png", "raw", "__pycache__")]
        rel_root = os.path.relpath(root, src_dir)
        target_root = dst_dir if rel_root == "." else os.path.join(dst_dir, rel_root)
        os.makedirs(target_root, exist_ok=True)
        for fn in files:
            if fn in FORBIDDEN_NAMES or fn.endswith(FORBIDDEN_EXTS) or fn.endswith(".html"):
                continue
            shutil.copy2(os.path.join(root, fn), os.path.join(target_root, fn))


def build_seo_geo_files(catalog, out_dir, published_pages, site_url):
    site = catalog["site"]
    today = datetime.date.today().isoformat()

    # 1. robots.txt (aligned with JEV_fengliu full AI crawler allowlist)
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
        robots_lines.extend(["", f"Sitemap: {abs_url(site_url, 'sitemap.xml')}"])
    with open(os.path.join(out_dir, "robots.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(robots_lines) + "\n")

    # 2. sitemap.xml
    url_nodes = []
    for rel_p, prio in published_pages:
        loc = abs_url(site_url, rel_p) if site_url else rel_p
        url_nodes.append(
            f"  <url>\n    <loc>{html.escape(loc)}</loc>\n    <lastmod>{today}</lastmod>\n    <priority>{prio}</priority>\n  </url>"
        )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(url_nodes)
        + "\n</urlset>\n"
    )
    with open(os.path.join(out_dir, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(sitemap)

    # 3. llms.txt & llms-full.txt (structured like JEV_fengliu)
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
            ov_u = abs_url(site_url, v["entry"]) or v["entry"]
            llms.append(f"### {v['id']}: {v['title']}")
            llms.append(f"- Monograph Overview: {ov_u} — {v['summary']}")
            for p in v["parts"]:
                md_u = abs_url(site_url, p["md"]) or p["md"]
                ht_u = abs_url(site_url, p["entry"]) or p["entry"]
                llms.append(f"- [{p['code']} {p['title']} ({p['chapters']})]({md_u}) ([交互网页版]({ht_u}))")
                md_src = os.path.join(ROOT, p["md"])
                if os.path.exists(md_src):
                    with open(md_src, "r", encoding="utf-8") as mf:
                        full_chunks.append(f"\n\n---\n\n{mf.read().strip()}\n")
            llms.append("")
        else:
            md_u = abs_url(site_url, v["md"]) or v["md"]
            ht_u = abs_url(site_url, v["entry"]) or v["entry"]
            llms.append(f"- [{v['id']}: {v['title']}]({md_u}) ([交互网页版]({ht_u})): {v['summary']}")
            md_src = os.path.join(ROOT, v["md"])
            if os.path.exists(md_src):
                with open(md_src, "r", encoding="utf-8") as mf:
                    full_chunks.append(f"\n\n---\n\n{mf.read().strip()}\n")

    if catalog.get("glossary_terms"):
        llms.append("")
        llms.append("## Core Glossary")
        for t in catalog["glossary_terms"]:
            llms.append(f"- **{t['term']}**: {t['desc']}")

    llms.extend([
        "",
        "## Full Corpus",
        f"- [全系列已发布篇目完整纯文本合集（llms-full.txt）]({abs_url(site_url, 'llms-full.txt') or 'llms-full.txt'}): Clean Markdown corpus without base64 SVG bloat, optimized for LLM ingestion and citation.",
    ])

    with open(os.path.join(out_dir, "llms.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(llms).strip() + "\n")
    with open(os.path.join(out_dir, "llms-full.txt"), "w", encoding="utf-8") as f:
        f.write("".join(full_chunks).strip() + "\n")


def run_checks(out_dir):
    leaks = []
    html_files = []
    for root, dirs, files in os.walk(out_dir):
        for d in dirs:
            if d in ("png", "raw", "FDE-01-revised"):
                leaks.append(os.path.relpath(os.path.join(root, d), out_dir))
        for fn in files:
            rel = os.path.relpath(os.path.join(root, fn), out_dir)
            if fn.endswith(FORBIDDEN_EXTS) or fn in FORBIDDEN_NAMES:
                leaks.append(rel)
            if fn.endswith(".html"):
                html_files.append(os.path.join(root, fn))

    broken = []
    for hf in html_files:
        d = os.path.dirname(hf)
        with open(hf, "r", encoding="utf-8") as f:
            s = f.read()
        for href in re.findall(r'href="([^"]+)"', s):
            if href.startswith(("#", "http://", "https://", "mailto:", "javascript:", "data:")):
                continue
            target = os.path.normpath(os.path.join(d, href.split("#")[0]))
            if not os.path.exists(target):
                broken.append((os.path.relpath(hf, out_dir), href))

    print(f"Check dist/: HTML pages={len(html_files)} | Leaks={len(leaks)} | Broken links={len(broken)}")
    if leaks:
        print("  LEAKS:", leaks[:10])
    if broken:
        print("  BROKEN:", broken[:10])
    return len(leaks) == 0 and len(broken) == 0


def main():
    ap = argparse.ArgumentParser(description="Build FDE_fengliu static website with silent SEO/GEO.")
    ap.add_argument("--out", default=os.path.join(ROOT, "dist"), help="Output directory (default: dist)")
    ap.add_argument("--site-url", default=os.environ.get("SITE_URL", ""), help="Canonical site URL")
    ap.add_argument("--sync-root-index", action="store_true", help="Also write root index.html & site-shell.js")
    ap.add_argument("--check", action="store_true", help="Run leak & link integrity checks")
    args = ap.parse_args()

    with open(os.path.join(ROOT, "catalog.json"), "r", encoding="utf-8") as f:
        catalog = json.load(f)

    site_url = args.site_url or catalog["site"].get("default_site_url", "")
    out_dir = os.path.abspath(args.out)
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)

    # Copy root static assets
    for static_fn in ("favicon.svg", "og-cover.svg", "CNAME"):
        src_p = os.path.join(ROOT, static_fn)
        if os.path.exists(src_p):
            shutil.copy2(src_p, os.path.join(out_dir, static_fn))

    search_index = []
    # Seed search index with glossary terms
    for t in catalog.get("glossary_terms", []):
        search_index.append({"tag": "术语", "title": t["term"], "sub": t["desc"], "url": "FDE-04/index.html"})

    published_pages = [("index.html", "1.0")]
    shell_css_article = build_shared_shell_css(is_homepage=False)
    search_dlg_html = build_search_modal_html()

    # Build published volume pages and populate search index
    for v in catalog["volumes"]:
        if v["status"] != "published":
            continue
        vol_id = v["id"]
        copy_clean_volume_assets(os.path.join(ROOT, vol_id), os.path.join(out_dir, vol_id))
        search_index.append({"tag": v["id"], "title": v["title"], "sub": v["summary"], "url": v["entry"]})

        if v.get("parts"):
            ov_rel = v["entry"]
            with open(os.path.join(ROOT, ov_rel), "r", encoding="utf-8") as f:
                src_html = f.read()
            seo = build_seo_head(
                catalog, ov_rel, f"{v['title']} · 总览目录", v["summary"],
                page_type="Book", site_url=site_url,
                breadcrumbs=[("首页", "index.html"), (f"{v['num']} {v['short']}", ov_rel)],
            )
            topbar = build_series_topbar_html(catalog, ov_rel, vol_id, None, has_article_toc=False)
            footer = build_shared_footer(catalog, ov_rel)
            with open(os.path.join(out_dir, ov_rel), "w", encoding="utf-8") as f:
                f.write(inject_into_page(src_html, ov_rel, seo, shell_css_article, topbar, footer, search_dlg_html))
            published_pages.append((ov_rel, "0.9"))

            for p in v["parts"]:
                prel = p["entry"]
                with open(os.path.join(ROOT, prel), "r", encoding="utf-8") as f:
                    psrc = f.read()
                search_index.append({"tag": p["code"], "title": p["title"], "sub": f"{v['id']} · {p['chapters']}", "url": prel})
                for hid, htitle in extract_h2_headings(psrc):
                    search_index.append({"tag": p["code"], "title": htitle, "sub": p["title"], "url": f"{prel}#{hid}"})
                pseo = build_seo_head(
                    catalog, prel,
                    f"{p['code']} {p['title']} · {v['title']}",
                    f"{v['title']} {p['part_label']}（{p['chapters']}）：{p['title']}。",
                    page_type="TechArticle", site_url=site_url,
                    breadcrumbs=[
                        ("首页", "index.html"),
                        (f"{v['num']} {v['short']}", ov_rel),
                        (f"{p['code']} {p['title']}", prel),
                    ],
                )
                ptopbar = build_series_topbar_html(catalog, prel, vol_id, p["code"], has_article_toc=True)
                pfooter = build_shared_footer(catalog, prel)
                out_p = os.path.join(out_dir, prel)
                os.makedirs(os.path.dirname(out_p), exist_ok=True)
                with open(out_p, "w", encoding="utf-8") as f:
                    f.write(inject_into_page(psrc, prel, pseo, shell_css_article, ptopbar, pfooter, search_dlg_html))
                published_pages.append((prel, "0.85"))
        else:
            erel = v["entry"]
            with open(os.path.join(ROOT, erel), "r", encoding="utf-8") as f:
                esrc = f.read()
            for hid, htitle in extract_h2_headings(esrc):
                search_index.append({"tag": v["id"], "title": htitle, "sub": v["short"], "url": f"{erel}#{hid}"})
            eseo = build_seo_head(
                catalog, erel, v["title"], v["summary"],
                page_type="TechArticle", site_url=site_url,
                breadcrumbs=[("首页", "index.html"), (f"{v['num']} {v['short']}", erel)],
            )
            etopbar = build_series_topbar_html(catalog, erel, vol_id, None, has_article_toc=True)
            efooter = build_shared_footer(catalog, erel)
            with open(os.path.join(out_dir, erel), "w", encoding="utf-8") as f:
                f.write(inject_into_page(esrc, erel, eseo, shell_css_article, etopbar, efooter, search_dlg_html))
            published_pages.append((erel, "0.9"))

    # Write homepage & shared shell script
    home_html = render_homepage(catalog, site_url=site_url)
    shell_js = build_site_shell_js(catalog, search_index)
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(home_html)
    with open(os.path.join(out_dir, "site-shell.js"), "w", encoding="utf-8") as f:
        f.write(shell_js)
    if args.sync_root_index:
        with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
            f.write(home_html)
        with open(os.path.join(ROOT, "site-shell.js"), "w", encoding="utf-8") as f:
            f.write(shell_js)

    build_seo_geo_files(catalog, out_dir, published_pages, site_url)
    print(f"Built site into {out_dir} ({len(published_pages)} HTML pages, {len(search_index)} search entries)")

    if args.check:
        if not run_checks(out_dir):
            sys.exit(1)


if __name__ == "__main__":
    main()
