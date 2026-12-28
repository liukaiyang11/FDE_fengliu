# 第五篇：AI 应用架构与开发（PART 06）：Harness——智能体运行与治理框架

> **副标题**：Agent Runtime、Host Profile、Preset、扩展机制与 HITL 人在回路治理（第 16–18 章）  
> **作者**：风柳骑士  
> **离线交互阅读版**：[FDE-05-P6.html](./FDE-05-P6.html)

---

在前面的五个部分中，我们已经研究了 RAG、Function Calling、MCP、Workflow、Agent、Multi-Agent、Memory 和 Skills。

这些技术分别解决了智能体的知识获取、工具调用、任务执行、上下文管理以及能力复用问题。

但是，当我们真正尝试构建一个能够长期运行的 AI 应用时，会发现还有一系列问题没有解决：

- 如何统一接入和切换不同的大模型？
- 如何管理智能体的整个运行生命周期？
- 如何动态加载 MCP 和 Skills？
- 如何组织上下文，避免上下文无限膨胀？
- 如何限制智能体的工具调用权限？
- 如何让任务在中断后继续执行？
- 如何引入人工审批与人工接管？
- 如何追踪、评估并治理智能体的运行过程？

这些问题并不完全属于模型能力，也不完全属于 Agent 本身，而是属于智能体的工程运行环境。

这就是我们接下来要研究的 **Agent Harness（智能体运行与治理框架）**。

![图 5–6–01：模型、智能体、能力体系与 Harness 的关系（概念示意，并非严格的软件依赖层级）](svg/5-6-01.svg)

*图 5–6–01：模型、智能体、能力体系与 Harness 的关系（概念示意，并非严格的软件依赖层级）*

## 第 16 章：Agent Harness 的架构与运行机制

### 16.1 到底什么是 Agent Harness？

如果说大语言模型是智能体的推理核心，那么 Harness 就是使这个推理核心能够在真实环境中持续工作的工程系统。

我更倾向于将 Agent Harness 定义为：

> 围绕模型与智能体建立的一套运行环境，负责组织上下文、管理能力、调度执行、约束行为、保存状态以及处理智能体运行过程中产生的各类工程问题。

这里的 Harness 并不是具有统一行业标准的软件组件，不同框架对于其职责范围可能存在差异。

一个完整的 Harness 通常可以包含以下能力：

| 能力领域  | 主要职责                    |
| ----- | ----------------------- |
| 模型管理  | 模型接入、参数配置、模型切换          |
| 任务执行  | Agent Loop、生命周期、任务调度    |
| 上下文管理 | 上下文装配、压缩、动态注入           |
| 工具管理  | 工具注册、发现、调用与校验           |
| 技能管理  | Skills 发现、加载与执行支持       |
| 协议接入  | MCP Client、连接与能力管理      |
| 记忆管理  | 会话状态、长期记忆、持久化           |
| 安全治理  | 权限、沙箱、人工审批              |
| 扩展机制  | Hooks、Events、Middleware |
| 运行管理  | 日志、链路追踪、失败恢复            |

可以用一个非严格数学意义上的表达式进行理解：

\\[ \text{Agent System} \approx \text{Model}+\text{Harness}+\text{Capabilities} \\]

其中 Capabilities（能力体系）包括工具、知识、技能和其他可调用服务，这些能力由 Harness 组织起来，支持 Agent 完成任务。

### 16.2 Model API、Agent、Runtime、Framework 与 Harness 的区别

这几个概念非常容易混淆。

| 概念                | 主要解决的问题        | 典型职责                 |
| ----------------- | -------------- | -------------------- |
| Model API         | 如何调用模型         | 文本生成、结构化输出、工具调用请求    |
| Agent             | 如何根据目标执行任务     | 判断、规划、选择工具、根据结果调整    |
| Agent Runtime     | 如何运行一个智能体      | 执行循环、状态管理、事件处理       |
| Agent Framework   | 如何开发智能体应用      | 编程抽象、流程编排、开发组件       |
| Agent Harness     | 如何组织和治理智能体运行环境 | 模型、工具、技能、上下文、权限与运行管理 |
| Agent Application | 如何满足具体用户需求     | 业务功能、产品交互、服务交付       |

需要注意，Runtime、Framework 和 Harness 在实际工程中的职责可能重叠，并不存在所有项目都遵守的严格边界。

例如，LangGraph 提供状态化任务执行、持久化与中断恢复等运行能力，因此既可以作为工作流开发框架，也可以成为构建 Harness 的基础组件。

> 参考来源：[LangGraph Interrupts & Persistence 官方文档](https://docs.langchain.com/oss/python/langgraph/interrupts)

![图 5–6–02：Agent Runtime 与 Harness 的典型职责边界（概念示意）](svg/5-6-02.svg)

*图 5–6–02：Agent Runtime 与 Harness 的典型职责边界（概念示意）*

举一个简单的例子。

假设我向 AI 提出一个需求：

> 帮我分析教育行业的 GEO 关键词，生成一份内容策略，并保存为 Markdown 文档。

大语言模型负责理解和推理。

Agent 负责选择当前应该执行关键词分析、竞品调研还是内容生成。

Skills 提供具体的方法和执行规范。

MCP 和 Tools 提供搜索、数据库查询、文件读写等外部能力。

而 Harness 则负责把这些模块组织起来，并决定这些能力如何加载、调用、限制和记录。

### 16.3 Agent Harness 的整体系统架构

![图 5–6–03：通用 Agent Harness 参考架构。各模块是逻辑职责，不要求每个项目都实现为独立服务。](svg/5-6-03.svg)

*图 5–6–03：通用 Agent Harness 参考架构。各模块是逻辑职责，不要求每个项目都实现为独立服务。*

这张图可以作为理解整个 Harness 技术体系的核心架构图。

接下来，我们逐一分析其中的核心模块。

### 16.4 Model Provider：模型供应层

Model Provider（模型供应层）负责将不同的大模型服务接入统一运行环境。

例如：

- OpenAI 系列模型。
- Claude 系列模型。
- DeepSeek 系列模型。
- Qwen 系列模型。
- 本地部署模型。
- 企业内部模型网关。

传统方式下，如果应用直接依赖某一个模型 SDK，那么切换模型时可能需要修改大量业务代码。

而在 Harness 中，可以通过 Model Adapter（模型适配器）对不同模型的调用接口进行封装。

![图 5–6–04：统一模型适配层](svg/5-6-04.svg)

*图 5–6–04：统一模型适配层*

#### TypeScript 接口设计示例

```typescript
interface ModelProvider {
  id: string;

  generate(
    request: ModelRequest
  ): Promise<ModelResponse>;

  capabilities: {
    streaming: boolean;
    toolCalling: boolean;
    structuredOutput: boolean;
  };
}
```

应用不必直接依赖某一家模型供应商，而是通过统一接口访问模型。

但是，统一接口并不意味着所有模型都具有完全相同的能力。

Harness 仍然需要处理：

- 不同模型的上下文窗口限制。
- 不同的 Tool Calling 消息格式。
- 结构化输出支持差异。
- 流式响应协议差异。
- 模型超时、限流和降级。
- 不同模型的推理成本与响应速度。

例如，在 GEO 内容生产系统中，可以使用成本较低的模型完成关键词分类，用能力较强的模型完成复杂内容策划，再使用其他模型进行内容审核。

这些模型选择策略可以交给业务流程或 Harness 的模型路由层管理。

### 16.5 Agent Loop：智能体执行循环

Agent Loop（智能体执行循环）是整个智能体运行环境中最核心的执行机制之一。

普通的模型调用通常表现为：

```text
输入 → 模型 → 输出
```

而一个需要调用外部能力的 Agent，通常表现为：

```text
输入 → 模型判断 → 工具调用
          ↑          ↓
          └── 执行结果
```

模型在观察工具执行结果后，可以决定继续执行其他操作，也可以结束任务。

![图 5–6–05：带有权限检查与执行预算的 Agent Loop（简化正常路径；拒绝、异常和预算耗尽另行处理）](svg/5-6-05.svg)

*图 5–6–05：带有权限检查与执行预算的 Agent Loop（简化正常路径；拒绝、异常和预算耗尽另行处理）*

一个最简单的 Agent Loop 可以用如下 TypeScript 伪代码表示：

```typescript
async function runAgent(task: string) {
  const state = createState(task);

  while (!state.finished) {
    checkExecutionBudget(state);

    const context = await buildContext(state);

    const response = await model.generate(context);

    if (response.toolCalls?.length) {
      for (const call of response.toolCalls) {
        await validateToolCall(call);

        const result = await executeAuthorizedTool(call);

        state.addToolResult(result);
      }
    } else {
      state.finished = true;
      state.result = response.text;
    }

    await saveCheckpoint(state);
  }

  return state.result;
}
```

但在生产环境中，不能仅仅使用一个无限 `while` 循环。

至少还需要考虑：

| 控制机制          | 作用          |
| ------------- | ----------- |
| Max Steps     | 限制模型与工具执行轮数 |
| Time Budget   | 限制任务运行时间    |
| Token Budget  | 限制模型消耗      |
| Cost Budget   | 限制整体执行费用    |
| Cancellation  | 支持主动取消任务    |
| Termination   | 定义任务结束条件    |
| Error Handler | 处理模型和工具异常   |
| Checkpoint    | 保存任务执行状态    |

因此，真正的 Agent Loop 不只是不断调用模型，而是一个**受约束的任务执行循环**。

### 16.6 Context Manager：上下文管理器

Context Manager（上下文管理器）解决的是：

**每一次调用模型时，究竟应该提供哪些信息？**

一个智能体在运行过程中可能拥有大量信息：

- 系统提示词。
- 用户当前输入。
- 历史消息。
- 当前任务状态。
- 企业业务规则。
- RAG 检索结果。
- Skills 执行说明。
- MCP 工具定义。
- 长期记忆。
- 之前的工具执行结果。

如果将所有信息直接传递给大模型，就会导致上下文膨胀、推理成本增加，并可能引入大量无关信息。

因此，Harness 通常需要在每次模型调用前构建当前上下文。

![图 5–6–06：Harness 中的动态上下文装配机制](svg/5-6-06.svg)

*图 5–6–06：Harness 中的动态上下文装配机制*

例如，用户正在执行 GEO 内容生产任务时，当前需要加载的是：

- 关键词分析结果。
- 品牌内容规范。
- 内容生产 Skill。
- 相关知识资料。
- 当前任务所允许使用的工具。

此时，不需要把其他客户的资料、之前的财务分析任务或所有历史 Skills 全部传递给模型。

Context Manager 的核心价值不在于给模型提供更多信息，而在于提供**当前任务所需要的有效信息**。

### 16.7 Tool Registry：工具注册表

Tool Registry（工具注册表）用于管理智能体能够使用的工具。

工具可能来自不同来源：

- 本地函数。
- 企业 REST API。
- MCP Server。
- 命令行程序。
- 数据库查询服务。
- 第三方应用。
- 自定义插件。

Harness 可以将这些能力统一注册为可发现、可调用的工具。

一个工具除了名称和参数之外，还应具备相应的治理属性。

```typescript
interface ToolDefinition {
  name: string;
  description: string;

  inputSchema: Record<string, unknown>;
  outputSchema?: Record<string, unknown>;

  source: "local" | "mcp" | "api";

  readOnly: boolean;

  riskLevel: "low" | "medium" | "high";

  requiredPermissions: string[];

  timeoutMs: number;

  requiresApproval: boolean;
}
```

例如：

| 工具名称                     | 属性      | 执行策略    |
| ------------------------ | ------- | ------- |
| `search_knowledge`       | 只读      | 自动执行    |
| `query_customer`         | 只读、敏感数据 | 权限校验后执行 |
| `create_followup_draft`  | 草稿操作    | 自动执行    |
| `update_customer_status` | 业务写入    | 按风险策略判断 |
| `publish_article`        | 外部发布    | 必要时人工确认 |
| `delete_customer`        | 高风险操作   | 严格审批或禁止 |

因此，工具已经不只是一个简单的函数。

在企业级智能体中，它还需要包含权限、风险、参数约束、执行要求和审计信息。

### 16.8 Skill Loader：技能加载器

在第五部分，我们已经详细研究了 Skills（技能）的封装方式。

Harness 中的 Skill Loader 负责将这些技能接入智能体运行过程。

典型流程包括：

1. 扫描技能目录或访问技能注册服务。
2. 读取技能名称及描述。
3. 建立可用技能索引。
4. 根据当前任务选择相关技能。
5. 加载完整 `SKILL.md`。
6. 按需读取关联文档、模板和脚本。
7. 验证技能依赖与运行权限。
8. 将任务所需说明装配到上下文中。

Agent Skills 规范采用以 `SKILL.md` 为核心、可附带脚本和资源目录的组织方式，适合按需读取，而不是把完整技能库全部注入模型。

> 参考来源：[Agent Skills Specification（agentskills.io）](https://agentskills.io/specification)

![图 5–6–07：Skills 的发现、选择与按需加载](svg/5-6-07.svg)

*图 5–6–07：Skills 的发现、选择与按需加载*

具体来说，在我们设计的 GEO 四技能体系中，Harness 不需要始终加载全部技能内容。

当用户要求进行关键词研究时，可以仅激活关键词策略 Skill；当进入文章生产阶段时，再加载内容生产 Skill。

这也是渐进式披露（Progressive Disclosure）在智能体工程中的应用。

不过，需要特别区分：技能描述中要求调用某个工具，并不意味着它自动获得了该工具的执行权限。最终权限仍然应该由 Harness 控制。

### 16.9 MCP Manager：协议接入管理

MCP Manager 主要负责 MCP Server 的连接与运行管理。

其典型职责包括：

- 读取 MCP Server 配置。
- 建立本地或远程连接。
- 完成协议初始化。
- 发现服务提供的工具和资源。
- 将 MCP Tool 转换为模型可调用的工具定义。
- 管理认证信息和连接生命周期。
- 处理连接异常与重连。
- 将工具调用与结果转换到 Agent Runtime。

MCP 采用 Host、Client、Server 的架构，Host 负责组织多个客户端连接及其安全边界。

> 参考来源：[Model Context Protocol · Architecture 规范](https://modelcontextprotocol.io/specification/2024-11-05/architecture/index)

![图 5–6–08：Harness 管理多个 MCP 服务的参考架构](svg/5-6-08.svg)

*图 5–6–08：Harness 管理多个 MCP 服务的参考架构*

值得注意的是，MCP Manager 并不是所有 Harness 都原生提供的功能。

对于一些轻量级 Harness，可以通过插件、扩展模块或者外部 MCP 客户端接入。

### 16.10 Memory Manager 与 State Manager

在第四部分，我们已经讲解了短期记忆、长期记忆及其场景化设计。

在这里需要理解它们与运行环境的关系。

| 信息类型           | 例子           | 管理方式          |
| -------------- | ------------ | ------------- |
| Conversation   | 当前对话历史       | 会话存储          |
| Runtime State  | 当前执行到哪个步骤    | 状态管理器         |
| Checkpoint     | 某一执行节点的持久化快照 | 检查点存储         |
| User Memory    | 用户长期偏好       | 长期记忆服务        |
| Business State | 订单状态、客户状态    | CRM、ERP 等业务系统 |
| Audit Log      | 调用了哪些工具      | 审计日志服务        |

这里最大的误区是将所有信息都当作 Agent Memory。

例如，订单是否已经完成审批，不应该通过对话摘要或向量检索结果判断，而应该查询企业订单系统中的权威状态。

同样，Checkpoint 用于任务恢复，也不等同于长期记忆。

Harness 应当分别管理任务状态、记忆及审计记录，而不是使用一个模糊的存储模块处理所有问题。

### 16.11 Sandbox：沙箱与隔离执行

当智能体开始具备调用工具、执行代码、读写文件以及访问企业系统的能力时，就必须考虑其运行安全。

Sandbox（沙箱）的作用，是为智能体提供一个权限受到限制的执行环境。

![图 5–6–09：沙箱与外部业务系统的安全边界](svg/5-6-09.svg)

*图 5–6–09：沙箱与外部业务系统的安全边界*

例如，在 Coding Agent 中，可以限制：

- 只能访问当前项目目录。
- 不能读取其他项目的密钥。
- 不能任意访问网络。
- 不能执行未经授权的高风险命令。
- 限制 CPU、内存、运行时长等资源。

在企业 Agent 中，则需要进一步限制：

- 可以访问哪些客户数据。
- 可以调用哪些业务接口。
- 是否允许修改业务状态。
- 是否允许将数据传输到外部服务。

需要特别区分以下几个机制。

| 技术          | 负责的问题        |
| ----------- | ------------ |
| Sandbox     | 程序能够在哪个环境中执行 |
| Permission  | 当前身份允许执行什么操作 |
| Tool Policy | 当前任务允许调用哪些工具 |
| HITL        | 哪些操作必须经过人工判断 |
| Audit       | 操作是否可以被追踪和审计 |

沙箱、权限与人工审批是相互配合的安全机制，不能相互替代。

仅仅在 Prompt 中告诉模型“不要执行危险操作”，不能视为真正的安全隔离。

### 16.12 Hooks、Events 与 Middleware

这三个概念是理解 Harness 扩展机制的关键。

很多时候，我们并不需要修改 Agent Runtime 的核心代码，而是通过扩展点改变其运行行为。

#### 一、Hooks（钩子）

Hooks 用于在特定生命周期节点插入自定义逻辑。

例如：

```text
before_model_call
after_model_call
before_tool_call
after_tool_call
before_context_build
before_task_start
after_task_finish
on_error
```

以上是通用示意命名，并非所有框架的真实接口名称。

假设我们希望在智能体调用任何企业写入接口之前检查权限，就可以在 `before_tool_call` 阶段加入权限检查逻辑。

```typescript
harness.hooks.on(
  "before_tool_call",
  async (event) => {
    await permissionService.check({
      userId: event.userId,
      toolName: event.toolName,
      arguments: event.arguments
    });
  }
);
```

这样不需要在每一个业务 Agent 中重复实现权限检查。

#### 二、Events（事件）

Events 主要用于传播智能体运行过程中已经发生或正在发生的事件。

例如：

```text
agent.started
model.completed
tool.started
tool.completed
approval.requested
task.failed
task.completed
```

前端可以通过订阅这些事件，实时展示 Agent 的执行进度。

其他系统也可以利用这些事件进行：

- 日志记录。
- 成本统计。
- 任务进度展示。
- 告警通知。
- 审计跟踪。

#### 三、Middleware（中间件）

Middleware 用于包裹一个完整的执行过程。

它一般不仅能够在操作前后插入逻辑，还可以对输入、输出及异常处理进行统一封装。

![图 5–6–10：Hooks、Events 与 Middleware 的典型区别](svg/5-6-10.svg)

*图 5–6–10：Hooks、Events 与 Middleware 的典型区别*

| 机制         | 典型用途             |
| ---------- | ---------------- |
| Hooks      | 在指定生命周期节点执行自定义逻辑 |
| Events     | 向其他模块传播运行状态与结果   |
| Middleware | 统一包裹、拦截和处理执行过程   |

三者可以共同使用，具体框架的实现边界可能有所重叠。

我认为，Hooks 和 Middleware 的存在，也是很多 Harness 能够在不修改核心代码的情况下不断扩展能力的重要原因。

### 16.13 日志、链路追踪与可观测性

当企业 AI 应用出现错误时，我们必须能够知道错误发生在哪里。

例如，一个销售分析 Agent 没有得到正确结果，原因可能是：

- 模型没有选择正确的工具。
- 工具参数错误。
- MCP 服务连接失败。
- 数据接口返回了异常数据。
- Skills 中的业务规则不正确。
- 上下文过长导致信息被裁剪。
- 长期记忆中存在过时信息。

如果只有最终回答，我们很难定位问题。

因此，Harness 需要具备一定的 Observability（可观测性）能力。

| 观测维度          | 记录内容             |
| ------------- | ---------------- |
| Trace 链路      | 一次任务完整的执行路径      |
| Span 执行单元     | 单次模型调用、工具调用或节点执行 |
| Metrics 指标    | 延迟、成功率、Token、成本  |
| Logging 日志    | 运行状态、异常信息        |
| Audit 审计      | 执行身份、工具、敏感操作     |
| Evaluation 评测 | 任务是否满足业务要求       |

#### 智能体任务执行链路示例

Task ID：geo-task-001

Context Build

上下文装配

Model Call 01

选择关键词分析工具

MCP Tool

获取关键词数据

Model Call 02

生成内容策略

Save Artifact

保存 Markdown 文档

任务开始任务结束

![图 5–6–11：Agent Trace 时间线。条形长度为示意性相对耗时，并非实际性能测试数据。](svg/5-6-11.svg)

*图 5–6–11：Agent Trace 时间线。条形长度为示意性相对耗时，并非实际性能测试数据。*

在实际记录日志时，还应控制敏感数据的暴露，不应将访问令牌、完整客户信息或不必要的原始上下文直接写入日志。

#### 第 16 章小结

到这里，我们可以将 Harness 的核心架构归纳为八个系统能力：

| 系统能力  | 核心模块                                  |
| ----- | ------------------------------------- |
| 模型接入  | Model Provider                        |
| 任务执行  | Agent Loop、Runtime                    |
| 信息组织  | Context Manager                       |
| 状态与记忆 | State Manager、Memory Manager          |
| 外部能力  | Tool Registry、MCP Manager             |
| 技能加载  | Skill Loader                          |
| 执行治理  | Permission、Sandbox、HITL               |
| 运行扩展  | Hooks、Events、Middleware、Observability |

**模型决定智能体具备怎样的推理能力，而 Harness 在很大程度上决定这些能力能否被稳定、持续、可控地使用。**

## 第 17 章：如何使用、扩展与构建 Harness

上一章讲解了 Harness 的架构与运行机制。

这一章开始进入工程实践。

我认为研究 Harness 的最终目的，并不是要求每一个 AI 开发者都从零实现一套智能体运行框架。

而是学会三个层次的能力：

**01**

使用 Harness

配置模型、加载 Skills、接入 Tools

**02**

扩展 Harness

编写插件、自定义工具、接入业务能力

**03**

构建 Harness

实现运行循环、上下文、状态与治理机制

*图 6-12：Harness 工程开发的三个层次*

这也可以直接承接我们之前对 DeepSeek Harness（DSH）、Pi 以及 GEO 工作台的研究。

### 17.1 如何选择一个现有 Harness？

首先明确一点：不同的 Harness 和 Agent Framework 具有不同的设计目标。

并不是所有支持 Agent 的框架都适合直接作为企业业务运行平台。

| 技术形态           | 代表性项目或方式        | 适用方向               |
| -------------- | --------------- | ------------------ |
| 通用模型 SDK       | 模型厂商 SDK        | 简单模型应用             |
| Agent 编排框架     | LangGraph       | 状态化业务流程与智能体编排      |
| Coding Harness | Pi 等            | 编程、开发工具、自动化任务      |
| 可扩展 Agent 环境   | 我们此前研究的 DSH 类架构 | 多入口、可配置智能体与业务工具    |
| 可视化应用平台        | Dify 等          | 快速构建知识库、工作流与 AI 应用 |
| 自定义 Harness    | 自研运行环境          | 特殊控制要求与专用 AI 产品    |

在选择时，我建议重点关注七个维度。

| 评估维度   | 需要确认的问题                   |
| ------ | ------------------------- |
| 模型能力   | 能否接入所需模型及模型网关？            |
| 工具能力   | 是否支持自定义工具及 MCP 扩展？        |
| Skills | 是否支持技能发现与按需加载？            |
| 状态管理   | 是否可以持久化状态、中断及恢复任务？        |
| 扩展性    | 是否具有插件、Hooks、SDK 等接口？     |
| 安全性    | 是否可以实施权限控制与运行隔离？          |
| 产品化    | 是否能够集成 CLI、Web、API 或业务界面？ |

不同产品、项目和版本所支持的能力并不一致，需要以实际验证为准。

对于我此前研究的 GEO 系统而言，重点可能是 Skills 加载、脚本执行、工具扩展与任务调度。

但对于销售订单与财务协同系统，重点则是状态持久化、流程编排、权限隔离和 HITL。

两者不一定适合采用完全相同的 Harness。

### 17.2 Host Profile、Agent Preset 与 Agent Instance

在之前研究 DSH 时，我们讨论过这样一个层次关系：

```text
Host Profile
    ↓
Agent Preset
    ↓
Agent Instance
```

我认为，这个抽象对于理解如何构建自己的 Harness 非常有价值。

下面将它作为一种通用设计模式来研究，而不假设所有框架都采用这些术语或配置格式。

![图 5–6–13：Host Profile、Agent Preset 与 Agent Instance 的抽象关系](svg/5-6-13.svg)

*图 5–6–13：Host Profile、Agent Preset 与 Agent Instance 的抽象关系*

#### 第一层：Host Profile（宿主配置）

Host Profile 负责定义 Harness 以什么方式运行，以及这个运行环境具备哪些基础能力。

例如：

- 终端 CLI。
- Web 应用。
- IDE 插件。
- API 服务。
- 后台异步任务。

不同 Host Profile 可以具有不同的：

- 用户交互方式。
- 模型配置。
- 插件配置。
- 权限策略。
- 文件访问范围。
- 事件输出方式。

示例配置：

```yaml
# profiles/web.yaml
name: web

host:
  type: web
  streaming: true

runtime:
  max_steps: 30

permissions:
  shell: false
  workspace_write: false

presets:
  - geo-agent
  - sales-agent
```

这意味着同一套核心 Agent 能够在不同产品入口下运行，但所具备的权限和交互方式不一定相同。

#### 第二层：Agent Preset（智能体预设）

Agent Preset 定义的是某一种智能体的能力组合与运行方式。

例如，一个 GEO Agent 可以具有：

- GEO 专属角色说明。
- 关键词策略 Skill。
- 内容生产 Skill。
- 分发评估 Skill。
- 搜索工具。
- 内容管理 MCP。
- 特定模型配置。
- 内容发布审批策略。

我们可以使用如下方式描述：

```yaml
# presets/geo-agent.yaml
name: geo-agent

model:
  provider: company-gateway
  id: reasoning-model

skills:
  - geo-orchestrator
  - keyword-strategy
  - content-production
  - distribution-review

tools:
  - search-web
  - read-article
  - save-draft

mcp_servers:
  - keyword-service
  - content-management

memory:
  namespace: geo-agent

limits:
  max_steps: 25
  max_runtime_seconds: 180

approval:
  required:
    - publish-article
```

这里的 YAML 是自定义 Harness 的参考配置，而不是 DSH 或 Pi 的官方配置格式。

#### 第三层：Agent Instance（智能体实例）

一个 Preset 可以被重复实例化。

例如：

```typescript
const agentA = await harness.createAgent({
  preset: "geo-agent",
  userId: "client-a",
  taskId: "geo-task-001"
});

const agentB = await harness.createAgent({
  preset: "geo-agent",
  userId: "client-b",
  taskId: "geo-task-002"
});
```

两个实例可以使用相同的智能体预设，但运行过程中应具备独立的：

- 用户身份。
- 任务上下文。
- 会话状态。
- 记忆命名空间。
- 工具权限。
- 执行记录。

这对于多用户、多客户以及多租户 AI 应用非常重要。

它让我们不必为每一个客户重新编写一套 Agent，而可以在共享能力定义的基础上实现运行隔离。

### 17.3 Harness 启动时发生了什么？

当我们启动一个 Harness 时，通常不是直接开始调用大模型。

完整的初始化过程可能包含多个 Loader（加载器）。

![图 5–6–14：Harness 的典型启动与资源加载过程，具体初始化顺序应由依赖关系决定。](svg/5-6-14.svg)

*图 5–6–14：Harness 的典型启动与资源加载过程，具体初始化顺序应由依赖关系决定。*

这也是为什么我们研究 Harness 时，需要理解 Loader、插件机制、服务注册与依赖注入，而不仅仅是研究 Agent Loop。

#### 依赖注入（Dependency Injection）

假设 Agent 需要调用模型、读取 Skills、调用企业工具。

我们可以在 Agent 创建时，将这些能力作为依赖传入。

```typescript
const services = {
  modelProvider,
  toolRegistry,
  skillLoader,
  memoryManager,
  permissionManager,
  eventBus
};

const runtime = new AgentRuntime(services);
```

这样，Agent Runtime 不需要自行创建所有底层服务。

它依赖的是统一接口，而不是具体实现。

例如：

- 今天接入 DeepSeek。
- 明天切换到企业模型网关。
- 本地使用文件存储。
- 线上使用数据库存储。
- 开发环境使用模拟 MCP 服务。
- 生产环境使用真实企业 MCP 服务。

这些变化不一定需要修改核心 Agent Loop。

### 17.4 如何在现有 Harness 中配置模型？

这里以我们之前研究过的 Pi 为例。

Pi 是一个具有模型调用、Agent 运行机制和扩展能力的开发工具体系，其项目将终端 Coding Agent 与支持开发者集成的相关核心组件结合起来。

> 参考来源：[pi / coding-agent 开源参考实现（GitHub）](https://github.com/earendil-works/pi)

它的自定义模型配置也能够用于接入兼容的模型供应服务。

> 参考来源：[pi / coding-agent 开源参考实现（GitHub）](https://github.com/earendil-works/pi)

例如，我们此前通过自定义模型网关接入 DeepSeek 的思路，本质上可以抽象为：

```text
Pi / Harness
       ↓
自定义 Model Provider
       ↓
模型 API 网关
       ↓
DeepSeek / 其他模型
```

一个合理的模型配置通常需要明确：

```yaml
provider:
  name: company-gateway
  base_url: https://gateway.example.com/v1
  protocol: openai-compatible

model:
  id: model-name
  context_window: 128000
  max_output_tokens: 8192

credentials:
  api_key_env: COMPANY_MODEL_API_KEY
```

以上是用于解释配置结构的通用示意，模型窗口大小等参数必须按照实际模型填写。

在使用真实 Harness 时，还要确认：

- 供应商 API 格式是否兼容。
- 是否支持 Tool Calling。
- 流式响应格式是否正确。
- Token 使用量是否可以正确统计。
- 模型是否支持所需的结构化输出能力。
- 密钥是否通过安全机制管理。

仅仅实现模型能够正常对话，并不能证明它适合一个完整的 Agent 应用。

### 17.5 如何加载 Skills 和 MCP？

假设我们要基于现有 Harness 构建一个 GEO 智能体。

可以按照如下目录组织开发资源：

```text
geo-agent/
├── config/
│   ├── providers.yaml
│   ├── permissions.yaml
│   └── mcp.yaml
│
├── profiles/
│   ├── cli.yaml
│   └── web.yaml
│
├── presets/
│   └── geo-agent.yaml
│
├── skills/
│   ├── geo-orchestrator/
│   ├── keyword-strategy/
│   ├── content-production/
│   └── distribution-review/
│
├── tools/
│   ├── article-validator.ts
│   └── keyword-exporter.ts
│
├── mcp/
│   ├── keyword-service/
│   └── content-management/
│
├── extensions/
│   ├── permission-hook.ts
│   └── execution-logger.ts
│
├── evaluations/
│   └── test-cases.json
│
└── workspace/
```

这套目录可以进一步映射到具体框架支持的插件目录与配置机制。

![图 5–6–15：基于 Harness 的 GEO 智能体能力装配架构](svg/5-6-15.svg)

*图 5–6–15：基于 Harness 的 GEO 智能体能力装配架构*

在运行过程中：

1. Harness 读取 GEO Agent Preset。
2. 加载相关 Skills 的元数据。
3. 注册本地工具。
4. 连接关键词服务与内容管理 MCP。
5. 根据当前用户身份过滤可用能力。
6. 将任务交给 Agent Runtime。
7. 根据当前任务动态加载对应的 Skill。
8. 执行工具并保存任务结果。

Skills 可以被重复使用，MCP Server 可以被多个应用共享，而 Harness 则负责组织它们的运行过程。

### 17.6 如何构建自定义工具？

我们不能把所有能力都封装为 MCP。

例如，GEO 系统中可能存在一个非常简单的确定性操作：

> 检查一篇文章是否包含必需的标题、关键词、引用信息和格式规范。

如果这个工具仅在当前应用内部使用，可以直接实现一个本地 Tool。

```typescript
const validateArticle = {
  name: "validate_article",

  description: "检查文章标题、字数与必需关键词",

  inputSchema: {
    type: "object",
    properties: {
      title: { type: "string" },
      content: { type: "string" },
      keywords: {
        type: "array",
        items: { type: "string" }
      }
    },
    required: ["title", "content", "keywords"]
  },

  async execute(input: {
    title: string;
    content: string;
    keywords: string[];
  }) {
    const missingKeywords =
      input.keywords.filter(
        keyword => !input.content.includes(keyword)
      );

    return {
      hasTitle: input.title.trim().length > 0,
      characterCount: input.content.length,
      missingKeywords
    };
  }
};
```

然后注册：

```typescript
harness.tools.register(validateArticle);
```

这里使用的是自定义工具接口示意，真正注册时需要适配具体框架 API，并进行 Schema 校验。

如果文章校验能力未来需要被多个 AI 应用、多个团队以及不同运行环境复用，那么再考虑将它封装为独立服务，并通过 MCP 暴露。

这也再次说明了几个概念之间的关系。

| 技术       | 适合封装的内容           |
| -------- | ----------------- |
| 本地 Tool  | 单个运行环境内的确定性操作     |
| MCP      | 跨应用标准化接入的外部能力     |
| Skill    | 完成某类任务的方法、资源和执行说明 |
| Workflow | 需要固定执行路径的流程       |
| Agent    | 需要动态判断和选择执行路径的任务  |
| Harness  | 组织以上能力的运行环境       |

### 17.7 如何通过 Hooks 扩展 Harness？

假设我们有这样一个需求：

在 GEO 系统中，智能体可以自动生成文章，也可以调用发布工具，但不能未经确认直接对外发布。

我们可以通过工具执行钩子统一加入控制。

Pi 则提供了 TypeScript Extensions（扩展模块）机制，可用于注册工具和订阅运行事件，包括在工具调用前实施拦截。

> 参考来源：[pi / coding-agent 开源参考实现（GitHub）](https://github.com/earendil-works/pi)

以下是使用类似扩展机制的示意代码：

```typescript
async function beforeToolCall(event: ToolCallEvent) {
  if (event.toolName !== "publish_article") {
    return;
  }

  const approval = await requestApproval({
    taskId: event.taskId,
    userId: event.userId,
    action: event.toolName,
    arguments: event.arguments
  });

  if (!approval.approved) {
    return {
      block: true,
      reason: "文章发布未获得授权"
    };
  }
}
```

注意，这里展示的是通用控制逻辑，并非 Pi 的可直接运行插件。

真实产品中，审批请求需要与准确的工具参数、执行身份和任务版本绑定，不能只检查一个布尔值就允许任意发布。

Hooks 还可以用于实现：

- 模型调用前检查 Token 预算。
- 工具执行前进行权限校验。
- 任务结束时生成运行报告。
- 对工具结果进行脱敏。
- 调用失败时发送告警。
- 记录任务级运行成本。
- 上下文过长时触发压缩。

如果 Harness 已经提供这些扩展点，就没有必要为了增加一个功能而直接修改核心源码。

### 17.8 如何设计一个轻量级 Harness？

我认为学习 Harness 最好的方式之一，是自己实现一个最小版本。

但没有必要第一天就开发一个完整的企业级平台。

一个最小 Harness 可以由以下六个模块组成：

![图 5–6–16：轻量级 Harness 的最小参考架构](svg/5-6-16.svg)

*图 5–6–16：轻量级 Harness 的最小参考架构*

最基本的工程目录可以设计为：

```text
mini-harness/
├── src/
│   ├── core/
│   │   ├── harness.ts
│   │   └── agent-loop.ts
│   ├── providers/
│   │   └── model-provider.ts
│   ├── context/
│   │   └── context-builder.ts
│   ├── tools/
│   │   └── tool-registry.ts
│   ├── state/
│   │   └── state-store.ts
│   ├── policy/
│   │   └── permission.ts
│   └── index.ts
├── skills/
├── config/
└── tests/
```

Agent Loop 的核心控制逻辑可以进一步设计为：

```typescript
async function run(task: Task, services: Services) {
  const state = await services.state.loadOrCreate(task);

  for (let step = state.nextStep;
       step < task.maxSteps;
       step++) {

    await services.budget.check(task, state);

    const context =
      await services.context.build(task, state);

    const reply =
      await services.model.generate(context);

    if (!reply.toolCalls?.length) {
      await services.state.complete(task.id, reply.text);
      return reply.text;
    }

    await services.state.savePendingCalls(
      task.id, reply.toolCalls
    );

    for (const call of reply.toolCalls) {
      const tool = services.tools.get(call.name);

      const input = tool.validate(call.arguments);

      await services.policy.authorize(task, tool, input);

      const result = await services.executor.execute({
        task,
        tool,
        input,
        operationId: `${task.id}:${step}:${call.id}`
      });

      state.recordResult(call.id, result);
    }

    state.nextStep = step + 1;
    await services.state.save(state);
  }

  throw new Error("Execution step budget exceeded");
}
```

这段架构级伪代码已经体现出几个 Harness 的基本思想：

- 模型与业务执行解耦。
- 工具统一注册。
- 上下文动态构建。
- 每次操作独立授权。
- 执行过程保存状态。
- 任务具备终止条件。
- 工具调用具备唯一操作标识。

但它还不是一个可以直接投入生产的 Runtime。真正的断点恢复必须能够重放已持久化的待执行调用，而不是简单重新请求模型、产生新的工具调用；涉及外部写入的操作也需要独立的幂等保障。

后续可以逐步补充：

- Skill Loader。
- MCP Manager。
- Event Bus。
- Middleware。
- 模型路由。
- 流式消息。
- Checkpoint。
- HITL。
- 沙箱与审计。
- 多 Agent 调度。

这是从一个最小运行环境逐步演进为成熟 Harness 的合理路径。

### 17.9 什么时候直接使用 Harness，什么时候二次开发，什么时候自研？

这是我认为研究 Harness 时最重要的一个工程选型问题。

我不认为每一个 AI 产品都需要拥有自己从零开发的 Harness。

我们应当根据业务需求与现有框架的能力边界进行判断。

![图 5–6–17：Harness 的使用、扩展、二开与自研决策路径](svg/5-6-17.svg)

*图 5–6–17：Harness 的使用、扩展、二开与自研决策路径*

#### 不同开发方式的对比

| 对比维度   | 直接使用 | 插件扩展 | 二次开发      | 完全自研   |
| ------ | ---- | ---- | --------- | ------ |
| 初始开发成本 | 低    | 较低   | 较高        | 高      |
| 架构自由度  | 较低   | 中等   | 较高        | 高      |
| 上线速度   | 快    | 较快   | 中等        | 较慢     |
| 核心控制能力 | 依赖框架 | 部分可控 | 较强        | 强      |
| 维护责任   | 较少   | 扩展模块 | 自定义部分及兼容性 | 全部系统   |
| 典型用途   | 通用任务 | 行业工具 | 专用 AI 产品  | 特殊运行环境 |

这里的成本与收益是相对判断，不代表具体项目的实际测算结果。

#### 情况一：直接使用现有 Harness

例如：

- 使用 Coding Agent 开发项目。
- 进行文档分析。
- 自动生成报告。
- 执行简单的 GEO 内容生产任务。

已有的运行机制基本能够满足需求，此时主要工作是配置模型、Skills 与工具。

#### 情况二：通过插件扩展

例如：

- 增加企业 CRM 查询工具。
- 增加 GEO 关键词分析功能。
- 增加文章发布前的审批机制。
- 增加专门的任务日志统计模块。
- 增加企业内部 MCP 服务。

对于这些需求，可以优先利用现有的扩展接口。

#### 情况三：在现有 Harness 上二次开发

例如，我们希望构建一个拥有独立 Web 界面、项目管理、行业能力库以及后台任务管理功能的 GEO 产品。

现有 Harness 已经提供：

- 模型调用。
- Agent Loop。
- Skills 加载。
- 工具调用。

但是产品还需要：

- 多租户管理。
- GEO 项目状态管理。
- 批量关键词任务。
- 后台任务调度。
- 内容资产管理。
- 多平台发布管理。

此时就可以基于现有 Harness 的核心能力进行二次开发，或者将它通过 SDK 嵌入独立应用。

#### 情况四：完全自研 Harness

只有当现有框架无法满足关键需求时，才有必要考虑。

例如：

- 对智能体执行机的行为具有特殊要求。
- 需要设计专有的任务调度架构。
- 需要支持特殊的权限隔离机制。
- 需要进行深度运行时优化。
- 自有运行架构已经成为产品的核心差异化能力。

自研所获得的控制能力，需要足以覆盖长期开发、测试、安全和维护成本。

### 17.10 实战：基于 Harness 构建 GEO 智能体系统

这里可以完整复用我们此前设计的 GEO 四技能体系。

#### 一、能力组成

| 技术模块                | GEO 系统中的应用         |
| ------------------- | ------------------ |
| Model Provider      | 接入不同推理与生成模型        |
| geo-orchestrator    | 管理整体任务与技能协调方法      |
| keyword-strategy    | 关键词分析与策略生成         |
| content-production  | 文章策划、写作与素材组织       |
| distribution-review | 分发记录与效果评估          |
| MCP                 | 搜索、关键词数据、内容管理、发布系统 |
| Memory              | 品牌规范、业务偏好、历史经验     |
| State               | 当前关键词任务与文章生产进度     |
| Workflow            | 批量内容生产与发布流程        |
| HITL                | 内容审核与发布审批          |
| Harness             | 统一组织模型、工具、技能及运行治理  |

![图 5–6–18：GEO 智能体系统的 Harness 参考架构](svg/5-6-18.svg)

*图 5–6–18：GEO 智能体系统的 Harness 参考架构*

#### 二、任务执行流程

假设用户提出需求：

> 为一家职业教育机构开展关键词策略分析，生成十篇内容选题及对应的文章，并进行审核。

整个执行过程可以设计为：

| 阶段 | 执行内容       | 技术能力            |
| -- | ---------- | --------------- |
| 01 | 读取品牌与行业信息  | Memory、RAG      |
| 02 | 判断任务范围     | Agent           |
| 03 | 加载关键词策略    | Skill Loader    |
| 04 | 获取关键词与搜索数据 | MCP             |
| 05 | 生成内容计划     | Agent、Skills    |
| 06 | 批量生成文章     | Workflow、Skills |
| 07 | 执行格式与内容检查  | Tools、评测规则      |
| 08 | 提交人工审核     | HITL            |
| 09 | 保存或授权发布    | MCP             |
| 10 | 记录效果与迭代策略  | Memory、State    |

整个系统可以从轻量级 Harness 开始，后续随着业务复杂度提升，再增加任务调度、API 服务、权限体系以及多租户管理等能力。

这个案例真正体现了 Harness 的价值：

**我们只需要在运行环境中持续增加和改进业务能力，而不必每开发一个新的智能体，就重新建设模型接入、上下文管理、工具调用与执行治理机制。**

## 第 18 章：HITL——人在回路与执行治理

Human-in-the-Loop（人在回路，简称 HITL）是企业 AI 应用中非常重要的一项技术机制。

因为智能体即使能够理解需求、调用工具和自主执行任务，也不意味着我们应该将所有业务决策权交给智能体。

真实业务中，很多行为涉及：

- 企业资金。
- 客户权益。
- 业务状态变更。
- 敏感数据。
- 外部内容发布。
- 不可逆操作。
- 组织内部的责任划分。

这些环节往往需要人工判断、确认或授权。

### 18.1 到底什么是 HITL？

我更倾向于将 HITL 理解为：

> 在自动化系统的任务执行过程中，将人的判断、决策、反馈或操作引入特定执行节点，使人与 AI 共同完成任务。

HITL 不仅是给系统增加一个审批按钮。

它需要解决运行过程中的四个问题：

1. 什么时候应该将控制权交给人？
2. 人需要查看哪些信息才能做出判断？
3. 人能够对任务进行哪些操作？
4. 人工介入后，系统如何继续执行？

![图 5–6–19：HITL 的基本执行闭环](svg/5-6-19.svg)

*图 5–6–19：HITL 的基本执行闭环*

### 18.2 HITL 的五种主要模式

#### 模式一：人工审批（Approval）

AI 已经形成执行方案，但需要具备对应权限的人员批准后才能执行。

例如：

- 退款申请。
- 订单审批。
- 合同状态变更。
- 对外发布内容。
- 客户重要信息修改。

#### 模式二：人工确认（Confirmation）

系统已经知道接下来应该执行什么操作，但需要用户确认其真实意愿。

例如：

> 系统已经生成文章，是否确认发布到指定平台？

与组织审批相比，人工确认通常发生在用户操作场景中。

#### 模式三：人工补充信息（Input）

AI 发现必要信息不足，不能继续执行，因此向用户请求补充。

例如：

- 缺少订单编号。
- 客户身份无法确认。
- 未指定文章发布平台。
- 业务规则存在歧义。
- 缺少必要的项目配置。

#### 模式四：人工修改（Edit）

AI 已经生成计划或工具参数，但允许人工修正。

例如，智能体生成了一份订单处理建议，财务人员可以修改需要核对的发票范围，然后让系统继续执行。

修改后的内容必须重新进行参数校验及权限检查，原有审批不能自动覆盖新的执行方案。

#### 模式五：人工接管（Takeover）

当 AI 无法处理当前问题，或者业务风险过高时，将任务交给人工处理。

例如：

- 客服智能体遇到复杂客诉。
- 系统发现异常订单。
- 审核过程中出现规则冲突。
- Agent 多次执行失败。

| HITL 模式      | 人的主要职责   | 后续处理         |
| ------------ | -------- | ------------ |
| Approval     | 判断是否授权执行 | 执行或拒绝        |
| Confirmation | 确认真实操作意愿 | 继续或取消        |
| Input        | 补充缺失信息   | 更新上下文并继续     |
| Edit         | 修正执行方案   | 重新校验或审批      |
| Takeover     | 直接接管业务任务 | 人工处理或重新移交 AI |

### 18.3 哪些任务应该引入 HITL？

不是所有智能体操作都需要人工参与。

否则会失去自动化系统的效率优势。

在设计 HITL 时，我建议从以下几个维度进行判断：

- 操作是否会产生外部副作用。
- 操作是否可逆。
- 操作涉及的数据是否敏感。
- 当前任务是否具备明确的业务规则。
- AI 的判断是否经过可靠验证。
- 当前用户是否拥有对应权限。
- 操作失败后会产生怎样的业务影响。

![图 5–6–20：基于风险等级与任务不确定性的 HITL 设计矩阵（建议性框架）](svg/5-6-20.svg)

*图 5–6–20：基于风险等级与任务不确定性的 HITL 设计矩阵（建议性框架）*

例如：

| 业务行为     | 建议控制方式       |
| -------- | ------------ |
| 查询公开产品知识 | 自动执行         |
| 查询敏感客户数据 | 权限校验         |
| 生成销售跟进建议 | 自动生成，可人工编辑   |
| 创建销售跟进草稿 | 自动执行         |
| 发送客户消息   | 根据授权及业务风险判断  |
| 批量修改订单   | 人工审批         |
| 执行重大退款操作 | 授权审批及业务系统校验  |
| 删除核心业务数据 | 严格限制或禁止智能体执行 |

这里还有一个非常重要的问题：

**不能仅仅根据大模型自己输出的置信度决定是否进行人工审批。**

模型自报置信度并不一定可靠。

企业系统应当结合业务规则、外部验证结果、经过校准的预测模型以及实际操作风险进行判断。

### 18.4 审批策略如何设计？

可以在 Harness 中建立独立的 Approval Policy（审批策略）模块。

例如：

```yaml
approval_policies:
  - tool: search_knowledge
    action: allow

  - tool: create_followup_draft
    action: allow

  - tool: publish_article
    action: require_confirmation

  - tool: approve_refund
    action: require_approval
    approver_role: finance_manager

  - tool: delete_customer
    action: deny
```

这里为一个示意性的审批策略。

真实的审批逻辑通常还需要考虑：

- 当前执行用户。
- 当前客户与组织。
- 工具参数。
- 数据范围。
- 操作对象。
- 业务状态。
- 是否存在有效的审批记录。
- 审批是否已经过期。
- 执行方案是否发生变化。

例如，审批人员批准的是将某一篇特定文章发布到指定平台，而不是授权 Agent 以后可以任意发布文章。

因此，审批必须绑定具体操作，而不是授予无限期、无限范围的执行权限。

#### 一个审批请求的数据结构

```typescript
interface ApprovalRequest {
  approvalId: string;
  taskId: string;
  tenantId: string;

  requestedBy: string;
  toolName: string;
  toolArguments: Record<string, unknown>;

  actionHash: string;
  stateVersion: number;

  riskLevel: "low" | "medium" | "high";

  requiredRole: string;
  expiresAt: string;

  status:
    | "pending"
    | "approved"
    | "rejected"
    | "expired"
    | "consumed";
}
```

其中：

- `actionHash` 用于绑定规范化后的具体操作内容。
- `stateVersion` 用于识别审批期间业务状态是否发生变化。
- `expiresAt` 用于限制审批的有效期。
- `consumed` 用于支持审批单次消费，避免重复使用。

这些字段只有配合服务端验证、审批人身份认证、事务性状态更新等机制，才能形成可靠的审批控制。

### 18.5 Interrupt 与 Resume：中断与恢复

这是 HITL 最核心的工程机制之一。

传统的程序运行过程通常是：

```text
开始 → 执行 → 结束
```

而具备 HITL 能力的智能体可能运行数小时，甚至数天。

例如，AI 在上午完成订单审核，财务人员下午才进行审批。

在这段等待时间中，系统不应该一直保持模型请求、进程线程或数据库事务处于占用状态。

合理的工程设计是：

1. 执行到审批节点。
2. 保存任务状态。
3. 创建待审批记录。
4. 暂停当前任务。
5. 释放正在使用的计算资源。
6. 等待人工审批结果。
7. 加载持久化状态。
8. 重新验证业务条件。
9. 恢复任务执行。

![图 5–6–21：HITL 异步中断与恢复时序图](svg/5-6-21.svg)

*图 5–6–21：HITL 异步中断与恢复时序图*

这意味着 HITL 不只是一个 UI 交互能力，而是涉及状态持久化、异步事件和任务恢复的完整工程机制。

### 18.6 如何使用 LangGraph 实现 HITL？

这部分可以直接承接我们之前研究过的 LangGraph 状态管理与工作流。

LangGraph 中与 HITL 密切相关的几个概念是：

| 组件                    | 作用           |
| --------------------- | ------------ |
| State                 | 保存当前任务状态     |
| Checkpointer          | 持久化工作流运行状态   |
| Thread ID             | 标识需要恢复的任务线程  |
| `interrupt()`         | 动态暂停工作流      |
| `Command(resume=...)` | 提供恢复时所需的人工输入 |

LangGraph 支持通过中断函数暂停任务，并借助检查点和相同的线程标识恢复任务执行。

> 参考来源：[LangGraph Interrupts & Persistence 官方文档](https://docs.langchain.com/oss/python/langgraph/interrupts)

#### 实战：销售订单人工审批

下面构建一个简单的订单审批流程。

![图 5–6–22：LangGraph 人工审批工作流](svg/5-6-22.svg)

*图 5–6–22：LangGraph 人工审批工作流*

安装依赖：

```bash
pip install langgraph
```

#### 第一步：定义任务状态

```python
from typing import TypedDict


class OrderState(TypedDict, total=False):
    order_id: str
    amount: float
    approved: bool
    result: str
```

#### 第二步：定义人工审批节点

```python
from langgraph.types import interrupt


def review_order(state: OrderState):
    decision = interrupt({
        "type": "order_approval",
        "order_id": state["order_id"],
        "amount": state["amount"],
        "message": "请审核当前订单"
    })

    if not isinstance(decision, bool):
        raise ValueError("Invalid approval response")

    return {
        "approved": decision
    }
```

当工作流执行到 `interrupt()` 时，将暂停并等待外部输入。

#### 第三步：定义审批后执行节点

```python
def execute_order(state: OrderState):
    # 教学示例：这里只返回模拟执行结果，
    # 不调用真实的订单系统。
    return {
        "result": f"订单 {state['order_id']} 已通过模拟执行"
    }


def reject_order(state: OrderState):
    return {
        "result": f"订单 {state['order_id']} 审批未通过"
    }
```

#### 第四步：构建条件路由

```python
def route_after_review(state: OrderState):
    if state["approved"]:
        return "execute"
    return "reject"
```

#### 第五步：构建与编译 LangGraph

```python
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver


builder = StateGraph(OrderState)

builder.add_node("review", review_order)
builder.add_node("execute", execute_order)
builder.add_node("reject", reject_order)

builder.add_edge(START, "review")

builder.add_conditional_edges(
    "review",
    route_after_review,
    {
        "execute": "execute",
        "reject": "reject"
    }
)

builder.add_edge("execute", END)
builder.add_edge("reject", END)

graph = builder.compile(
    checkpointer=InMemorySaver()
)
```

#### 第六步：触发任务并暂停

```python
config = {
    "configurable": {
        "thread_id": "order-task-001"
    }
}

result = graph.invoke(
    {
        "order_id": "ORD-001",
        "amount": 15000.0
    },
    config
)

print(result)
```

此时任务进入等待审批状态，返回的中断信息可以用于前端展示。

#### 第七步：人工审批后恢复任务

```python
from langgraph.types import Command


result = graph.invoke(
    Command(resume=True),
    config
)

print(result)
```

如果人工拒绝：

```python
Command(resume=False)
```

系统则进入拒绝分支。

真实系统应由可信后端验证审批身份和审批记录后再发送恢复命令，而不是直接接受任意客户端提交的 `True`。

以上代码为教学示例，使用内存 Checkpointer 模拟中断与恢复；生产环境需要使用持久化检查点、业务接口以及完整的审批授权机制。

### 交互演示：体验 HITL 执行机制

> 交互版见 [FDE-05-P6.html#tool-hitl](./FDE-05-P6.html#tool-hitl)

### 18.7 Checkpoint、任务恢复与幂等性

这里有一个非常容易忽略的技术问题。

**任务恢复并不意味着程序一定从中断所在的那一行代码继续执行。**

以 LangGraph 的中断机制为例，恢复任务时，被中断的节点可能从节点开头重新运行。因此，`interrupt()` 之前已经执行过的操作可能再次执行。

> 参考来源：[LangGraph Interrupts & Persistence 官方文档](https://docs.langchain.com/oss/python/langgraph/interrupts)

例如，以下代码存在设计问题：

```python
def review_order(state):

    create_payment_record(state["order_id"])

    approved = interrupt("是否确认订单？")

    return {"approved": approved}
```

在任务恢复时，`create_payment_record()` 可能会再次运行。

如果这个函数具有业务副作用，就可能产生重复记录。

更合理的架构是将审批与业务执行分开。

```python
def review_order(state):
    approved = interrupt({
        "order_id": state["order_id"],
        "message": "是否批准该订单？"
    })

    return {"approved": approved}
```

然后在独立执行节点中处理经过授权的业务写入。

```python
def execute_order(state):

    operation_id = (
        f"{state['task_id']}:"
        f"{state['order_id']}:approve:v1"
    )

    return order_service.approve(
        order_id=state["order_id"],
        idempotency_key=operation_id
    )
```

这里的 `order_service` 是示意性的业务服务。

实际系统必须在服务端真正实现幂等键校验，重复传入相同幂等键时返回已有执行结果，而不是重复进行业务操作。

![图 5–6–23：人工审批场景中的重复执行风险与幂等设计](svg/5-6-23.svg)

*图 5–6–23：人工审批场景中的重复执行风险与幂等设计*

对于企业级系统，除了幂等性，还需要考虑：

| 机制              | 主要解决的问题              |
| --------------- | -------------------- |
| Checkpoint      | 任务如何恢复               |
| Idempotency     | 重复请求如何避免重复副作用        |
| Optimistic Lock | 业务状态发生变化时如何避免错误修改    |
| Retry           | 临时性错误如何再次尝试          |
| Compensation    | 部分操作成功、后续失败时如何进行业务补偿 |
| Timeout         | 审批或任务等待过久如何处理        |
| Audit           | 如何追踪审批及每次执行操作        |

特别是在订单、财务与外部发布系统中，这些机制比 Agent 能否生成一份看起来正确的计划更加重要。

### 18.8 长事务与异步任务管理

传统数据库事务一般适合短时间内完成的操作。

但智能体任务可能包含：

- 多次模型调用。
- 多个外部系统操作。
- 长时间运行的后台任务。
- 跨部门人工审批。
- 多轮补充信息。

真正的业务处理可能持续数小时，甚至更长时间。

此时，不能简单地用一个数据库事务覆盖整个 Agent 执行过程。

更适合的方式是将整个任务设计为持久化状态机，并通过本地事务、事件机制和必要的业务补偿处理跨系统操作。

![图 5–6–24：长时间运行的智能体任务状态机（简化示意，异常与取消也可发生于其他运行状态）](svg/5-6-24.svg)

*图 5–6–24：长时间运行的智能体任务状态机（简化示意，异常与取消也可发生于其他运行状态）*

例如，一个企业 AI 订单审核任务应当拥有独立的任务记录。

```json
{
  "task_id": "order-task-001",
  "thread_id": "order-thread-001",
  "status": "WAITING_HUMAN",
  "current_node": "finance_approval",
  "checkpoint_id": "checkpoint-003",
  "approval_id": "approval-001",
  "state_version": 7
}
```

系统即使发生重启，也应该能够根据持久化记录重新找到任务，并在必要条件满足时恢复运行。

需要注意，是否能够可靠恢复不仅取决于 Checkpoint，还取决于外部工具的执行状态、操作幂等、任务版本以及持久化系统的可靠性。

### 18.9 HITL 在不同 AI 应用中的实践

| 应用场景         | 人工介入节点       | 人工介入目的      |
| ------------ | ------------ | ----------- |
| Coding Agent | 执行高风险命令、部署代码 | 控制开发环境风险    |
| GEO 内容系统     | 内容审核、外部发布    | 控制内容质量与发布风险 |
| 智能客服         | 复杂客诉、重大异常    | 保护客户权益      |
| 教育 AI 助手     | 重要学习评价与教学建议  | 引入教师专业判断    |
| 销售 Agent     | 重要客户沟通与报价    | 确认业务意图      |
| 财务 Agent     | 对账异常、审批操作    | 控制数据及资金风险   |
| 企业多智能体       | 跨部门规则冲突      | 由有权限的人员解决冲突 |

这里可以直接结合我们之前研究过的销售订单与财务多智能体协同系统。

![图 5–6–25：销售、财务、风控多智能体协作与 HITL 的结合方式](svg/5-6-25.svg)

*图 5–6–25：销售、财务、风控多智能体协作与 HITL 的结合方式*

销售 Agent、财务 Agent 和风控 Agent 均可以提出分析结果和处理建议。

但是，智能体内部的多数意见不能代替企业规定的审批权限。

最终业务操作仍然需要由相应权限策略控制，并在必要时经过人工授权。

## 第六部分总结

### 一、Harness 将前面研究的技术统一组织起来

到这里，我们已经可以重新理解整套 AI 应用工程技术体系。

![图 5–6–26：Harness 与整个 AI 应用技术体系的组织关系（概念架构）](svg/5-6-26.svg)

*图 5–6–26：Harness 与整个 AI 应用技术体系的组织关系（概念架构）*

| 技术               | 主要解决的问题       |
| ---------------- | ------------- |
| RAG              | AI 如何获取知识     |
| Function Calling | AI 如何调用工具     |
| MCP              | 如何标准化接入外部能力   |
| Workflow         | 如何组织确定性业务流程   |
| Agent            | 如何动态判断与执行任务   |
| Multi-Agent      | 如何组织多个智能体协作   |
| Memory           | 如何维护上下文与长期信息  |
| Skills           | 如何沉淀可复用的任务能力  |
| Harness          | 如何组织和治理整个运行过程 |
| HITL             | 如何在关键环节引入人的决策 |
| 决策模型             | 如何完成专用预测与决策任务 |

这些技术并不都是相互替代的关系，而是分别解决完整 AI 应用中的不同问题。

### 二、Harness 核心知识速查

| 核心模块            | 应该掌握的能力        |
| --------------- | -------------- |
| Model Provider  | 统一接入与切换模型      |
| Agent Loop      | 理解执行循环、预算与终止条件 |
| Context Manager | 动态组织模型输入       |
| Tool Registry   | 注册、校验及执行工具     |
| Skill Loader    | 技能发现、选择、按需加载   |
| MCP Manager     | 连接和管理外部能力      |
| Memory Manager  | 管理记忆及其生命周期     |
| State Manager   | 保存任务状态与恢复信息    |
| Sandbox         | 限制程序运行环境       |
| Hooks           | 扩展智能体生命周期      |
| Events          | 传播任务执行状态       |
| Middleware      | 统一处理执行逻辑       |
| HITL            | 实现人工介入与审批      |
| Observability   | 定位问题、评估效果与控制成本 |

### 三、本部分的核心认知

经过前面几个部分的研究，我认为我们可以将 AI 应用工程划分为三个相互关联的层次。

**第一层：模型智能**

理解、生成、推理、预测

LLM

Embedding

决策模型

**第二层：业务能力**

获取知识、执行方法、调用外部系统

RAG

Tools

MCP

Skills

Memory

**第三层：运行与治理**

任务组织、状态管理、安全控制、人工协同

Harness

Workflow

Agent

Multi-Agent

HITL

*图 6-27：从模型智能到业务能力，再到运行与治理的三层工程认知模型*

我认为，未来开发 AI 应用的一个重要变化，是开发者可以在很多场景中复用成熟的 Harness，然后通过 MCP 接入外部能力，通过 Skills 沉淀任务方法，通过 Workflow 和 Agent 组织具体业务。

不一定需要每天重新研究如何编写一个 Agent Loop，也不需要在每个项目中重新开发所有运行基础设施。

对于我们之前研究的 GEO 系统、教育智能销售系统，以及未来可能构建的独立 AI 产品而言，真正值得长期积累的能力是：

- 对 Harness 的理解与扩展能力。
- 高质量的 MCP 工具体系。
- 可持续迭代的 Skills 能力库。
- 面向不同业务场景的 Agent 和 Workflow。
- 可评测、可追踪、可治理的执行机制。

**MCP 解决智能体可以使用什么，Skills 解决智能体应该如何完成任务，而 Harness 解决这些能力如何被组织起来并安全、稳定地运行。**

这也是我对整个 Agent 工程技术体系的一个阶段性总结。

下一部分将进入第五篇的最后一个部分：

- 第 19 章：传统决策模型与大模型的协同。

- 第 20 章：面向不同业务场景的技术架构设计。

- 第 21 章：AI 应用的生产级工程化。

届时，我们可以将前面研究的所有技术真正串联起来，回答第五篇最初提出的问题：**面对一个真实的企业需求，为什么选择这套 AI 技术架构，而不是另外一套？**
