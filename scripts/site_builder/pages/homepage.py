# -*- coding: utf-8 -*-
"""Flagship Editorial Bento + Split-Card Homepage renderer."""

import html

from ..components import (
    build_search_modal_html,
    build_series_topbar_html,
    build_shared_footer,
    build_shared_shell_css,
)
from ..config import THEME_INIT_SCRIPT, rel_href
from ..seo import build_seo_head

CN_NUM = {"01": "一", "02": "二", "03": "三", "04": "四", "05": "五", "06": "六", "07": "七", "08": "八"}
KICKER_MAP = {
    "01": "VOLUME 01 · 角色与产业",
    "02": "VOLUME 02 · 商业与立项",
    "03": "VOLUME 03 · 诊断与蓝图",
    "07": "VOLUME 07 · 交付与验收",
    "08": "VOLUME 08 · 全系列收官",
}


def render_bento_card(v):
    num = v["num"]
    href = rel_href("", v["slug"])
    kicker = KICKER_MAP.get(num, f"VOLUME {num} · {v['short']}")
    tool_lbl = f"{v.get('tool_count', 0)} 张在线交付表" if v.get("tools_entry") else f"{v.get('tool_count', 0)} 个工具"
    go_lbl = "阅读收官篇" if num == "08" else "阅读全文"
    return (
        f'<a class="b-card" href="{html.escape(href)}">'
        f'<span class="b-wm">{num}</span>'
        f'<span class="b-kicker">{html.escape(kicker)}</span>'
        f'<h3>{html.escape(v["title"])}</h3>'
        f'<p>{html.escape(v["summary"])}</p>'
        f'<div class="b-foot"><span>{v.get("svg_count", 0)} 幅矢量图 · {tool_lbl}</span>'
        f'<span class="b-go">{go_lbl} <i>→</i></span></div>'
        f'</a>'
    )


def render_monograph_split(v):
    num = v["num"]
    cn = CN_NUM.get(num, num)
    vhref = rel_href("", v["slug"])
    parts = v.get("parts", [])
    badge = v.get("badge", f"{len(parts)}册专刊")
    ch_cnt = v.get("chapter_count", 0)
    lab_note = "与配套实战工程" if v.get("lab") else f"，涵盖 {ch_cnt} 章完整工程体系"

    part_chips = []
    for idx, p in enumerate(parts):
        phref = rel_href("", p["slug"])
        span_style = ' style="grid-column:1/-1"' if (len(parts) % 2 == 1 and idx == len(parts) - 1) else ""
        part_chips.append(
            f'<a class="m-part" href="{html.escape(phref)}"{span_style}>'
            f'<span class="m-part-l"><span class="m-part-c">{html.escape(p["code"])}</span>'
            f'<span class="m-part-t">{html.escape(p["title"])}</span></span>'
            f'<span class="m-part-m">{p.get("svg_count", 0)} 图</span>'
            f'</a>'
        )

    return (
        f'<div class="m-split" id="vol-{num}">'
        f'  <div class="m-spine">'
        f'    <div>'
        f'      <div class="m-sp-top"><span class="m-sp-num">{num}</span><span class="m-sp-badge">{html.escape(badge)} · {ch_cnt} 章</span></div>'
        f'      <h3>{html.escape(v["title"])}</h3>'
        f'      <p>{html.escape(v["summary"])}</p>'
        f'    </div>'
        f'    <div class="m-sp-foot">'
        f'      <span class="m-sp-stat">{v.get("svg_count", 0)} 图 · {v.get("tool_count", 0)} 实验</span>'
        f'      <a class="m-sp-btn" href="{html.escape(vhref)}">第{cn}篇总览 →</a>'
        f'    </div>'
        f'  </div>'
        f'  <div class="m-body">'
        f'    <div class="m-b-hd"><span><strong>第{cn}篇分册直达</strong> · 共 {len(parts)} 个独立分册{lab_note}</span><span>按序精读或按需跳转</span></div>'
        f'    <div class="m-parts">{"".join(part_chips)}</div>'
        f'  </div>'
        f'</div>'
    )


def render_homepage(catalog, site_url=""):
    site = catalog["site"]
    vols = [v for v in catalog["volumes"] if v["status"] == "published"]
    vol_by_num = {v["num"]: v for v in vols}

    pub_count = len(vols)
    total_count = len(catalog["volumes"])
    total_articles = sum(len(v["parts"]) if v.get("parts") else 1 for v in vols)
    total_svgs = sum(v.get("svg_count", 0) for v in vols)
    total_tools = sum(v.get("tool_count", 0) for v in vols)

    stage1_cards = "".join(render_bento_card(v) for v in vols if int(v["num"]) <= 3)
    mono_cards = "".join(render_monograph_split(v) for v in vols if v.get("parts"))
    stage3_cards = "".join(render_bento_card(v) for v in vols if int(v["num"]) >= 7)

    mono_parts_total = sum(len(v["parts"]) for v in vols if v.get("parts"))
    mono_chs_total = sum(v.get("chapter_count", 0) for v in vols if v.get("parts"))
    mono_svgs_total = sum(v.get("svg_count", 0) for v in vols if v.get("parts"))

    first_href = rel_href("", vols[0]["slug"]) if vols else "#stage-1"

    def v_href(n):
        return html.escape(rel_href("", vol_by_num[n]["slug"])) if n in vol_by_num else "#"

    seo_head = build_seo_head(
        catalog, "", site["name"], site["description"],
        page_type="WebSite", site_url=site_url, include_glossary_ld=True,
    )
    shell_css = build_shared_shell_css(is_homepage=True)
    topbar = build_series_topbar_html(catalog, "", active_vol_id=None)
    footer = build_shared_footer(catalog, "")
    search_dlg = build_search_modal_html()

    return f"""<!doctype html>
<html lang="zh-CN" data-root="./">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(site['name'])}</title>
{seo_head}
{THEME_INIT_SCRIPT}
<style>
*{{box-sizing:border-box}}
:root{{
  --n:#172B3A;--p:#F5F4EF;--o:#D96C37;--g:#56616C;
  --line:rgba(23,43,58,.14);--wash:rgba(23,43,58,.04);--surface:#FAF9F6;
  --mx:50vw;--my:30vh;
}}
[data-theme="dark"]{{
  --n:#E8E6DF;--p:#0F141B;--o:#E8824D;--g:#98A4B3;
  --line:rgba(232,230,223,.15);--wash:rgba(232,230,223,.05);--surface:#141B24;
  color-scheme:dark;
}}
html{{scroll-behavior:smooth;overflow-x:clip}}
body{{
  margin:0;color:var(--n);background:var(--p);
  font:16px/1.75 "PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif;
  overflow-x:clip;
  background-image:
    radial-gradient(640px circle at var(--mx) var(--my), rgba(217,108,55,.08), transparent 62%),
    radial-gradient(rgba(23,43,58,.11) 1px, transparent 1px);
  background-size:100% 100%, 26px 26px;
  background-attachment:fixed;
}}
[data-theme="dark"] body{{
  background-image:
    radial-gradient(640px circle at var(--mx) var(--my), rgba(232,130,77,.09), transparent 62%),
    radial-gradient(rgba(232,230,223,.09) 1px, transparent 1px);
}}
body::before{{
  content:"";position:fixed;inset:0;z-index:-2;pointer-events:none;
  background:
    radial-gradient(580px circle at 6% 20%, rgba(217,108,55,.11), transparent 66%),
    radial-gradient(640px circle at 94% 18%, rgba(23,43,58,.09), transparent 66%),
    radial-gradient(600px circle at 92% 68%, rgba(217,108,55,.095), transparent 66%),
    radial-gradient(560px circle at 8% 76%, rgba(23,43,58,.075), transparent 66%);
  animation:flHomeDrift 16s ease-in-out infinite alternate;
}}
[data-theme="dark"] body::before{{
  background:
    radial-gradient(580px circle at 6% 20%, rgba(232,130,77,.10), transparent 66%),
    radial-gradient(640px circle at 94% 18%, rgba(152,164,179,.08), transparent 66%),
    radial-gradient(600px circle at 92% 68%, rgba(232,130,77,.09), transparent 66%),
    radial-gradient(560px circle at 8% 76%, rgba(152,164,179,.07), transparent 66%);
}}
@keyframes flHomeDrift{{
  0%{{transform:translate3d(0,0,0) scale(1);opacity:.85}}
  100%{{transform:translate3d(0,-22px,0) scale(1.05);opacity:1}}
}}

/* Feathered Center Stage (zero hard vertical borders) */
.stage{{position:relative;width:min(1260px,92%);margin:0 auto;padding:0 16px 24px}}
.stage::before{{
  content:"";position:absolute;top:0;bottom:0;left:-150px;right:-150px;z-index:-1;pointer-events:none;
  background:linear-gradient(90deg, transparent 0px, var(--p) 160px, var(--p) calc(100% - 160px), transparent 100%);
  opacity:.95;
}}

/* 1. Dual-Column Hero */
.hero{{display:grid;grid-template-columns:1.12fr 0.96fr;gap:44px;align-items:center;padding:58px 0 42px}}
.kicker{{display:inline-flex;align-items:center;gap:10px;font:700 12.5px ui-monospace,Menlo,monospace;letter-spacing:1.8px;color:var(--o);text-transform:uppercase;margin-bottom:16px}}
.kicker::before{{content:"";width:32px;height:3px;background:var(--o);border-radius:2px}}
.hero h1{{margin:0 0 18px;font-family:"Songti SC",STSong,"Noto Serif CJK SC",serif;font-size:clamp(36px,4vw,54px);line-height:1.18;letter-spacing:-.025em;font-weight:900;color:var(--n)}}
.hero h1 em{{font-style:normal;color:var(--o)}}
.hero p.lead{{margin:0 0 28px;font-size:16px;color:var(--g);line-height:1.82;max-width:560px}}
.cta-row{{display:flex;flex-wrap:wrap;gap:12px;margin-bottom:30px}}
.btn-pri{{display:inline-flex;align-items:center;gap:8px;padding:13px 26px;border-radius:6px;background:var(--n);color:var(--p);font-weight:700;font-size:14.5px;text-decoration:none;box-shadow:0 8px 22px rgba(23,43,58,.18);transition:transform .16s ease,background .16s ease,box-shadow .16s ease}}
.btn-pri:hover{{background:var(--o);color:#fff;transform:translateY(-2px);box-shadow:0 12px 28px rgba(217,108,55,.28)}}
[data-theme="dark"] .btn-pri{{background:var(--o);color:#0F141B}}
.btn-sec{{display:inline-flex;align-items:center;gap:8px;padding:13px 20px;border-radius:6px;border:1.5px solid var(--line);background:var(--surface);color:var(--n);font-weight:700;font-size:14.5px;text-decoration:none;transition:border-color .16s ease,color .16s ease,transform .16s ease}}
.btn-sec:hover{{border-color:var(--o);color:var(--o);transform:translateY(-2px)}}

.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;padding-top:22px;border-top:1px solid var(--line)}}
.kpi strong{{display:block;font-size:26px;font-weight:800;font-variant-numeric:tabular-nums;color:var(--n);line-height:1.15}}
.kpi strong i{{font-style:normal;color:var(--o);font-size:16px;font-weight:700}}
.kpi span{{font-size:12px;color:var(--g)}}

/* Live Animated FDE Topology SVG */
.topo-card{{position:relative;border-radius:12px;background:var(--surface);border:1px solid var(--line);padding:18px;box-shadow:0 20px 50px rgba(23,43,58,.08);overflow:hidden}}
[data-theme="dark"] .topo-card{{box-shadow:0 20px 50px rgba(0,0,0,.38)}}
.topo-card::before{{content:"";position:absolute;top:0;left:0;right:0;height:3px;background:linear-gradient(90deg, var(--n), var(--o), var(--n))}}
.topo-head{{display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;font-size:12px;color:var(--g);font-weight:600}}
.topo-live{{display:inline-flex;align-items:center;gap:6px;color:var(--o);font:700 11px ui-monospace,Menlo,monospace}}
.topo-live i{{width:7px;height:7px;border-radius:50%;background:var(--o);animation:flPulseDot 1.8s infinite}}
@keyframes flPulseDot{{0%,100%{{opacity:1;transform:scale(1)}}50%{{opacity:.4;transform:scale(1.4)}}}}
.topo-svg{{width:100%;height:auto;display:block}}
.flow-line{{stroke-dasharray:6 6;animation:flFlowDash 18s linear infinite}}
@keyframes flFlowDash{{to{{stroke-dashoffset:-240}}}}
.node-g{{cursor:pointer}}
.node-g:hover .node-box{{stroke:var(--o);stroke-width:2}}
[data-theme="dark"] .topo-light-box{{fill:#1B2533;stroke:rgba(232,230,223,.25)}}
[data-theme="dark"] .topo-light-txt{{fill:#E8E6DF}}
[data-theme="dark"] .topo-sub-txt{{fill:#98A4B3}}
.topo-tip{{margin-top:8px;padding:9px 12px;border-radius:6px;background:var(--wash);border:1px solid var(--line);font-size:12.5px;color:var(--n);display:flex;justify-content:space-between;align-items:center;gap:10px}}
.topo-tip b{{color:var(--o)}}

/* 2. Architectural Section Headers */
.sec-hd{{display:flex;align-items:baseline;justify-content:space-between;gap:16px;margin:38px 0 18px;padding-bottom:10px;border-bottom:1px solid var(--line);flex-wrap:wrap}}
.sec-hd-l{{display:flex;align-items:center;gap:12px;flex-wrap:wrap}}
.sec-tag{{font:700 11.5px ui-monospace,Menlo,monospace;padding:3px 9px;border-radius:4px;background:var(--n);color:var(--p);letter-spacing:.8px}}
[data-theme="dark"] .sec-tag{{background:#1B2533;color:#E8E6DF;border:1px solid var(--line)}}
.sec-tag.o{{background:var(--o);color:#fff;border:0}}
[data-theme="dark"] .sec-tag.o{{color:#0F141B}}
.sec-hd h2{{margin:0;font-size:20px;font-weight:800;color:var(--n);letter-spacing:-.01em}}
.sec-hd span.sub{{font-size:13px;color:var(--g)}}

/* 3. Bento Cards (01-03 & 07-08) */
.bento-3{{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}}
.bento-2{{display:grid;grid-template-columns:repeat(2,1fr);gap:18px}}
.b-card{{position:relative;display:flex;flex-direction:column;padding:24px 24px 20px;border-radius:10px;background:var(--surface);border:1px solid var(--line);text-decoration:none;color:var(--n);overflow:hidden;transition:transform .22s cubic-bezier(.16,1,.3,1),border-color .22s ease,box-shadow .22s ease}}
.b-card::after{{content:"";position:absolute;inset:0;pointer-events:none;opacity:0;transition:opacity .25s ease;background:radial-gradient(320px circle at var(--cx,50%) var(--cy,50%), rgba(217,108,55,.12), transparent 65%)}}
.b-card:hover::after{{opacity:1}}
.b-card::before{{content:"";position:absolute;top:0;left:0;right:0;height:3px;background:var(--o);transform:scaleX(0);transform-origin:left;transition:transform .26s cubic-bezier(.16,1,.3,1)}}
.b-card:hover{{transform:translateY(-5px);border-color:rgba(217,108,55,.6);box-shadow:0 18px 38px rgba(23,43,58,.09)}}
[data-theme="dark"] .b-card:hover{{box-shadow:0 18px 38px rgba(0,0,0,.42)}}
.b-card:hover::before{{transform:scaleX(1)}}
.b-wm{{position:absolute;right:16px;top:6px;font:900 62px/1 ui-monospace,Menlo,monospace;color:var(--n);opacity:.045;pointer-events:none;transition:opacity .22s ease,color .22s ease}}
.b-card:hover .b-wm{{opacity:.11;color:var(--o)}}
.b-kicker{{font:700 11.5px ui-monospace,Menlo,monospace;color:var(--o);letter-spacing:.8px;margin-bottom:10px}}
.b-card h3{{margin:0 0 10px;font-size:18.5px;line-height:1.4;font-weight:800;color:var(--n);position:relative;z-index:1}}
.b-card p{{margin:0 0 20px;font-size:13.5px;color:var(--g);line-height:1.7;flex:1;position:relative;z-index:1}}
.b-foot{{display:flex;justify-content:space-between;align-items:center;padding-top:14px;border-top:1px solid var(--line);font-size:12.5px;color:var(--g);position:relative;z-index:1}}
.b-go{{font-weight:700;color:var(--n);display:inline-flex;align-items:center;gap:4px}}
.b-go i{{font-style:normal;transition:transform .18s ease}}
.b-card:hover .b-go{{color:var(--o)}}
.b-card:hover .b-go i{{transform:translateX(5px)}}

/* 4. Flagship Monograph Deep-Navy Split-Cards (04 / 05 / 06) */
.mono-stack{{display:flex;flex-direction:column;gap:20px}}
.m-split{{display:grid;grid-template-columns:360px 1fr;border-radius:12px;overflow:hidden;border:1px solid var(--line);background:var(--surface);box-shadow:0 12px 32px rgba(23,43,58,.06);transition:transform .22s cubic-bezier(.16,1,.3,1),box-shadow .22s ease,border-color .22s ease}}
.m-split:hover{{transform:translateY(-3px);border-color:rgba(217,108,55,.55);box-shadow:0 20px 44px rgba(23,43,58,.11)}}
[data-theme="dark"] .m-split{{box-shadow:0 12px 32px rgba(0,0,0,.35)}}
.m-spine{{position:relative;background:#172B3A;color:#F5F4EF;padding:26px 26px 22px;display:flex;flex-direction:column;justify-content:space-between;overflow:hidden}}
[data-theme="dark"] .m-spine{{background:#192330;border-right:1px solid var(--line)}}
.m-spine::before{{content:"";position:absolute;top:0;left:0;bottom:0;width:5px;background:var(--o)}}
.m-spine::after{{content:"";position:absolute;right:-40px;bottom:-40px;width:190px;height:190px;border-radius:50%;background:radial-gradient(circle, rgba(217,108,55,.24), transparent 70%);pointer-events:none}}
.m-sp-top{{display:flex;align-items:center;justify-content:space-between;margin-bottom:14px}}
.m-sp-num{{font:800 28px/1 ui-monospace,Menlo,monospace;color:var(--o)}}
.m-sp-badge{{font:700 11px "PingFang SC",sans-serif;padding:3px 9px;border-radius:4px;background:rgba(217,108,55,.2);color:#F7C9AE;border:1px solid rgba(217,108,55,.4)}}
.m-spine h3{{margin:0 0 10px;font-size:19.5px;line-height:1.38;font-weight:800;color:#F5F4EF;position:relative;z-index:1}}
.m-spine p{{margin:0 0 18px;font-size:13px;line-height:1.68;color:rgba(245,244,239,.76);position:relative;z-index:1}}
.m-sp-foot{{display:flex;align-items:center;justify-content:space-between;gap:10px;position:relative;z-index:1}}
.m-sp-stat{{font-size:12px;color:rgba(245,244,239,.72);font-variant-numeric:tabular-nums}}
.m-sp-btn{{display:inline-flex;align-items:center;gap:5px;padding:7px 14px;border-radius:5px;background:var(--o);color:#fff;font:700 12.5px "PingFang SC",sans-serif;text-decoration:none;transition:transform .15s ease,opacity .15s ease}}
[data-theme="dark"] .m-sp-btn{{color:#0F141B}}
.m-sp-btn:hover{{transform:translateX(2px);opacity:.92}}

.m-body{{min-width:0;padding:22px 24px;display:flex;flex-direction:column;justify-content:space-between}}
.m-b-hd{{display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;font-size:12.5px;color:var(--g);gap:10px;flex-wrap:wrap}}
.m-b-hd strong{{color:var(--n)}}
.m-parts{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}}
.m-part{{min-width:0;display:flex;align-items:center;justify-content:space-between;gap:10px;padding:11px 14px;border-radius:7px;background:var(--p);border:1px solid var(--line);text-decoration:none;color:var(--n);transition:transform .16s ease,border-color .16s ease,background .16s ease}}
.m-part:hover{{border-color:var(--o);background:var(--surface);transform:translateX(3px)}}
.m-part-l{{display:flex;align-items:baseline;gap:8px;min-width:0}}
.m-part-c{{font:700 12px ui-monospace,Menlo,monospace;color:var(--o);flex:none}}
.m-part-t{{font-size:13.5px;font-weight:600;color:var(--n);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.m-part:hover .m-part-t{{color:var(--o)}}
.m-part-m{{font-size:11.5px;color:var(--g);white-space:nowrap;flex:none;font-variant-numeric:tabular-nums}}

@media(prefers-reduced-motion:reduce){{body::before,.flow-line,.topo-live i{{animation:none}}}}
@media(max-width:1024px){{.hero,.m-split,.bento-3,.bento-2{{grid-template-columns:1fr}}.m-parts{{grid-template-columns:1fr}}.kpis{{grid-template-columns:repeat(2,1fr)}}}}
</style>
{shell_css}
<script defer src="https://cloud.umami.is/script.js" data-website-id="4739bb56-d008-425f-abae-aae7c1d1e5f0"></script>
</head>
<body id="top">
{topbar}

<main class="stage">
  <section class="hero">
    <div>
      <div class="kicker">{html.escape(site['series_kicker'])} · 全八卷完结</div>
      <h1>FDE 企业级 <em>AI 交付实战</em></h1>
      <p class="lead">{html.escape(site['description'])}</p>
      <div class="cta-row">
        <a class="btn-pri" href="{html.escape(first_href)}">从第一篇开始精读 →</a>
        <a class="btn-sec" href="#stage-2">直达三大核心专刊 ↘</a>
      </div>
      <div class="kpis">
        <div class="kpi"><strong>{pub_count:02d}<i>/{total_count:02d}</i></strong><span>八卷 {total_articles} 篇完结</span></div>
        <div class="kpi"><strong>{total_svgs}<i>+</i></strong><span>四色矢量信息图</span></div>
        <div class="kpi"><strong>{total_tools}<i>+</i></strong><span>离线交互实验与表</span></div>
        <div class="kpi"><strong>100<i>%</i></strong><span>支持离线高清缩放</span></div>
      </div>
    </div>

    <div class="topo-card">
      <div class="topo-head">
        <span>FDE 全生命周期交付拓扑 · 悬停预览 / 点击直达</span>
        <span class="topo-live"><i></i>LIVE ARCHITECTURE</span>
      </div>
      <svg class="topo-svg" viewBox="0 0 520 340" xmlns="http://www.w3.org/2000/svg">
        <path class="flow-line" d="M84 62 H436 M260 62 V146 M136 146 H384 M136 146 V230 M384 146 V230 M136 230 H384 M260 230 V296" fill="none" stroke="#D96C37" stroke-width="1.8" opacity="0.72"/>
        <path class="flow-line" d="M454 296 C495 296 495 62 454 62" fill="none" stroke="currentColor" stroke-width="1.4" opacity="0.32"/>

        <a href="{v_href('01')}"><g class="node-g" data-tip="01 · 为什么需要 FDE：产业价值链、落地鸿沟与能力模型">
          <rect class="node-box topo-light-box" x="24" y="34" width="128" height="54" rx="6" fill="#F5F4EF" stroke="#172B3A" stroke-opacity=".28"/>
          <circle cx="38" cy="52" r="4" fill="#D96C37"/><text class="topo-light-txt" x="50" y="56" font-size="12" font-weight="800" fill="#172B3A">01 FDE 定位</text><text class="topo-sub-txt" x="38" y="75" font-size="10.5" fill="#56616C">产业价值与角色</text>
        </g></a>
        <a href="{v_href('02')}"><g class="node-g" data-tip="02 · 商业立项：采购招投标、成本结构与 ROI 测算">
          <rect class="node-box topo-light-box" x="196" y="34" width="128" height="54" rx="6" fill="#F5F4EF" stroke="#172B3A" stroke-opacity=".28"/>
          <circle cx="210" cy="52" r="4" fill="#D96C37"/><text class="topo-light-txt" x="222" y="56" font-size="12" font-weight="800" fill="#172B3A">02 商业立项</text><text class="topo-sub-txt" x="210" y="75" font-size="10.5" fill="#56616C">ROI 与报价决策</text>
        </g></a>
        <a href="{v_href('03')}"><g class="node-g" data-tip="03 · 业务诊断：现场访谈、流程建模与北极星指标">
          <rect class="node-box topo-light-box" x="368" y="34" width="128" height="54" rx="6" fill="#F5F4EF" stroke="#172B3A" stroke-opacity=".28"/>
          <circle cx="382" cy="52" r="4" fill="#D96C37"/><text class="topo-light-txt" x="394" y="56" font-size="12" font-weight="800" fill="#172B3A">03 业务诊断</text><text class="topo-sub-txt" x="382" y="75" font-size="10.5" fill="#56616C">现场蓝图与指标</text>
        </g></a>

        <a href="{v_href('04')}"><g class="node-g" data-tip="04 · 本体工程（六册专刊）：18 章 · 174 图 · 数据治理到 Ontology">
          <rect class="node-box" x="42" y="118" width="196" height="58" rx="7" fill="#172B3A"/><rect x="42" y="118" width="5" height="58" rx="2" fill="#D96C37"/>
          <text x="58" y="142" font-size="12.5" font-weight="800" fill="#F5F4EF">04 本体工程 · 六册专刊</text><text x="58" y="162" font-size="10.5" fill="#F5F4EF" opacity=".78">SoR · MDM · Ontology · 问数</text>
        </g></a>
        <a href="{v_href('05')}"><g class="node-g" data-tip="05 · AI 应用架构（七册专刊）：21 章 · 186 图 · RAG 到 Decision Harness">
          <rect class="node-box" x="282" y="118" width="196" height="58" rx="7" fill="#172B3A"/><rect x="282" y="118" width="5" height="58" rx="2" fill="#D96C37"/>
          <text x="298" y="142" font-size="12.5" font-weight="800" fill="#F5F4EF">05 AI 应用架构 · 七册专刊</text><text x="298" y="162" font-size="10.5" fill="#F5F4EF" opacity=".78">MCP · Agent · Memory · Skills</text>
        </g></a>

        <a href="{v_href('06')}"><g class="node-g" data-tip="06 · 生产级治理（六册专刊）：20 章 · 55 图 · 集成、安全、推理与评测">
          <rect class="node-box" x="42" y="202" width="196" height="58" rx="7" fill="#172B3A"/><rect x="42" y="202" width="5" height="58" rx="2" fill="#D96C37"/>
          <text x="58" y="226" font-size="12.5" font-weight="800" fill="#F5F4EF">06 生产级治理 · 六册专刊</text><text x="58" y="246" font-size="10.5" fill="#F5F4EF" opacity=".78">连接器 · 权限 · GPU · Saga · 评测</text>
        </g></a>
        <a href="{v_href('07')}"><g class="node-g" data-tip="07 · 项目管理与验收：八周交付里程碑、四层验收与 14 张交互交付表">
          <rect class="node-box topo-light-box" x="282" y="202" width="196" height="58" rx="7" fill="#F5F4EF" stroke="#172B3A" stroke-opacity=".35"/>
          <circle cx="298" cy="222" r="4" fill="#D96C37"/><text class="topo-light-txt" x="310" y="226" font-size="12.5" font-weight="800" fill="#172B3A">07 项目管理与验收</text><text class="topo-sub-txt" x="298" y="246" font-size="10.5" fill="#56616C">RACI · UAT 阻断项 · 14 张表</text>
        </g></a>

        <a href="{v_href('08')}"><g class="node-g" data-tip="08 · 产品化与商业复制：资产沉淀飞轮与 OPC + FDE 一人公司模式">
          <rect class="node-box" x="112" y="276" width="296" height="46" rx="7" fill="#D96C37"/>
          <text x="260" y="304" font-size="13" font-weight="800" fill="#F5F4EF" text-anchor="middle">08 产品化与商业复制 · 交付资产复利飞轮 ↻</text>
        </g></a>
      </svg>
      <div class="topo-tip" id="topo-tip"><span><b>全系列闭环</b> 悬停上方节点查看卷目摘要，点击直接进入</span><span>01 → 08</span></div>
    </div>
  </section>

  <div class="sec-hd" id="stage-1">
    <div class="sec-hd-l"><span class="sec-tag">STAGE 01</span><h2>商业认知、立项与现场诊断（01 — 03）</h2></div>
    <span class="sub">先算清账、看透业务，再决定是否动用工程投入</span>
  </div>
  <section class="bento-3">{stage1_cards}</section>

  <div class="sec-hd" id="stage-2">
    <div class="sec-hd-l"><span class="sec-tag o">CORE MONOGRAPHS</span><h2>三大核心工程专刊：本体、应用架构与生产治理（04 — 06）</h2></div>
    <span class="sub">共 {mono_parts_total} 册 {mono_chs_total} 章 · {mono_svgs_total} 幅矢量图谱 · 全系列工程硬核底座</span>
  </div>
  <section class="mono-stack">{mono_cards}</section>

  <div class="sec-hd" id="stage-3">
    <div class="sec-hd-l"><span class="sec-tag">STAGE 03</span><h2>项目管理验收与商业产品化复利（07 — 08）</h2></div>
    <span class="sub">把一次成功交付，变成可复制、高毛利的 AI 交付飞轮</span>
  </div>
  <section class="bento-2">{stage3_cards}</section>
</main>

{footer}
{search_dlg}
<script src="./site-shell.js" defer></script>
<script>
(function(){{
  if(window.matchMedia && !window.matchMedia('(prefers-reduced-motion: reduce)').matches){{
    let raf = 0, mx = 0, my = 0;
    document.addEventListener('mousemove', e => {{
      mx = e.clientX; my = e.clientY;
      if(!raf){{
        raf = requestAnimationFrame(() => {{
          document.documentElement.style.setProperty('--mx', mx + 'px');
          document.documentElement.style.setProperty('--my', my + 'px');
          raf = 0;
        }});
      }}
    }}, {{ passive: true }});
  }}
  document.querySelectorAll('.b-card').forEach(c => {{
    c.addEventListener('mousemove', e => {{
      const r = c.getBoundingClientRect();
      c.style.setProperty('--cx', (e.clientX - r.left) + 'px');
      c.style.setProperty('--cy', (e.clientY - r.top) + 'px');
    }});
  }});
  const tip = document.getElementById('topo-tip');
  if(tip){{
    document.querySelectorAll('.node-g').forEach(n => {{
      n.addEventListener('mouseenter', () => {{
        tip.innerHTML = '<span><b>预览</b> ' + n.getAttribute('data-tip') + '</span><span>点击直达 →</span>';
      }});
    }});
  }}
}})();
</script>
</body>
</html>
"""
