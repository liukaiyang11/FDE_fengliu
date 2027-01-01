#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Thin CLI entrypoint for 风柳骑士 (Fengliu) · FDE_fengliu static site builder.

All templates, styles, scripts, processors, and checks live cleanly under scripts/site_builder/.
"""

import argparse
import json
import os
import shutil
import sys

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from site_builder.checker import run_checks
from site_builder.components import (
    build_article_pager_html,
    build_reading_sequence,
    build_search_modal_html,
    build_series_topbar_html,
    build_shared_footer,
    build_shared_shell_css,
    build_site_shell_js,
)
from site_builder.config import ROOT
from site_builder.pages.glossary import render_glossary_page
from site_builder.pages.homepage import render_homepage
from site_builder.pages.monograph import render_monograph_page
from site_builder.processor import (
    copy_clean_leaf_assets,
    externalize_base64_svgs,
    extract_h2_headings,
    inject_into_page,
    rewrite_internal_links,
)
from site_builder.seo import build_seo_geo_files, build_seo_head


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

    search_index = [
        {"tag": "术语", "title": t["term"], "sub": t["desc"], "url": f"glossary/#term-{t['id']}"}
        for t in catalog.get("glossary_terms", [])
    ]

    reading_seq = build_reading_sequence(catalog)
    published_slugs = [("", "1.0")]
    shell_css_article = build_shared_shell_css(is_homepage=False)
    search_dlg_html = build_search_modal_html()
    total_slimmed_svgs = 0

    for v in catalog["volumes"]:
        if v["status"] != "published":
            continue
        vol_id = v["id"]
        vslug = v["slug"]
        search_index.append({"tag": vol_id, "title": v["title"], "sub": v["summary"], "url": f"{vslug}/"})

        if v.get("parts"):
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

                search_index.append({"tag": p["code"], "title": p["title"], "sub": f"{vol_id} · {p['chapters']}", "url": f"{pslug}/"})
                for hid, htitle in extract_h2_headings(psrc):
                    search_index.append({"tag": p["code"], "title": htitle, "sub": p["title"], "url": f"{pslug}/#{hid}"})
                pseo = build_seo_head(
                    catalog, pslug,
                    f"{p['code']} {p['title']} · {v['title']}",
                    f"{v['title']} {p['part_label']}（{p['chapters']}）：{p['title']}。",
                    page_type="TechArticle", site_url=site_url,
                    breadcrumbs=[("首页", ""), (f"{v['num']} {v['short']}", vslug), (f"{p['code']} {p['title']}", pslug)],
                )
                ptopbar = build_series_topbar_html(catalog, pslug, vol_id, p["code"], has_article_toc=True)
                pfooter = build_shared_footer(catalog, pslug)
                ppager = build_article_pager_html(reading_seq, pslug)
                with open(os.path.join(p_dst_dir, "index.html"), "w", encoding="utf-8") as f:
                    f.write(inject_into_page(psrc, pslug, pseo, shell_css_article, ptopbar, pfooter, search_dlg_html, pager_html=ppager))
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
                search_index.append({"tag": vol_id, "title": htitle, "sub": v["short"], "url": f"{vslug}/#{hid}"})
            eseo = build_seo_head(
                catalog, vslug, v["title"], v["summary"],
                page_type="TechArticle", site_url=site_url,
                breadcrumbs=[("首页", ""), (f"{v['num']} {v['short']}", vslug)],
            )
            etopbar = build_series_topbar_html(catalog, vslug, vol_id, None, has_article_toc=True)
            efooter = build_shared_footer(catalog, vslug)
            epager = build_article_pager_html(reading_seq, vslug)
            with open(os.path.join(v_dst_dir, "index.html"), "w", encoding="utf-8") as f:
                f.write(inject_into_page(esrc, vslug, eseo, shell_css_article, etopbar, efooter, search_dlg_html, pager_html=epager))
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
                    ttopbar = build_series_topbar_html(catalog, vslug, vol_id, None, has_article_toc=False)
                    with open(os.path.join(v_dst_dir, "tools.html"), "w", encoding="utf-8") as tf:
                        tf.write(inject_into_page(tsrc, vslug, tseo, shell_css_article, ttopbar, efooter, search_dlg_html))
                    search_index.append({"tag": f"{vol_id} 工具", "title": f"{v['short']} · 在线交付工具包", "sub": v["title"], "url": f"{vslug}/tools.html"})

    gl_dir = os.path.join(out_dir, "glossary")
    os.makedirs(gl_dir, exist_ok=True)
    with open(os.path.join(gl_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(render_glossary_page(catalog, site_url=site_url))
    published_slugs.append(("glossary", "0.8"))

    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(render_homepage(catalog, site_url=site_url))
    with open(os.path.join(out_dir, "site-shell.js"), "w", encoding="utf-8") as f:
        f.write(build_site_shell_js(catalog, search_index))

    build_seo_geo_files(catalog, out_dir, published_slugs, site_url, sync_root=args.sync_root)

    # Emit Cloudflare Pages _headers for edge caching & security headers (ignored harmlessly by GitHub Pages)
    cf_headers = """/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN

/site-shell.js
  Cache-Control: public, max-age=86400, stale-while-revalidate=604800

/*.svg
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000

/*/*.svg
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000

/*/*/*.svg
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000

/og-cover.png
  Cache-Control: public, max-age=604800
"""
    with open(os.path.join(out_dir, "_headers"), "w", encoding="utf-8") as hf:
        hf.write(cf_headers)

    print(f"Built Clean-URL site into {out_dir} ({len(published_slugs)} pages, {len(search_index)} search entries, {total_slimmed_svgs} SVGs externalized)")

    if args.check and not run_checks(out_dir):
        sys.exit(1)


if __name__ == "__main__":
    main()
