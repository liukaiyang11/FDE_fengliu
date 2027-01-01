# AGENTS.md — `FDE_fengliu` 仓库协作公约

本仓库是「风柳骑士 · FDE 企业级 AI 交付实战（全八卷）」的开源知识可视化专著站点，采用零 Node 依赖的 Python 静态构建系统 + Cloudflare Pages 边缘函数。

## 1. 核心命令与发布门禁

- **构建与静态校验**（修改页面、脚本或 `catalog.json` 后必跑）：
  ```bash
  python3 scripts/build_site.py --out dist --sync-root --check
  ```
- **运行时冒烟验收**（全站 30 页桌面 `1440×900` + 移动端 `390×844`，断言 0 报错、0 溢出、Umami 覆盖与核心交互）：
  ```bash
  NODE_PATH=/tmp/pw-smoke/node_modules node scripts/smoke_test.mjs dist
  ```
- GitHub Actions（`.github/workflows/deploy.yml`）会在推送 `main` 时强制执行上述两道门禁，不通过则阻断发布。

## 2. 内容与视觉红线

- **原稿保护**：严禁擅自删减、摘要或改写 `FDE-01/` ~ `FDE-08/` 中已定稿的正文、表格、公式、代码块与图注；新增交互实验（如 `FDE-05-P1` 的 GSAP 架构演进与 Three.js 3D 实验室）须完整保留原稿并支持离线降级。
- **视觉体系**：严格遵循 `fengliu-design-system` 锁定四色（暖纸白 `#F5F4EF` / 深墨蓝 `#172B3A` / 焦橙 `#D96C37` / 石墨灰 `#56616C`）及暗色模式 CSS 变量，禁止引入品牌外杂色或外链阻塞式 Google Fonts。
- **技能协同**：单篇/图解制作遵循 `fengliu-knowledge-viz`，整站质检与性能基线遵循 `fengliu-site-qa`。

## 3. 架构与安全边界

- **双线自动托管**：推送 `main` 同时触发 GitHub Pages（`liukaiyang11.github.io/FDE_fengliu`）与 Cloudflare Pages（`fde-fengliu.pages.dev`）。
- **边缘接口与密钥**：`functions/api/engage.js` 为全站点赞与读者勘误反馈接口（后端为 Supabase Postgres + RLS），由 `.github/workflows/keepalive.yml` 每 3 天探活防休眠。**严禁**将 `SUPABASE_SERVICE_ROLE_KEY`、`IP_SALT` 等任何密钥写入代码或提交到 Git（仅存于 Cloudflare Pages 加密环境变量）。
- **本地隔离目录**：`dist/`、`docs/`、`**/raw/`、`**/png/`、`*.zip` 均已在 `.gitignore` 中隔离，切勿强行 `git add -f` 提交私人调研文档或原始大文件。
