# `site_builder` — 风柳骑士静态知识可视化出版引擎

面向「风柳骑士 · Knowledge Visualization」系列专著的**零依赖静态站点构建包**（仅使用 Python 3 标准库）。通过根目录的 `catalog.json` 驱动，将各卷独立离线 HTML / Markdown / 四色 SVG 统一装配为带 Clean-URL、三级弹出目录、AI-Native 伴学与 SEO/GEO 资产的线上静态站点。

---

## 目录结构与模块职责

```text
scripts/
├── build_site.py                  # 薄 CLI 入口：解析参数、串联构建流水线并生成 dist/_headers
├── smoke_test.mjs                 # Playwright 全站双视口（1440/390）运行时冒烟、溢出与埋点验收
└── site_builder/
    ├── config.py                  # 路径常量、Brand Logo 与 Lucide 风格线性 SVG 图标、泄漏校验规则
    ├── assets/                    # 前端真实样式与脚本（独立维护，告别 Python 字符串转义）
    │   ├── shell.css              # 顶栏、三级目录、四列页脚、翻页卡、用 AI 学、文末点赞与勘误条、暗黑主题
    │   ├── article-overrides.css  # 正文页专属覆盖：超宽屏羽化渐变/点阵、Scroll Reveal、三档版宽、移动端防溢出
    │   └── shell.js               # 主题切换、⌘K 检索、三级目录、用 AI 学、Umami 5 类事件埋点、点赞/勘误互动
    ├── components.py              # 公共 HTML 片段：顶栏、四列页脚、搜索弹窗、全站统一文末上下篇翻页卡
    ├── pages/
    │   ├── homepage.py            # 全站首页（编辑部书卷目录风，含 <title> 与 Umami）
    │   ├── monograph.py           # 多册专刊旗舰总览页（Hero 仪表条 + 学习路线图 + 分册卡片）
    │   └── glossary.py            # 核心术语词典页（DefinedTermSet）
    ├── processor.py               # 正文加工：SVG 外置瘦身、预注入 fl-has-toc 防 CLS、旧 #toc 空值保护
    ├── seo.py                     # SEO/GEO 资产：JSON-LD、robots.txt、sitemap.xml、llms.txt、llms-full.txt
    └── checker.py                 # 构建门禁自检：零内部文件泄漏、零断链、零缺失静态资产（依赖 beautifulsoup4）
```

---

## 常见维护速查

| 你想改什么 | 直接修改的文件 |
| :--- | :--- |
| 顶栏、页脚、目录抽屉、翻页卡、暗黑模式样式 | `assets/shell.css` |
| 超宽屏背景点阵、羽化渐变、三档版宽（`940/1180/1420px`） | `assets/article-overrides.css` |
| 快捷键（`⌘K` / `[` / `W`）、目录联动、用 AI 学提示词 | `assets/shell.js` |
| 顶栏菜单结构、四列页脚栏目、文末上下篇翻页逻辑 | `components.py` |
| 首页 / 专刊总览页 / 术语词典页布局 | `pages/homepage.py` / `pages/monograph.py` / `pages/glossary.py` |
| 新增卷目、分册或术语 | 根目录 `catalog.json`（无需改动引擎代码） |

---

## 本地构建与校验

```bash
# 在仓库根目录执行：构建 dist/、同步根目录索引并运行断链与泄漏门禁
python3 scripts/build_site.py --out dist --sync-root --check

# 运行 Playwright 全站双视口冒烟测试（CI 同款门禁）
NODE_PATH=/tmp/pw-smoke/node_modules node scripts/smoke_test.mjs dist

# 本地静态预览
python3 -m http.server 8080 --directory dist
```

> **Cloudflare Pages 构建提示**：纯净 Python 环境未预装 `beautifulsoup4`，构建命令需写为 `pip install beautifulsoup4 && python3 scripts/build_site.py --out dist --site-url https://<domain>/ --check`。

## 复用到其他系列（如 JEV 手册）

只需将 `scripts/build_site.py` 与整个 `scripts/site_builder/` 目录复制到目标仓库，并按相同 schema 准备该仓库的 `catalog.json` 与各卷源稿即可开箱构建。
