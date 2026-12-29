# -*- coding: utf-8 -*-
"""Glossary (DefinedTermSet) page renderer."""

import html

from ..components import (
    build_search_modal_html, build_series_topbar_html,
    build_shared_footer, build_shared_shell_css,
)
from ..config import THEME_INIT_SCRIPT, rel_href
from ..seo import build_seo_head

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


