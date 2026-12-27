#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static Site & Silent SEO/GEO Builder for 风柳骑士 · FDE 企业级 AI 交付实战.

Reads catalog.json and generates a clean, self-contained deployable site in dist/:
  - Scheme A (Editorial Index) homepage with zero AI/crawler UI clutter
  - Unified sticky top series switcher bar injected into every published article/part page
  - Silent SEO & GEO infrastructure: JSON-LD, OpenGraph, canonical, robots.txt, sitemap.xml, llms.txt, llms-full.txt
  - Strict exclusion of png/, raw/, *.zip, 原始粘贴文本.txt, and FDE-01-revised/
  - Built-in link integrity and leak check (--check)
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
LOGO_SVG = '<svg viewBox="0 0 40 40" width="28" height="28" aria-hidden="true"><path fill="#172B3A" d="M1 4H38L32 12H9ZM9 16H30L24 24H17Z"/><path fill="#D96C37" d="M17 28H32L24 38Z"/></svg>'
LOGO_SVG_DARK = '<svg viewBox="0 0 40 40" width="20" height="20" aria-hidden="true"><path fill="#F5F4EF" d="M1 4H38L32 12H9ZM9 16H30L24 24H17Z"/><path fill="#D96C37" d="M17 28H32L24 38Z"/></svg>'

FORBIDDEN_EXTS = (".zip", ".png")
FORBIDDEN_NAMES = {"原始粘贴文本.txt", "原始文稿.md", ".DS_Store"}


def rel_url(from_page_rel, target_rel):
    """Compute clean relative URL from one HTML page (posix path) to another."""
    from_dir = posixpath.dirname(from_page_rel) or "."
    return posixpath.relpath(target_rel, from_dir)


def abs_url(site_url, rel_path):
    if not site_url:
        return ""
    base = site_url.rstrip("/") + "/"
    if rel_path in ("", "index.html"):
        return base
    return base + rel_path.lstrip("/")


def build_seo_head(site, page_rel, title, desc, page_type="TechArticle", site_url="", breadcrumbs=None):
    """Build silent SEO/GEO meta tags, favicon, OpenGraph, and JSON-LD (invisible in UI)."""
    fav_href = rel_url(page_rel, "favicon.svg")
    canon = abs_url(site_url, page_rel)
    tags = [
        f'<link rel="icon" type="image/svg+xml" href="{html.escape(fav_href)}">',
        f'<meta name="description" content="{html.escape(desc)}">',
        f'<meta name="author" content="{html.escape(site["author"])}">',
        f'<meta property="og:site_name" content="{html.escape(site["name"])}">',
        f'<meta property="og:type" content="{"website" if page_type == "WebSite" else "article"}">',
        f'<meta property="og:title" content="{html.escape(title)}">',
        f'<meta property="og:description" content="{html.escape(desc)}">',
    ]
    if canon:
        tags.append(f'<link rel="canonical" href="{html.escape(canon)}">')
        tags.append(f'<meta property="og:url" content="{html.escape(canon)}">')

    today = datetime.date.today().isoformat()
    graph = []
    if page_type == "WebSite":
        obj = {
            "@type": "WebSite",
            "name": site["name"],
            "description": desc,
            "inLanguage": site["language"],
            "author": {"@type": "Person", "name": site["author"]},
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
            "author": {"@type": "Person", "name": site["author"]},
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

    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    tags.append(f'<script type="application/ld+json">{ld}</script>')
    return "\n".join(tags)


def build_series_topbar(catalog, current_rel, active_vol_id, active_part_code=None):
    """Build the sticky global series switcher bar injected into all article/monograph pages."""
    home_href = rel_url(current_rel, "index.html")
    nav_items = []
    mob_items = [f'<a href="{html.escape(home_href)}">全系列首页（01–08）</a>']

    for v in catalog["volumes"]:
        vid = v["id"]
        num = v["num"]
        is_act = (vid == active_vol_id)
        if v["status"] != "published":
            nav_items.append(f'<span class="fsb-soon" title="{html.escape(v["title"])}（筹备中）">{num}</span>')
            continue

        href = rel_url(current_rel, v["entry"])
        if v.get("parts"):
            # Monograph with dropdown parts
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
                f'<div class="fsb-dd {"on" if is_act else ""}">'
                f'<button type="button" class="fsb-link fsb-dd-btn {"on" if is_act else ""}" aria-expanded="false">{num} {html.escape(v["short"])} ▾</button>'
                f'<div class="fsb-menu">{"".join(part_links)}</div>'
                f'</div>'
            )
        else:
            nav_items.append(
                f'<a class="fsb-link {"on" if is_act else ""}" href="{html.escape(href)}" title="{html.escape(v["title"])}">{num} {html.escape(v["short"])}</a>'
            )
            mob_items.append(f'<a class="{"on" if is_act else ""}" href="{html.escape(href)}">{num} · {html.escape(v["short"])}</a>')

    css = """
<style id="fde-series-bar-css">
:root{scroll-padding-top:124px}
.fsb{position:sticky;top:0;z-index:30;background:#172B3A;color:#F5F4EF;border-bottom:1px solid #F5F4EF24;font:500 13px/1 "PingFang SC","Microsoft YaHei",sans-serif}
.fsb-in{width:min(1140px,93%);margin:auto;height:40px;display:flex;align-items:center;justify-content:space-between;gap:14px}
.fsb-home{display:inline-flex;align-items:center;gap:8px;color:#F5F4EF;font-weight:700;text-decoration:none;white-space:nowrap;flex:none}
.fsb-home:hover{color:#D96C37}
.fsb-nav{display:flex;align-items:center;gap:4px;min-width:0}
.fsb-link{display:inline-flex;align-items:center;height:40px;padding:0 10px;color:#F5F4EFCC;text-decoration:none;border-bottom:2px solid transparent;white-space:nowrap;background:none;border-top:0;border-left:0;border-right:0;font:inherit;cursor:pointer}
.fsb-link:hover,.fsb-link.on{color:#F5F4EF;border-bottom-color:#D96C37}
.fsb-link.on{font-weight:700}
.fsb-soon{padding:0 7px;color:#F5F4EF4D;font:600 12px Arial;cursor:default}
.fsb-dd{position:relative}
.fsb-menu{display:none;position:absolute;right:0;top:40px;min-width:296px;background:#172B3A;border:1px solid #F5F4EF2E;box-shadow:0 10px 28px #00000044;padding:6px 0;z-index:40}
.fsb-dd:hover .fsb-menu,.fsb-dd.open .fsb-menu{display:block}
.fsb-menu a{display:flex;align-items:baseline;gap:10px;padding:9px 14px;color:#F5F4EFD8;text-decoration:none;font-size:13px;line-height:1.45;border-left:3px solid transparent}
.fsb-menu a:hover,.fsb-menu a.on{background:#F5F4EF12;color:#F5F4EF;border-left-color:#D96C37}
.fsb-menu a strong{color:#D96C37;font:700 12px ui-monospace,Menlo,monospace;white-space:nowrap}
.fsb-mob-btn{display:none;color:#F5F4EF;font:600 13px "PingFang SC",sans-serif;padding:6px 10px;border:1px solid #F5F4EF33;border-radius:3px;background:none;cursor:pointer}
.fsb-mob-menu{display:none;background:#172B3A;border-top:1px solid #F5F4EF24;padding:8px 4%}
.fsb-mob-menu.open{display:block}
.fsb-mob-menu a{display:block;padding:9px 10px;color:#F5F4EFD8;text-decoration:none;border-bottom:1px solid #F5F4EF14;font-size:14px}
.fsb-mob-menu a.sub{padding-left:24px;font-size:13px;color:#F5F4EFAA}
.fsb-mob-menu a.on{color:#D96C37;font-weight:700}
body>header{top:40px!important}
aside nav{top:128px!important;max-height:calc(100dvh - 148px)!important}
@media(max-width:1020px){
  .fsb-nav{display:none}
  .fsb-mob-btn{display:inline-block}
  body>aside{top:109px!important}
}
@media(max-width:640px){
  body>aside{top:97px!important}
}
@media print{.fsb{display:none!important}body>header{top:0!important}}
</style>
"""
    bar_html = f"""
<div class="fsb" role="navigation" aria-label="FDE 全系列篇目切换">
  <div class="fsb-in">
    <a class="fsb-home" href="{html.escape(home_href)}">{LOGO_SVG_DARK}<span>FDE 交付实战 · 全系列</span></a>
    <div class="fsb-nav">{"".join(nav_items)}</div>
    <button type="button" class="fsb-mob-btn" id="fsb-mob-btn" aria-expanded="false">切换篇目 ▾</button>
  </div>
  <div class="fsb-mob-menu" id="fsb-mob-menu">{"".join(mob_items)}</div>
</div>
"""
    js = """
<script id="fde-series-bar-js">
(()=>{
  const mobBtn=document.getElementById('fsb-mob-btn'), mobMenu=document.getElementById('fsb-mob-menu');
  if(mobBtn&&mobMenu){
    mobBtn.onclick=()=>{
      const o=mobMenu.classList.toggle('open');
      mobBtn.setAttribute('aria-expanded',String(o));
      mobBtn.textContent=o?'收起篇目 ▴':'切换篇目 ▾';
    };
  }
  document.querySelectorAll('.fsb-dd-btn').forEach(b=>{
    b.onclick=e=>{
      e.stopPropagation();
      const dd=b.closest('.fsb-dd');
      const o=dd.classList.toggle('open');
      b.setAttribute('aria-expanded',String(o));
    };
  });
  document.addEventListener('click',()=>{
    document.querySelectorAll('.fsb-dd.open').forEach(d=>d.classList.remove('open'));
  });
})();
</script>
"""
    return css, bar_html, js


def render_homepage(catalog, site_url=""):
    """Generate final Scheme A (Editorial Index) homepage HTML — zero cards, zero AI/crawler UI clutter."""
    site = catalog["site"]
    vols = catalog["volumes"]
    pub_count = sum(1 for v in vols if v["status"] == "published")
    total_count = len(vols)
    total_svgs = sum(v.get("svg_count", 0) for v in vols if v["status"] == "published")
    total_tools = sum(v.get("tool_count", 0) for v in vols if v["status"] == "published")
    p4_parts = next((len(v["parts"]) for v in vols if v["id"] == "FDE-04"), 6)

    seo_head = build_seo_head(
        site,
        "index.html",
        site["name"],
        site["description"],
        page_type="WebSite",
        site_url=site_url,
    )

    # Top quick switcher items on homepage
    top_links = []
    for v in vols:
        if v["status"] == "published":
            top_links.append(f'<a href="{html.escape(v["entry"])}">{v["num"]} {html.escape(v["short"])}</a>')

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
<html lang="{site['language']}">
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
  --line:#172b3a2b;
  --wash:#172b3a08;
  --serif:"Songti SC",STSong,"Noto Serif CJK SC",Georgia,serif;
  --sans:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",-apple-system,sans-serif;
  --mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
}}
body{{margin:0;background:var(--p);color:var(--n);font:16px/1.75 var(--sans);font-variant-numeric:tabular-nums;-webkit-font-smoothing:antialiased}}
a{{color:inherit;text-decoration:none}}
button{{font:inherit;color:inherit;background:none;border:0;cursor:pointer;padding:0}}
.bar{{border-bottom:1px solid var(--line);background:var(--p);position:sticky;top:0;z-index:20}}
.bar-in,.wrap{{width:min(1080px,90%);margin:auto}}
.bar-in{{height:64px;display:flex;align-items:center;justify-content:space-between;gap:16px}}
.brand{{display:flex;align-items:center;gap:10px;font-weight:700;font-size:19px;white-space:nowrap}}
.brand span{{font:500 13px Arial;color:var(--g);letter-spacing:.9px;padding-left:12px;border-left:1px solid var(--line)}}
.top-nav{{display:flex;gap:18px;font-size:13.5px;color:var(--g);font-weight:550;overflow:auto}}
.top-nav a{{white-space:nowrap;padding:4px 0;border-bottom:2px solid transparent}}
.top-nav a:hover{{color:var(--n);border-bottom-color:var(--o)}}

.masthead{{padding:64px 0 40px;border-bottom:2px solid var(--n)}}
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
.vol-tag{{display:inline-block;font:700 11px Arial;letter-spacing:.8px;padding:2px 7px;margin-left:10px;vertical-align:middle;border-radius:2px;background:var(--o);color:var(--p)}}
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
.lab-strip{{margin-top:16px;padding:13px 16px;background:var(--n);color:var(--p);display:flex;justify-content:space-between;align-items:center;gap:16px;font-size:14px;flex-wrap:wrap}}
.lab-strip code{{font-family:var(--mono);color:var(--o);font-weight:700}}
.lab-strip span{{opacity:.9}}
.lab-strip a{{color:var(--p);border-bottom:1px solid var(--o);font-weight:600;white-space:nowrap}}
.lab-soon{{font-size:12.5px;opacity:.75}}

.site-foot{{margin:56px 0 48px;padding-top:20px;border-top:2px solid var(--n);display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px;font-size:13.5px;color:var(--g)}}
@media(max-width:900px){{
  .top-nav{{display:none}}
  .vol-main{{grid-template-columns:48px 1fr;gap:8px 14px}}
  .vol-meta,.vol-act{{text-align:left;grid-column:2}}
  .sub-drawer{{padding-left:14px}}
  .sub-grid{{grid-template-columns:1fr}}
  .ledger{{grid-template-columns:repeat(2,1fr);gap:16px}}
  .ledger div+div{{border-left:0;padding-left:0}}
}}
@media(max-width:560px){{
  .brand span{{display:none}}
}}
</style>
</head>
<body>
<header class="bar">
  <div class="bar-in">
    <a class="brand" href="index.html">{LOGO_SVG}{html.escape(site['brand'])} <span>{html.escape(site['brand_en'])}</span></a>
    <nav class="top-nav" aria-label="已发布篇目快捷导航">{"".join(top_links)}</nav>
  </div>
</header>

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

  <footer class="site-foot">
    <span>{html.escape(site['brand'])} · {html.escape(site['brand_en'])} · {html.escape(site['headline'])}</span>
    <span>持续更新中（01 — 08）</span>
  </footer>
</main>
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
</body>
</html>
"""


def inject_into_page(src_html, seo_head, bar_css, bar_html, bar_js):
    """Idempotently inject silent SEO head + sticky global series switcher bar into an HTML page."""
    out = src_html
    # Inject SEO head + bar CSS right before </head>
    if "</head>" in out:
        out = out.replace("</head>", f"\n{seo_head}\n{bar_css}\n</head>", 1)
    # Inject top bar right after <body...>
    out = re.sub(r"(<body[^>]*>)", r"\1\n" + bar_html, out, count=1)
    # Inject bar JS right before </body>
    if "</body>" in out:
        out = out.replace("</body>", f"\n{bar_js}\n</body>", 1)
    return out


def copy_clean_volume_assets(src_dir, dst_dir):
    """Copy clean deployable assets (.md, svg/*.svg, etc.) excluding png/, raw/, *.zip, raw txt."""
    for root, dirs, files in os.walk(src_dir):
        # Prune forbidden directories
        dirs[:] = [d for d in dirs if d not in ("png", "raw", "__pycache__")]
        rel_root = os.path.relpath(root, src_dir)
        target_root = dst_dir if rel_root == "." else os.path.join(dst_dir, rel_root)
        os.makedirs(target_root, exist_ok=True)
        for fn in files:
            if fn in FORBIDDEN_NAMES or fn.endswith(FORBIDDEN_EXTS):
                continue
            src_f = os.path.join(root, fn)
            dst_f = os.path.join(target_root, fn)
            # HTML files will be written after injection, skip blind copy here
            if fn.endswith(".html"):
                continue
            shutil.copy2(src_f, dst_f)


def build_seo_geo_files(catalog, out_dir, published_pages, site_url):
    """Generate silent robots.txt, sitemap.xml, llms.txt, and llms-full.txt in out_dir."""
    site = catalog["site"]
    today = datetime.date.today().isoformat()

    # 1. robots.txt
    robots_lines = [
        "User-agent: *",
        "Allow: /",
        "",
        "User-agent: OAI-SearchBot",
        "Allow: /",
        "",
        "User-agent: PerplexityBot",
        "Allow: /",
        "",
        "User-agent: Claude-SearchBot",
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

    # 3. llms.txt & llms-full.txt
    llms = [
        f"# {site['name']}",
        "",
        f"> {site['description']}",
        f"> Author: {site['author']} | Series: FDE Engineering Series (01–08)",
        "",
        "## Published Volumes (Clean Markdown Sources)",
        "",
    ]
    full_chunks = [f"# {site['name']}\n\n{site['description']}\n"]

    for v in catalog["volumes"]:
        if v["status"] != "published":
            continue
        if v.get("parts"):
            llms.append(f"### {v['id']}: {v['title']}")
            llms.append(f"- Overview: {abs_url(site_url, v['entry']) or v['entry']} — {v['summary']}")
            for p in v["parts"]:
                md_link = abs_url(site_url, p["md"]) or p["md"]
                llms.append(f"- [{p['code']} {p['title']} ({p['chapters']})]({md_link})")
                md_src = os.path.join(ROOT, p["md"])
                if os.path.exists(md_src):
                    with open(md_src, "r", encoding="utf-8") as mf:
                        full_chunks.append(f"\n\n---\n\n{mf.read().strip()}\n")
            llms.append("")
        else:
            md_link = abs_url(site_url, v["md"]) or v["md"]
            llms.append(f"- [{v['id']}: {v['title']}]({md_link}): {v['summary']}")
            md_src = os.path.join(ROOT, v["md"])
            if os.path.exists(md_src):
                with open(md_src, "r", encoding="utf-8") as mf:
                    full_chunks.append(f"\n\n---\n\n{mf.read().strip()}\n")

    with open(os.path.join(out_dir, "llms.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(llms).strip() + "\n")
    with open(os.path.join(out_dir, "llms-full.txt"), "w", encoding="utf-8") as f:
        f.write("".join(full_chunks).strip() + "\n")


def run_checks(out_dir):
    """Verify zero broken internal links and zero leaked png/raw/zip files in dist/."""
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
    ap = argparse.ArgumentParser(description="Build FDE static website with silent SEO/GEO.")
    ap.add_argument("--out", default=os.path.join(ROOT, "dist"), help="Output directory (default: dist)")
    ap.add_argument("--site-url", default=os.environ.get("SITE_URL", ""), help="Canonical site URL for sitemap/llms.txt")
    ap.add_argument("--sync-root-index", action="store_true", help="Also write root index.html for local direct opening")
    ap.add_argument("--check", action="store_true", help="Run leak & link integrity checks")
    args = ap.parse_args()

    with open(os.path.join(ROOT, "catalog.json"), "r", encoding="utf-8") as f:
        catalog = json.load(f)

    site_url = args.site_url or catalog["site"].get("default_site_url", "")
    out_dir = os.path.abspath(args.out)
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)

    # Copy favicon.svg & optional CNAME
    shutil.copy2(os.path.join(ROOT, "favicon.svg"), os.path.join(out_dir, "favicon.svg"))
    cname_src = os.path.join(ROOT, "CNAME")
    if os.path.exists(cname_src):
        shutil.copy2(cname_src, os.path.join(out_dir, "CNAME"))

    # Write homepage
    home_html = render_homepage(catalog, site_url=site_url)
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(home_html)
    if args.sync_root_index:
        with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
            f.write(home_html)

    published_pages = [("index.html", "1.0")]

    # Process each published volume
    for v in catalog["volumes"]:
        if v["status"] != "published":
            continue
        vol_id = v["id"]
        src_vol_dir = os.path.join(ROOT, vol_id)
        dst_vol_dir = os.path.join(out_dir, vol_id)
        copy_clean_volume_assets(src_vol_dir, dst_vol_dir)

        if v.get("parts"):
            # Monograph overview page
            ov_rel = v["entry"]
            with open(os.path.join(ROOT, ov_rel), "r", encoding="utf-8") as f:
                src_html = f.read()
            seo = build_seo_head(
                catalog["site"], ov_rel, f"{v['title']} · 总览目录", v["summary"],
                page_type="Book", site_url=site_url,
                breadcrumbs=[("首页", "index.html"), (f"{v['num']} {v['short']}", ov_rel)],
            )
            bcss, bhtml, bjs = build_series_topbar(catalog, ov_rel, vol_id, None)
            with open(os.path.join(out_dir, ov_rel), "w", encoding="utf-8") as f:
                f.write(inject_into_page(src_html, seo, bcss, bhtml, bjs))
            published_pages.append((ov_rel, "0.9"))

            # Monograph parts
            for p in v["parts"]:
                prel = p["entry"]
                with open(os.path.join(ROOT, prel), "r", encoding="utf-8") as f:
                    psrc = f.read()
                pseo = build_seo_head(
                    catalog["site"], prel,
                    f"{p['code']} {p['title']} · {v['title']}",
                    f"{v['title']} {p['part_label']}（{p['chapters']}）：{p['title']}。",
                    page_type="TechArticle", site_url=site_url,
                    breadcrumbs=[
                        ("首页", "index.html"),
                        (f"{v['num']} {v['short']}", ov_rel),
                        (f"{p['code']} {p['title']}", prel),
                    ],
                )
                pcss, phtml, pjs = build_series_topbar(catalog, prel, vol_id, p["code"])
                out_p = os.path.join(out_dir, prel)
                os.makedirs(os.path.dirname(out_p), exist_ok=True)
                with open(out_p, "w", encoding="utf-8") as f:
                    f.write(inject_into_page(psrc, pseo, pcss, phtml, pjs))
                published_pages.append((prel, "0.85"))
        else:
            erel = v["entry"]
            with open(os.path.join(ROOT, erel), "r", encoding="utf-8") as f:
                esrc = f.read()
            eseo = build_seo_head(
                catalog["site"], erel, v["title"], v["summary"],
                page_type="TechArticle", site_url=site_url,
                breadcrumbs=[("首页", "index.html"), (f"{v['num']} {v['short']}", erel)],
            )
            ecss, ehtml, ejs = build_series_topbar(catalog, erel, vol_id, None)
            with open(os.path.join(out_dir, erel), "w", encoding="utf-8") as f:
                f.write(inject_into_page(esrc, eseo, ecss, ehtml, ejs))
            published_pages.append((erel, "0.9"))

    build_seo_geo_files(catalog, out_dir, published_pages, site_url)
    print(f"Built site into {out_dir} ({len(published_pages)} HTML pages + robots.txt + sitemap.xml + llms.txt + llms-full.txt)")

    if args.check:
        ok = run_checks(out_dir)
        if not ok:
            sys.exit(1)


if __name__ == "__main__":
    main()
