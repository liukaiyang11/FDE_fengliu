# -*- coding: utf-8 -*-
"""SEO & GEO builders: meta tags, JSON-LD, robots.txt, sitemap.xml, llms.txt & llms-full.txt."""

import datetime
import html
import json
import os

from .config import ROOT, THEME_INIT_SCRIPT, abs_url, rel_href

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


