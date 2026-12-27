# FDE_fengliu SEO & GEO 工程规范（SEO_GEO_SPEC）

> **文档定位**：本文件是 `FDE_fengliu`（[https://liukaiyang11.github.io/FDE_fengliu/](https://liukaiyang11.github.io/FDE_fengliu/)）在传统搜索引擎优化（SEO）与生成式引擎引用优化（GEO / AEO）方面的唯一工程规范与迭代台账。后续所有 SEO / GEO 改造均同步更新至此文档。  
> **展示铁律**：所有面向搜索引擎与 AI 爬虫的底层资产（`robots.txt`、`sitemap.xml`、`llms.txt`、`llms-full.txt`、JSON-LD）均保持**后台静默运行**，绝不在面向人类读者的前端 UI 中堆砌暴露。

---

## 1. Clean URL 语义化路由规范

本地源目录继续保持 `FDE-01/` ~ `FDE-08/`（兼容 `fengliu-knowledge-viz` 离线单文件交付流），线上发布包 `dist/` 统一映射为全小写、含英文核心关键词、零 `.html` 后缀的目录式 Clean URL（`dist/<slug>/index.html`）：

| 篇目 / 页面 | 本地源路径 | 线上 Clean URL（相对站点根） |
| :--- | :--- | :--- |
| 官网首页 | `index.html` | `/` |
| 第一篇：FDE 定位 | `FDE-01/FDE-01.html` | `/01-why-fde/` |
| 第二篇：商业立项 | `FDE-02/FDE-02.html` | `/02-ai-project-business/` |
| 第三篇：业务诊断 | `FDE-03/FDE-03.html` | `/03-business-diagnosis/` |
| 第四篇总览 | `FDE-04/index.html` | `/04-ontology-engineering/` |
| 第四篇 PART 01 | `FDE-04/FDE-04-P1/FDE-04-P1.html` | `/04-ontology-engineering/part-1-data-discovery/` |
| 第四篇 PART 02 | `FDE-04/FDE-04-P2/FDE-04-P2.html` | `/04-ontology-engineering/part-2-data-governance/` |
| 第四篇 PART 03 | `FDE-04/FDE-04-P3/FDE-04-P3.html` | `/04-ontology-engineering/part-3-ontology-modeling/` |
| 第四篇 PART 04 | `FDE-04/FDE-04-P4/FDE-04-P4.html` | `/04-ontology-engineering/part-4-rag-semantic-layer/` |
| 第四篇 PART 05 | `FDE-04/FDE-04-P5/FDE-04-P5.html` | `/04-ontology-engineering/part-5-mcp-skills-harness/` |
| 第四篇 PART 06 | `FDE-04/FDE-04-P6/FDE-04-P6.html` | `/04-ontology-engineering/part-6-delivery-sop-platform/` |
| 核心术语词典 | 构建生成 | `/glossary/` |

---

## 2. HTML 爬虫信噪比与性能瘦身规范

- **外链 SVG 异步解码瘦身**：本地源稿保留 Base64 内嵌 SVG（支持离线单文件分发），但构建线上 `dist/` 时自动按内容哈希将 `<img src="data:image/svg+xml;base64,...">` 还原为外链 `<img src="svg/<file>.svg" decoding="async">`；
- **收益**：单页 HTML 体积平均瘦身 **75%–85%**（如 `P6` 从 ~585 KB 降至 ~100 KB 以内），大幅降低首屏加载时间（LCP），避免搜索引擎与 AI 抓取器在读取正文前触发字节截断阈值。

---

## 3. 爬虫发现与 AI 语料索引基建

构建脚本自动在 `dist/`（并同步一份至仓库根目录留档）生成以下标准文件：

1. **`robots.txt`**：显式放行 `*` 以及主流 AI 搜索与引用爬虫（`GPTBot`、`OAI-SearchBot`、`ChatGPT-User`、`PerplexityBot`、`ClaudeBot`、`Google-Extended`），并声明绝对路径 `Sitemap`。
2. **`sitemap.xml`**：覆盖全部已发布 Clean URL（首页、`01`–`04`、第四篇 6 分册、`/glossary/`）及最新 `lastmod`。
3. **`llms.txt`**：面向大模型与 Agent 的结构化站点地图，包含 `Core Topics`、每篇 Clean URL 网页版与纯净 Markdown 版双链、核心术语及 `llms-full.txt` 入口。
4. **`llms-full.txt`**：合并全部已发布篇目的无噪声 Markdown 全文语料，零 Base64 冗余，专供 AI 深度检索与准确引用。
5. **HTML `<head>` 静默声明**：
   - `<link rel="canonical">`（始终指向带尾斜杠的 Clean URL）；
   - `<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">`；
   - `<link rel="alternate" type="text/markdown">` 指向 `llms.txt` 与 `llms-full.txt`；
   - OpenGraph & Twitter Card 统一指向标准 `1200×630` PNG 封面 `og-cover.png`（兼容微信、飞书、X、LinkedIn 链接卡片）。

---

## 4. 结构化数据（JSON-LD Schema）与 `/glossary/`

- **首页 `/`**：`WebSite` + `Person`（`sameAs` 关联 GitHub 与知乎主页）+ `DefinedTermSet`。
- **专刊总览 `/04-ontology-engineering/`**：`Book` + `BreadcrumbList`。
- **单篇与分册页**：`TechArticle` + `BreadcrumbList`（含 `isPartOf` 归属关系与 `dateModified`）。
- **术语词典 `/glossary/`**：独立静态页，汇集全系列核心概念（FDE、Ontology、SoR、MDM、Semantic Layer、RAG、MCP、Skills、Agent Harness、Golden Dataset 等），每条具备独立 `#term-*` 锚点、简明定义、所属篇目直链及完整 `DefinedTermSet` Schema，极大提升被 AI 回答定义类问题时的直接引用率。

---

## 5. 站外收录与细粒度监控路线图

### 5.1 搜索引擎主动提交清单（手工一次即可长期生效）
- [ ] **Google Search Console**：添加属性 `https://liukaiyang11.github.io/FDE_fengliu/` 并提交 `sitemap.xml`；
- [ ] **Bing Webmaster Tools**（ChatGPT Search 高度依赖 Bing 索引）：导入站点并提交 `sitemap.xml`；
- [ ] **兄弟站双向内链**：`FDE_fengliu` ↔ `JEV_fengliu` 页脚双向互链，传递域内权重。

### 5.2 流量与阅读行为细粒度监控选型
- **当前基线**：底栏保留不蒜子（汇总整个 `liukaiyang11.github.io` 域名的 UV/PV，零配置展示）；
- **进阶细粒度监控（按需择一接入，均提供免费额度、支持按子路径 `/FDE_fengliu/` 独立隔离统计）**：
  1. **Cloudflare Web Analytics**（推荐首选）：永久免费、零 Cookie、不拖慢首屏、按具体页面路径统计 PV/UV、来源 Referrer、设备与 Core Web Vitals（LCP/CLS）；
  2. **Umami Cloud / 自托管**：开源轻量，可视化按篇目/分册维度看停留时长、跳出率、外链点击（如 GitHub Star / 知乎点击转化）；
  3. **GoatCounter**：极简隐私友好型静态站统计，按子路径精准区分每篇文章阅读量；
  4. **Microsoft Clarity**（深度阅读体验分析）：永久免费，可看读者在长文中的**滚动深度热力图**与交互工具点击热区。

---

## 6. 变更记录

- **2026-12-27（v1.0）**：确立 Clean URL 语义化路由、线上外链 SVG 瘦身、`og-cover.png` 社交封面、独立 `/glossary/` 术语词典页、全爬虫 `robots.txt`、`sitemap.xml`、`llms.txt` / `llms-full.txt` 与 JSON-LD 规范。
