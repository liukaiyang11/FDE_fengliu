# -*- coding: utf-8 -*-
"""Flagship Monograph Overview renderer (FDE-04 / FDE-05 / FDE-06)."""

import html
import os
import re

from ..components import (
    build_search_modal_html, build_series_topbar_html,
    build_shared_footer, build_shared_shell_css,
)
from ..config import ROOT, THEME_INIT_SCRIPT, rel_href
from ..seo import build_seo_head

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
<title>{html.escape(vol['title'])} · 核心深度专刊 — {html.escape(site['name'])}</title>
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
<script defer src="https://cloud.umami.is/script.js" data-website-id="4739bb56-d008-425f-abae-aae7c1d1e5f0"></script>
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


