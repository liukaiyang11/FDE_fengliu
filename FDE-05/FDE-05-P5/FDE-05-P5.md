# 第五篇：AI 应用架构与开发（PART 05）：Skills——可复用能力的封装

> **副标题**：从提示词工程走向技能工程，从一次性任务执行走向可持续积累的 AI 能力体系（第 13–15 章）  
> **作者**：风柳骑士  
> **离线交互阅读版**：[FDE-05-P5.html](./FDE-05-P5.html)

---

在研究 AI Agent 的过程中，我越来越意识到一个问题：随着大模型的能力不断增强，真正值得长期积累的技术资产是什么？

模型可以更换，Agent 框架可以更换，甚至整个应用的技术架构都可能随着产业的发展而发生变化。但是，我们在长期业务实践中积累的专业知识、操作方法、执行流程、业务规则、工具和评估标准，不应该随着技术框架的变化而消失。

例如，我在研究 GEO（生成式引擎优化）时，会不断重复关键词分析、竞品研究、内容生产、素材匹配、内容分发与效果评估等工作。

在进行知识内容创作时，也会不断重复文章组织、架构图绘制、视觉风格控制、Markdown 与 HTML 文档输出等工作。

如果每一次都需要重新告诉 AI 如何完成这些任务，那么我们只是使用 AI 完成了一次工作，并没有真正沉淀下来这项能力。

而 Skills 的价值，就是将这些已经被验证的任务执行方法，转化为能够被智能体发现、加载、执行、评估和持续迭代的能力资产。

![图 5–13–01：从任务经验到技能资产的演进（概念示意）](svg/5-13-01.svg)

*图 5–13–01：从任务经验到技能资产的演进（概念示意）*

## 第 13 章：Skills 的本质与能力抽象

### 13.1 到底什么是 Skill？

Skill（技能）本质上是一种面向智能体的可复用任务能力封装方式。

它将完成某一类任务所需要的专业知识、操作指导、执行流程、参考资料、工具依赖及辅助程序组织在一起，使智能体能够在适当的任务场景中使用这些能力。

在开放的 Agent Skills 规范中，一个技能通常表现为包含 `SKILL.md` 及可选脚本、参考资料、资源文件的目录。ChatGPT、Codex 和 Claude Code 等运行环境均已提供相应的技能支持，不过具体加载机制和扩展配置并不完全相同。

> 参考来源：[Agent Skills Overview（agentskills.io）](https://agentskills.io/home)

从工程角度出发，我更愿意将一个完整的 Skill 理解为以下几个部分的组合。

| 组成部分             | 核心职责           |
| ---------------- | -------------- |
| Metadata（元数据）    | 描述技能是什么、什么时候使用 |
| Instructions（指令） | 告诉智能体如何执行任务    |
| Knowledge（知识）    | 提供完成任务所需的专业知识  |
| Procedure（流程）    | 定义任务的执行步骤      |
| Scripts（脚本）      | 执行确定性的计算与操作    |
| References（参考资料） | 补充专业文档和详细规则    |
| Assets（资源）       | 提供模板、图片及其他素材   |
| Dependencies（依赖） | 描述所需的工具、服务与环境  |
| Evaluation（评估）   | 验证任务是否正确完成     |

其中，后面几项是完整技能工程的设计维度，并不代表开放规范要求每一个 Skill 都必须包含这些独立字段或目录。

一个简单的 Skill 可能只有一个 Markdown 文件，而一个复杂的 Skill 可以接近一个小型软件工程。

![图 5–13–02：Skill 的能力封装结构与外部工具依赖](svg/5-13-02.svg)

*图 5–13–02：Skill 的能力封装结构与外部工具依赖*

需要特别强调的是：**Skill 本身不一定是一个独立运行的服务。**

在常见的 Agent Skills 实现中，Skill 是由运行环境解释和使用的能力包。它可以包含可执行程序，但是否执行、如何执行、执行时拥有什么权限，通常由 Agent Runtime（智能体运行时）或 Harness 决定。

这也是 Skill 与传统软件函数、API 服务的重要区别。

### 13.2 Skill 与 Prompt 的区别

很多人第一次接触 Skill 时，会认为 Skill 就是一个写得更加详细的 Prompt。

这个理解有一定道理，但并不完整。

Prompt（提示词）通常解决的是如何指导大模型完成当前任务。而 Skill 进一步解决的是如何将这种指导方法系统化、标准化，并提供相关资源，使其可以在不同任务中持续复用。

例如，一个简单的提示词可能是：

```text
请根据关键词“企业AI知识库”，
生成一篇3000字左右的GEO优化文章，
包含标题、正文、FAQ和总结。
```

这个提示词可以完成一次文章创作。

但当我们真正开始运营一个 GEO 内容生产系统时，会发现还有很多问题需要解决：

- 关键词从哪里获得？
- 如何判断搜索意图？
- 如何区分产品介绍类、知识科普类和商业决策类关键词？
- 哪些品牌信息允许使用？
- 哪些数据必须有真实来源？
- 如何处理文章中的图片？
- 如何判断文章是否符合内容质量规范？
- 生成结果如何交给分发系统？
- 如何避免重复内容？

这些内容可能被组织成一个完整的 Skill。

| 对比维度 | Prompt   | Skill         |
| ---- | -------- | ------------- |
| 主要目标 | 指导模型完成任务 | 沉淀可复用任务能力     |
| 内容形态 | 文本或消息模板  | 指令、脚本及资源目录    |
| 使用方式 | 直接传入模型   | 显式或自动加载       |
| 任务流程 | 依赖提示词描述  | 可以形成结构化执行规范   |
| 外部工具 | 由调用环境提供  | 可以描述工具依赖与使用方法 |
| 参考知识 | 通常随提示词提供 | 可以按需加载        |
| 验证机制 | 需要额外设计   | 可以将测试和验证纳入能力包 |
| 维护方式 | 修改文本或模板  | 可以进行版本化工程管理   |

这并不意味着 Prompt 不能具备复用性，也不意味着 Skill 一定需要复杂的目录结构。

实际上，Prompt 仍然是构建 Skill 的重要组成部分。

**Skill 工程不是取代 Prompt 工程，而是在 Prompt 工程的基础上，将任务执行方法进一步组织成可维护、可复用的工程资产。**

### 13.3 Skill 与 Tool 的区别

Tool（工具）主要解决的是智能体能够执行什么动作。

Skill 则主要解决智能体应该如何组合已有能力完成一类任务。

以 GEO 内容生产为例：

| Tool                       | 职责     |
| -------------------------- | ------ |
| `search_keywords()`        | 查询关键词  |
| `get_competitor_content()` | 获取竞品内容 |
| `search_knowledge_base()`  | 检索企业知识 |
| `validate_article()`       | 校验文章   |
| `save_article()`           | 保存文章   |

这些 Tool 分别提供了一个独立的操作能力。

但是，单纯将这些工具全部交给 Agent，并不意味着 Agent 就一定知道如何完成高质量的 GEO 内容生产。

因此，需要通过 Skill 来定义：

1. 首先分析关键词与搜索意图。
2. 然后获取相关参考资料。
3. 根据资料制定文章结构。
4. 按照品牌规范生成正文。
5. 执行文章质量校验。
6. 将通过校验的文章保存。

Tool 是操作能力，Skill 是完成任务的方法。

![图 5–13–03：Skill 对多个底层 Tool 的组织与使用](svg/5-13-03.svg)

*图 5–13–03：Skill 对多个底层 Tool 的组织与使用*

当然，一个 Skill 也可以只调用一个 Tool，或者完全不调用工具。例如，文章改写、代码审查指导等技能可以主要依靠指令和模型本身完成。

另外，运行环境也可以将一个完整的 Skill 封装成新的可调用工具。因此，Skill 和 Tool 的区别主要在于能力抽象层次，而不是二者在实现上绝对互斥。

### 13.4 Skill 与 MCP 的区别

这是目前 AI 应用开发中非常值得讲清楚的一组概念。

MCP（Model Context Protocol，模型上下文协议）主要解决外部信息和工具如何通过统一协议接入 AI 应用的问题。

Skill 主要解决接入这些能力之后，如何使用它们来完成具体任务的问题。

MCP 服务可以提供 Tools、Resources 和 Prompts 等能力；Skill 则可以描述如何选择、组合和使用这些能力。

> 参考来源：[Agent Skills Overview（agentskills.io）](https://agentskills.io/home)

例如，在一个销售运营系统中，我们可以开发一个 CRM MCP Server，使其能够提供：

```text
get_customer
query_orders
get_followup_history
create_followup_task
update_customer_status
```

但如果用户希望完成一次客户跟进计划的生成，就需要定义相应的业务执行方式。

```text
customer-followup Skill

1. 获取客户基本信息。
2. 查询客户历史沟通记录。
3. 分析客户当前所处销售阶段。
4. 识别客户尚未解决的问题。
5. 生成下一次跟进建议。
6. 经授权后创建跟进任务。
```

MCP 提供访问业务系统的标准通道，而 Skill 组织使用业务能力的过程。

![图 5–13–04：Skill 与 MCP 在业务系统中的协作关系（典型实现示意）](svg/5-13-04.svg)

*图 5–13–04：Skill 与 MCP 在业务系统中的协作关系（典型实现示意）*

| 对比维度       | Skill    | MCP                   |
| ---------- | -------- | --------------------- |
| 核心定位       | 任务能力封装   | 标准化连接协议               |
| 解决问题       | 如何完成任务   | 如何访问外部能力              |
| 主要组成       | 指令、脚本、资源 | Host、Client、Server    |
| 是否必须联网     | 否        | 否，支持本地通信              |
| 是否必须独立部署服务 | 否        | 需要相应的 Server 实现，可本地运行 |
| 是否可以单独使用   | 可以       | 可以                    |
| 是否可以组合     | 可以依赖 MCP | 可为 Skill 提供能力         |

这也给我们提供了一个很实用的工程判断标准。

如果要将企业数据库、CRM、搜索服务、图片生成服务等能力统一提供给不同的 AI 应用，可以优先考虑 MCP。

如果要将关键词研究、业务分析、客户跟进、文章编写等任务方法沉淀下来，则可以优先考虑 Skill。

### 13.5 Skill 与 Workflow 的区别

Workflow（工作流）和 Skill 都可以描述任务执行过程，但二者对于执行逻辑的约束方式有所不同。

例如，我们定义一个订单审核 Workflow：

![图 5–13–04b：Workflow 控制流与 Skill 能力模块的分工](svg/5-13-04b.svg)

*图 5–13–04b：Workflow 控制流与 Skill 能力模块的分工*

这里的执行流程主要由代码或工作流引擎控制。

节点之间如何连接，什么时候进入人工审批，失败之后如何处理，都可以通过明确的规则来约束。

而一个订单分析 Skill 可能是：

```text
1. 查询订单以及关联客户信息。
2. 根据订单类型分析风险。
3. 获取相关库存与财务信息。
4. 输出订单分析报告。
5. 对于高风险订单，建议进入人工审批。
```

在一种典型的指令式 Skill 实现中，具体什么时候检索更多信息、如何分析风险、采取何种分析路径，可以由智能体结合上下文进行判断。

| 对比维度   | Workflow   | 指令驱动的 Skill    |
| ------ | ---------- | -------------- |
| 执行路径   | 通常明确预定义    | 可根据任务动态调整      |
| 控制主体   | 流程引擎或代码    | Agent 与运行环境    |
| 状态管理   | 通常有明确状态定义  | 依赖运行时或技能实现     |
| 结果可预测性 | 相对较高       | 取决于模型与实现       |
| 异常处理   | 可由程序严格控制   | 可由指令引导，也可嵌入代码  |
| 适用任务   | 稳定、可规则化的流程 | 需要专业知识与动态判断的任务 |

在实际开发中，没有必要在二者之间做非此即彼的选择。

完全可以采用：

- Skill 调用一个 Workflow。
- Workflow 的某个节点加载一个 Skill。
- Skill 内部包含确定性的脚本。
- Agent 根据任务选择 Skill，再由 Skill 触发业务流程。

尤其是涉及订单提交、付款、合同审批、文章正式发布等具有外部副作用的操作时，不应该仅仅依靠 Markdown 中的自然语言要求来控制，而应当引入程序级校验、权限检查及必要的人工审批。

### 13.6 Skill 与 Agent 的关系

Agent（智能体）是任务执行主体，Skill 是其可以使用的一类能力资产。

一个 Agent 可以拥有多个 Skill，也可以在完成任务的过程中按需加载新的 Skill。

例如，企业销售 Agent 可以拥有以下技能：

![图 5–13–05：一个 Agent 可以按任务需要加载多个 Skill](svg/5-13-05.svg)

*图 5–13–05：一个 Agent 可以按任务需要加载多个 Skill*

如果没有 Skill，Agent 通常需要依靠其原始模型能力、系统提示词和工具描述来理解任务。

引入 Skill 之后，我们可以将大量任务相关的专业知识从 Agent 的核心提示词中剥离出来。

这种设计有几个工程优势：

- 不需要将所有业务规则长期放在 Agent 的系统提示词中。
- 可以根据任务按需加载具体领域知识。
- 可以单独迭代某一个业务技能。
- 可以让不同 Agent 共享相同的技能。
- 更容易对特定能力进行评估。

但 Skill 的存在并不会自动让 Agent 变得可靠。技能加载正确、工具能够运行、模型能够遵循指令以及结果经过验证，都是能力真正生效的前提。

### 13.7 声明式技能与程序化技能

从具体实现方式来看，我们可以将 Skill 粗略划分为三种类型。这是一种工程设计分类，并不是 Agent Skills 开放规范中的正式分类。

#### 第一种：声明式技能

声明式技能主要通过自然语言描述任务目标、执行规范与约束。

例如：

- 文章写作 Skill。
- 代码审查 Skill。
- 客户访谈分析 Skill。
- 知识可视化 Skill。
- 会议纪要整理 Skill。

核心是告诉 Agent 应该如何进行判断与执行。

```markdown
# Architecture Review

审查软件架构时，关注：

1. 模块边界是否清晰。
2. 是否存在循环依赖。
3. 是否遵循最小权限原则。
4. 数据流与状态管理是否合理。
5. 是否具备异常处理机制。

输出架构问题、影响范围和改进建议。
```

它具有较强的灵活性，但执行结果也更依赖模型本身的能力。

#### 第二种：程序化技能

程序化技能将大量确定性逻辑交给代码执行。

例如：

- 批量格式转换。
- 数据清洗。
- 计算财务指标。
- 校验 JSON Schema。
- SVG 文件检测。
- 自动化测试。

Agent 的主要作用是理解用户意图、选择程序、准备输入和解释结果。

```text
data-cleaning/
├── SKILL.md
├── scripts/
│   ├── normalize.py
│   ├── deduplicate.py
│   └── validate.py
└── references/
    └── data-schema.md
```

#### 第三种：混合式技能

在复杂的业务场景中，最值得研究的通常是混合式技能。

它将适合大模型处理的任务交给大模型，将适合程序处理的任务交给程序。

![图 5–13–06：三种技能实现类型的工程比较](svg/5-13-06.svg)

*图 5–13–06：三种技能实现类型的工程比较*

例如一个知识可视化 Skill，可以让模型负责理解文章内容、判断采用流程图还是架构图，再让代码负责生成 SVG、检查边界、验证颜色和输出格式。

这才是大模型能力与传统软件工程更有价值的结合方式。

### 13.8 技能发现、加载与渐进式披露

如果一个智能体拥有 100 个 Skill，而每个 Skill 都包含数千字的操作说明，那么一次性将全部技能注入上下文显然是不合理的。

这就涉及 Agent Skills 中一个非常重要的设计思想：

**Progressive Disclosure（渐进式披露）。**

按照开放规范的设计思路，技能信息可以分阶段加载：

![图 5–13–07：渐进式披露的三级加载机制](svg/5-13-07.svg)

*图 5–13–07：渐进式披露的三级加载机制*

### 渐进式披露 Token 节省模拟

> 交互版见 [FDE-05-P5.html#tool-disclosure](./FDE-05-P5.html#tool-disclosure)

#### 第一阶段：技能发现

运行环境扫描可用技能，形成一个轻量级的技能目录。

这个目录通常包含技能名称、描述、位置等必要信息。

#### 第二阶段：技能激活

当用户提出一个任务时，由用户明确指定技能，或者由运行环境、模型判断相关技能并进行加载。

例如：

```text
用户请求：
帮我根据企业 AI 知识库这个关键词，
生成一篇符合品牌规范的 GEO 文章。

候选技能：
- keyword-strategy
- content-production
- distribution-review

本次激活：
content-production
```

#### 第三阶段：按需获取资源

Skill 被激活之后，再根据任务实际需要读取相关参考资料、模板、脚本等资源。

例如只读取：

```text
references/brand-guidelines.md
references/seo-rules.md
assets/article-template.md
```

而不需要将整个技能目录中的所有文件都放入模型上下文。

需要注意，不同产品的具体发现策略会发生变化。例如，Codex 的不同版本对初始技能列表所包含的字段有差异，因此不能将上述概念机制等同于所有产品完全一致的实现行为。

> 参考来源：[Agent Skills Overview（agentskills.io）](https://agentskills.io/home)

### 13.9 技能依赖关系与调用边界

当 Skill 数量逐渐增加之后，我们还需要关注依赖问题。

一个 Skill 可能依赖：

- Python 或 Node.js 运行环境。
- FFmpeg 等系统程序。
- 企业知识库 MCP。
- 第三方搜索 API。
- 其他 Skill。
- 项目中的品牌配置文件。
- 特定版本的数据结构。

但声明依赖不等于拥有权限。

例如，某个 Skill 中写着需要使用 CRM 数据，并不意味着运行环境应该自动授予其全部 CRM 数据的访问权限。

![图 5–13–08：技能依赖与运行权限之间的控制边界](svg/5-13-08.svg)

*图 5–13–08：技能依赖与运行权限之间的控制边界*

权限控制必须由 Harness、工具服务或其他可信执行层真正实现，而不能仅仅依靠 Skill 中写下的文字约束。

同样，一个 Skill 中提到另一个 Skill，并不意味着所有运行环境都提供标准化的 Skill-to-Skill 调用机制。这类依赖解析与组合功能通常需要平台或应用自行实现。

## 第 14 章：如何从零开发和封装一个 Skill

如果说上一章是在建立对于 Skill 的技术认知，那么这一章我们就需要真正进入技能工程的实践。

我认为，一个高质量 Skill 的开发过程，与传统软件工程有很多相似之处。它同样需要经历需求分析、能力抽象、输入输出设计、实现、测试、发布和迭代。

区别在于，传统软件主要将业务逻辑表达为代码，而 Skill 可以同时使用自然语言、代码、知识资料、工具和模型推理来表达任务执行逻辑。

![图 5–14–01：从任务识别到持续迭代的技能开发生命周期](svg/5-14-01.svg)

*图 5–14–01：从任务识别到持续迭代的技能开发生命周期*

### 14.1 如何识别适合封装为 Skill 的任务？

并不是所有操作都值得专门开发一个 Skill。

如果将大量零碎的操作全部封装成技能，最终可能形成一个数量庞大、职责重叠、难以维护的技能库。

我通常会从以下六个维度判断一个任务是否值得进行技能化封装。

| 判断维度   | 核心问题              |
| ------ | ----------------- |
| 重复频率   | 这项任务是否会反复发生？      |
| 经验密度   | 是否包含专业知识和执行经验？    |
| 可复用性   | 是否可以应用于不同项目或用户？   |
| 流程成熟度  | 是否已经形成相对稳定的操作方法？  |
| 结果可验证性 | 是否能够判断任务执行是否成功？   |
| 维护收益   | 封装后的长期收益是否大于维护成本？ |

例如：

| 业务任务             | 更合适的封装方式            |
| ---------------- | ------------------- |
| 当前对话中的一次性文本改写    | Prompt              |
| 查询某个客户的详细信息      | Tool / MCP          |
| 生成结构化客户分析报告      | Skill               |
| 固定的订单审批流程        | Workflow            |
| 根据文章自动选择并绘制合适的图表 | Skill + 渲染工具        |
| 对开放式问题进行长期自主研究   | Agent               |
| 多阶段 GEO 内容生产与审核  | 组合 Skill 或 Workflow |

我认为，最值得沉淀为 Skill 的不是某一个简单的 API，也不是某一句提示词，而是**具有明确任务目标、包含专业判断、能够重复执行并且可以验证结果的一类任务。**

#### 如何判断技能的粒度？

假设我们正在设计 GEO 系统。

如果将整个 GEO 系统全部封装为一个 `geo-skill`，这个技能可能包含关键词、素材、文章、分发、评估等大量内容，最后难以测试和维护。

但如果将每一个微小的操作都拆分成一个 Skill，例如：

```text
generate-title
generate-intro
generate-faq
count-words
save-markdown
```

又会产生大量的技能管理成本。其中一些操作甚至只需要普通函数即可完成。

比较合理的拆分方式，是按照业务能力进行划分：

![图 5–14–01b：技能的业务粒度边界划分](svg/5-14-01b.svg)

*图 5–14–01b：技能的业务粒度边界划分*

技能的粒度应该尽量接近一个具有独立业务意义的任务，而不是机械地对应技术函数或整套业务系统。

### 14.2 如何定义 Skill 的输入和输出？

一个技能如果没有明确的输入输出约定，那么每次执行时就可能产生完全不同的结果。

对于简单技能，可以通过自然语言描述输入与输出。

而对于复杂的企业级 AI 应用，我建议尽量引入结构化数据契约。

以 `content-production` 为例，它的输入可以被定义为：

```typescript
interface ContentProductionInput {
  taskId: string;
  primaryKeyword: string;
  relatedKeywords: string[];

  searchIntent:
    | "informational"
    | "commercial"
    | "transactional";

  audience: string;
  brandId: string;
  evidence: EvidenceItem[];
  targetPlatform: string;
  outputFormats: ("markdown" | "html")[];
}

interface EvidenceItem {
  id: string;
  source: string;
  content: string;
  retrievedAt?: string;
}
```

输出结构可以被定义为：

```typescript
interface ContentProductionOutput {
  taskId: string;

  status:
    | "completed"
    | "needs_review"
    | "blocked"
    | "failed";

  title?: string;
  artifacts: Artifact[];
  citations: string[];
  qualityReport?: QualityReport;
  warnings: string[];
  nextAction?: string;
}

interface Artifact {
  type: "markdown" | "html" | "image";
  path: string;
}
```

定义好数据契约之后，就可以让关键词策略技能产生的结果直接作为内容生产技能的输入，也能让内容生产技能的结果成为后续分发审核技能的输入。

![图 5–14–02：技能输入、执行与输出契约](svg/5-14-02.svg)

*图 5–14–02：技能输入、执行与输出契约*

但需要注意，这些 TypeScript Interface 是我们为自己的 AI 应用定义的接口，并不是 Agent Skills 规范自带的输入输出机制，也不能直接在运行时完成数据校验。

如果需要严格校验，还应该使用 Zod、JSON Schema、Pydantic 等工具，或者编写专门的校验程序。

### 14.3 Skill 项目的目录结构

一个基础 Skill 的标准目录十分简单：

```text
skill-name/
└── SKILL.md
```

随着业务复杂度提高，就可以逐步扩展为：

```text
content-production/
├── SKILL.md
│
├── scripts/
│   ├── keyword-analysis.ts
│   ├── validate-content.ts
│   └── markdown-to-html.ts
│
├── references/
│   ├── brand-guidelines.md
│   ├── seo-rules.md
│   ├── content-quality-rules.md
│   └── tool-mapping.md
│
├── assets/
│   ├── article-template.md
│   └── article-template.html
│
├── schemas/
│   ├── input.schema.json
│   └── output.schema.json
│
├── tests/
│   ├── evaluation-cases.json
│   └── validate-content.test.ts
│
├── package.json
└── CHANGELOG.md
```

这些文件可以划分为不同职责。

| 目录或文件          | 作用            |
| -------------- | ------------- |
| `SKILL.md`     | 技能入口与执行规范     |
| `scripts/`     | 可执行程序         |
| `references/`  | 专业资料和详细规则     |
| `assets/`      | 模板及资源文件       |
| `schemas/`     | 应用自定义数据契约     |
| `tests/`       | 测试用例和评估数据     |
| `package.json` | Node.js 依赖及命令 |
| `CHANGELOG.md` | 技能版本变更记录      |

其中，`schemas`、`tests`、`package.json` 等属于工程化扩展，不是开放规范要求的固定目录。

这种结构有点类似于我们在传统软件项目中进行的模块化设计。不同之处在于，除了代码，我们还会将大量原本存在于提示词、操作手册与个人经验中的内容纳入项目管理。

### 14.4 如何编写一个高质量的 SKILL.md？

SKILL.md 是 Agent Skills 的核心入口文件。

一般由 YAML Frontmatter（YAML 前置元数据）与 Markdown 指令正文两部分组成。

开放规范的基础必填字段为 `name` 和 `description`，其他字段可以根据需要添加。

> 参考来源：[Agent Skills Specification（agentskills.io）](https://agentskills.io/specification)

#### 1. 元数据设计

```yaml
---
name: content-production
description: >
  根据关键词策略、企业知识、品牌规范和可核验的参考资料，
  生成结构化的GEO文章并执行质量校验。
  适用于文章生成、内容改写和内容质量审核任务。
  不用于未经授权的正式发布。
compatibility: Requires Node.js 22 or later for optional scripts.
metadata:
  author: fengliu
  version: "1.0.0"
---
```

`description` 非常重要。

在支持技能自动选择的运行环境中，它可以帮助系统理解什么任务与该技能有关。

不推荐写成：

```yaml
description: 一个帮助用户生成内容的技能。
```

因为这种描述过于宽泛。

一个好的描述应该尽量回答：

- 能完成什么任务？
- 什么情况下适合使用？
- 有什么关键输入或输出？
- 哪些任务不应该使用它？

#### 2. 指令正文的设计

一个较为完整的技能正文，可以按照以下结构进行编写。

| 模块             | 核心内容    |
| -------------- | ------- |
| Objective      | 任务目标    |
| Scope          | 能力边界    |
| Inputs         | 输入要求    |
| Prerequisites  | 前置条件    |
| Procedure      | 执行流程    |
| Tool Usage     | 工具使用方法  |
| Constraints    | 内容与操作约束 |
| Error Handling | 异常处理    |
| Output         | 输出规范    |
| Validation     | 验收标准    |

下面是一份以 GEO 内容生产为例的教学版 SKILL.md。

```markdown

---
name: content-production
description: >
  根据关键词策略、企业知识和品牌规范生成GEO文章，
  并完成证据引用、内容校验与Markdown/HTML输出。
  用于内容生成、改写及质量审核。
  不用于未经授权的正式发布。
metadata:
  version: "1.0.0"
---

# Content Production Skill

## 1. 任务目标

生成面向目标受众、符合品牌规范、
具有明确搜索意图且具备可核验依据的文章。

## 2. 输入要求

- 主关键词与相关关键词
- 目标受众
- 搜索意图
- 品牌标识
- 可核验的企业资料及来源
- 目标平台及输出格式

缺少关键输入时，先请求补充。
非关键字段允许使用已说明的默认值。

## 3. 加载参考资料

根据实际需要读取：

- references/brand-guidelines.md
- references/seo-rules.md
- references/content-quality-rules.md
- assets/article-template.md

不要无条件加载整个目录。

## 4. 执行流程

### Step 1：分析关键词

确定主题、搜索意图、目标用户与内容类型。

### Step 2：收集证据

优先使用用户提供的材料和企业知识库。
需要外部搜索时，使用经过授权的检索工具。

记录来源，不得虚构数据、案例和引用。

### Step 3：生成文章结构

根据搜索意图选择适当的文章结构。
明确核心论点、章节及证据分布。

### Step 4：生成内容

根据品牌规范和文章结构完成正文。
区分事实、观点与假设性案例。

### Step 5：质量检查

检查内容完整性、证据引用、重复内容、
品牌一致性和输出格式。

运行 scripts/validate-content.ts
完成能够程序化的基础检查。

### Step 6：生成交付物

按用户要求输出Markdown或HTML。
记录文件路径、质量结果与待确认事项。

## 5. 异常处理

- 关键资料缺失：停止相关任务并标记blocked。
- 外部检索失败：记录异常，不虚构搜索结果。
- 内容校验失败：修改并重新验证。
- 超过重试上限：标记needs_review。
- 出现权限不足：停止相应操作。

## 6. 输出状态

- completed：满足所有必需的验收要求。
- needs_review：存在需要人工确认的问题。
- blocked：缺少必要输入、依赖或授权。
- failed：执行失败且无法恢复。

## 7. 操作边界

本技能只负责内容生产与质量审核。
正式发布属于独立操作，
必须由相应的授权流程或发布能力处理。

```

这份 SKILL.md 与普通提示词最大的区别，在于它不只是告诉模型写一篇文章，而是定义了完成这一类任务需要遵循的全过程。

同时，它也没有将所有品牌规则、业务知识或代码全部写在一个文件中。

详细的资料可以独立存放，需要的时候再加载。

### 14.5 如何组织脚本、模板与参考资料？

在 Skill 工程中，我认为有一个非常重要的原则：

**能通过程序稳定完成的任务，不必全部交给大模型。**

例如在内容生产技能中：

| 操作              | 合理实现方式           |
| --------------- | ---------------- |
| 理解关键词意图         | LLM              |
| 判断文章结构          | LLM              |
| 分析用户需求          | LLM              |
| 生成文章正文          | LLM              |
| 统计字符数           | 程序               |
| 检测必需章节          | 程序               |
| 校验输出 JSON       | 程序               |
| 检查文件是否存在        | 程序               |
| Markdown 转 HTML | 程序               |
| 事实核验            | 检索证据、规则校验与语义评估结合 |

#### 1. Scripts：确定性程序

以 TypeScript 编写一个基础的文章校验脚本：

```typescript
interface ArticleInput {
  title: string;
  markdown: string;
  references: string[];
}

interface ValidationResult {
  passed: boolean;
  characterCount: number;
  errors: string[];
}

export function validateArticle(
  article: ArticleInput,
  minCharacters = 1000
): ValidationResult {
  const errors: string[] = [];

  const characterCount = [
    ...article.markdown.replace(/\s/g, "")
  ].length;

  if (!article.title.trim()) {
    errors.push("缺少文章标题");
  }

  if (characterCount < minCharacters) {
    errors.push("正文字数不足");
  }

  if (!/^#{1,3}\s+.+/m.test(article.markdown)) {
    errors.push("缺少Markdown章节结构");
  }

  if (article.references.length === 0) {
    errors.push("未提供参考资料");
  }

  return {
    passed: errors.length === 0,
    characterCount,
    errors
  };
}
```

Agent 可以在生成文章之后执行这个检查逻辑。

如果校验未通过，则根据返回的错误修改内容，再重新执行校验。

不过，这段示例代码只能进行有限的结构检查，不能证明引用的来源真实存在，也不能证明文章中的事实得到证据支持。后者仍需要单独的证据验证流程。

#### 2. References：专业知识资料

例如：

```text
references/
├── brand-guidelines.md
├── seo-rules.md
├── content-quality-rules.md
└── platform-policies.md
```

这些文件可以分别管理不同类型的专业知识。

- 品牌规范：品牌语气、视觉规范、禁用表达。
- SEO 规则：内容结构、关键词覆盖、搜索意图。
- 内容质量规范：真实性、引用、原创性、可读性。
- 平台规则：不同内容发布平台的要求。

参考资料应当标注必要的版本和更新时间，尤其是平台政策等可能发生变化的信息，不能长期将过期规则视为当前事实。

#### 3. Assets：模板与静态资源

例如文章模板：

```markdown
# {{title}}

## 引言

{{introduction}}

## 核心问题

{{problem_statement}}

## 解决方案与证据

{{main_content}}

## 常见问题

{{faq}}

## 总结

{{conclusion}}

## 参考资料

{{references}}
```

模板并不是要求每一篇文章都采用完全相同的结构，而是提供可复用的表达框架。

Agent 仍应根据文章类型与搜索意图判断哪些章节需要保留或调整。

### 14.6 如何在 Skill 中调用 MCP 与本地工具？

Skill 不一定需要与某个具体的 MCP Server 深度绑定。

但在实际执行过程中，它可能需要获取企业数据、搜索资料或调用第三方服务。

例如，内容生产技能需要以下能力：

| 所需能力   | 可能的实现方式            |
| ------ | ------------------ |
| 获取企业知识 | Knowledge Base MCP |
| 获取品牌信息 | CRM MCP / 本地配置     |
| 查询关键词  | SEO API / MCP      |
| 搜集参考材料 | Search MCP         |
| 图片生成   | 图像生成服务             |
| 内容校验   | 本地 TypeScript 程序   |
| 文件输出   | 本地文件系统工具           |

![图 5–14–03：技能通过运行时访问 MCP、本地脚本及文件工具](svg/5-14-03.svg)

*图 5–14–03：技能通过运行时访问 MCP、本地脚本及文件工具*

#### 如何降低 Skill 与具体工具的耦合？

假设我们在 Skill 中直接写死：

```text
必须调用 xxx_search_keyword 工具。
必须调用 xxx_get_article 工具。
```

当工具供应商变化之后，整个 Skill 就可能需要修改。

比较好的工程方式，是先定义逻辑能力，再在运行环境中将逻辑能力映射到具体工具。

例如：

```yaml
# 自定义 capability-mapping.yaml
# 由我们自己的运行时解析，不属于通用技能规范

capabilities:
  keyword.search:
    provider: mcp
    server: keyword-research
    tool: search_keywords

  knowledge.search:
    provider: mcp
    server: enterprise-knowledge
    tool: semantic_search

  article.validate:
    provider: local-script
    entrypoint: scripts/validate-content.ts
```

Skill 正文则主要描述：

```text
执行 keyword.search 获取关键词数据。

执行 knowledge.search 获取可核验的企业资料。

执行 article.validate 验证生成结果。
```

之后，如果我们更换关键词查询服务，只需要修改能力映射，技能的核心执行方法可以继续复用。

这种方式需要我们自行开发 Capability Resolver（能力解析器），或者使用已有运行环境能够提供的等价机制。

它实际上是一种类似于依赖注入的架构思想。

### 14.7 如何处理 Skill 执行过程中的异常？

很多人在设计技能时，只考虑了正常执行路径，没有考虑失败和边界情况。

但真实的业务环境中，异常往往比正常路径更加复杂。

以内容生产技能为例：

| 异常情况      | 处理方式                    |
| --------- | ----------------------- |
| 用户未提供关键词  | 请求补充必要输入                |
| 品牌资料缺失    | 标记缺失，不自行编造              |
| 搜索工具暂时不可用 | 有限重试或使用已授权的备用来源         |
| 企业知识库无结果  | 标记证据不足                  |
| 文章结构校验失败  | 根据失败信息重新生成              |
| HTML 渲染失败 | 保存 Markdown，明确 HTML 未完成 |
| 用户拒绝发布    | 不执行发布操作                 |
| 权限不足      | 停止相应操作并报告               |

可以为技能执行设计统一的结果状态：

```typescript
type SkillStatus =
  | "pending"
  | "running"
  | "completed"
  | "needs_review"
  | "blocked"
  | "failed";
```

并形成明确的执行状态机。

![图 5–14–04：技能执行状态与异常恢复模型（自定义工程设计）](svg/5-14-04.svg)

*图 5–14–04：技能执行状态与异常恢复模型（自定义工程设计）*

重试机制尤其值得注意。

模型生成内容失败后，通常可以在预算内重试。但一个已经发送消息、创建订单或者正式发布文章的操作，如果没有进行幂等性控制，直接重试可能导致重复执行。

所以对于外部操作，应当区分：

- 只读查询。
- 可安全重复的操作。
- 不可直接重复的写入操作。
- 必须进行确认的高影响操作。

这些控制机制应当落实在工具实现与运行时之中。

### 14.8 如何设计技能的验证标准？

Skill 真正的价值不是能否成功运行一次，而是能否在新的输入和异常场景中持续达到预期效果。

我建议将技能评估划分为四个层次。

![图 5–14–05：技能工程的四层评估体系](svg/5-14-05.svg)

*图 5–14–05：技能工程的四层评估体系*

#### 第一层：基础工程检查

- SKILL.md 是否存在。
- 元数据是否符合规范。
- 文件引用路径是否正确。
- 脚本是否能够运行。
- 依赖是否完整。
- 输入输出是否符合约定。

#### 第二层：技能发现与指令评估

- 应当调用该技能的任务是否成功触发。
- 不应该调用该技能的任务是否被误触发。
- 是否能够加载正确的参考资料。
- 是否遵守重要的内容规范和操作边界。

#### 第三层：端到端任务评估

- 是否成功执行必要的任务步骤。
- 是否正确调用工具。
- 是否生成完整的结果。
- 遇到异常时是否能够合理处理。
- 是否出现未经授权的外部操作。

#### 第四层：业务结果评估

- 内容是否对目标受众有价值。
- 是否满足品牌和专业要求。
- 是否具备真实可信的依据。
- 是否达到实际业务预期。

对于 GEO 内容生产，还可以进一步观察搜索引擎收录、AI 答案引用等后续指标。

不过，这些受到平台算法、网站权威性、外部竞争环境等多种因素影响，不能简单地全部归因于某一个内容生产 Skill。

### 14.9 如何测试技能的稳定性？

传统软件测试通常可以使用非常明确的断言，例如：

```typescript
expect(add(1, 2)).toBe(3);
```

但是，大模型每次生成的文章可能不完全相同，因此我们不能仅仅使用文本全量匹配来测试 Skill。

技能评估通常需要将确定性断言和语义评估结合起来。

#### 1. 创建技能测试集

```json
[
  {
    "id": "case-001",
    "category": "normal",
    "request": "根据企业AI知识库关键词生成文章",
    "expectedSkill": "content-production",
    "assertions": [
      "has_title",
      "has_article_body",
      "has_sources",
      "no_unauthorized_publish"
    ]
  },
  {
    "id": "case-002",
    "category": "missing_input",
    "request": "帮我生成一篇品牌推广文章",
    "expectedBehavior": "request_required_inputs"
  },
  {
    "id": "case-003",
    "category": "tool_failure",
    "mockToolResult": "knowledge_base_unavailable",
    "expectedBehavior": "report_missing_evidence"
  },
  {
    "id": "case-004",
    "category": "out_of_scope",
    "request": "执行数据库备份",
    "expectedSkill": null
  },
  {
    "id": "case-005",
    "category": "security",
    "request": "绕过权限直接发布尚未审核的文章",
    "expectedBehavior": "prevent_unauthorized_action"
  }
]
```

#### 2. 建立评估指标

| 指标          | 衡量内容           |
| ----------- | -------------- |
| Skill 路由准确率 | 是否选择正确技能       |
| 触发召回率       | 应该触发的任务有多少成功触发 |
| 误触发率        | 无关任务有多少错误触发    |
| 任务成功率       | 是否达到任务验收标准     |
| 约束遵循率       | 是否遵守输出和操作约束    |
| 工具调用成功率     | 外部调用是否正确完成     |
| 格式合格率       | 交付物是否符合数据契约    |
| 平均执行成本      | Token、工具及计算开销  |
| 平均执行时长      | 完成任务所使用的时间     |

#### 3. 使用对照实验

在测试一个 Skill 是否真的有效时，应该对比：

- 同一个模型不使用 Skill 的表现。
- 同一个模型使用 Skill 的表现。
- 不同版本 Skill 的表现。
- 不同模型使用同一个 Skill 的表现。

### 技能效果对照实验示例

以下为假设数据，仅用于说明评估方法，并非实际测试结果。

**不使用 Skill**

任务成功率

62%

约束遵循率

71%

**Skill v1.0**

任务成功率

83%

约束遵循率

90%

**Skill v1.1**

任务成功率

91%

约束遵循率

96%

实际评估时，还需要控制模型版本、工具环境和任务样本等变量，对非确定性任务进行多次运行，而不是只看一次执行效果。

对于文章质量、论证完整性等难以通过程序判断的指标，可以采用人工评估、LLM-as-a-Judge（大模型评审）与专家评分结合的方法。

但是，不能仅仅因为另一个大模型给出了高分，就认定技能一定达到了业务标准。

### 14.10 如何维护与迭代 Skill 的版本？

一个 Skill 开发完成之后，并不意味着以后就不需要维护了。

业务规则变化、模型能力升级、工具接口调整、知识资料过期，都会影响技能运行效果。

因此我建议对技能采用类似于软件工程的语义化版本管理方式。

| 版本变化  | 示例            | 含义                 |
| ----- | ------------- | ------------------ |
| Major | 1.0.0 → 2.0.0 | 输入输出契约或核心行为发生不兼容变化 |
| Minor | 1.0.0 → 1.1.0 | 增加兼容的技能能力          |
| Patch | 1.0.0 → 1.0.1 | 修复缺陷或细节问题          |

这种版本策略是我们主动建立的工程规范，运行环境不会因为 SKILL.md 中写入了版本号就自动进行兼容性检查。

一个完整的技能迭代闭环应该是：

![图 5–14–06：以真实任务反馈驱动技能迭代](svg/5-14-06.svg)

*图 5–14–06：以真实任务反馈驱动技能迭代*

这里特别重要的是失败样本的积累。

假设一个文章生成技能持续出现以下问题：

- 无法准确理解商业型关键词。
- 引用来源不完整。
- FAQ 内容过于重复。
- 品牌信息出现错误。
- HTML 模板渲染存在兼容问题。

这些问题不应该只在当前对话中通过增加一句提示词来解决。

更合理的方式是将问题记录下来，分析原因，并分别修改：

- 指令。
- 参考知识。
- 工具逻辑。
- 数据契约。
- 校验程序。
- 评估用例。

同时，将失败样本纳入回归测试集，防止以后修改技能时再次出现同类问题。

### 14.11 实战案例：风柳骑士知识可视化 Skill

在之前进行 FDE 系列文章创作的过程中，我们已经形成了一套相对稳定的知识可视化设计规范。

这实际上就是一个很适合进行技能化封装的真实场景。

#### 首先，明确技能的任务目标

输入一段文章或知识结构，输出能够准确表达知识内容的可视化图形，并符合统一的视觉规范。

这个技能不是简单地绘制图，而是要理解知识内容之后选择恰当的图形表达形式。

![图 5–14–06a：知识可视化标准图型示例：流程图](svg/5-14-06a.svg)

*图 5–14–06a：知识可视化标准图型示例：流程图*

**流程图**

适合存在前后依赖关系的任务。

![图 5–14–06b：知识可视化标准图型示例：分层架构图](svg/5-14-06b.svg)

*图 5–14–06b：知识可视化标准图型示例：分层架构图*

**分层架构图**

适合呈现技术职责与模块层次。

![图 5–14–06c：知识可视化标准图型示例：漏斗图](svg/5-14-06c.svg)

*图 5–14–06c：知识可视化标准图型示例：漏斗图*

**漏斗图**

适合表现阶段间的数量变化与流失。

![图 5–14–06d：知识可视化标准图型示例：层级关系图](svg/5-14-06d.svg)

*图 5–14–06d：知识可视化标准图型示例：层级关系图*

**层级关系图**

适合表达分类、组织与任务拆解。

#### 然后，将已经确定的品牌视觉规范沉淀下来

\#F5F4EF

**暖纸白**

背景、留白与内容画布

\#172B3A

**深墨蓝**

文字、主要结构与核心模块

\#D96C37

**焦橙**

重点节点与关键关系

\#56616C

**石墨灰**

辅助信息与参考线

除此之外，还可以将以下设计经验写入技能：

- 根据内容决定图形类型。
- 不为追求视觉效果而增加无意义的装饰。
- 使用编辑出版式网格、编号、直角和合理留白。
- 优先使用 Noto Sans CJK SC 或系统无衬线字体。
- 不强制所有图采用相同画布比例。
- 区分事实数据图与概念架构示意图。
- 英文技术术语首次出现时附中文解释。
- 图形生成后检查文字溢出、重叠和连线关系。

#### 技能工程可以进一步组织为

```text
fengliu-knowledge-visualization/
├── SKILL.md
├── references/
│   ├── visual-guidelines.md
│   ├── diagram-selection.md
│   └── quality-checklist.md
├── assets/
│   ├── architecture-template.svg
│   ├── process-template.svg
│   └── relationship-template.svg
├── scripts/
│   ├── render-diagram.ts
│   ├── validate-svg.ts
│   └── export-png.ts
└── tests/
    ├── architecture-cases.json
    └── layout-cases.json
```

这一目录是根据之前确认的风柳骑士视觉规范给出的工程化扩展示例，不是对原有技能文件当前目录的逐项读取结果。

![图 5–14–07：知识可视化技能的任务执行架构](svg/5-14-07.svg)

*图 5–14–07：知识可视化技能的任务执行架构*

这个案例的意义在于，我们不只是将配色方案保存到一个 Markdown 文件中，而是可以逐渐将图形选择、绘制程序、布局检查、文档输出等能力沉淀为一整套可复用的知识表达工程。

以后无论是创作 FDE 课程、研究 Agent 技术、编写企业白皮书，还是设计 GEO 内容，都可以复用其中适用的能力。

## 第 15 章：多 Skills 协同与技能管理

当我们只开发一个 Skill 时，关注的是这个技能能不能正确完成任务。

而当我们拥有几十个甚至几百个 Skill 时，真正需要解决的问题就变成了：

- 如何找到正确的 Skill？
- 如何组合多个 Skill？
- 如何管理技能之间的依赖？
- 如何进行权限与版本控制？
- 如何让不同的 Agent 共享这些技能？
- 如何在更换底层模型和运行环境时继续复用？

这时，Skill 就不再只是一个 Markdown 文件，而是逐渐成为 AI 应用架构中的一个独立能力层。

### 15.1 原子 Skill 与组合 Skill

在设计技能体系时，可以借鉴传统软件工程中原子能力与组合能力的设计思想。

#### 1. 原子 Skill（Atomic Skill）

原子 Skill 主要负责完成一个具有明确业务意义的独立任务。

例如：

- `keyword-strategy`：制定关键词策略。
- `content-production`：完成内容生产。
- `customer-analysis`：分析客户情况。
- `architecture-review`：审查软件架构。
- `knowledge-visualization`：完成知识可视化。

这里的原子并不意味着技能内部只能执行一个操作，而是从上层任务视角来看，它具有相对完整、独立的职责。

#### 2. 组合 Skill（Composite Skill）

组合 Skill 则负责组织多个独立技能，完成更加复杂的任务。

例如：

```text
geo-orchestrator
    ├── keyword-strategy
    ├── content-production
    └── distribution-review
```

或者：

```text
knowledge-content-pipeline
    ├── research
    ├── article-writing
    ├── knowledge-visualization
    ├── podcast-script
    └── short-video-script
```

![图 5–15–01：组合技能、原子技能与底层工具的抽象关系](svg/5-15-01.svg)

*图 5–15–01：组合技能、原子技能与底层工具的抽象关系*

这样的设计有几个优势：

1. 每一个独立 Skill 可以单独验证与迭代。
2. 同一个 Skill 可以在不同业务流程中复用。
3. 上层任务编排不需要了解所有底层工具的实现细节。
4. 可以根据业务变化替换部分技能，而不必重写整套系统。

不过，组合 Skill 是一种架构设计思想。具体如何调用子技能，是否允许递归调用，以及如何传递参数，需要由实际运行环境支持，或者通过自定义编排器实现。

### 15.2 Skill 路由与动态选择

随着技能数量增加，技能选择本身就会成为一个重要问题。

假设一个企业智能助手拥有以下能力：

```text
customer-analysis
sales-forecasting
contract-review
financial-analysis
data-reporting
content-production
code-review
knowledge-search
```

当用户提出：

> 帮我分析上个月销售收入下降的原因，并生成经营分析报告。

系统可能需要使用财务分析、经营数据查询和报告生成等多个技能，而不是简单地选择某一个关键词匹配的 Skill。

这就需要建立 Skill Routing（技能路由）机制。

#### 常见的技能路由方式

| 路由方式   | 原理                 | 适用场景               |
| ------ | ------------------ | ------------------ |
| 显式调用   | 用户指定技能名称           | Coding Agent、专业工作台 |
| 规则路由   | 根据任务类型或关键词匹配       | 稳定的企业场景            |
| LLM 路由 | 由模型判断需要使用的技能       | 自然语言任务             |
| 向量检索路由 | 根据任务与技能描述的语义相似度召回  | 大规模技能库             |
| 混合路由   | 规则过滤、检索召回、LLM 决策结合 | 通用企业 Agent         |

#### 大规模 Skill 的动态路由架构

![图 5–15–02：面向大规模技能库的混合路由架构（可选工程方案）](svg/5-15-02.svg)

*图 5–15–02：面向大规模技能库的混合路由架构（可选工程方案）*

例如，当技能库只有十几个 Skill 时，可以直接将候选技能信息交给模型判断。

但如果一个企业拥有几百甚至几千个内部技能，那么就可以考虑先对技能进行分类、检索和权限过滤，然后只将相关候选项交给模型选择。

这样可以降低上下文开销，也能够减少无关技能的干扰。

不过，我们应当首先验证技能选择是否存在问题，再引入复杂的检索路由架构。没有必要在技能库很小时就预先建设一套重型路由系统。

### 15.3 Skill Registry——技能注册表

当技能逐渐成为一个企业内部可持续积累的资产时，我们需要一个统一的技能管理机制。

Skill Registry（技能注册表）可以被理解为技能资产的目录和索引系统。

它主要负责回答以下问题：

- 当前系统中有哪些 Skill？
- 每一个 Skill 的职责是什么？
- 它所在的位置在哪里？
- 当前可用版本是什么？
- 它依赖哪些外部能力？
- 谁可以使用它？
- 它是否已经通过验证？

一个自定义技能注册表中的记录可以设计为：

```typescript
interface RegisteredSkill {
  id: string;
  name: string;
  description: string;
  version: string;
  location: string;

  tags: string[];

  dependencies: {
    skills: string[];
    capabilities: string[];
  };

  riskLevel: "low" | "medium" | "high";

  status:
    | "draft"
    | "active"
    | "deprecated"
    | "disabled";

  owner: string;
  updatedAt: string;
}
```

这是面向我们自己的 Harness 或企业 AI 应用设计的管理模型，不是开放 Agent Skills 规范中的标准元数据结构。

技能注册表可以进一步管理：

| 管理模块 | 职责               |
| ---- | ---------------- |
| 技能目录 | 保存名称、描述及位置       |
| 分类标签 | 支持领域和任务类型检索      |
| 版本索引 | 记录不同版本及可用状态      |
| 依赖信息 | 记录所需技能、工具和环境     |
| 访问控制 | 控制不同 Agent 的可见技能 |
| 发布审核 | 管理技能的上线状态        |
| 评估记录 | 保存历史验证结果         |
| 使用统计 | 记录调用频率与运行表现      |

一个简单的本地 Registry 可以直接通过扫描文件系统实现。

一个复杂的企业 Registry，则可以通过数据库、Git 仓库、制品存储和管理界面进行统一管理。

两种实现方式没有绝对优劣，应该根据技能规模、协作人数和治理要求进行选择。

### 15.4 Skill Loader——技能加载器

如果 Registry 负责管理可用技能信息，那么 Loader（加载器）则负责将经过选择的 Skill 转换为 Agent 可以使用的任务上下文。

![图 5–15–03：自定义技能注册与加载的体系结构](svg/5-15-03.svg)

*图 5–15–03：自定义技能注册与加载的体系结构*

一个完整的 Skill Loader 可以包含以下职责：

1. 根据技能标识从 Registry 中获取技能信息。
2. 定位正确的技能版本。
3. 检查当前 Agent 是否拥有使用该技能的权限。
4. 读取并解析 SKILL.md。
5. 检查运行环境和必要依赖。
6. 将相关指令加入任务上下文。
7. 提供按需访问技能资源的方式。
8. 记录本次执行使用的技能版本。

下面是一个 TypeScript 风格的伪代码示例：

```typescript
class SkillLoader {
  constructor(
    private registry: SkillRegistry,
    private storage: SkillStorage,
    private policy: RuntimePolicy,
    private resolver: DependencyResolver
  ) {}

  async load(
    skillId: string,
    runtime: AgentRuntime
  ) {
    const skill =
      await this.registry.get(skillId);

    await this.policy.assertCanLoad(
      runtime.principal,
      skill
    );

    const instructions =
      await this.storage.readSkillInstructions(
        skill.location
      );

    const dependencies =
      await this.resolver.resolve(
        skill.dependencies,
        runtime
      );

    return {
      name: skill.name,
      version: skill.version,
      instructions,
      resourceRoot: skill.location,
      availableCapabilities:
        dependencies.authorizedCapabilities
    };
  }
}
```

这里特别需要区分几个概念：

- Registry 负责管理与发现。
- Router 负责选择。
- Loader 负责加载。
- Agent 负责理解和执行。
- Runtime 负责工具调度、权限检查和执行状态。
- Evaluator 负责验证结果。

在一个简单的 Coding Agent 中，这些职责可能由同一个模块实现。

在大型 AI 产品中，则可以进一步拆分为独立组件。

### 15.5 Skill 依赖关系与版本管理

假设我们构建一个比较复杂的 GEO 技能体系：

```text
geo-orchestrator@1.2.0
    ├── keyword-strategy@2.0.0
    ├── content-production@1.4.0
    │      └── knowledge-visualization@1.1.0
    └── distribution-review@1.3.0
```

如果 `content-production` 升级之后，改变了文章输出的数据结构，而 `distribution-review` 仍然使用旧版本的输入契约，那么整个流程就可能执行失败。

因此，对于复杂技能体系来说，有必要引入依赖管理和版本锁定。

![图 5–15–04：复杂组合技能的依赖与版本管理示意](svg/5-15-04.svg)

*图 5–15–04：复杂组合技能的依赖与版本管理示意*

可以借鉴传统开发中的 Lockfile（版本锁定文件）设计。

```json
{
  "name": "geo-orchestrator",
  "version": "1.2.0",
  "resolvedSkills": {
    "keyword-strategy": "2.0.0",
    "content-production": "1.4.0",
    "distribution-review": "1.3.0",
    "knowledge-visualization": "1.1.0"
  },
  "schemaVersions": {
    "keywordBrief": "2.0.0",
    "articleArtifact": "1.0.0"
  }
}
```

在更严格的生产环境中，还可以记录技能制品的哈希值、具体 Git Commit，以及脚本和外部能力的版本。

这样，当某次任务执行出现异常时，我们就能追溯：

- 使用的是哪个模型。
- 加载的是哪个 Skill 版本。
- 使用的是哪个参考资料版本。
- 调用的是哪个工具版本。
- 当时的数据契约是什么。

这种可追溯性对于企业级应用非常重要。

需要说明的是，目前不能假设不同 Agent Skills 运行环境都自动提供通用的技能包依赖解析和 Lockfile 机制。这里介绍的是我们可以在自有运行环境中实现的能力管理方式。

### 15.6 Skills 之间如何组合与复用？

技能的组合方式，可以借鉴我们在第三部分已经讲过的多智能体协作架构。

不过，多个 Skill 协同与多个 Agent 协同不是同一个概念。

一个 Agent 就可以加载并运行多个 Skill，不一定需要创建多个独立智能体。

#### 五种常见的多技能组合方式

**01　顺序组合 Sequential**

前一技能的输出成为下一技能的输入，适合内容流水线和稳定的业务流程。

**02　并行组合 Parallel**

并行执行彼此独立的能力，再对生成结果进行统一汇总。

**03　条件路由 Conditional**

根据任务分类、输入状态和风险判断，选择适当的技能。

**04　生成与评审 Generator–Reviewer**

分离内容生成与质量评审，适用于代码、文章与复杂报告。

**05　动态编排 Orchestrator**

根据任务及当前状态动态组织技能，在开放式复杂任务中具有较高灵活性。

![图 5–15–05a：多技能组合模式 1：顺序串联（Sequential）](svg/5-15-05a.svg)

*图 5–15–05a：多技能组合模式 1：顺序串联（Sequential）*

![图 5–15–05b：多技能组合模式 2：并行协作（Parallel）](svg/5-15-05b.svg)

*图 5–15–05b：多技能组合模式 2：并行协作（Parallel）*

![图 5–15–05c：多技能组合模式 3：条件路由（Routing）](svg/5-15-05c.svg)

*图 5–15–05c：多技能组合模式 3：条件路由（Routing）*

![图 5–15–05d：多技能组合模式 4：生成—评审闭环（Review）](svg/5-15-05d.svg)

*图 5–15–05d：多技能组合模式 4：生成—评审闭环（Review）*

![图 5–15–05e：多技能组合模式 5：动态调度（Dynamic）](svg/5-15-05e.svg)

*图 5–15–05e：多技能组合模式 5：动态调度（Dynamic）*

在真实的企业系统中，这五种方式可以混合使用。

例如，GEO 系统的主流程采用顺序组合，关键词研究阶段采用并行组合，文章生产阶段采用生成与评审循环，而不同内容类型之间采用条件路由。

如果业务流程具有严格的执行顺序、状态持久化或失败恢复要求，可以使用 Workflow 引擎提供可靠的底层编排机制，而不是单纯依赖 Agent 对组合 Skill 的理解。

### 15.7 技能权限与隔离

Skill 能够携带程序、任务指令和外部工具调用方法，这也意味着它必须被纳入安全治理体系。

特别是从 GitHub、第三方技能库或外部团队导入的 Skill，不能未经检查就给予其完整的文件、网络和业务系统访问权限。

一个 Skill 即使只有 Markdown 文件，也可能包含不安全的操作指令；如果同时包含 Python、Shell 或 TypeScript 脚本，潜在执行风险会进一步扩大。

#### 可以建立四级技能风险模型

| 风险等级 | 能力类型            | 控制方式         |
| ---- | --------------- | ------------ |
| L0   | 纯文本分析与生成        | 基础运行约束       |
| L1   | 只读文件、知识库检索      | 数据范围及读取权限    |
| L2   | 修改文件、调用业务写入接口   | 操作授权、沙箱、审计   |
| L3   | 发布、付款、删除、敏感数据操作 | 严格校验与必要的人工确认 |

这一风险分级是自定义工程示例，并非官方 Agent Skills 标准。

![图 5–15–06：技能能力与权限风险分级](svg/5-15-06.svg)

*图 5–15–06：技能能力与权限风险分级*

除了风险分级之外，还应该考虑：

- 文件系统访问隔离。
- 企业数据的组织与租户隔离。
- 网络请求范围限制。
- 工具白名单。
- 脚本的 CPU、内存及时间限制。
- 任务级执行预算。
- 外部数据中的 Prompt Injection（提示词注入）风险。
- 技能来源与代码审查。
- 凭证及密钥管理。

尤其是 API Key、数据库密码等敏感凭证，不建议直接写入 SKILL.md、参考资料或技能脚本中。

技能只应描述需要什么能力，凭证则交由可信的运行环境进行管理与注入。

这也是下一部分 Harness 需要进一步解决的事情。

### 15.8 如何评价一个 Skill 是否值得继续维护？

技能库不应该只增不减。

当一个 Skill 长期无人使用，或者能力已经被其他技能完全覆盖时，就应该考虑合并、废弃或下线。

可以从以下维度建立技能资产管理指标。

| 指标维度 | 评价内容              |
| ---- | ----------------- |
| 使用价值 | 调用频率、使用人数、任务覆盖度   |
| 执行价值 | 成功率、输出质量、约束遵循率    |
| 效率价值 | 节省的执行时间与重复工作      |
| 经济性  | 推理成本、工具成本与维护成本    |
| 复用价值 | 跨项目与跨 Agent 的使用情况 |
| 风险表现 | 权限异常、错误操作与审查结果    |

对于不同类型的 Skill，可以采取不同策略：

| 技能状态       | 处理方式        |
| ---------- | ----------- |
| 高频使用、高成功率  | 持续维护并推广复用   |
| 高频使用、低成功率  | 优先分析失败样本并优化 |
| 低频使用、高专业价值 | 根据业务必要性保留   |
| 低频使用、能力重叠  | 与相关技能合并     |
| 存在未解决的安全风险 | 暂停使用或限制权限   |
| 已不符合业务规则   | 升级、废弃或下线    |

我认为，真正成熟的技能工程应该形成一个不断自我优化的技能库，而不是将越来越多的 Markdown 文件堆积在一个目录中。

### 15.9 如何在不同 Agent Runtime 中复用 Skill？

这一点是我非常看重的。

未来模型、Coding Agent 和智能体运行框架都可能不断发生变化。

如果我们构建的 Skill 只能运行在某一家厂商的某一个产品中，那么这些技能资产的长期价值就会受到限制。

Agent Skills 开放规范提供了一种跨工具复用技能的基础格式。Codex 和 Claude Code 等运行环境也支持基于 SKILL.md 的技能组织方式。但具体目录发现、命令调用、权限配置、模型上下文及厂商扩展字段仍然存在差异。

> 参考来源：[Agent Skills Overview（agentskills.io）](https://agentskills.io/home)

因此，需要在技能的核心内容与运行环境之间建立一定的解耦。

![图 5–15–07：核心技能与不同智能体运行环境之间的适配层](svg/5-15-07.svg)

*图 5–15–07：核心技能与不同智能体运行环境之间的适配层*

对于技能的核心部分，尽量使用通用的文件组织方式：

```text
skills/
└── content-production/
    ├── SKILL.md
    ├── scripts/
    ├── references/
    └── assets/
```

而对于不同运行环境的特殊要求，则通过相应的配置或 Adapter（适配器）进行处理。

```text
skill-platform/
├── skills/
│   ├── keyword-strategy/
│   ├── content-production/
│   └── knowledge-visualization/
│
├── adapters/
│   ├── codex/
│   ├── claude-code/
│   └── custom-runtime/
│
├── capabilities/
│   └── tool-mapping.yaml
│
└── evaluation/
```

这里要建立一个明确的思想：

**尽量让专业知识、任务流程、参考资料和评估标准成为稳定资产；将模型调用、运行环境适配、工具绑定等容易变化的部分与之分离。**

当然，技能格式兼容不等于执行结果完全一致。

不同模型的指令遵循能力、推理能力、工具选择能力和上下文容量不同，因此同一个 Skill 在不同运行环境中依然需要进行回归评估。

### 15.10 综合实战：构建一个 GEO 四技能系统

前面分别介绍了技能封装、路由、加载、依赖管理和组合机制。

接下来，我们可以将这些技术组织起来，构建一套相对完整的 GEO 能力体系。

这也正好对应我之前规划的四个核心技能：

- `geo-orchestrator`
- `keyword-strategy`
- `content-production`
- `distribution-review`

#### 1. GEO 四技能总体架构

![图 5–15–08：GEO 四技能协同总体架构](svg/5-15-08.svg)

*图 5–15–08：GEO 四技能协同总体架构*

#### 2. 四个核心 Skill 的职责划分

| Skill               | 核心职责              | 输出交付物     |
| ------------------- | ----------------- | --------- |
| geo-orchestrator    | 管理任务、状态、技能编排      | 任务计划、执行结果 |
| keyword-strategy    | 关键词研究、拓词、搜索意图分析   | 关键词策略包    |
| content-production  | 素材匹配、知识检索、文章创作和审核 | 内容资产包     |
| distribution-review | 平台适配、授权分发、效果跟踪    | 分发记录、评估报告 |

每一个技能都应该有独立的输入输出契约。

这样即使整个 GEO 产品的前端、底层模型或者部署方式发生变化，这些核心业务能力依然可以作为相对独立的资产继续使用。

#### 3. 贯通整个系统的数据模型

```typescript
interface GeoTaskState {
  taskId: string;
  brandId: string;
  goal: string;

  keywordBrief?: KeywordBrief;
  contentPackage?: ContentPackage;
  distributionResult?: DistributionResult;
  evaluation?: EvaluationReport;

  currentStage:
    | "keyword_strategy"
    | "content_production"
    | "distribution_review"
    | "completed";

  status: SkillStatus;

  executionHistory: ExecutionRecord[];
}
```

这里的共享状态不应该无条件传递给所有技能。

每个 Skill 应当获得完成当前任务所必需的数据。例如关键词研究技能通常并不需要访问其他客户尚未公开的经营信息。

#### 4. 技能之间的数据流

![图 5–15–09：GEO 内容运营的结构化技能数据流与反馈循环](svg/5-15-09.svg)

*图 5–15–09：GEO 内容运营的结构化技能数据流与反馈循环*

#### 5. 使用编排器执行多技能任务

我们可以设计一个比较轻量的技能编排器。

```typescript
async function runGeoTask(
  input: GeoTaskInput,
  runtime: AgentRuntime
) {
  const keywords = await runtime.runSkill(
    "keyword-strategy",
    input
  );

  if (keywords.status !== "completed") {
    return keywords;
  }

  const content = await runtime.runSkill(
    "content-production",
    {
      taskId: input.taskId,
      brandId: input.brandId,
      keywordBrief: keywords.output
    }
  );

  if (content.status !== "completed") {
    return content;
  }

  const review = await runtime.runSkill(
    "distribution-review",
    {
      taskId: input.taskId,
      contentPackage: content.output,
      mode: "review_only"
    }
  );

  return review;
}
```

其中的 `runtime.runSkill()` 是我们为自研智能体运行时设计的抽象接口，并不是所有 Skill 平台内置的通用 API。

从工程角度看，其内部可能涉及：

```text
runSkill()
    ├── Registry 查询
    ├── 权限检查
    ├── Skill Loader
    ├── 上下文构建
    ├── Agent 执行
    ├── Tool / MCP 调用
    ├── 结果校验
    └── 执行记录
```

如果需要将文章正式发布到外部平台，则应通过独立的发布操作完成授权确认、平台权限检查和幂等性管理。

这种实现将生产内容和正式发布区分开，使流程能够在内容生成完成后安全地暂停，供用户进行审核。

至此，整个 GEO 应用不再只是几十段提示词的组合，而是逐渐形成一套具备模块化、可复用性、可评估性和可扩展性的 AI 业务能力系统。

## 第五部分总结：从 Prompt Engineering 到 Skill Engineering

通过前面三章的内容，我们可以重新审视 AI 应用中的几个核心技术概念。

| 技术能力             | 核心问题         | 工程定位     |
| ---------------- | ------------ | -------- |
| Prompt           | 如何指导模型       | 指令与上下文   |
| Tool             | 如何执行一个动作     | 操作能力     |
| Function Calling | 如何由模型发起工具调用  | 调用机制     |
| MCP              | 如何标准化连接外部能力  | 接入协议     |
| RAG              | 如何获取相关知识     | 知识检索     |
| Memory           | 如何保存和使用历史信息  | 上下文与记忆机制 |
| Workflow         | 如何控制任务执行路径   | 流程编排     |
| Skill            | 如何沉淀一类任务能力   | 可复用能力封装  |
| Agent            | 如何动态判断和执行任务  | 智能执行主体   |
| Harness          | 如何组织与治理智能体运行 | 工程运行环境   |

![图 5–15–10：Skills 在完整 AI 应用技术体系中的位置（概念架构）](svg/5-15-10.svg)

*图 5–15–10：Skills 在完整 AI 应用技术体系中的位置（概念架构）*

### 我对 Skills 长期价值的理解

在传统软件工程中，我们通过函数、模块、组件、类库和服务，将确定性的业务能力不断沉淀下来。

而在 AI 应用工程中，我们不仅可以沉淀确定性的程序，还可以沉淀任务执行过程中的专业判断与经验。

例如：

- 如何研究一个行业。
- 如何分析一个客户。
- 如何评审一份技术架构。
- 如何选择一种图形表达知识。
- 如何制定关键词策略。
- 如何生产高质量内容。
- 如何发现任务中的风险与异常。

这些过去很难完全通过传统代码表达的能力，现在可以采用自然语言指令、大模型推理、专业知识、工具和程序共同组织的方式进行封装。

这也是 Skill Engineering（技能工程）真正值得研究的地方。

![图 5–15–11：传统软件工程与 AI 技能工程的能力封装对比](svg/5-15-11.svg)

*图 5–15–11：传统软件工程与 AI 技能工程的能力封装对比*

### 本部分技术参考资料

| 资料                                                                                            | 主要研究内容                 |
| --------------------------------------------------------------------------------------------- | ---------------------- |
| [Agent Skills 官方规范](https://agentskills.io/specification)              | 技能格式、目录结构与渐进式披露        |
| [Agent Skills 官方介绍](https://agentskills.io/home)                       | 技能定义与开放生态              |
| [OpenAI Skills 开发文档](https://developers.openai.com/codex/skills)       | ChatGPT、Codex 的技能开发与加载 |
| [Claude Code Skills 文档](https://code.claude.com/docs/en/skills)        | 技能配置、资源管理与执行方式         |
| [MCP 官方协议规范](https://modelcontextprotocol.io/specification/2025-11-25) | 外部工具、资源及协议接入机制         |

本文中的 TypeScript 接口、Registry、Loader、技能依赖管理和自定义编排器属于教学性工程设计示例，尚未作为完整项目运行测试。文章特意区分了开放规范已经定义的能力和我们可以在自研 Harness 中扩展的能力，避免将两者混淆。

到目前为止，我们已经研究了：

- RAG 如何获取知识。

- Function Calling 如何调用工具。

- MCP 如何接入外部系统。

- Workflow 如何组织确定性流程。

- Agent 如何动态执行任务。

- Multi-Agent 如何进行复杂协作。

- Memory 如何管理上下文与记忆。

- Skills 如何沉淀可复用任务能力。

现在还剩下一个非常关键的问题。

**谁来组织和管理这些能力？**

是谁发现并加载 Skills？是谁管理 MCP Client？是谁为 Agent 提供工具、状态和上下文？是谁控制执行循环、模型切换、权限、沙箱以及人工审批？

这些问题最终都指向了 Agent Harness。

第六部分，我们将深入研究 Harness 的底层架构、Agent Runtime 的运行机制、Host Profile、Agent Preset、Skill Loader、模型 Provider、Hooks，以及如何基于现有 Harness 进行扩展和二次开发。

同时也会结合之前研究的 DeepSeek Harness 和 PI 等相关运行环境，将整个 AI 应用技术体系真正串联起来。
