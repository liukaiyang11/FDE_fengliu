# FDE_fengliu 站点架构与视觉规范（SITE_SPEC）

> **品牌唯一事实源**：遵循 `fengliu-design-system` 与 `fengliu-knowledge-viz`，与兄弟站 [JEV_fengliu](https://liukaiyang11.github.io/JEV_fengliu/) 保持视觉血脉与工程标准 100% 统一。  
> **线上地址**：`https://liukaiyang11.github.io/FDE_fengliu/`  
> **代码仓库**：`https://github.com/liukaiyang11/FDE_fengliu`

---

## 1. 品牌身份与视觉色阶（亮 / 暗双主题）

| 语义角色 | CSS 变量 | 亮色模式（默认） | 暗色护眼模式 (`[data-theme="dark"]`) |
| :--- | :--- | :--- | :--- |
| 主画布底色 | `--p` | `#F5F4EF`（暖纸白） | `#0F141B`（深炭蓝） |
| 主文字 / 结构线 | `--n` | `#172B3A`（深墨蓝） | `#E8E6DF`（暖象牙白） |
| 唯一主强调色 | `--o` | `#D96C37`（焦橙） | `#E8824D`（柔亮焦橙） |
| 次级文字 / 图注 | `--g` | `#56616C`（石墨灰） | `#98A4B3`（冷灰） |
| 浮起表面 / 弹层 | `--surface` | `#FAF9F6` | `#161E28` |
| 细分割线 | `--line` | `#172b3a2b` | `rgba(232,230,223,.15)` |
| 轻洗底色 | `--wash` | `#172b3a08` | `rgba(232,230,223,.05)` |

- **主题持久化**：使用 `localStorage['fengliu-theme']`，在 `<head>` 首屏同步初始化（防白屏闪烁）；首页与全站所有阅读页共享状态。
- **暗色配图护眼**：`[data-theme="dark"] figure img` 应用适度柔化滤镜与边框（`filter: brightness(.92) contrast(1.03)`），保证暖纸底 SVG 清晰不刺眼。

---

## 2. 信息架构与导航规范

1. **首页形态（方案 A · 编辑部书卷目录风）**：
   - 无边框卡片，以极简细横线卷目表呈现 `01`–`08` 主线；
   - 多册专刊（如 `FDE-04`）在索引行下方原地缩进展开 `04.1`–`04.6` 分册清单与配套开源工程条（`enterprise-ontology-lab`）；
   - **界面纯净原则**：所有面向搜索引擎与 AI 爬虫的产物（`llms.txt`、`sitemap.xml`、`robots.txt`、`GEO` 标签）**绝不在页面 UI 上展示**。
2. **全局顶部固定导航栏（首页与所有阅读页统一）**：
   - **左区**：风柳骑士几何 Logo（点击回首页）+ `风柳骑士` + `FDE 专著` 徽章；
   - **中区**：全系列篇目快速切换（`01` `02` `03` `04 ▾`（展开总览 + P1–P6）`05–08`），高频切换 0ms 瞬切；
   - **右区**：`🔍 检索 ⌘K` 按钮 + `🌙 / ☀️` 亮暗主题切换 + `GitHub Star ★` 按钮（实时拉取仓库 Star 数，失败降级为 `★`）；
   - **移动端**：自动收纳篇目切换至紧凑下拉菜单，保持 0 横向溢出。
3. **`⌘K` 全站检索弹窗**：
   - 构建时自动提取全部已发布篇目、分册、章节（`H2`/`H3`）与核心术语，内置到轻量全站检索索引中（离线与线上均可用）；
   - 支持 `⌘K` / `Ctrl+K` 呼出、`Esc` 关闭、键盘上下选择与回车跳转。
4. **出版级三栏 Footer（全站统一）**：
   - **左栏**：风柳骑士品牌简介 + GitHub 仓库 + 知乎主页（`https://www.zhihu.com/people/pi-pi-kai-9-84`）；
   - **中栏**：全系列已发布篇目直链；
   - **右栏**：开源共建（Star / Issues 勘误）+ 兄弟专著互链（`JEV_fengliu`）；
   - **底栏**：版权署名 + 不蒜子静默 PV/UV 统计（默认隐藏，加载成功才显示）+ 最近更新日期 + 返回顶部。

---

## 3. 后台静默 SEO & GEO 规范（界面零露出）

1. **页面 `<head>` 静默声明**：
   - `favicon.svg`（FDE 家族化图标）；
   - `description`、`keywords`、`author`、`robots: index, follow, max-snippet:-1, max-image-preview:large`、`canonical`；
   - `<link rel="alternate" type="text/markdown">` 指向 `llms.txt` 与 `llms-full.txt`；
   - OpenGraph & Twitter Card（配自动生成的四色品牌封面 `og-cover.svg`）；
   - JSON-LD：`WebSite` / `Book` / `TechArticle` / `BreadcrumbList` + 全系列核心术语 `DefinedTermSet`。
2. **站点根目录静默产物**：
   - `robots.txt`（放行主流搜索与 AI 爬虫：`GPTBot`、`OAI-SearchBot`、`ChatGPT-User`、`PerplexityBot`、`ClaudeBot`、`Google-Extended`）；
   - `sitemap.xml`（全部已发布页面与 `lastmod`）；
   - `llms.txt`（含 `Core Topics`、每篇 Markdown + 交互网页双链、Full Corpus 索引）与 `llms-full.txt`（全系列干净 Markdown 合集）。

---

## 4. 构建、Git 边界与 CI/CD 规范

- **唯一配置源**：`catalog.json`；
- **构建命令**：`python3 scripts/build_site.py --out dist --sync-root-index --check`；
- **Git 严禁追踪**：`dist/`、`**/png/`、`*.zip`、`**/raw/`、`原始粘贴文本.txt`、`原始文稿.md`、`.DS_Store`；
- **自动化部署**：`.github/workflows/deploy.yml` 在每次推送 `main` 时自动构建、执行泄漏与 0 断链门禁校验，并部署到 GitHub Pages。
