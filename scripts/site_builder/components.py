# -*- coding: utf-8 -*-
"""Reusable UI shell components: topbar, 4-col footer, search modal, unified article pager, and shell CSS/JS loaders."""

import datetime
import html
import json
import os

from .config import (
    ASSETS_DIR, GH_ICON, ICO_BOOK, ICO_COPY, ICO_LINK, ICO_MOON,
    ICO_PIN, ICO_SEARCH, ICO_SPARK, ICO_SUN, ICO_TERM, LOGO_SVG, rel_href,
)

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
      <span><span id="busuanzi_container_site_uv" style="display:none">全站访客 <b id="busuanzi_value_site_uv">-</b> · 累计阅读 <b id="busuanzi_value_site_pv">-</b> · </span>最近更新：{today} · <a href="#top">返回顶部 ↑</a></span>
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
    common = open(os.path.join(ASSETS_DIR, "shell.css"), "r", encoding="utf-8").read()
    extra = "" if is_homepage else open(os.path.join(ASSETS_DIR, "article-overrides.css"), "r", encoding="utf-8").read()
    return f'\n<style id="fl-shell-css">\n{extra}\n{common}\n</style>\n'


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
    tpl = open(os.path.join(ASSETS_DIR, "shell.js"), "r", encoding="utf-8").read()
    idx_json = json.dumps(search_index, ensure_ascii=False)
    repo_json = json.dumps(catalog["site"]["github_repo"])
    return tpl.replace("__SEARCH_INDEX__", idx_json).replace("__REPO__", repo_json)


def build_reading_sequence(catalog):
    """Flatten all published articles in reading order for prev/next pagination."""
    seq = []
    for v in catalog["volumes"]:
        if v["status"] != "published":
            continue
        if v.get("parts"):
            for p in v["parts"]:
                seq.append({
                    "slug": p["slug"],
                    "label": f'{p["part_label"]} · {p["chapters"]}',
                    "title": f'{p["code"]} {p["title"]}',
                    "parent_slug": v["slug"],
                    "parent_title": f'返回第 {v["num"]} 篇专刊总览（{v["short"]}）',
                })
        else:
            seq.append({
                "slug": v["slug"],
                "label": f'第 {v["num"]} 篇 · {v["short"]}',
                "title": v["title"],
                "parent_slug": "",
                "parent_title": "返回全系列总览（01–08）",
            })
    return seq


def build_article_pager_html(seq, current_slug):
    """Render unified 3-column bottom prev / overview / next navigation bar."""
    idx = next((i for i, item in enumerate(seq) if item["slug"] == current_slug), -1)
    if idx < 0:
        return ""
    cur = seq[idx]
    prev_item = seq[idx - 1] if idx > 0 else None
    next_item = seq[idx + 1] if idx + 1 < len(seq) else None

    if prev_item:
        phref = rel_href(current_slug, prev_item["slug"])
        prev_html = (
            f'<a class="fl-pg-card prev" href="{html.escape(phref)}">'
            f'<span class="fl-pg-lbl">← 上一篇 · {html.escape(prev_item["label"])}</span>'
            f'<span class="fl-pg-title">{html.escape(prev_item["title"])}</span></a>'
        )
    else:
        prev_html = '<span class="fl-pg-card empty" aria-hidden="true"></span>'

    mid_href = rel_href(current_slug, cur["parent_slug"])
    mid_lbl = "返回专刊目录" if cur["parent_slug"] else "全系列首页"
    mid_html = (
        f'<a class="fl-pg-card center" href="{html.escape(mid_href)}">'
        f'<span class="fl-pg-lbl">{mid_lbl}</span>'
        f'<span class="fl-pg-title">{html.escape(cur["parent_title"])}</span></a>'
    )

    if next_item:
        nhref = rel_href(current_slug, next_item["slug"])
        next_html = (
            f'<a class="fl-pg-card next" href="{html.escape(nhref)}">'
            f'<span class="fl-pg-lbl">下一篇 · {html.escape(next_item["label"])} →</span>'
            f'<span class="fl-pg-title">{html.escape(next_item["title"])}</span></a>'
        )
    else:
        next_html = '<span class="fl-pg-card empty" aria-hidden="true"></span>'

    return f'\n<div class="fl-pager" id="fl-pager" role="navigation" aria-label="章节上下篇导航">{prev_html}{mid_html}{next_html}</div>\n'
