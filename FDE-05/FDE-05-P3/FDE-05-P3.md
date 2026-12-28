# 第五篇：AI 应用架构与开发（PART 03）：Multi-Agent 多智能体架构

> **副标题**：多智能体基本原理、六大协作模式与企业级工程实现（第 7–9 章）  
> **作者**：风柳骑士  
> **离线交互阅读版**：[FDE-05-P3.html](./FDE-05-P3.html)

---

在前面研究 Workflow（工作流）与 Agent（智能体）的过程中，我们已经解决了两个问题：

- 如何将确定性的业务流程转化为可执行的程序。
- 如何让大模型根据任务目标、环境信息和工具执行结果，动态决定下一步行动。

但是，当我们面对更加复杂的企业业务时，就会发现单个 Agent 并不一定是最合适的组织方式。

例如，我之前研究的销售订单与财务多智能体协同平台，就涉及销售、财务、风控等多个业务领域。不同业务领域拥有不同的知识体系、业务规则、工具接口、权限边界和判断逻辑。

如果将这些能力全部交给一个 Agent，它需要理解大量领域知识，同时管理大量工具和上下文。

于是，一个新的架构问题出现了：

**我们是否可以像组织一个软件系统一样，将不同的智能能力拆分为相对独立的模块，再通过一定的协作机制完成复杂任务？**

这就是我们研究 Multi-Agent 的起点。

![图 5–3–01：单智能体与多智能体的能力组织方式对比（概念示意）](svg/5-3-01.svg)

*图 5–3–01：单智能体与多智能体的能力组织方式对比（概念示意）*

需要注意的是，多智能体并不意味着模型本身变得更加聪明，而是通过任务拆分、专业分工、上下文隔离和协作机制，改变复杂任务的组织与执行方式。

## 第 7 章：多智能体的基本原理

### 7.1 到底什么是 Multi-Agent？

Multi-Agent（多智能体）是指由多个具有相对独立职责、上下文、工具或决策能力的智能体，通过一定的通信与协作机制，共同完成业务目标的系统架构。

可以将其抽象为：

$$
MAS=(A,T,S,C,O)
$$

| 符号      | 含义            | 说明        |
| ------- | ------------- | --------- |
| \\(A\\) | Agents        | 智能体集合     |
| \\(T\\) | Tasks         | 任务与子任务集合  |
| \\(S\\) | State         | 系统状态      |
| \\(C\\) | Communication | 通信与协作机制   |
| \\(O\\) | Orchestration | 任务编排与协调机制 |

这是为了便于理解而建立的工程抽象，并非多智能体系统的唯一数学定义。

一个多智能体系统通常需要解决五个核心问题：

1. 有哪些 Agent？
2. 每个 Agent 负责什么任务？
3. Agent 如何获得完成任务所需的信息？
4. Agent 之间如何进行协作？
5. 如何判断整个任务已经完成？

#### 多智能体不等于多模型

这是一个很容易混淆的问题。

例如：

```text
销售 Agent  ──→ 同一个 LLM
财务 Agent  ──→ 同一个 LLM
风控 Agent  ──→ 同一个 LLM
```

三个 Agent 完全可以使用同一个大语言模型。

它们之间的区别主要在于：

- System Prompt（系统提示词）
- Context（上下文）
- Tools（工具）
- Skills（技能）
- State（状态）
- Permission（权限）
- Execution Policy（执行策略）

反过来，一个 Agent 也可以根据任务难度，在不同模型之间进行路由。

因此，**Agent 的数量与模型的数量是两个独立的架构维度。**

#### 多次模型调用是否属于多智能体？

也不一定。

| 系统实现                         | 是否属于典型 Multi-Agent |
| ---------------------------- | ------------------ |
| 连续调用三次 LLM 完成翻译              | 否，属于模型调用链          |
| 一个 Agent 调用三个普通 API          | 否，属于单智能体工具调用       |
| Workflow 包含三个 LLM 节点         | 不一定                |
| 一个主 Agent 调度三个具有独立职责的子 Agent | 是                  |
| 多个 Agent 维护各自上下文并协同执行        | 是                  |
| 一个 Agent 根据任务加载不同 Skills     | 通常仍属于单智能体          |

关键是这些组件是否拥有相对独立的任务执行或决策能力，而不是系统内部调用了多少次大模型。

### 7.2 为什么需要多个 Agent？

我认为多智能体最主要的技术价值，可以归纳为以下五点。

![图 5–3–02：多智能体架构试图解决的五类工程问题](svg/5-3-02.svg)

*图 5–3–02：多智能体架构试图解决的五类工程问题*

#### 第一，专业能力拆分

例如企业订单审核过程中：

- 销售需要理解订单合同与客户需求。
- 财务需要理解应收账款、发票和结算规则。
- 风控需要理解信用额度、异常交易和风险政策。

这三个领域可以使用不同的提示词、知识库和工具集，并分别建立评测体系。

#### 第二，上下文隔离

假设一个企业 Agent 拥有数十个业务工具以及大量业务规则。

如果每一次调用大模型，都将所有工具描述、历史消息和企业规则注入上下文，会带来：

- Token 消耗增加。
- 工具选择难度增加。
- 无关信息干扰判断。
- 领域规则发生冲突。
- 长任务的上下文持续膨胀。

将任务交给专门的子 Agent，可以只提供与当前任务相关的信息。

#### 第三，并行执行

例如分析一家客户是否适合继续开展合作，需要同时完成：

- 历史订单分析。
- 回款情况分析。
- 客户信用风险分析。
- 近期沟通情况分析。

如果这些任务没有前后依赖关系，就可以并行执行，而不需要逐一等待。

#### 第四，权限隔离

销售 Agent 不应该拥有所有财务操作权限，财务 Agent 也不一定需要访问完整的客户营销数据。

多智能体可以为不同职责配置独立的能力集合。

但需要强调：**真正的权限隔离必须由服务端身份认证、访问控制和工具执行层实现，不能仅依赖 Agent 的提示词。**

#### 第五，独立开发、测试与迭代

当订单审核规则发生变化时，我们可以只调整负责该领域的 Agent，而不需要修改整个应用的提示词和行为逻辑。

这与传统软件工程中的模块化设计存在一定的相似性。

LangChain 的多智能体技术指南也将上下文管理、分布式开发与任务并行视为采用这类架构的重要原因。

> 参考来源：[LangGraph Persistence 官方文档](https://docs.langchain.com/oss/python/langgraph/persistence)

### 7.3 多智能体系统中的角色与职责划分

一个 Agent 可以从以下几个维度进行定义：

| 组成部分          | 作用           |
| ------------- | ------------ |
| Role          | 定义智能体的业务角色   |
| Goal          | 定义任务目标       |
| Instructions  | 定义执行规则       |
| Tools         | 定义可调用的工具     |
| Skills        | 定义可复用的任务方法   |
| Context       | 定义可读取的信息范围   |
| State         | 定义当前执行状态     |
| Permission    | 定义允许进行的操作    |
| Output Schema | 约束任务输出结构     |
| Budget        | 限制时间、成本与执行次数 |

例如，我们定义一个财务 Agent：

```yaml
name: finance-agent

role: 企业财务分析助手

goal:
  - 分析客户应收账款
  - 核查订单结算条件
  - 判断是否满足财务审核规则

tools:
  - query_receivables
  - query_payment_history
  - query_invoice_status

permissions:
  - finance:read

skills:
  - financial-reconciliation
  - payment-risk-analysis

output:
  - outstanding_balance
  - overdue_status
  - financial_review
  - evidence
```

这里使用 YAML 作为概念性配置示例，并不代表某个框架规定的 Agent 配置格式。

我更倾向于按照**相对独立的任务能力**划分 Agent，而不是简单按照企业组织架构划分。

例如，一家企业有十个部门，并不意味着我们需要创建十个 Agent。

如果某一个部门的业务需求只是查询数据库，那么一个普通 Tool 就足够了。

### 7.4 Agent 之间如何进行通信？

这是多智能体区别于单智能体的关键问题之一。

多个 Agent 本身并不会自动共享知识、状态和记忆。开发者需要明确它们之间如何传递信息。

常见通信方式有四种。

![图 5–3–03：多智能体的四种典型通信方式](svg/5-3-03.svg)

*图 5–3–03：多智能体的四种典型通信方式*

#### 方式一：直接调用

主 Agent 通过函数、工具或者子图调用子 Agent。

```python
result = finance_agent.invoke({
    "order_id": "ORDER-1001",
    "task": "检查客户回款情况"
})
```

适合：

- 同一个应用进程中的多个 Agent。
- 主从式任务协作。
- 调用方需要立即获得执行结果的场景。

优点是简单，缺点是调用双方的依赖关系比较紧密。

#### 方式二：结构化消息传递

Agent 之间通过统一的数据协议传递任务。

例如定义一个统一的任务消息：

```python
from pydantic import BaseModel

class AgentTask(BaseModel):
    task_id: str
    run_id: str
    sender: str
    receiver: str
    objective: str
    context_ref: str | None = None
    deadline_seconds: int = 60
```

再定义统一的结果协议：

```python
from typing import Literal

class AgentResult(BaseModel):
    task_id: str
    agent: str
    status: Literal[
        "success", "failed", "needs_review"
    ]
    result: dict
    evidence: list[str]
    error: str | None = None
```

相比直接传递一段自然语言，结构化消息更加容易进行：

- 参数验证。
- 任务追踪。
- 异常处理。
- 结果聚合。
- 日志记录。
- 跨服务调用。

#### 方式三：共享状态

多个 Agent 通过统一 State 交换业务数据。

例如：

```json
{
  "task_id": "TASK-001",
  "order_id": "ORDER-1001",
  "sales_result": {
    "contract_valid": true
  },
  "finance_result": {
    "payment_status": "verified"
  },
  "risk_result": {
    "risk_level": "low"
  }
}
```

销售 Agent 执行完成后，更新 `sales_result`。

财务 Agent 执行完成后，更新 `finance_result`。

风控 Agent 可以在有权限的情况下读取相关结果，再进行自己的风险判断。

这是 LangGraph 等状态图编排框架中非常适合使用的一种方式。

#### 方式四：事件驱动与消息队列

当不同 Agent 部署于独立服务中，或者任务执行时间比较长时，可以采用异步消息机制。

例如：

```text
订单审核任务创建
        ↓
发布 OrderReviewRequested 事件
        ↓
财务 Agent 消费任务
        ↓
发布 FinanceReviewCompleted 事件
        ↓
协调服务汇总执行结果
```

可以使用 RabbitMQ、Kafka、Redis Streams 等消息基础设施。

不过，多智能体不一定需要消息队列。只有在分布式部署、异步解耦、任务吞吐量和独立扩缩容确实有要求时，才值得引入。

### 7.5 共享状态与独立状态

在多智能体架构中，State（状态）的设计可能比 Agent 本身的提示词更加重要。

我通常会将状态划分为三类。

![图 5–3–04：全局共享状态、智能体独立状态与任务输出](svg/5-3-04.svg)

*图 5–3–04：全局共享状态、智能体独立状态与任务输出*

| 状态类型               | 典型内容                    | 生命周期     |
| ------------------ | ----------------------- | -------- |
| Global State（全局状态） | 任务编号、全局进度、公共业务数据引用      | 整个业务任务   |
| Local State（局部状态）  | 子 Agent 的消息、工具调用结果、中间变量 | 单个子任务或会话 |
| Result State（结果状态） | 结论、证据、失败原因、审核结果         | 根据业务需要保存 |

例如销售 Agent 的具体分析过程，没有必要完整传递给财务 Agent。

财务 Agent 可能只需要知道：

- 订单编号。
- 客户编号。
- 订单金额。
- 合同要求的付款条件。

这就足够完成财务审核。

此外，Agent 工作状态与企业真实业务状态也必须区分：

- Redis 中保存的订单审核进度，属于 Agent 执行状态。
- ERP 系统中订单是否正式生效，属于企业业务状态。

前者不能替代后者。

#### 并发状态更新问题

如果三个 Agent 同时修改同一个 State 字段，就可能出现覆盖、冲突或重复写入。

通常可以采用以下方法：

- 为每个 Agent 分配独立结果字段。
- 使用 Reducer（状态归并函数）合并并发结果。
- 为任务结果增加唯一 ID。
- 对关键业务更新使用事务或版本校验。
- 由统一协调节点负责更新全局状态。

尤其是订单金额、审批结果、库存数量等关键业务字段，不应该由多个 Agent 自由覆盖。

### 7.6 任务分发与结果聚合

一个典型的多智能体系统包含以下执行阶段：

![图 5–3–05：多智能体任务分发与结果聚合机制](svg/5-3-05.svg)

*图 5–3–05：多智能体任务分发与结果聚合机制*

任务分发有两种主要方式。

#### 静态任务分发

开发者事先定义：

- 什么情况下使用哪个 Agent。
- 哪些任务需要并行。
- 哪些任务存在前后依赖。
- 哪些节点必须进行审批。

适用于规则相对明确的企业业务，并且可以降低运行的不确定性。

#### 动态任务分发

由 Supervisor（监督者）或主 Agent 根据当前目标、执行进度和中间结果决定下一步调用谁。

适用于无法提前穷举执行路径的复杂任务。

动态调度的灵活性更强，但也需要限制：

- 可调度的 Agent 范围。
- 最大调用次数。
- 任务结束条件。
- 总执行时间和成本。
- 重复任务检查。

#### 结果聚合方式

| 聚合方式     | 适用场景         |
| -------- | ------------ |
| 结构化字段合并  | 财务分析、订单核查    |
| 规则引擎聚合   | 所有审核条件必须通过   |
| 数值评分     | 多维度风险评估      |
| LLM 综合生成 | 研究报告、客户分析报告  |
| 人工裁决     | 多方意见冲突或高风险决策 |

特别值得注意的是，**有些结果应该由程序进行聚合，而不是重新交给 LLM 判断。**

例如，订单审批要求销售、财务、风控三个审核全部通过，那么直接使用布尔规则即可。

```python
approved = (
    sales_passed
    and finance_passed
    and risk_passed
)
```

没有必要让另一个大模型重新判断三个布尔值。

### 7.7 上下文隔离与 Context Engineering

Context Engineering（上下文工程）是多智能体架构中非常核心的一项能力。

它研究的不是如何让每一个 Agent 获得更多信息，而是如何让每一个 Agent **在正确的时机获得正确的信息**。

**完整上下文共享**

全部用户消息

所有领域知识

全部工具描述

其他 Agent 的中间结果

每一个 Agent

实现简单，但上下文膨胀、无关信息干扰和数据泄露风险较高。

**按职责选择性注入**

当前子任务目标

必要业务数据

授权工具与 Skills

相关前置任务结果

指定业务 Agent

降低无关信息干扰，需要额外设计上下文装配与数据契约。

*图 5-3-6：两种多智能体上下文组织策略*

实际开发时，可以为每个 Agent 单独提供 Context Builder（上下文构建器）。

```python
def build_finance_context(global_state):

    return {
        "task_id": global_state["task_id"],
        "order_id": global_state["order_id"],
        "customer_id": global_state["customer_id"],
        "order_amount": global_state["order_amount"],
        "task": "核查订单财务条件"
    }
```

这里没有直接将整个 `global_state` 注入财务 Agent。

这种方式使得 Agent 的输入更加可预测，也更加容易进行独立测试。

**上下文隔离是逻辑隔离，权限隔离是安全隔离。两者不能相互替代。**

### 7.8 多智能体的协作成本

多智能体有自己的工程收益，但它一定会引入额外的复杂度。

#### Token 与推理成本

对于单 Agent：

$$
C_{single}=C_{model}+C_{tools}
$$

对于多 Agent：

$$
C_{multi}=C_{orchestrator}+ \sum_{i=1}^{n}C_{agent_i}+ C_{communication}+C_{aggregation}
$$

实际成本还要考虑输入与输出 Token 的差异、模型价格、缓存、失败重试以及外部工具费用。

下面用一个纯粹的示例说明上下文隔离可能带来的影响。

### 多智能体上下文 Token 成本模拟

> 交互版见 [FDE-05-P3.html#tool-ctx-cost](./FDE-05-P3.html#tool-ctx-cost)

#### 执行延迟

如果 N 个子任务串行执行，其耗时约为：

$$
T_{seq}=\sum_{i=1}^{n}T_i+T_{overhead}
$$

当任务完全独立且计算资源足够时，并行执行的理想耗时约为：

$$
T_{parallel}=\max(T_1,\ldots,T_n)+T_{overhead}
$$

![图 5–3–07：独立任务串行与并行执行耗时对比。假设数据，未计调度、排队、聚合及限流费用。](svg/5-3-07.svg)

*图 5–3–07：独立任务串行与并行执行耗时对比。假设数据，未计调度、排队、聚合及限流费用。*

除此之外，还有：

- Agent 之间的通信成本。
- 状态管理复杂度。
- 多模块测试与维护成本。
- 任务失败传播。
- 协作冲突与重复执行。
- 多智能体链路的可观测性成本。

因此，在选择多智能体架构之前，需要证明这些额外成本能够换来实际的系统收益。

### 7.9 单 Agent 与 Multi-Agent 如何选择？

以下是一套实用的选型判断方式。

![图 5–3–08：单智能体与多智能体的初步选型决策树（启发式方法）](svg/5-3-08.svg)

*图 5–3–08：单智能体与多智能体的初步选型决策树（启发式方法）*

| 场景               | 优先考虑                     |
| ---------------- | ------------------------ |
| 企业知识库问答          | RAG                      |
| 查询订单或库存          | 单 Agent + Tools，或者普通 API |
| 固定审批流程           | Workflow                 |
| 动态完成多个相关工具操作     | 单 Agent                  |
| 按需使用不同专业方法       | 单 Agent + Skills         |
| 多个领域需要独立工具和上下文   | Multi-Agent              |
| 存在独立复杂子任务及并行执行需求 | Multi-Agent 或并行 Workflow |
| 大规模动态任务拆解与层级调度   | Hierarchical Multi-Agent |

我的核心观点是：

> 不要因为系统能够使用多个 Agent，就默认应该使用多个 Agent。多智能体应该是解决具体工程问题之后得出的架构选择，而不是项目开发之前预设的技术目标。

## 第 8 章：主流多智能体架构模式

不同的 Multi-Agent 架构，本质上是在解决三个问题：

- **控制权：** 谁决定下一步执行什么任务？
- **通信拓扑：** Agent 之间如何传递信息？
- **执行关系：** Agent 之间采取串行、并行还是动态协作？

在实际的 AI 应用开发过程中，我们可以重点掌握以下六种具有代表性的模式。

![图 5–3–09：六种典型的多智能体架构。延续原大纲的六宫格结构，实际工程中可以组合使用，并非互斥的标准分类。](svg/5-3-09.svg)

*图 5–3–09：六种典型的多智能体架构。延续原大纲的六宫格结构，实际工程中可以组合使用，并非互斥的标准分类。*

不同框架和研究资料对于多智能体模式的命名有所差异。例如 LangChain 将 Subagents、Handoffs、Skills、Router 与 Custom Workflow 作为主要设计方式。本文的六种模式主要从控制权和任务协作拓扑出发进行归纳。

> 参考来源：[LangGraph Persistence 官方文档](https://docs.langchain.com/oss/python/langgraph/persistence)

### 8.1 Supervisor 监督者模式

Supervisor 是一种中心化的多智能体协调模式，也是我之前研究销售、财务、风控协同场景时主要采用的思路。

#### 运行机制

系统存在一个主协调 Agent，它负责：

1. 理解用户目标。
2. 判断需要调用哪些子 Agent。
3. 分发任务。
4. 获取子 Agent 执行结果。
5. 判断是否需要继续调用其他 Agent。
6. 生成最终结论或结束任务。

![图 5–3–10：销售、财务、风控 Supervisor 协作架构](svg/5-3-10.svg)

*图 5–3–10：销售、财务、风控 Supervisor 协作架构*

#### Supervisor 与 Orchestrator 的关系

这两个概念有时会被混用，但需要从职责上进行区分。

| 概念                | 核心职责                   |
| ----------------- | ---------------------- |
| Supervisor        | 判断下一步该调用哪个 Agent       |
| Orchestrator（编排器） | 负责整个任务的组织、执行、状态与生命周期管理 |

Supervisor 可以是一个具有动态决策能力的 LLM Agent。

Orchestrator 则可以由 LangGraph、传统程序、工作流引擎等实现，也可以包含一个 Supervisor。

不是所有 Orchestrator 都必须使用大模型进行调度。

#### 核心代码实现

以下为框架无关的实现示意：

```python
MAX_STEPS = 8

agents = {
    "sales": sales_agent,
    "finance": finance_agent,
    "risk": risk_agent
}

state = create_task_state(user_request)

for step in range(MAX_STEPS):

    decision = supervisor.decide(state)

    if decision.next_agent == "FINISH":
        validate_completion(state)
        break

    agent = agents[decision.next_agent]

    result = agent.run(
        build_context(state, decision)
    )

    state = merge_result(state, result)

else:
    state["status"] = "needs_review"
```

其中 `supervisor.decide()` 可以通过 LLM Structured Output（结构化输出）产生路由决定。

工程上还应该验证：

- Agent 名称是否合法。
- 当前状态是否允许调用该 Agent。
- 该任务是否已经完成。
- 结束条件是否真正满足。
- 是否超过执行预算。

Supervisor 不应该拥有任意执行权限。

#### 优缺点

| 优点             | 局限性            |
| -------------- | -------------- |
| 协调逻辑集中，容易理解    | 可能形成调度瓶颈       |
| 子 Agent 可以独立维护 | 增加模型路由调用       |
| 适合跨领域复杂任务      | 协调者判断错误会影响后续执行 |
| 较容易统一对外输出      | 需要额外防范重复调度和死循环 |

#### 适用场景

- 企业跨部门业务协同。
- 通用个人 AI 助手。
- 复杂研究任务。
- 具有多个专业领域的运营助手。

如果各业务节点的执行顺序已经明确，就不需要引入动态 Supervisor，直接使用 Workflow 更简单。

### 8.2 Sequential 顺序协作模式

Sequential 是按照预先定义的顺序组织多个 Agent，使前一个 Agent 的执行结果成为后一个 Agent 的输入。

![图 5–3–11：顺序协作与有限返工机制](svg/5-3-11.svg)

*图 5–3–11：顺序协作与有限返工机制*

#### 状态管理

每个 Agent 都有明确的输入和输出契约。

| Agent     | 输入        | 输出       |
| --------- | --------- | -------- |
| 关键词 Agent | 行业、品牌、产品  | 关键词与搜索意图 |
| 内容 Agent  | 关键词与写作要求  | 文章草稿     |
| 审核 Agent  | 文章草稿与审核规范 | 审核意见     |
| 分发 Agent  | 通过审核的内容   | 发布执行结果   |

#### 核心代码实现

```python
keywords = keyword_agent.invoke({
    "topic": topic
})

draft = writing_agent.invoke({
    "keywords": keywords
})

for attempt in range(3):

    review = review_agent.invoke({
        "draft": draft
    })

    if review["passed"]:
        break

    if attempt == 2:
        return {"status": "manual_review"}

    draft = writing_agent.invoke({
        "draft": draft,
        "feedback": review["feedback"]
    })

return {
    "status": "ready_for_publish",
    "content": draft
}
```

这里的重点有两个：

- 各节点的交付结果必须符合下一节点的输入要求。
- 审核返工应该拥有最大迭代次数。

#### 优缺点

| 优点          | 局限性           |
| ----------- | ------------- |
| 执行流程明确      | 整体耗时容易累积      |
| 易于测试和定位失败节点 | 前面节点的错误可能向后传播 |
| 易于维护、审计和恢复  | 不擅长开放式动态任务    |

#### 适用场景

- 内容生产与审核流水线。
- 合同抽取与检查。
- 报告生成。
- 数据处理流水线。
- 教育课程内容生成与审校。

不过，如果每个节点都只是一次简单模型调用，那么它仍然可以被实现为普通 Workflow，没有必要刻意将其封装为多个 Agent。

### 8.3 Parallel 并行协作模式

Parallel 指将多个相互独立的任务同时分发给不同 Agent，并在所有必要任务执行完成后进行结果聚合。

这种结构通常称为 Fan-out / Fan-in（扇出与扇入），与传统软件工程中的 Map-Reduce 思想也存在相似之处。

![图 5–3–12：Fan-out / Fan-in 并行任务结构](svg/5-3-12.svg)

*图 5–3–12：Fan-out / Fan-in 并行任务结构*

#### 核心代码实现

在 Python 中，可以使用异步任务并行执行。

```python
import asyncio

async def run_parallel(order):

    jobs = {
        "sales": sales_agent.ainvoke(order),
        "finance": finance_agent.ainvoke(order),
        "risk": risk_agent.ainvoke(order)
    }

    results = await asyncio.gather(
        *jobs.values(),
        return_exceptions=True
    )

    return {
        name: (
            {"status": "failed"}
            if isinstance(result, Exception)
            else {"status": "success", "data": result}
        )
        for name, result in zip(jobs, results)
    }
```

生产环境还需要加入：

- 单任务超时。
- 最大并发数。
- 独立重试。
- 模型 API 限流。
- 部分结果返回策略。
- 必要任务与可选任务区分。

在 LangGraph 中，如果并行任务数量需要根据运行时数据动态确定，还可以通过 `Send` 向同一个 Worker 节点动态分发不同子任务。

> 参考来源：[LangGraph Persistence 官方文档](https://docs.langchain.com/oss/python/langgraph/persistence)

#### 状态管理

最重要的是不能让多个并行 Agent 无序覆盖同一个字段。

例如：

```text
Sales Agent    → sales_result
Finance Agent  → finance_result
Risk Agent     → risk_result
Aggregator     → final_result
```

分别写入独立字段，再由汇总节点组合结果。

#### 优缺点

| 优点          | 局限性            |
| ----------- | -------------- |
| 缩短独立任务的执行时间 | 瞬时并发量更高        |
| 适合多来源信息收集   | 需要解决并发状态归并     |
| 子任务相对独立     | 必要分支失败可能阻塞整体任务 |

#### 适用场景

- 多维度企业经营分析。
- 多来源知识检索。
- GEO 竞品内容分析。
- 多文档审查。
- 相互独立的订单审核项。

如果风控 Agent 必须依赖财务 Agent 的审核结果，那么这两个节点之间就存在任务依赖，不能直接全部并行。

**并行的依据是数据依赖关系，而不是 Agent 数量。**

### 8.4 Handoff 任务交接模式

Handoff 与 Supervisor 的主要区别在于控制权的转移。

Supervisor 模式中，主 Agent 通常保持全局协调权，子 Agent 完成任务后将结果返回主 Agent。

Handoff 模式中，当前 Agent 可以将后续任务或对话的控制权移交给另一个 Agent。

![图 5–3–13：Handoff 模式中的会话与任务控制权转移](svg/5-3-13.svg)

*图 5–3–13：Handoff 模式中的会话与任务控制权转移*

例如，在教育销售场景中：

1. 首先由招生咨询 Agent 接待客户。
2. 如果客户询问具体课程，则交由课程顾问 Agent。
3. 如果客户需要预约试听，则交由预约 Agent。
4. 如果客户提出复杂的费用或售后问题，则转交人工或对应专业服务。

#### 状态管理

Handoff 模式的重要字段是 `active_agent`，即当前拥有会话控制权的 Agent。

同时，需要为交接提供必要的信息：

- 当前用户目标。
- 已经获取的业务信息。
- 已完成与未完成的任务。
- 转交原因。
- 可访问的业务数据引用。
- 会话和任务 ID。

#### 核心代码实现

在 LangGraph 的概念实现中，可以使用 `Command` 同时更新状态和切换执行节点。

```python
from typing import Literal
from langgraph.types import Command

def consultation_node(state) -> Command[
    Literal["sales", "after_sales"]
]:

    decision = classify_request(state["request"])

    if decision == "refund":
        target = "after_sales"
    else:
        target = "sales"

    return Command(
        update={
            "active_agent": target,
            "handoff_reason": decision
        },
        goto=target
    )
```

这是在同一状态图内进行交接的示例。跨独立服务的 Agent 交接，还需要实现消息传递和会话路由。

#### 优缺点

| 优点                  | 局限性            |
| ------------------- | -------------- |
| 适合连续的多轮用户交互         | 会话状态管理更加复杂     |
| 专业 Agent 可以直接处理用户需求 | 可能出现频繁切换和循环交接  |
| 不依赖一个主 Agent 处理所有对话 | 需要清晰的交接协议与路由规则 |

#### 适用场景

- 多业务类型的智能客服。
- 招生咨询与课程预约。
- 多层级技术支持。
- 多专业助手之间的会话交接。

与 Supervisor 不同，Handoff 更关注**下一步由谁继续负责当前任务或会话**。

LangChain 的 Handoff 模式同样可以通过状态更新改变当前处理能力，而不一定每次都创建新的独立 Agent 实例。

> 参考来源：[LangGraph Persistence 官方文档](https://docs.langchain.com/oss/python/langgraph/persistence)

### 8.5 Hierarchical 层级管理模式

Hierarchical 是 Supervisor 模式的一种层级化扩展。

当一个任务规模比较大，需要管理大量子任务时，可以先将任务拆分成多个领域，再在各领域内部继续分配任务。

![图 5–3–14：分层式多智能体任务组织](svg/5-3-14.svg)

*图 5–3–14：分层式多智能体任务组织*

#### 运行机制

系统一般划分为三类角色：

| 层级                 | 职责           |
| ------------------ | ------------ |
| Global Coordinator | 全局目标拆分与任务管理  |
| Domain Coordinator | 管理某个业务领域的子任务 |
| Worker Agent       | 执行具体专业任务     |

#### 核心代码实现

```python
sales_team = build_sales_subgraph()
finance_team = build_finance_subgraph()
supply_team = build_supply_subgraph()

teams = {
    "sales": sales_team,
    "finance": finance_team,
    "supply": supply_team
}

def domain_worker(task):
    team = teams[task["domain"]]

    return team.invoke({
        "objective": task["objective"],
        "context": task["context"]
    })
```

如果使用 LangGraph，可以将相对独立的业务团队实现为 Subgraph（子图），再由父图进行编排。

这允许不同业务团队拥有独立的内部状态结构和执行逻辑，并通过明确的输入输出契约与父图通信。

#### 状态管理

层级式多智能体一般不应该让底层所有 Agent 共享完整的全局状态。

更适合采用：

```text
Global State
    ├── Sales Team State
    │       ├── Worker A
    │       └── Worker B
    ├── Finance Team State
    │       ├── Worker C
    │       └── Worker D
    └── Supply Team State
            ├── Worker E
            └── Worker F
```

各领域的内部状态由领域协调者管理，对外只返回必要结果。

#### 优缺点

| 优点           | 局限性          |
| ------------ | ------------ |
| 适合组织规模较大的任务  | 多层调度开销较高     |
| 领域边界清晰       | 状态传递和错误定位更复杂 |
| 可以按团队独立开发与评估 | 层级过多可能造成信息失真 |

#### 适用场景

- 大规模企业研究与经营分析。
- 复杂的软件开发任务。
- 长时间运行的多领域任务。
- 无法由单个协调 Agent 有效管理的任务体系。

如果企业只需要三个相对独立的业务 Agent，通常一个 Supervisor 就已经足够，无需继续构建多层组织架构。

### 8.6 Debate / Review 评审模式

Debate 与 Review 都属于通过多个角色进行结果验证、反馈和修正的协作方式，但二者并不完全相同。

- Debate（辩论）：多个 Agent 提出不同观点并进行交叉论证。
- Review（评审）：一个 Agent 负责生成结果，另一个 Agent 按明确标准进行审核。

![图 5–3–15：多方论证模式与生成—评审模式的差异](svg/5-3-15.svg)

*图 5–3–15：多方论证模式与生成—评审模式的差异*

#### 核心代码实现

```python
draft = generator.invoke(task)

for iteration in range(3):

    review = reviewer.invoke({
        "task": task,
        "candidate": draft,
        "rubric": evaluation_criteria
    })

    if review["passed"]:
        return {
            "status": "success",
            "result": draft
        }

    if iteration < 2:
        draft = generator.invoke({
            "previous_result": draft,
            "feedback": review["feedback"]
        })

return {
    "status": "needs_human_review",
    "result": draft
}
```

#### 如何设计评审标准？

评审者不应该只是收到一句“帮我判断这个结果是否正确”。

应该尽可能给出可验证的标准。

例如文章审核：

```yaml
evaluation_criteria:
  factual_claims:
    require_evidence: true

  brand:
    follow_brand_guidelines: true

  structure:
    require_complete_sections: true

  content:
    avoid_unsupported_claims: true
```

对于代码评审，还可以先使用确定性工具：

- 单元测试。
- 静态代码分析。
- Linter。
- 类型检查。
- 构建与运行测试。

然后再由 Reviewer Agent 检查程序设计与业务逻辑。

#### 优缺点

| 优点             | 局限性            |
| -------------- | -------------- |
| 可以发现初次生成结果中的问题 | 增加推理次数与运行成本    |
| 适合具有明确质量标准的任务  | 模型可能共享相同的认知偏差  |
| 支持交叉验证与有限迭代    | 评分标准不可靠时可能无效返工 |

#### 适用场景

- 代码开发与代码审查。
- GEO 内容审核。
- 研究报告生成。
- 企业项目方案评估。
- 复杂推理结果的交叉验证。

需要特别注意：三个 Agent 达成一致，不代表结论一定真实。

如果多个 Agent 使用同一个模型、同一份错误的数据或相同的错误假设，它们可能一致地产生错误结果。

真正可靠的验证需要外部证据、确定性规则、独立数据源或人工审核。

### 8.7 六种多智能体架构如何选择？

### 多智能体架构对比矩阵

| 架构模式            | 控制方式   | 灵活性 | 工程复杂度 |
| --------------- | ------ | --- | ----- |
| Supervisor      | 中心化调度  |     |       |
| Sequential      | 预定义顺序  |     |       |
| Parallel        | 任务分发聚合 |     |       |
| Handoff         | 控制权转移  |     |       |
| Hierarchical    | 多层协调   |     |       |
| Debate / Review | 反馈与评审  |     |       |

相对工程特征示意，评级为本文的启发式判断，不是基准测试结果；实际复杂度取决于具体实现。

### 业务场景与多智能体架构选型演示

> 交互版见 [FDE-05-P3.html#tool-arch-pick](./FDE-05-P3.html#tool-arch-pick)

#### 真实的企业架构通常是混合式的

没有必要将一个企业系统限制在某种单一多智能体模式中。

例如：

```text
Supervisor
    │
    ├── Sequential 子流程
    │       ├── Agent A
    │       └── Agent B
    │
    ├── Parallel 子流程
    │       ├── Agent C
    │       └── Agent D
    │
    └── Review 子流程
            ├── 生成者
            └── 评审者
```

这些模式完全可以嵌套。

我认为掌握多智能体的核心，并不是背诵六种模式的名称，而是能够分析一个复杂任务内部的依赖关系、控制权分配以及上下文边界，并据此设计合适的协作拓扑。

## 第 9 章：企业多智能体系统的工程实现

前面两章主要研究了多智能体的基本原理与架构模式。

这一章，我希望结合之前研究的两个业务场景，将这些知识放到实际的工程架构中进行理解。

- 案例一：销售订单与财务多智能体协同平台。
- 案例二：GEO 内容生产与分发系统。

这两个案例的业务特征完全不同，因此也会采用不同的多智能体架构。

## 案例一：销售订单与财务多智能体协同平台

### 9.1 业务场景与架构演进

回顾我之前研究的几个 AI 应用项目，可以发现它们实际上经历了一个逐渐增加系统能力的过程。

![图 5–3–16：结合既有项目研究经历的 AI 应用架构演进（概念归纳，并非所有系统必须经过的升级路径）](svg/5-3-16.svg)

*图 5–3–16：结合既有项目研究经历的 AI 应用架构演进（概念归纳，并非所有系统必须经过的升级路径）*

#### 第一阶段：知识型应用

主要解决销售人员如何获取企业知识的问题：

- 产品信息查询。
- 销售话术检索。
- 新员工知识培训。
- 企业规章制度问答。

核心架构是 RAG。

#### 第二阶段：业务执行型应用

开始接入企业已有业务系统，实现：

- 订单查询。
- 库存查询。
- 销售数据分析。
- 供应链业务流程执行。

核心架构是 Workflow + Function Calling。

#### 第三阶段：复杂业务协同型应用

当业务涉及：

- 销售订单。
- 财务结算。
- 客户信用。
- 企业风险控制。
- 跨领域专业判断。

此时，如果单 Agent 已经难以管理多个专业领域的上下文、工具和业务任务，就可以进一步考虑 Multi-Agent。

### 9.2 企业多智能体系统的整体架构

我会将订单协同平台设计为一个以 LangGraph Orchestrator 为核心的混合编排系统。

![图 5–3–17：销售订单与财务多智能体协同平台参考架构](svg/5-3-17.svg)

*图 5–3–17：销售订单与财务多智能体协同平台参考架构*

整个系统包含五个关键部分：

| 模块                  | 职责                   |
| ------------------- | -------------------- |
| Orchestrator        | 图执行、任务调度、状态持久化       |
| Supervisor / Router | 动态任务决策或确定性路由         |
| Domain Agents       | 销售、财务、风控领域任务执行       |
| Governance          | 规则校验、人工审批、权限与审计      |
| Tools & Data        | 企业既有 CRM、ERP、财务及风险系统 |

这里的核心不是让三个 Agent 自由讨论，而是将它们组织在一个**有确定业务边界、可追踪、可恢复的执行系统**中。

LangGraph 本身提供状态图、确定性和智能节点混合执行、持久化以及人工干预等运行基础，可以用来构建这样的系统。

> 参考来源：[LangGraph Persistence 官方文档](https://docs.langchain.com/oss/python/langgraph/persistence)

### 9.3 如何设计实际业务执行流程？

我们以订单审核为例。

假设一份订单需要进行以下检查：

- 销售合同是否有效？
- 订单信息是否完整？
- 客户是否存在逾期款项？
- 付款条件是否满足要求？
- 客户信用额度是否允许本次交易？
- 是否需要人工审批？

经过业务依赖分析，可以设计如下流程。

![图 5–3–18：订单审核混合编排流程。销售与财务并行，依赖其结果的风控检查随后执行。](svg/5-3-18.svg)

*图 5–3–18：订单审核混合编排流程。销售与财务并行，依赖其结果的风控检查随后执行。*

这里为什么没有让 Supervisor 完全自主决定业务执行路径？

因为订单审核存在明确的企业流程与安全约束。

例如：

- 所有订单都必须参加必要的审核。
- 风控判断需要依赖财务数据。
- 关键风险不能因为模型判断而被跳过。
- 符合审批条件的订单必须提交授权人员。

因此，我更加倾向于使用：

**Workflow 管理确定性业务流程，Multi-Agent 处理专业任务，Supervisor 处理有限范围内的动态任务。**

### 9.4 统一 State Schema 设计

对于 LangGraph，多智能体系统首先需要设计状态结构。

```python
from typing import TypedDict, Annotated
from operator import add


class AgentFinding(TypedDict):
    passed: bool
    reason: str
    evidence: list[str]


class OrderReviewState(TypedDict, total=False):

    # 任务身份
    task_id: str
    order_id: str

    # 企业业务数据
    customer_id: str
    order_amount_cents: int

    # 各领域分析结果
    sales_result: AgentFinding
    finance_result: AgentFinding
    risk_result: AgentFinding

    # 并行任务错误
    errors: Annotated[list[str], add]

    # 全局业务状态
    status: str
    decision: str

    # 人工审批结果
    approval: dict

    # 最终输出
    final_result: dict
```

#### Reducer 的作用

默认情况下，两个并行节点同时更新同一个状态字段可能造成更新冲突。

因此我们为 `errors` 字段配置：

```python
errors: Annotated[list[str], add]
```

这意味着并行节点返回的多个错误列表，可以通过列表拼接进行合并。

例如：

```python
sales_update = {
    "errors": ["合同资料不完整"]
}

finance_update = {
    "errors": ["付款记录暂时不可用"]
}
```

归并结果为：

```python
{
    "errors": [
        "合同资料不完整",
        "付款记录暂时不可用"
    ]
}
```

实际工程中，Reducer 还需要考虑重复事件、结果排序、幂等性和冲突处理，不能认为所有共享字段都适合使用列表拼接。

#### 哪些信息应该进入全局 State？

| 信息              | 建议            |
| --------------- | ------------- |
| 任务 ID、订单 ID     | 应该            |
| 必要的业务数据         | 应该，或者保存受控数据引用 |
| 各 Agent 的结构化结果  | 应该            |
| 审批状态与执行进度       | 应该            |
| 完整的子 Agent 对话历史 | 通常不需要         |
| API 密钥与访问凭证     | 不应该           |
| 无限制增长的原始日志      | 不应该           |
| 企业主业务系统的全部数据    | 不应该           |

完整日志可以存放于独立的 Trace 系统，而企业权威数据应该由原业务系统维护。

### 9.5 如何构建独立的业务 Agent？

可以为销售、财务和风控定义相应的工具集与执行规则。

例如销售 Agent：

```python
from langchain.agents import create_agent
from langchain_core.tools import tool


@tool
def query_order(order_id: str) -> dict:
    """查询指定订单的业务信息。"""
    return order_service.get_order(order_id)


@tool
def query_contract(order_id: str) -> dict:
    """查询订单关联的合同信息。"""
    return contract_service.get_contract(order_id)


sales_agent = create_agent(
    model=model,
    tools=[query_order, query_contract],
    system_prompt="""
你负责销售订单资料核查。

只分析授权订单和合同信息。
不得修改订单，不得承诺审批通过。
结论必须包含业务依据。
资料不足时，返回需要人工核查。
"""
)
```

财务 Agent 可以采用相同的底层模型，但拥有完全不同的工具。

```python
finance_agent = create_agent(
    model=model,
    tools=[
        query_receivables,
        query_payment_history,
        query_invoice_status
    ],
    system_prompt=FINANCE_INSTRUCTIONS
)
```

风控 Agent：

```python
risk_agent = create_agent(
    model=model,
    tools=[
        query_credit_limit,
        query_risk_policy,
        evaluate_customer_risk
    ],
    system_prompt=RISK_INSTRUCTIONS
)
```

这里的 `model`、业务服务和部分工具是预留的企业集成接口，需要根据具体业务系统进行实现。

#### 工具白名单设计

#### 业务智能体工具权限矩阵

| **工具能力** | **销售** | **财务** | **风控** |
| -------- | ------ | ------ | ------ |
| 查询订单     |        |        |        |
| 查询合同     |        |        |        |
| 查询应收款    |        |        |        |
| 查询发票     |        |        |        |
| 查询信用额度   |        |        |        |
| 执行风险评分   |        |        |        |
| 修改订单状态   |        |        |        |
| 执行付款操作   |        |        |        |

*图 5-3-19：示例性的最小权限配置。实际权限应细化到租户、用户、业务对象及操作类型。*

即使向 Agent 暴露了某一个工具，工具执行时也需要重新检查：

- 当前用户身份。
- Agent 身份。
- 租户范围。
- 数据访问权限。
- 业务对象权限。
- 操作是否需要审批。

应由可信运行环境提供真实身份，而不能让大模型自行生成权限参数后直接相信它。

### 9.6 基于 LangGraph 的 Orchestrator 实现

在前面定义的 State 基础上，我们可以构建一套最小订单审核状态图。

下面给出一个教学版示例，通过模拟数据演示核心编排结构，不依赖真实的企业数据库或模型密钥。

#### 第一步：定义业务节点

```python
def load_order(state: OrderReviewState):

    return {
        "customer_id": "CUSTOMER-001",
        "order_amount_cents": 500_000,
        "status": "reviewing"
    }


def sales_node(state: OrderReviewState):

    return {
        "sales_result": {
            "passed": True,
            "reason": "模拟合同检查通过",
            "evidence": ["mock:contract-001"]
        }
    }


def finance_node(state: OrderReviewState):

    return {
        "finance_result": {
            "passed": True,
            "reason": "模拟账款检查通过",
            "evidence": ["mock:receivables-001"]
        }
    }


def risk_node(state: OrderReviewState):

    passed = (
        state["sales_result"]["passed"]
        and state["finance_result"]["passed"]
    )

    return {
        "risk_result": {
            "passed": passed,
            "reason": "模拟风险审核结果",
            "evidence": ["mock:risk-policy-001"]
        }
    }
```

真实系统中，可以在这些节点内部调用独立 Agent，再对其输出进行 Pydantic 或 JSON Schema 验证。

这里使用模拟节点是为了单独展示编排机制。

#### 第二步：结果聚合与确定性规则

```python
def aggregate_node(state: OrderReviewState):

    reviews = [
        state["sales_result"],
        state["finance_result"],
        state["risk_result"]
    ]

    all_passed = all(
        result["passed"]
        for result in reviews
    )

    if not all_passed:
        decision = "rejected"

    elif state["order_amount_cents"] >= 300_000:
        decision = "needs_approval"

    else:
        decision = "review_passed"

    return {"decision": decision}
```

这里假设人民币 3,000 元及以上的订单需要人工审批，仅用于演示条件分支，不代表真实企业的审批政策。

#### 第三步：实现人工审批

```python
from langgraph.types import interrupt


def approval_node(state: OrderReviewState):

    response = interrupt({
        "type": "order_approval",
        "task_id": state["task_id"],
        "order_id": state["order_id"],
        "amount_cents": state["order_amount_cents"],
        "decision": state["decision"]
    })

    approved = (
        isinstance(response, dict)
        and response.get("approved") is True
    )

    return {
        "approval": {"approved": approved},
        "decision": (
            "review_passed"
            if approved
            else "rejected"
        )
    }
```

这里假设审批意见已经由可信的人机交互服务接收并完成身份验证。真正的企业审批还需要校验审批人权限、审批对象、版本、有效期和防重放机制。

#### 第四步：定义最终输出

```python
def finalize_node(state: OrderReviewState):

    return {
        "status": "completed",
        "final_result": {
            "order_id": state["order_id"],
            "decision": state["decision"],
            "sales": state["sales_result"],
            "finance": state["finance_result"],
            "risk": state["risk_result"]
        }
    }
```

#### 第五步：构建状态图

```python
from langgraph.graph import StateGraph, START, END

builder = StateGraph(OrderReviewState)

builder.add_node("load", load_order)
builder.add_node("sales", sales_node)
builder.add_node("finance", finance_node)
builder.add_node("risk", risk_node)
builder.add_node("aggregate", aggregate_node)
builder.add_node("approval", approval_node)
builder.add_node("finalize", finalize_node)

builder.add_edge(START, "load")

# 销售与财务并行执行
builder.add_edge("load", "sales")
builder.add_edge("load", "finance")

# 必须等待两个分支完成
builder.add_edge(["sales", "finance"], "risk")

builder.add_edge("risk", "aggregate")


def route_after_review(state):
    if state["decision"] == "needs_approval":
        return "approval"

    return "finalize"


builder.add_conditional_edges(
    "aggregate",
    route_after_review,
    {
        "approval": "approval",
        "finalize": "finalize"
    }
)

builder.add_edge("approval", "finalize")
builder.add_edge("finalize", END)
```

上述代码的核心不是实现三个互相聊天的 Agent，而是把多智能体的业务执行关系转化为一个可控的状态图。

编排框架控制执行顺序，子 Agent 负责各自领域内的智能任务。

### 9.7 Checkpointer 与 Redis 状态持久化

多智能体系统往往不是一次模型调用就可以结束的。

它可能涉及：

- 多个子任务。
- 长时间运行的业务操作。
- 等待用户补充数据。
- 等待人工审批。
- 外部系统暂时不可用。
- 程序退出后重新恢复任务。

如果所有状态都只保存在 Python 进程内存中，那么进程退出之后，整个执行任务就可能丢失。

这时我们需要 Checkpointer（检查点持久化组件）。

![图 5–3–20：状态检查点与任务恢复机制。图中的节点快照为概念示意，实际检查点由框架调度边界决定。](svg/5-3-20.svg)

*图 5–3–20：状态检查点与任务恢复机制。图中的节点快照为概念示意，实际检查点由框架调度边界决定。*

#### 开发环境：InMemorySaver

```python
from langgraph.checkpoint.memory import InMemorySaver

graph = builder.compile(
    checkpointer=InMemorySaver()
)
```

适用于：

- 本地开发。
- 单元测试。
- 快速验证状态图。
- 不要求重启后恢复的临时任务。

#### 持久化环境：RedisSaver

安装相关依赖：

```bash
pip install langgraph langgraph-checkpoint-redis
```

连接 Redis：

```python
from langgraph.checkpoint.redis import RedisSaver

config = {
    "configurable": {
        "thread_id": "tenant-01:order-review-001"
    },
    "recursion_limit": 30
}

with RedisSaver.from_conn_string(
    "redis://localhost:6379"
) as saver:

    saver.setup()

    graph = builder.compile(
        checkpointer=saver
    )

    result = graph.invoke(
        {
            "task_id": "task-001",
            "order_id": "ORDER-001",
            "errors": []
        },
        config=config
    )

    print(graph.get_state(config))
```

Redis Checkpointer 的连接与初始化方式参考 `langgraph-checkpoint-redis` 项目的实现文档。实际部署还需要确认 Redis 服务具备对应版本要求的功能，并配置持久化、权限认证、备份和保留期限。

> 参考来源：[LangGraph Redis Checkpointer](https://github.com/redis-developer/langgraph-redis/blob/main/docs/user_guide/checkpointers.md)

#### Checkpoint 不等于长期记忆

这是非常需要区分的一点。

| 组件                | 主要职责               |
| ----------------- | ------------------ |
| State             | 当前任务执行中的业务状态       |
| Checkpointer      | 按任务线程保存状态快照        |
| Store             | 跨任务、跨会话保存需要长期使用的信息 |
| Business Database | 保存企业权威业务记录         |
| Trace System      | 保存运行日志、调用链路和观测数据   |

LangGraph 的 Checkpointer 与 Store 分别面向线程级状态和跨线程数据持久化。

> 参考来源：[LangGraph Persistence 官方文档](https://docs.langchain.com/oss/python/langgraph/persistence)

这一部分会在下一部分的 Memory 技术体系中进一步展开。

### 9.8 HITL 人工审批与任务恢复

假设订单执行到人工审批节点之后，需要等待主管审批。

流程如下：

![图 5–3–21：人工审批暂停与恢复时序图](svg/5-3-21.svg)

*图 5–3–21：人工审批暂停与恢复时序图*

收到授权审批人的意见后，使用原任务相同的 `thread_id` 恢复执行。

```python
from langgraph.types import Command

result = graph.invoke(
    Command(
        resume={
            "approved": True
        }
    ),
    config=config
)
```

这里最重要的知识点是：

**任务恢复不是从 Python 暂停的某一行代码继续执行，而是可能重新进入发生中断的节点。**

因此，调用 `interrupt()` 之前，不应该直接执行无法安全重复的业务副作用。

例如：

```python
# 不推荐的设计

def approval_node(state):

    order_service.confirm_order(
        state["order_id"]
    )

    response = interrupt("是否批准？")

    return response
```

这既把业务操作放在了审批之前，也可能在节点恢复时重复执行操作。

更合理的设计是：

```text
生成操作计划
    ↓
人工审批节点
    ↓
验证审批授权
    ↓
重新检查企业业务状态
    ↓
独立业务执行节点
    ↓
记录执行结果
```

如果真实操作具有修改订单、扣减库存或者产生资金变化等副作用，应在执行服务中设计事务、幂等键和授权校验。

LangGraph 官方文档也特别强调了中断恢复过程中的节点重执行及副作用幂等问题。

> 参考来源：[LangGraph Persistence 官方文档](https://docs.langchain.com/oss/python/langgraph/persistence)

### 9.9 如何实现跨 Agent 的上下文传递？

实际开发时，我建议采用显式上下文构建，而不是将整个父图 State 无条件传递给所有子 Agent。

例如风控 Agent 可以这样组织输入：

```python
def build_risk_context(state):

    return {
        "task_id": state["task_id"],
        "order_id": state["order_id"],
        "customer_id": state["customer_id"],
        "order_amount_cents":
            state["order_amount_cents"],

        "sales_evidence":
            state["sales_result"]["evidence"],

        "finance_evidence":
            state["finance_result"]["evidence"],

        "objective":
            "结合授权数据判断订单风险"
    }
```

在子 Agent 执行完成之后，只返回约定的结构化结果：

```json
{
  "agent": "risk-agent",
  "status": "success",
  "result": {
    "passed": true,
    "risk_level": "low"
  },
  "evidence": [
    "credit-check-001",
    "policy-version-03"
  ]
}
```

实际系统中的证据引用需要对应真实数据、文档版本、工具执行记录或者业务系统返回结果，而不是由模型随意生成。

我会将这种通信方式理解为多智能体系统中的**业务数据契约**。

### 9.10 多智能体的异常处理与死循环控制

多智能体进入企业生产环境之后，困难往往不是如何让它第一次运行成功，而是如何处理各种异常情况。

#### 第一类：Agent 重复调用

例如 Supervisor 一直在销售 Agent 与财务 Agent 之间来回切换。

![图 5–3–22：多智能体重复调度与循环控制](svg/5-3-22.svg)

*图 5–3–22：多智能体重复调度与循环控制*

解决方式包括：

- 最大图执行步数。
- 最大 Agent 调用次数。
- 最大任务重试次数。
- Token 或费用预算。
- 总任务执行时间。
- 检查执行结果是否产生有效进展。
- 记录已经完成的子任务。

例如：

```python
config = {
    "configurable": {
        "thread_id": "order-review-001"
    },
    "recursion_limit": 30
}
```

需要注意，LangGraph 的 `recursion_limit` 主要用于限制图的执行步数，并不直接等于模型调用次数或 Token 消耗，因此仍需单独的预算控制。

#### 第二类：异常传播

例如：

- 销售 Agent 执行成功。
- 财务 Agent 因接口超时执行失败。
- 风控 Agent 无法获得完整数据。

此时不能由风控 Agent 自行猜测财务情况。

应当按照任务依赖关系处理：

| 失败场景        | 处理方式             |
| ----------- | ---------------- |
| 网络抖动、临时接口异常 | 有限次数重试           |
| 工具参数错误      | 修正参数或终止任务        |
| 缺少必要业务数据    | 等待补充或转人工         |
| 未授权访问       | 拒绝执行，不自动重试       |
| 非必要分支失败     | 根据业务规则返回部分结果     |
| 必要审核分支失败    | 暂停、终止或人工复核       |
| 业务规则冲突      | 保留证据并交由规则或授权人员裁决 |

#### 第三类：任务恢复与重复执行

假设企业订单系统已经成功执行了一次订单更新，但在 API 响应返回之前，网络发生中断。

Orchestrator 可能认为该任务失败，随后重新调用工具。

如果业务接口没有幂等设计，就可能重复更新订单，甚至产生重复的业务操作。

![图 5–3–23：失败重试与幂等保护的关系](svg/5-3-23.svg)

*图 5–3–23：失败重试与幂等保护的关系*

因此，需要为具有业务副作用的操作设计唯一的幂等键。

例如：

```python
idempotency_key = (
    f"{tenant_id}:"
    f"{task_id}:"
    f"{order_id}:"
    f"confirm-order:v1"
)
```

业务服务应以事务方式记录该键及操作结果，并验证相同幂等键对应相同的操作内容。

**Checkpointer 可以帮助恢复智能体任务，但它不能自动保证外部业务系统中的操作只执行一次。**

### 9.11 多智能体的链路追踪与评估

与单 Agent 不同，多 Agent 需要评估整个协作系统，而不只是最终输出文本。

![图 5–3–24：多智能体执行链路 Trace 示例（模拟数据）](svg/5-3-24.svg)

*图 5–3–24：多智能体执行链路 Trace 示例（模拟数据）*

#### Agent 级评估

- 任务完成率。
- 工具选择准确率。
- 工具调用参数正确率。
- 结构化输出合法率。
- 业务判断准确率。
- 证据引用质量。

#### 协作级评估

- 任务路由正确率。
- 任务分解完整率。
- 重复任务执行率。
- 状态归并错误率。
- 子任务失败传播情况。
- 结果聚合正确率。

#### 系统级评估

- 端到端任务成功率。
- 单任务运行成本。
- P50 / P95 执行延迟。
- 人工干预率。
- 任务恢复成功率。
- 未授权操作拦截率。
- 业务规则绕过情况。

进行多智能体系统评估时，我建议至少保留三套基线架构：

1. 单 Agent 方案。
2. Workflow 方案。
3. Multi-Agent 方案。

在相同业务数据、评测集和模型条件下进行比较。

如果多 Agent 的任务成功率与业务收益没有明显改善，反而增加了 Token、延迟及维护成本，那么架构升级就没有得到充分证明。

## 案例二：GEO 内容生产与分发系统

### 9.12 为什么 GEO 不应该直接复用订单协同的架构？

之前我在研究 GEO/SEO 内容生产系统时，已经规划过一套四技能体系：

```text
geo-orchestrator
keyword-strategy
content-production
distribution-review
```

这个案例与销售财务协同系统存在一个非常重要的区别：

销售、财务、风控拥有相对独立的业务领域、数据权限和任务判断方式。

而 GEO 内容生产拥有相对明确的整体生产流程：

1. 关键词研究。
2. 内容选题。
3. 素材收集。
4. 内容生产。
5. 内容审核。
6. 分发发布。
7. 效果反馈与迭代。

因此，GEO 的基础架构更加适合采用 Workflow 与 Skills，而不是默认构建一个大型 Supervisor 多智能体网络。

![图 5–3–25：基于四技能体系的 GEO 混合编排架构](svg/5-3-25.svg)

*图 5–3–25：基于四技能体系的 GEO 混合编排架构*

这个系统实际上结合了四种不同的技术能力：

| 技术         | 在 GEO 系统中的作用     |
| ---------- | ---------------- |
| Sequential | 管理整体内容生产顺序       |
| Parallel   | 同时执行多个关键词或竞品研究任务 |
| Review     | 实现内容审核与修改循环      |
| Skills     | 沉淀可复用的任务方法与规范    |

而真正需要 Agent 的位置，可以主要集中于：

- 动态资料研究。
- 搜索意图判断。
- 内容生成。
- 内容质量综合评审。
- 针对异常情况调整任务策略。

固定的数据采集、内容格式转换、发布接口调用等任务，可以优先采用传统程序、Tools 或 Workflow。

### 9.13 Skills 与 Multi-Agent 的选择

这是我们研究 GEO 系统时很值得讨论的问题。

假设当前已经存在三个 Skills：

- `keyword-strategy`
- `content-production`
- `distribution-review`

我们有两种实现方式。

**方案 A：单 Agent + Skills**

一个 Agent 保持控制权，根据任务按需加载不同 Skills。

**方案 B：多个专业 Agent**

不同 Agent 具有独立上下文、工具集合及任务边界。

![图 5–3–26a：GEO 组织方式 A：单 Agent + 多 Skills 组织](svg/5-3-26a.svg)

*图 5–3–26a：GEO 组织方式 A：单 Agent + 多 Skills 组织*

![图 5–3–26b：GEO 组织方式 B：多 Agent 独立边界组织](svg/5-3-26b.svg)

*图 5–3–26b：GEO 组织方式 B：多 Agent 独立边界组织*

| 判断维度     | 单 Agent + Skills    | Multi-Agent |
| -------- | ------------------- | ----------- |
| 基础搭建成本   | 较低                  | 较高          |
| 上下文隔离    | 依赖动态装配              | 可以独立管理      |
| 技能复用     | 支持                  | 支持          |
| 专业角色独立迭代 | 相对有限                | 较方便         |
| 并行执行     | 可以通过工具或 Workflow 实现 | 适合专业任务并行    |
| 权限边界     | 动态工具授权              | 可按角色独立授权    |
| 协调成本     | 较低                  | 较高          |

对于当前的 GEO 四技能体系，我认为完全可以首先实现成单 Agent + Skills + Workflow。

未来，当内容研究的任务规模持续扩大，出现大量独立的长期研究任务，或者不同角色需要完全独立的上下文和工具权限时，再逐步抽象出子 Agent。

这样既能够保留架构扩展空间，又不会过早增加系统复杂度。

## 9.14 企业多智能体参考工程目录

结合前面的所有知识，一个基于 LangGraph 的项目可以采用下面的目录结构。

```text
enterprise-multi-agent/
│
├── app/
│   ├── main.py
│   └── api/
│       ├── tasks.py
│       └── approvals.py
│
├── agents/
│   ├── supervisor/
│   │   ├── agent.py
│   │   └── router.py
│   │
│   ├── sales/
│   │   ├── agent.py
│   │   ├── instructions.md
│   │   ├── tools.py
│   │   └── schema.py
│   │
│   ├── finance/
│   │   ├── agent.py
│   │   ├── instructions.md
│   │   ├── tools.py
│   │   └── schema.py
│   │
│   └── risk/
│       ├── agent.py
│       ├── instructions.md
│       ├── tools.py
│       └── schema.py
│
├── orchestration/
│   ├── graph.py
│   ├── state.py
│   ├── nodes.py
│   ├── routing.py
│   └── reducers.py
│
├── context/
│   ├── builder.py
│   └── policies.py
│
├── skills/
│   ├── order-review/
│   ├── finance-analysis/
│   └── customer-risk/
│
├── integrations/
│   ├── crm/
│   ├── erp/
│   ├── finance/
│   └── mcp/
│
├── infrastructure/
│   ├── model_provider.py
│   ├── checkpoint.py
│   ├── queue.py
│   └── database.py
│
├── governance/
│   ├── permissions.py
│   ├── tool_policy.py
│   ├── approval.py
│   ├── budget.py
│   └── audit.py
│
├── evaluation/
│   ├── datasets/
│   ├── agent_metrics.py
│   └── workflow_metrics.py
│
├── tests/
│   ├── test_agents.py
│   ├── test_routing.py
│   ├── test_permissions.py
│   ├── test_parallel.py
│   ├── test_approval.py
│   └── test_recovery.py
│
├── config/
│   └── agents.yaml
│
├── pyproject.toml
└── README.md
```

这份目录是中等规模系统的参考组织方式，不意味着小型项目必须创建所有模块。

它的主要设计原则是：

- Agent 与业务系统接口解耦。
- Orchestration 与 Agent 内部实现解耦。
- Skills 与具体模型解耦。
- 权限、安全和审批独立管理。
- Checkpoint、业务数据库与日志分别管理。
- 子 Agent 评估与端到端系统评估分离。

## 第 10 节：第三部分技术知识总结

为了避免增加正式章节编号，这里作为第 7—9 章的统一小结。

### 一、六种多智能体架构的完整对比

| 架构              | 主要控制方式     | 状态特点            | 典型业务    |
| --------------- | ---------- | --------------- | ------- |
| Supervisor      | 中心协调者动态调度  | 全局状态与子任务状态      | 企业跨部门协同 |
| Sequential      | 预定义的执行顺序   | 前后节点数据传递        | 内容生产流水线 |
| Parallel        | 任务分发与结果聚合  | 并行状态归并          | 多维度分析   |
| Handoff         | 会话与任务控制权移交 | Active Agent 状态 | 智能客服    |
| Hierarchical    | 多层任务协调     | 分层状态管理          | 大规模复杂任务 |
| Debate / Review | 论证、评审与反馈   | 多版本结果与反馈记录      | 代码与内容审查 |

### 二、Workflow、Agent 与 Multi-Agent 的关系

![图 5–3–27：三种技术的职责抽象。这是一种理解企业混合架构的概念模型，并非强制依赖层级或技术成熟度排名。](svg/5-3-27.svg)

*图 5–3–27：三种技术的职责抽象。这是一种理解企业混合架构的概念模型，并非强制依赖层级或技术成熟度排名。*

三种技术分别解决不同的问题：

- **Workflow：** 如何在确定边界内组织业务执行。
- **Agent：** 如何动态选择完成任务的行动。
- **Multi-Agent：** 如何组织多个相对独立的智能任务执行单元。

在企业 AI 应用中，它们通常不是替代关系，而是组合关系。

### 三、我对多智能体架构的五点认识

**第一，多智能体不是为了增加 Agent 数量，而是为了合理划分任务与智能能力。**

**第二，多智能体系统的核心难题不是模型调用，而是任务调度、上下文、共享状态和业务边界。**

**第三，真实的企业 AI 应用更适合混合架构。** 确定性流程交给程序，动态任务交给 Agent，复杂专业协作再交给 Multi-Agent。

**第四，多智能体并不会天然提高正确率。** 协作收益必须通过真实业务评估、成本比较和可靠性测试来验证。

**第五，不要将所有可复用的能力都设计为 Agent。** 有些应该是 Tool，有些应该是 MCP，有些应该是 Skill，有些只是普通函数。

## 第三部分 · 知识自检

### Multi-Agent 随堂测试（6 题）

> 交互自测版见 [FDE-05-P3.html#tool-quiz](./FDE-05-P3.html#tool-quiz)

### 技术参考资料

- [LangChain：Multi-Agent Patterns](https://docs.langchain.com/oss/python/langchain/multi-agent/index)
- [LangGraph：Workflows and Agents](https://docs.langchain.com/oss/python/langgraph/workflows-agents)
- [LangGraph：Graph API](https://docs.langchain.com/oss/python/langgraph/use-graph-api)
- [LangGraph：Persistence](https://docs.langchain.com/oss/python/langgraph/persistence)
- [LangGraph：Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)
- [GitHub：LangGraph Redis Checkpointer](https://github.com/redis-developer/langgraph-redis)

完成多智能体的研究之后，我们已经掌握了如何组织多个智能体共同执行任务。

接下来需要解决的问题是：一个 Agent 如何记住已经完成的事情？多个 Agent 如何共享必要的历史信息？一次任务结束之后，哪些知识应该保留下来？

第四部分将按照已经确定的大纲继续展开：

| 章节     | 研究重点               |
| ------ | ------------------ |
| 第 10 章 | 上下文工程与短期记忆         |
| 第 11 章 | 长期记忆的分类与设计         |
| 第 12 章 | 不同业务场景下的 Memory 设计 |

重点讲清楚 Agent State、Context Window、Checkpoint、短期记忆、长期记忆、Memory Store、RAG 及企业业务数据之间的关系，并结合销售、教育、GEO 和 Coding Agent 等不同业务场景进行详细分析。
