# 风柳骑士 · FDE 企业级 AI 交付实战（01 — 08）

面向前线部署工程师（Forward Deployed Engineer）的知识可视化开源专著与静态站点工程。

## 本地构建与预览

```bash
# 构建完整站点到 dist/ 并执行链接与泄漏自检
python3 scripts/build_site.py --out dist --sync-root-index --check

# 本地起静态服务预览完整跳转与顶部全系列切换栏
python3 -m http.server 8080 --directory dist
```

构建后自动生成：
- 首页（编辑部书卷目录风）与全站所有阅读页的顶部固定篇目切换栏；
- 后台静默 SEO / GEO 资产：`robots.txt`、`sitemap.xml`、`llms.txt`、`llms-full.txt` 与页面级 JSON-LD 结构化数据。

## 如何新增 `FDE-05` — `FDE-08`

1. 按 `fengliu-knowledge-viz` 规范生成对应分册文件夹（如 `FDE-05/`）；
2. 在 `catalog.json` 中将该篇 `status` 改为 `"published"` 并补齐 `entry`、`md`、`svg_count`、`tool_count`；
3. 提交并 `git push` 到 `main` 分支，GitHub Actions 将自动重新构建、校验并部署上线。

## GitHub Pages 自动部署配置

1. 在 GitHub 新建仓库后推送本目录代码到 `main` 分支；
2. 打开仓库 **Settings → Pages → Build and deployment → Source**，选择 **GitHub Actions**；
3. 推送后即可通过 `https://<你的GitHub用户名>.github.io/<仓库名>/` 访问（若绑定自定义域名，添加根目录 `CNAME` 文件并在仓库 Variables 中设置 `SITE_URL` 即可）。
