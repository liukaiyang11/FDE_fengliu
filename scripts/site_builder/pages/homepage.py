# -*- coding: utf-8 -*-
"""Editorial Index Homepage renderer."""

import html

from ..components import (
    build_search_modal_html, build_series_topbar_html,
    build_shared_footer, build_shared_shell_css,
)
from ..config import THEME_INIT_SCRIPT, rel_href
from ..seo import build_seo_head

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


