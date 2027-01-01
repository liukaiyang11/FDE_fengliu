<p align="center">
  <img src="./og-cover.png" alt="风柳骑士 · FDE 企业级 AI 交付实战" width="100%" />
</p>

# 风柳骑士 · FDE 企业级 AI 交付实战（全八卷完结）

> 从大模型产业链与商业立项，到现场业务诊断、企业数据治理与 Ontology 本体工程，再到 AI 应用架构、生产级工程与治理、项目管理验收与商业产品化复制——一套面向 **前线部署工程师（Forward Deployed Engineer, FDE）** 的知识可视化开源专著。

- **在线交互阅读（双线高速托管）**：
  - **Cloudflare Pages（国内推荐）**：[https://fde-fengliu.pages.dev/](https://fde-fengliu.pages.dev/)
  - **GitHub Pages（官方主站）**：[https://liukaiyang11.github.io/FDE_fengliu/](https://liukaiyang11.github.io/FDE_fengliu/)
- **AI 时代伴学入口（AI-Native）**：
  - 全站目录索引（给 ChatGPT / Claude / Codex / Cursor 按需读取）：[`llms.txt`](https://liukaiyang11.github.io/FDE_fengliu/llms.txt)
  - 全八卷纯文本合集（适合 NotebookLM / Gemini 长上下文整本导入）：[`llms-full.txt`](https://liukaiyang11.github.io/FDE_fengliu/llms-full.txt)
  - 每篇正文均自带同路径干净 Markdown（`article.md`）与右下角 **「✦ 用 AI 学」** 伴学面板，支持一键复制、苏格拉底式提问与 Codex 实战演练。
- **全站规模**：**8 卷 · 24 篇正文（含 3 部多册专刊） · 510 张四色规范 SVG · 100+ 离线交互实验 / 估算器 / 交付表**

---

## 全系列八卷目录（FDE-01 — FDE-08）

| 卷号 | 主题 | 形态与规模 | 在线阅读 |
| :--- | :--- | :--- | :--- |
| **01** | **为什么 AI 时代需要 FDE？从大模型产业链到企业交付** | 单篇长文 · 16 图 · 1 交互工具 | [在线阅读 →](https://liukaiyang11.github.io/FDE_fengliu/01-why-fde/) |
| **02** | **企业商业与项目立项：一个 AI 项目到底值不值得做？** | 单篇长文 · 25 图 · 4 交互工具 | [在线阅读 →](https://liukaiyang11.github.io/FDE_fengliu/02-ai-project-business/) |
| **03** | **业务诊断与需求分析：从客户现场到可执行方案** | 单篇长文 · 32 图 · 4 交互工具 | [在线阅读 →](https://liukaiyang11.github.io/FDE_fengliu/03-business-diagnosis/) |
| **04** | **从企业数字化到 AI 原生化：数据治理与 Ontology 本体工程实战** | **六册专刊** · 18 章 · 174 图 · 44 交互实验 | [专刊总览 →](https://liukaiyang11.github.io/FDE_fengliu/04-ontology-engineering/) |
| **05** | **AI 应用架构与开发：从知识检索、工具调用到智能体的工程化技术体系** | **七册专刊** · 21 章 · 186 图 · 23 交互实验 | [专刊总览 →](https://liukaiyang11.github.io/FDE_fengliu/05-ai-application-architecture/) |
| **06** | **生产级工程与治理：系统集成、安全权限、推理基础设施与高可用评测** | **六册专刊** · 20 章 · 55 图 · 7 交互实验 + 现场工具包 | [专刊总览 →](https://liukaiyang11.github.io/FDE_fengliu/06-production-eval-guardrails/) |
| **07** | **项目管理与验收：从第一场启动会，到最后一笔尾款** | 单篇长文 · 11 图 · 14 张离线交付表 | [在线阅读 →](https://liukaiyang11.github.io/FDE_fengliu/07-delivery-governance-scale/) ｜ [交付工具包 →](https://liukaiyang11.github.io/FDE_fengliu/07-delivery-governance-scale/tools.html) |
| **08** | **产品化与商业复制：从交付一个 AI 项目，到经营一家 AI 公司** | 单篇长文 · 9 图 · 平台投入测算器 | [在线阅读 →](https://liukaiyang11.github.io/FDE_fengliu/08-fde-assets-compounding/) |

> 另附全站 [核心术语词典（Glossary）](https://liukaiyang11.github.io/FDE_fengliu/glossary/) 与 `⌘K` 全站即时检索。

---

## 仓库目录结构

```text
FDE_fengliu/
├── FDE-01/ ~ FDE-08/       # 各卷离线可读 HTML、干净 Markdown、四色规范 SVG 与配套现场工具包
├── catalog.json            # 全站卷目、分册、术语词典唯一数据源
├── functions/api/engage.js # Cloudflare Pages Function（全站点赞与读者勘误反馈边缘接口）
├── scripts/build_site.py   # 静态站点构建器（Clean-URL、三级目录、AI 伴学、SEO/GEO、_headers）
├── scripts/smoke_test.mjs  # Playwright 全站 30 页双视口运行时冒烟与溢出验收脚本
├── .github/workflows/      # GitHub Actions 自动构建、Playwright 门禁发布与数据库防休眠
├── llms.txt / sitemap.xml  # 面向搜索引擎与 AI Agent 的索引文件
└── viz-profile.json        # 「风柳骑士 · Knowledge Visualization」出版配置
```

> 说明：`dist/` 为构建产物，原始草稿（`raw/`、`*.zip`、`png/`）与本地研究笔记（`docs/`）均由 `.gitignore` 隔离在本地不入库；推送 `main` 后会自动触发 **GitHub Pages（含 Playwright 冒烟门禁）** 与 **Cloudflare Pages** 双线同步构建发布。

---

## 本地构建与预览

```bash
# 构建完整站点到 dist/，同步根索引，并执行断链/泄漏自检
python3 scripts/build_site.py --out dist --sync-root --check

# （可选）运行 Playwright 全站 30 页双视口冒烟测试（0 报错、0 溢出）
NODE_PATH=/tmp/pw-smoke/node_modules node scripts/smoke_test.mjs dist

# 本地启动静态服务预览
python3 -m http.server 8080 --directory dist
```

---

## 作者与姊妹专栏

- **作者**：风柳骑士 (Fengliu) · [知乎主页](https://www.zhihu.com/people/pi-pi-kai-9-84)
- **姊妹专著**：[AI 决策模型深度研究（JEV 手册）](https://liukaiyang11.github.io/JEV_fengliu/)
