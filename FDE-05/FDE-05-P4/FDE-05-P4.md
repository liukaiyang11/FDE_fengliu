# 第五篇：AI 应用架构与开发（PART 04）：Memory——智能体的上下文与记忆

> **副标题**：从单次模型推理，到具备持续工作能力的 AI Agent（第 10–12 章）  
> **作者**：风柳骑士  
> **离线交互阅读版**：[FDE-05-P4.html](./FDE-05-P4.html)

---

在前面的三个部分中，我们已经研究了 RAG、Function Calling、MCP、Workflow、Agent，以及不同的 Multi-Agent 协作架构。

这些技术解决了 AI 如何获取知识、使用工具、执行任务和组织协作的问题。

但是，当我们真正开始构建一个能够长期运行的 AI 应用时，就会遇到另外一系列问题：

- AI 如何记住之前和用户沟通过的内容？
- 一个执行到一半的任务，如何在第二天继续执行？
- AI 如何知道用户过去的偏好和习惯？
- 多个 Agent 之间如何共享任务状态？
- 当上下文窗口被填满时，Agent 如何继续工作？
- AI 如何从过去成功或失败的任务中积累经验？

这些问题共同指向了 AI 应用工程中的另一个核心模块：**Memory（记忆系统）。**

在我看来，记忆系统不能简单地理解为短期记忆使用 Redis、长期记忆使用向量数据库。

数据库只是存储介质。

真正需要研究的是：**信息的语义、作用范围、生命周期、写入机制、读取机制，以及如何将这些信息组织成大模型当前所需要的上下文。**

![图 5–4–01：智能体记忆体系总览（概念示意）](svg/5-4-01.svg)

*图 5–4–01：智能体记忆体系总览（概念示意）*

## 第10章：上下文工程与短期记忆

### 10.1 大语言模型为什么需要记忆系统？

首先，我们需要理解一个最基本的事实：

**大语言模型本身的单次推理，不等于一个具备持续状态的应用系统。**

假设我们直接调用一个无状态的 LLM API。

第一次请求：

> 我叫李明，我主要负责公司的销售业务。

第二次请求：

> 我的工作是什么？

如果应用没有将第一次对话的信息传递给模型，也没有通过其他机制提供相关记忆，那么第二次请求中的模型无法依赖第一次请求来得出答案。

我们平时使用的 ChatGPT、Coding Agent 和企业智能助手所表现出的对话连续性，实际上需要应用层或模型服务提供相应的上下文与状态管理机制。

**没有记忆管理的应用**

**具备记忆管理的应用**

![图 5–4–02a：无状态模型调用与具备记忆管理的应用对比](svg/5-4-02a.svg)

*图 5–4–02a：无状态模型调用与具备记忆管理的应用对比*

![图 5–4–02b：应用层记忆如何实现跨请求的信息连续性](svg/5-4-02b.svg)

*图 5–4–02b：应用层记忆如何实现跨请求的信息连续性*

因此，AI 应用可以从以下三个层面理解记忆。

| 层面                       | 含义                 | 是否动态变化       |
| ------------------------ | ------------------ | ------------ |
| Parametric Memory（参数化记忆） | 模型在训练过程中形成的知识与能力   | 普通推理不会更新模型权重 |
| Context（上下文）             | 本次模型推理能够访问的信息      | 随每次请求变化      |
| External Memory（外部记忆）    | 保存在应用、文件或数据库中的历史信息 | 可以持续读写和更新    |

我们这一部分研究的主要是外部记忆，以及外部记忆如何进入模型上下文。

这也意味着，Agent 记住一项客户偏好，并不代表大模型因此完成了一次训练或微调。

### 10.2 Context Window：上下文窗口

Context Window（上下文窗口）是模型在一次推理中能够处理的 Token 范围。

在一个真实的 Agent 系统中，上下文通常不只是用户输入。

还包括：

- System Prompt（系统提示词）。
- 用户当前的问题。
- 历史对话。
- Function Calling 工具定义。
- MCP 工具描述。
- 当前加载的 Skills。
- RAG 检索结果。
- 长期记忆召回结果。
- 当前任务状态。
- 工具调用及其执行结果。
- 其他运行时注入的信息。

很多人认为，只要上下文窗口足够大，就不再需要记忆系统。

但实际上，上下文容量大，并不意味着所有信息都能够被模型同等有效地利用。早期的《Lost in the Middle》研究就发现，在所测试的长上下文任务中，关键信息的放置位置会显著影响模型表现。

> 参考来源：[LangChain Memory Overview](https://docs.langchain.com/oss/python/concepts/memory)

此外，我们还需要考虑：

1. 长上下文带来的推理成本。
2. 长上下文带来的响应延迟。
3. 无关信息对决策的干扰。
4. 历史信息之间的矛盾。
5. 任务不断运行造成的上下文膨胀。

#### 10.2.1 一个上下文预算示例

假设某个 Agent 具有 64,000 Token 的总上下文预算，我们可以采用下面的分配方式。

### Context Window 上下文预算模拟（图 5-4-03）

> 交互版见 [FDE-05-P4.html#tool-ctx-budget](./FDE-05-P4.html#tool-ctx-budget)

真正成熟的 Agent，不是把所有数据都塞给模型，而是让模型在需要的时候获得需要的信息。

### 10.3 Session、Conversation、Thread、Run 的区别

在开发 AI 应用时，经常会遇到这几个概念。

不同框架对它们的定义并不完全统一，因此我们需要从应用架构层面进行区分。

| 概念           | 建议定义                    | 典型标识            |
| ------------ | ----------------------- | --------------- |
| User         | 用户身份                    | user_id         |
| Session      | 一段应用访问或交互会话             | session_id      |
| Conversation | 用户视角下的对话                | conversation_id |
| Thread       | 可以延续和恢复的执行上下文           | thread_id       |
| Run          | 一次 Agent 或 Workflow 的执行 | run_id          |
| Message      | 一条具体的交互消息               | message_id      |
| Step         | 一次执行中的具体节点或步骤           | step_id         |
| Checkpoint   | 某个执行时刻的状态快照             | checkpoint_id   |

例如，某个用户在企业销售助手中开启两个任务：

- 任务一：分析客户 A 的销售情况。
- 任务二：查询客户 B 的历史订单。

虽然是同一个用户，但两个任务可能属于不同的 Thread。

每个 Thread 又可能包含多次 Run。

![图 5–4–04：用户、任务线程、单次执行与状态快照的典型关系](svg/5-4-04.svg)

*图 5–4–04：用户、任务线程、单次执行与状态快照的典型关系*

这里一个非常重要的设计原则是：

**不能因为两个任务属于同一个用户，就把它们的所有状态混合在一起。**

在实际系统中，需要同时处理用户身份、会话隔离、任务隔离和跨任务记忆共享。

### 10.4 Message History：对话历史

Message History（对话历史）是短期记忆中最常见的一种实现。

通常会按照消息角色保存：

```json
[
  {
    "role": "user",
    "content": "帮我查询客户 C1001 的订单"
  },
  {
    "role": "assistant",
    "content": "我将查询客户的历史订单"
  },
  {
    "role": "tool",
    "content": "客户共有3笔订单"
  },
  {
    "role": "assistant",
    "content": "该客户目前共有3笔订单。"
  }
]
```

这是简化后的消息结构。生产环境中的工具消息还需要记录工具调用标识、调用参数、执行状态以及与调用请求的关联关系。

但是，Message History 只是过去发生过的交互记录。

它不能完全替代 Agent 的任务状态。

例如，一个销售分析 Agent 已经执行了以下步骤：

1. 查询客户基本资料。
2. 查询历史订单。
3. 查询付款记录。
4. 等待人工审批。
5. 尚未生成最终分析报告。

如果我们只保存对话历史，Agent 可能需要重新阅读全部消息，才能推断出当前任务执行到了哪里。

更好的方式是将任务进度独立组织成结构化状态。

### 10.5 Working Memory：工作记忆

Working Memory（工作记忆）主要保存 Agent 为完成当前任务而临时使用的信息。

例如：

- 当前的任务目标。
- 已经制定的执行计划。
- 已知的业务事实。
- 尚未解决的问题。
- 中间计算结果。
- 后续需要调用的工具。
- 当前执行预算。

它类似于人类在解决复杂问题时使用的草稿纸。

例如，一个 GEO 内容生产 Agent 在处理某个关键词时，其工作记忆可以是：

```json
{
  "goal": "生成一篇企业AI获客主题文章",
  "keyword": "教育行业AI智能获客",
  "target_audience": "教育企业负责人",
  "completed_steps": [
    "关键词分析",
    "竞品内容分析"
  ],
  "findings": [
    "目标用户重视获客成本",
    "内容需要解释转化流程"
  ],
  "pending_steps": [
    "内容生成",
    "事实核查",
    "品牌风格审核"
  ],
  "artifact_refs": [
    "research/competitor-analysis.json"
  ]
}
```

这部分信息未必需要在未来的新任务中继续使用。

但对于当前任务而言，它非常重要。

### 10.6 Agent State：任务状态

Agent State（智能体任务状态）是一个更加广泛的工程概念。

工作记忆强调 Agent 当前工作所需要的信息，而 State 则可以记录整个任务的运行状态，包括那些模型不需要直接读取、但程序必须使用的数据。

例如：

```python
from typing import TypedDict, Literal

class OrderReviewState(TypedDict):
    task_id: str
    customer_id: str
    order_id: str

    status: Literal[
        "pending",
        "analyzing",
        "waiting_approval",
        "completed",
        "failed"
    ]

    customer_info: dict
    order_info: dict
    risk_result: dict

    approval_status: str
    retry_count: int
    completed_steps: list[str]
    artifact_refs: list[str]
    errors: list[str]
```

其中：

- `customer_info` 和 `risk_result` 可能需要提供给模型。
- `retry_count` 通常由运行程序管理。
- `approval_status` 需要由可信的审批系统更新。
- `status` 用来确定业务流程下一步应该如何执行。

不能因为模型能够输出一个新的 State，就让它不受约束地改变所有字段。

例如，模型不能自行将 `approval_status` 修改为 `approved`，来绕过人工审批。

#### 对话历史、工作记忆与任务状态的区别

| 概念              | 主要作用        | 内容形式       |
| --------------- | ----------- | ---------- |
| Message History | 记录发生过什么     | 消息序列       |
| Working Memory  | 记录当前需要知道什么  | 事实、计划、中间发现 |
| Agent State     | 记录任务运行到什么位置 | 结构化字段      |
| Context         | 本次推理提供给模型什么 | 实际模型输入     |

它们可以存在包含和重叠关系，并不需要物理上建立四套独立的存储系统。

但在设计上，需要明确它们的不同职责。

### 10.7 Checkpoint：检查点与断点恢复

Checkpoint（检查点）主要解决任务运行过程中的持久化与恢复问题。

假设企业的订单审核工作流需要经过销售、财务和风控三个环节。

其中财务审核已经完成，当前正在等待人工确认。

如果此时程序重启，或者用户第二天才回来进行审批，我们希望系统能够从正确的位置继续执行，而不是从头执行全部任务。

![图 5–4–05：检查点支持长时间任务暂停、恢复与容错](svg/5-4-05.svg)

*图 5–4–05：检查点支持长时间任务暂停、恢复与容错*

一个 Checkpoint 通常需要保存或关联：

- Thread 标识。
- 当前状态快照。
- 已完成的节点。
- 后续待执行的节点。
- 中断和恢复信息。
- 状态版本。
- 相关的任务元数据。

这里需要特别注意：

**Checkpoint 不等于业务事务，也不能天然保证外部操作只执行一次。**

如果某个工具已经成功创建订单，但程序还未来得及记录执行成功就发生故障，那么恢复任务时可能产生重复创建的问题。

因此仍然需要：

- Idempotency Key（幂等键）。
- 外部操作结果查询。
- 事务和状态一致性控制。
- 必要的失败补偿机制。

#### 10.7.1 LangGraph 中的短期记忆与状态持久化

这部分可以直接关联我们之前研究的销售订单与财务多智能体项目。

LangGraph 提供了两种互补的持久化能力：Checkpointer 保存线程内的图状态，而 Store 用于应用自定义的跨线程记忆。

> 参考来源：[LangChain Memory Overview](https://docs.langchain.com/oss/python/concepts/memory)

下面是一个简化的 LangGraph 示例。

```python
from langgraph.graph import StateGraph, MessagesState
from langgraph.graph import START, END
from langgraph.checkpoint.memory import InMemorySaver
from langchain.chat_models import init_chat_model

model = init_chat_model("openai:gpt-4.1-mini")

def call_model(state: MessagesState):
    result = model.invoke(state["messages"])
    return {"messages": [result]}

builder = StateGraph(MessagesState)

builder.add_node("assistant", call_model)
builder.add_edge(START, "assistant")
builder.add_edge("assistant", END)

graph = builder.compile(
    checkpointer=InMemorySaver()
)
```

第一次执行：

```python
config = {
    "configurable": {
        "thread_id": "sales-thread-001"
    }
}

graph.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "我主要负责教育行业销售"
            }
        ]
    },
    config=config
)
```

第二次执行：

```python
graph.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "我主要负责哪个行业？"
            }
        ]
    },
    config=config
)
```

这两次执行使用了相同的 `thread_id`，因此可以通过 Checkpointer 延续同一个线程的状态。

但这里使用的 `InMemorySaver` 是内存实现，进程退出后不会保留状态。

在生产环境中，则可以根据业务情况使用持久化 Checkpointer，例如基于 PostgreSQL 或 Redis 的实现。

### 10.8 如何解决上下文不断膨胀的问题？

一个 Agent 每次调用模型、执行工具、获取结果，都会产生新的信息。

如果没有上下文管理机制，任务执行得越久，模型输入就越长。

假设一个简化的 Agent：

- 初始上下文为 4,000 Token。
- 每次循环新增 2,000 Token。
- 不进行任何裁剪或摘要。
- 每次又将此前全部上下文传给模型。

那么运行 30 轮后，单轮上下文可能增长至 64,000 Token。

而 30 轮累计输入将达到约 990,000 Token（假定新增信息在每轮结束后进入下一轮输入）。

这就是为什么长时间运行的 Agent 不仅需要 Agent Loop，还需要 Context Manager（上下文管理器）。

#### 常见的六种上下文管理策略

| 策略                       | 核心机制              | 优点      | 局限性        |
| ------------------------ | ----------------- | ------- | ---------- |
| Sliding Window 滑动窗口      | 保留最近若干消息          | 简单、低成本  | 可能丢失早期关键信息 |
| Trimming 裁剪              | 按 Token 预算删除部分消息  | 精确控制长度  | 需要合理的删除策略  |
| Summarization 摘要         | 将历史消息压缩为摘要        | 保留历史脉络  | 可能丢失细节     |
| Selective Retrieval 按需检索 | 召回与当前任务有关的历史      | 减少无关信息  | 依赖检索质量     |
| Externalization 外部化      | 大型结果存为文件或外部对象     | 降低上下文占用 | 需要二次读取     |
| Context Isolation 上下文隔离  | 不同子 Agent 使用独立上下文 | 降低任务间干扰 | 增加协作和汇总成本  |

#### 不同策略下的上下文增长趋势

不进行管理

固定窗口

周期性压缩

![图 5–4–06：不同上下文管理策略的模拟趋势。非实测性能数据。](svg/5-4-06.svg)

*图 5–4–06：不同上下文管理策略的模拟趋势。非实测性能数据。*

在复杂 Coding Agent 中，可以进一步将任务计划、架构决策、未完成事项保存在独立文件中，例如：

```text
project/
├── AGENTS.md
├── PLAN.md
├── NOTES.md
├── PROGRESS.md
├── artifacts/
└── logs/
```

这样，即使模型上下文发生压缩，仍然能够通过重新读取项目文件恢复关键工作信息。

Anthropic 在其上下文工程研究中也介绍了上下文压缩、结构化笔记以及子智能体上下文隔离等长任务处理方式。

> 参考来源：[LangChain Memory Overview](https://docs.langchain.com/oss/python/concepts/memory)

### 10.9 Context Engineering：上下文工程

Prompt Engineering（提示词工程）主要研究如何设计模型指令。

Context Engineering（上下文工程）则研究：

**在正确的时间，将正确的信息，以正确的形式，提供给正确的模型或智能体。**

它包括但不限于提示词设计。

![图 5–4–07：上下文工程的动态装配架构](svg/5-4-07.svg)

*图 5–4–07：上下文工程的动态装配架构*

一个通用的上下文装配过程，可以抽象为以下伪代码：

```python
def build_context(request, state, user, token_budget):

    policies = load_system_policies(user)

    recent_messages = load_recent_messages(
        thread_id=state["thread_id"]
    )

    memories = retrieve_memories(
        query=request,
        user_id=user["id"]
    )

    knowledge = retrieve_knowledge(
        query=request,
        permissions=user["permissions"]
    )

    tools = select_relevant_tools(request)

    skills = select_relevant_skills(request)

    context = assemble_context(
        policies=policies,
        current_request=request,
        history=recent_messages,
        state=state,
        memories=memories,
        knowledge=knowledge,
        tools=tools,
        skills=skills
    )

    return optimize_context(
        context,
        token_budget=token_budget
    )
```

这里有三个尤其重要的原则：

1. **不是所有已存储的记忆都需要进入上下文。**
2. **不是所有进入上下文的数据都具有指令权限。**
3. **上下文压缩不应该删除当前任务必须遵守的约束。**

因此，Context Engineering 实际上是连接知识、记忆、工具、Skills 和模型推理的一项基础工程能力。

## 第11章：长期记忆的分类与设计

如果说短期记忆解决的是 Agent 如何完成当前任务，那么长期记忆解决的就是：

**Agent 如何利用过去积累的信息，更好地完成未来的任务。**

我们可以将 AI 应用从一个无状态的问答工具，逐步演进为具备跨任务连续性的智能系统。

但是，长期记忆的建设并不是把用户的所有聊天记录保存到向量数据库。

它本质上是一套信息筛选、知识抽取、持久化、检索、更新与治理机制。

### 11.1 到底什么是长期记忆？

长期记忆（Long-term Memory）指的是能够超越当前任务或会话生命周期，并被后续任务重新使用的信息。

判断某一项信息是否属于长期记忆，主要看三个维度：

- **作用范围**：是否需要跨越当前 Thread。
- **生命周期**：是否需要在未来持续使用。
- **复用价值**：是否能够改善未来的任务执行。

例如，用户今天要求生成一篇关于 AI 外呼的文章。

其中的信息可以分别进行处理：

| 信息                        | 是否适合跨会话记忆         |
| ------------------------- | ----------------- |
| 当前文章标题                    | 通常不需要，保留在项目记录     |
| 本次文章的临时草稿                 | 保留为项目产物           |
| 用户长期使用的品牌配色               | 适合                |
| 用户偏好 Markdown 和 HTML 双份输出 | 适合                |
| 某一次失败的文章审核记录              | 可以作为情景记忆          |
| 经过验证的文章生产流程               | 可以沉淀为程序性记忆或 Skill |
| 企业当前产品价格                  | 应从权威业务系统获取        |

短期与长期，是从信息的使用范围与生命周期进行划分的。

例如，一个持续数月的工程任务的 State 依然可能是任务级短期记忆；而一项今天刚刚确认、以后所有任务都会使用的品牌偏好，则可以立即成为长期记忆。

**保存时间很长，不等于长期记忆；保存时间很短，也不一定意味着短期记忆。**

### 11.2 长期记忆的三种典型分类

在智能体记忆工程中，我们可以借鉴认知科学中的三种记忆分类：

- Semantic Memory（语义记忆）。
- Episodic Memory（情景记忆）。
- Procedural Memory（程序性记忆）。

这是一种有用的工程分类方法，而不是所有 AI 系统都必须遵守的统一实现标准。LangChain 的记忆概念指南也采用了类似的分类。

> 参考来源：[LangChain Memory Overview](https://docs.langchain.com/oss/python/concepts/memory)

![图 5–4–08：长期记忆的三种典型语义类型](svg/5-4-08.svg)

*图 5–4–08：长期记忆的三种典型语义类型*

#### 11.2.1 Semantic Memory：语义记忆

语义记忆主要保存已经获得的事实、属性、概念和偏好。

例如：

- 用户主要从事 AI 应用开发。
- 用户关注教育行业。
- 用户偏好 TypeScript。
- 用户的品牌名称是风柳骑士。
- 某个企业的项目采用 PostgreSQL。
- 某个客户偏好线上沟通。

语义记忆通常具有相对明确的结构。

例如：

```json
{
  "memory_type": "semantic",
  "subject_id": "user_001",
  "key": "preferred_output_format",
  "value": {
    "formats": ["markdown", "html"],
    "include_illustrations": true
  },
  "source": "user_explicit",
  "status": "confirmed",
  "version": 1
}
```

对于明确的用户属性、业务偏好、配置项等信息，我更倾向于采用结构化存储。

因为这些信息往往需要：

- 精确读取。
- 精确更新。
- 多版本管理。
- 冲突处理。
- 权限过滤。

没有必要把所有这些内容都转化为向量。

#### 11.2.2 Episodic Memory：情景记忆

情景记忆主要保存过去发生过的事件、任务经历、成功案例和失败案例。

例如，在 GEO 内容生产过程中，某次文章审核没有通过。

系统可以保留以下信息：

```json
{
  "memory_type": "episodic",
  "task_type": "geo_content_production",
  "context": {
    "industry": "adult_education",
    "platform": "zhihu"
  },
  "action": "生成行业知识文章",
  "result": "review_failed",
  "feedback": "文章缺少可信数据来源",
  "lesson": "发布前需要检查关键事实与证据",
  "artifact_ref": "reviews/task-001.json",
  "observed_at": "2026-12-27"
}
```

这样的记忆可以帮助未来的 Agent：

- 检索相似的历史任务。
- 参考之前采取过的解决方案。
- 避免重复犯同样的错误。
- 发现过去有效的任务执行模式。

但有一个边界需要明确：

**某一次任务的成功，不代表形成了一条普遍有效的业务规则。**

例如，某篇文章使用某种标题获得了较高的点击率，也可能受到平台推荐、发布时间、受众特征等因素影响。

因此，情景记忆首先是记录经验，而不是自动生成绝对正确的规律。

#### 11.2.3 Procedural Memory：程序性记忆

程序性记忆主要保存如何完成任务的方法、规则与经验。

例如：

- 如何进行销售客户分析。
- 如何进行项目代码审查。
- 如何进行 GEO 关键词生产。
- 如何生成符合企业视觉规范的知识图表。
- 如何对文章进行发布前审核。

这部分就能够与我们下一部分即将研究的 Skills 形成非常紧密的联系。

程序性记忆不一定只有一种实现形式。

| 实现形式          | 适用情况              |
| ------------- | ----------------- |
| System Prompt | 所有相关任务必须遵守的基本行为规范 |
| SKILL.md      | 可按需加载的任务知识与操作方法   |
| Workflow      | 路径必须稳定、可控的业务流程    |
| Script        | 可以明确用代码完成的确定性逻辑   |
| Rule Engine   | 必须严格执行的业务规则       |
| SOP 文档        | 需要人工阅读、维护与协作的操作规范 |

例如，我们之前研究的风柳骑士知识可视化 Skill，本质上就是将经过明确确认的设计规范与工作方法，沉淀为一种具有程序性记忆特征的能力资产。

但 **Procedural Memory 与 Skills 不是完全等价的概念**。

前者是一种信息类型，后者是一种可以组织和封装任务执行能力的工程方式。

### 11.3 长期记忆是如何形成的？

在设计一个长期运行的 Agent 系统时，我们必须解决两个方向的问题：

- 如何将值得记忆的信息保存下来。
- 如何在未来恰当的时机重新读取这些信息。

由此形成完整的 Memory Lifecycle（记忆生命周期）。

![图 5–4–09：长期记忆从信息产生到更新、遗忘的完整生命周期](svg/5-4-09.svg)

*图 5–4–09：长期记忆从信息产生到更新、遗忘的完整生命周期*

长期记忆系统的核心不是单纯的数据库 CRUD（增删改查），而是如何对信息进行有效的生命周期管理。

### 11.4 Memory Write：记忆写入机制

#### 11.4.1 不是所有信息都值得保存

假设用户与 Agent 进行了 100 次对话。

如果系统将所有对话直接放入一个所谓的长期记忆向量库，可能会出现以下问题：

- 同一事实被重复记录。
- 临时需求被误认为长期偏好。
- 错误的模型推断被当成事实。
- 已失效的信息持续被召回。
- 大量无关内容降低检索质量。
- 敏感信息被不必要地长期保存。

因此，记忆写入之前应该存在一个 Memory Extraction（记忆抽取）和 Memory Policy（记忆策略）过程。

我们可以为不同类型的信息定义写入策略。

| 信息来源        | 写入建议           |
| ----------- | -------------- |
| 用户明确要求记住的信息 | 按权限和敏感性检查后写入   |
| 用户明确确认的长期偏好 | 可以直接形成结构化记忆    |
| 系统推断出的用户偏好  | 暂存为候选记忆，避免当作事实 |
| 单次任务的临时要求   | 保留在任务状态        |
| 已验证的业务执行结果  | 保存为事件或情景记忆     |
| 多次验证有效的任务方法 | 进入待审核的程序性记忆    |
| 密码、密钥等凭证    | 不进入普通记忆系统      |
| 未经验证的模型生成内容 | 不直接提升为可信事实     |

#### 11.4.2 自动记忆与人工确认记忆

我们可以将记忆的可信状态设计成四类：

- Candidate：候选记忆。
- Confirmed：已确认记忆。
- Superseded：已经被新版本替换。
- Revoked：已撤销或不可再使用。

![图 5–4–10：自动记忆写入与人工确认策略](svg/5-4-10.svg)

*图 5–4–10：自动记忆写入与人工确认策略*

#### 11.4.3 同步写入与异步写入

长期记忆通常有两种写入时机。

| 模式               | 运行方式             | 适用场景               |
| ---------------- | ---------------- | ------------------ |
| 同步写入（Hot Path）   | 在当前任务执行过程中完成记忆写入 | 用户明确设置偏好、要求立即记住的信息 |
| 异步写入（Background） | 在任务结束后抽取、整理和更新记忆 | 历史经验分析、会话总结、行为模式发现 |

同步写入能够使新的记忆立即生效，但会增加当前任务的延迟。

异步写入不会明显阻塞当前任务，却存在数据延迟和后台任务可靠性问题。

在真实应用中，两种方式往往需要结合使用。

### 11.5 如何设计长期记忆的数据结构？

我认为建立长期记忆系统时，应该尽量先定义统一的 Memory Schema（记忆数据模型），而不是先决定使用哪个向量数据库。

例如：

```typescript
type MemoryType =
  | "semantic"
  | "episodic"
  | "procedural";

type MemoryScope =
  | "user"
  | "project"
  | "organization"
  | "agent";

type MemoryStatus =
  | "candidate"
  | "confirmed"
  | "superseded"
  | "revoked";

interface MemoryRecord {
  memory_id: string;

  tenant_id: string;
  scope: MemoryScope;
  scope_id: string;

  type: MemoryType;
  key?: string;
  content: Record<string, unknown>;

  source_type: string;
  source_ref: string;

  confidence?: number;
  status: MemoryStatus;

  created_at: string;
  updated_at: string;
  valid_from?: string;
  valid_until?: string;
  expires_at?: string;

  version: number;
  supersedes?: string;

  tags: string[];
}
```

这几个字段尤其重要。

| 字段                       | 解决的问题              |
| ------------------------ | ------------------ |
| tenant_id                | 企业租户之间的数据隔离        |
| scope / scope_id         | 记忆属于哪个用户、项目或组织     |
| type                     | 记忆的语义分类            |
| source_ref               | 记忆的依据和来源           |
| status                   | 是否已经确认、失效或撤销       |
| confidence               | 对抽取或推断结果的置信估计      |
| valid_from / valid_until | 信息在业务上什么时候有效       |
| expires_at               | 系统什么时候不再继续使用或保留该记忆 |
| version                  | 记忆的版本管理            |
| supersedes               | 新旧记忆之间的替代关系        |

其中置信度不能简单地依赖大模型自己生成一个 0.95 或者 0.99 的数值，就认为数据已经可信。

真正可靠的置信判断需要结合信息来源、验证规则、业务反馈，以及必要的校准机制。

### 11.6 Memory Update：记忆更新与冲突处理

长期记忆系统必须认识到，过去正确的信息在今天可能已经失效。

例如，某个用户之前明确表示：

> 我的知识图表主要采用蓝色和灰色。

之后又明确表示：

> 将品牌配色统一为暖纸白、深墨蓝、焦橙和石墨灰。

如果系统只是持续向向量数据库追加信息，未来可能同时召回两个不同版本的视觉规范。

这就会形成 Memory Conflict（记忆冲突）。

![图 5–4–11：长期记忆的版本更新与冲突治理](svg/5-4-11.svg)

*图 5–4–11：长期记忆的版本更新与冲突治理*

#### 不同类型记忆的更新方式

| 记忆类型  | 推荐更新方式           |
| ----- | ---------------- |
| 个人偏好  | 按语义键更新，保留必要版本    |
| 历史事件  | 通常追加事件，并通过纠错记录修正 |
| 业务事实  | 根据有效时间和权威数据源判断   |
| 程序性规则 | 版本化管理，审核后发布      |
| 未确认推断 | 允许被更可信的证据替换或撤销   |

冲突处理可以根据以下因素进行判断：

1. 信息来源是否具有权威性。
2. 信息是否经过用户或业务人员确认。
3. 新旧信息是否描述同一对象和属性。
4. 新信息是否真的改变了旧事实。
5. 哪一个版本在当前时间有效。
6. 发生冲突时是否需要人工确认。

尤其在企业环境中，Agent 的记忆不能覆盖企业权威系统中的业务事实。

例如，历史记忆中保存的客户信用额度是 10 万元，但财务系统当前返回的是 5 万元，那么涉及当前订单审批时，必须以经过授权查询的最新财务数据为准。

### 11.7 Memory Retrieval：记忆检索与排序

记忆检索与普通 RAG 检索有相似之处。

但普通知识检索通常关注问题与文档之间的相关性，而记忆检索还需要关注记忆属于谁、是否仍然有效、是否经过确认等因素。

#### 11.7.1 记忆召回的六个步骤

01

**明确当前任务**

识别任务目标、业务对象与所需信息类型

02

**身份与作用域过滤**

限定租户、用户、项目及访问权限

03

**有效性过滤**

排除已失效、已撤销、过期或不允许使用的记忆

04

**候选记忆检索**

使用精确查询、关键词检索、向量检索或组合检索

05

**相关性排序与去重**

综合相关程度、时效性、可信度和业务价值

06

**上下文注入**

受 Token 预算约束，只使用当前任务需要的记忆

*图 5-4-12：带作用域和有效性约束的记忆召回流程*

#### 11.7.2 如何进行记忆相关性排序

我们可以定义一个简化的记忆评分模型：

$$
Score(m,q)= w_sS+w_rR+w_cC+w_iI
$$

其中：

- \\(S\\)：Semantic Relevance，语义相关性。
- \\(R\\)：Recency，时间新鲜度。
- \\(C\\)：Confidence，可信程度。
- \\(I\\)：Importance，重要程度。
- \\(w\\)：各个评分维度的权重。

时间新鲜度还可以采用指数衰减方式计算：

$$
R(t)=2^{-\frac{\Delta t}{h}}
$$

其中 \\(h\\) 表示时间半衰期。

但这个公式只是设计示例，并不是所有记忆都应该随时间衰减。

例如，企业已经确认的固定品牌配色，不应该因为保存了三个月，就自动降低使用优先级。

### 记忆相关性排序模拟（图 5-4-13）

> 交互版见 [FDE-05-P4.html#tool-mem-rank](./FDE-05-P4.html#tool-mem-rank)

对于不同的任务，可以采用不同的召回策略。

比如：

- 用户画像查询：优先精确匹配。
- 类似历史案例：优先向量或混合检索。
- 项目当前配置：优先查找最新有效版本。
- 历史执行记录：优先按业务对象与时间过滤。
- 程序性记忆：优先匹配适用任务和技能版本。

并不存在一种适合所有 Memory 的通用检索算法。

### 11.8 Memory Forgetting：记忆遗忘机制

人类的记忆会随着时间发生变化，AI 应用中的外部记忆同样需要被更新、遗忘和清理。

不然系统的运行时间越长，累积的无效记忆就可能越多。

常见的记忆遗忘方式包括：

| 方式        | 原理                |
| --------- | ----------------- |
| TTL（生存时间） | 到期后自动失效或清理        |
| 时间衰减      | 降低过旧信息的召回优先级      |
| 版本替换      | 不再默认读取已经被新版本替换的信息 |
| 主动撤销      | 用户或管理员明确要求不再使用    |
| 低价值归档     | 将不常用的历史记忆转移到冷存储   |
| 定期合并      | 对重复、冗余的记忆进行整理     |

例如：

一个智能销售助手可以采用如下策略。

| 记忆内容          | 生命周期设计示例      |
| ------------- | ------------- |
| 当前沟通状态        | 当前任务结束后归档     |
| 临时沟通偏好        | 根据业务定义设置有效期   |
| 客户明确确认的长期沟通偏好 | 保留至更新、撤销或规定期限 |
| 历史跟进记录        | 根据企业数据保留制度管理  |
| 已失效的优惠活动      | 到期后停止作为当前政策召回 |
| 已撤销的客户授权      | 立即禁止继续使用对应能力  |

这里还要区分**遗忘与物理删除**。

降低召回优先级、设置过期状态，并没有真正从系统中删除数据。

真正的删除还可能需要处理：

- 原始记忆记录。
- 向量索引。
- 检索缓存。
- 已生成的摘要。
- 相关的状态快照。
- 备份与审计保留机制。

具体保存期限需要根据相应业务规则、用户授权及企业的数据治理要求确定。

### 11.9 用户级、会话级、项目级与组织级记忆隔离

在个人 AI 助手中，我们通常只关注一个用户的记忆。

但在企业 AI 应用中，一个系统可能同时服务多个租户、多个部门、多个项目，以及多个 Agent。

因此，必须为不同记忆设置命名空间与访问范围。

![图 5–4–14：企业 Memory 的多级作用域与隔离设计](svg/5-4-14.svg)

*图 5–4–14：企业 Memory 的多级作用域与隔离设计*

命名空间可以采用类似的结构：

```text
tenant/education-a/organization

tenant/education-a/project/enrollment

tenant/education-a/user/user-001

tenant/education-a/agent/sales-agent

tenant/education-a/thread/task-001
```

需要注意，这仅仅是数据组织方式。

**命名空间本身不等于权限控制。**

在实际开发中，读取记忆时还必须验证：

- 当前用户经过认证的身份。
- 所属租户。
- 相关项目的访问权限。
- 数据访问角色。
- 对应记忆的敏感级别。

这些权限应由可信程序进行强制校验，而不是依赖大模型自行判断。

特别是在 Multi-Agent 场景中，风控 Agent 可以访问的内部风控数据，并不意味着销售 Agent 就可以通过共享记忆读取。

### 11.10 长期记忆与 RAG 到底有什么区别？

这是实际项目中非常容易混淆的一个知识点。

因为 RAG 和 Memory 都可能使用：

- 文档数据库。
- 向量数据库。
- Embedding。
- 关键词检索。
- 混合检索。
- Rerank。

但它们的设计目的并不相同。

| 对比维度   | RAG            | Long-term Memory |
| ------ | -------------- | ---------------- |
| 核心目的   | 为当前任务提供外部知识证据  | 利用历史信息改善后续任务     |
| 典型数据来源 | 企业文档、知识库、外部资料  | 历史交互、用户偏好、任务经验   |
| 内容产生方式 | 文件导入、数据同步、知识治理 | 任务运行中抽取、确认和沉淀    |
| 更新方式   | 知识库更新和索引同步     | 动态写入、纠错、冲突处理     |
| 作用范围   | 企业、部门或知识领域     | 用户、项目、组织或 Agent  |
| 主要检索维度 | 知识相关性、权限、文档版本  | 相关性、时效性、作用域、可信度  |
| 典型问题   | 企业的退款政策是什么？    | 用户上次为什么申请了退款？    |
| 工程重点   | 知识覆盖与证据准确性     | 个性化、连续性和记忆治理     |

![图 5–4–15：RAG 与长期记忆在同一 Agent 架构中的分工](svg/5-4-15.svg)

*图 5–4–15：RAG 与长期记忆在同一 Agent 架构中的分工*

例如，在一个智能销售助手中：

用户问：

> 给客户王先生推荐一门合适的课程。

系统可能需要同时获取：

- RAG：企业当前课程的介绍、教学特色。
- Memory：客户过去表达的需求与偏好。
- CRM API：客户当前订单和报名状态。
- Skills：课程推荐的业务方法。
- Agent State：当前推荐任务的执行进度。

它们最终共同组成模型当前推理所需的上下文。

因此，**RAG 和 Memory 可以共享检索基础设施，但不是相互替代的应用能力。**

### 11.11 Redis、PostgreSQL、向量数据库到底应该怎么选？

存储介质应该由数据结构、访问方式、一致性要求和生命周期决定，而不是按照记忆名称进行机械划分。

| 存储方式                 | 适合保存的信息            | 主要特点               |
| -------------------- | ------------------ | ------------------ |
| 进程内存                 | 临时任务上下文            | 访问快，进程退出即丢失        |
| Redis                | 活跃任务状态、缓存、临时会话     | 低延迟，支持有效期；持久性取决于配置 |
| PostgreSQL           | 结构化记忆、任务元数据、版本记录   | 强事务能力、结构化查询        |
| MongoDB 等文档数据库       | 灵活的记忆记录、复杂 JSON 文档 | 数据结构灵活             |
| pgvector             | 与关系数据结合的向量检索       | 便于统一数据和检索管理        |
| Qdrant、Milvus 等向量数据库 | 大量非结构化记忆的相似度检索     | 面向向量搜索             |
| 对象存储                 | 大型工具结果、原始录音、历史报告   | 适合大体积存储            |
| Markdown / Git       | 项目约定、操作方法、Skills   | 易阅读、易维护、易进行版本管理    |
| 图数据库                 | 复杂实体关系和历史关联        | 支持关系遍历             |

对于中小型企业应用，我建议优先评估 PostgreSQL + pgvector，再根据实际的低延迟状态处理需求考虑 Redis。

不需要在系统初期就部署多个数据库和分布式记忆服务。

### 11.12 LangGraph 中如何实现跨线程长期记忆？

我们可以使用 LangGraph 的 Store 来保存不同线程之间能够共享的应用数据。

下面是一个最小的教学示例。

```python
from langgraph.store.memory import InMemoryStore

store = InMemoryStore()

namespace = (
    "tenant_001",
    "user_001",
    "preferences"
)

store.put(
    namespace,
    "preferred_language",
    {
        "value": "zh-CN",
        "source": "user_explicit",
        "status": "confirmed"
    }
)

memory = store.get(
    namespace,
    "preferred_language"
)

print(memory.value)
```

当同一个用户在未来开启新的 Thread 时，只要经过身份校验后访问相同的 Namespace，就可以读取之前保存的偏好。

将 Checkpointer 和 Store 组合之后：

```python
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore

checkpointer = InMemorySaver()
store = InMemoryStore()

graph = builder.compile(
    checkpointer=checkpointer,
    store=store
)
```

这就形成了两个不同的状态边界。

![图 5–4–16：LangGraph Checkpointer 与 Store 的双重持久化机制](svg/5-4-16.svg)

*图 5–4–16：LangGraph Checkpointer 与 Store 的双重持久化机制*

| 组件              | 用途              |
| --------------- | --------------- |
| Checkpointer    | 维护任务执行状态和断点恢复   |
| Store           | 保存可跨任务使用的应用定义数据 |
| Context Manager | 在每次模型调用前选择必要信息  |
| Memory Policy   | 控制哪些记忆允许读写和更新   |

这里的内存存储实现仅适合最小示例与开发测试。在需要跨进程和跨服务运行时，应替换为满足持久性要求的实际存储实现。

## 第12章：不同业务场景下的 Memory 设计

前面两章已经讲解了短期记忆、长期记忆、上下文工程、检查点、记忆生命周期以及存储选型。

但是，我认为真正理解 Memory，还需要将它放在不同的业务场景中进行研究。

因为一个销售 Agent、一个 Coding Agent 和一个教育 AI 助手，它们对记忆的需求实际上差别非常大。

我们不能设计一套统一的 Memory 结构，然后将其机械地应用到所有业务场景。

### 12.1 六种典型业务场景的记忆设计总览

![图 5–4–17：六种典型 AI 业务场景的记忆需求对比](svg/5-4-17.svg)

*图 5–4–17：六种典型 AI 业务场景的记忆需求对比*

下面分别进行分析。

### 12.2 智能客服 Agent 的 Memory 设计

智能客服对于记忆的核心需求，是保持服务过程的连续性，以及减少用户重复描述问题的成本。

例如，一个用户昨天申请退款，但因为需要补充订单信息，最终没有处理完成。

今天再次打开客服系统时，应该能够继续处理之前的退款问题，而不是让用户重新说明全部情况。

#### 短期记忆设计

| 信息     | 用途           |
| ------ | ------------ |
| 当前会话内容 | 理解用户正在咨询的问题  |
| 当前订单编号 | 确定服务对象       |
| 当前服务意图 | 确定退款、投诉或咨询   |
| 工具调用结果 | 保存订单查询等中间信息  |
| 工单处理进度 | 确定下一步操作      |
| 人工接管状态 | 防止机器人和人工重复处理 |

```json
{
  "thread_id": "support_001",
  "customer_id": "C1001",
  "current_ticket": "T202601",
  "intent": "refund",
  "status": "waiting_customer",
  "completed_steps": [
    "identify_customer",
    "query_order"
  ],
  "pending_steps": [
    "confirm_refund_reason",
    "check_refund_policy"
  ]
}
```

#### 长期记忆设计

- 历史工单和服务经历。
- 用户主动确认的沟通偏好。
- 已解决问题及处理结果。
- 重复出现的服务问题。
- 经验证的历史处理经验。

#### 推荐架构

![图 5–4–18：智能客服 Agent 的记忆与业务系统协同架构](svg/5-4-18.svg)

*图 5–4–18：智能客服 Agent 的记忆与业务系统协同架构*

#### 存储与检索策略

| 模块          | 建议实现                    |
| ----------- | ----------------------- |
| 活跃会话状态      | Redis 或持久化 Checkpointer |
| 正式工单记录      | 工单系统、关系数据库              |
| 用户服务偏好      | 结构化长期记忆                 |
| 历史类似问题      | 关键词与向量混合检索              |
| 当前服务政策      | RAG 读取有效版本              |
| 实时订单金额与退款状态 | 工单系统或订单 API             |

这里非常重要的一点是，历史工单应该以业务系统为主要数据来源，而不是再由大模型生成一套独立事实记录。

Memory 可以保存工单引用、历史摘要和服务偏好，但不应代替权威业务系统。

### 12.3 教育 AI 助手的 Memory 设计

教育行业对于记忆的需求，与普通客服有很大的区别。

智能客服主要希望解决当前问题。

而教育 AI 助手需要理解学生在较长时间内的学习过程。

例如：

- 学生掌握了哪些知识点？
- 哪些知识点经常出现错误？
- 学生过去使用过哪些解题方法？
- 哪种讲解方式更容易被理解？
- 哪些知识点需要进行复习？

如果每次教学都从零开始，就很难形成真正的个性化学习体验。

#### 短期记忆设计

- 当前学习课程。
- 当前知识点。
- 当前题目。
- 学生本次提交的答案。
- 本次错误原因。
- 当前讲解进度。
- 已经给予的提示。

#### 长期记忆设计

教育 AI 中的长期记忆，应该重点关注学生的学习状态，而不是简单的历史对话。

可以按照知识点建立长期学习画像。

```json
{
  "learner_id": "student_001",
  "knowledge_point_id": "linear_equation",
  "mastery_estimate": 0.65,
  "attempt_count": 12,
  "correct_count": 8,
  "common_errors": [
    "移项时忘记改变符号"
  ],
  "evidence_refs": [
    "exercise_record_011",
    "exercise_record_012"
  ],
  "last_practiced_at": "2026-12-27",
  "assessment_version": 2
}
```

这里的 `mastery_estimate` 是示例字段，需要由明确的学习评估算法和有效证据生成，不能直接把答题正确率或大模型主观判断等同于学生真实的知识掌握程度。

#### 教育场景中的三类长期记忆

| 类型    | 内容               |
| ----- | ---------------- |
| 语义记忆  | 学习目标、经过确认的讲解偏好   |
| 情景记忆  | 历史答题记录、错题经历、辅导反馈 |
| 程序性记忆 | 经过验证的教学策略与讲解方法   |

![图 5–4–19：基于学习记录、知识语义与当前任务状态的教育 AI 架构](svg/5-4-19.svg)

*图 5–4–19：基于学习记录、知识语义与当前任务状态的教育 AI 架构*

#### 数据库与检索设计

| 数据       | 建议实现              |
| -------- | ----------------- |
| 学生知识掌握记录 | PostgreSQL 等关系数据库 |
| 原始答题记录   | 学习记录系统或事件表        |
| 知识点关系    | Ontology 或图结构     |
| 历史错题     | 结构化过滤 + 相似题检索     |
| 当前教学状态   | Thread State      |
| 教学方法     | Skills、规则、教学资源    |

教育场景中，尤其不应该直接根据一次回答，就给学生形成永久性、负面的能力标签。

学生的学习状态应该能够随新证据动态调整，并根据需要提供纠正、更新和人工复核机制。

针对学生个人数据，还需要严格控制收集范围和访问权限。

### 12.4 销售 Agent 的 Memory 设计

这是与我们之前研究的 AI 外呼、智能获客、CRM 销售协同非常相关的一个场景。

一个销售 Agent 可能需要在持续数周甚至数月的销售过程中，与同一个客户进行多次交互。

因此，长期记忆的核心是维持客户沟通的连续性，并辅助后续销售决策。

#### 短期记忆设计

- 当前客户。
- 当前通话或交流内容。
- 本次意向判断。
- 当前跟进任务。
- 已经调用的 CRM 工具。
- 本次预约的执行状态。
- 是否需要人工接管。

#### 长期记忆设计

- 客户历史需求。
- 经确认的产品偏好。
- 历史沟通时间和结果。
- 曾经提出的异议。
- 已承诺的服务内容。
- 有效的跟进方式。
- 历史成交或流失经历。

这里建议区分三类数据。

| 数据类型   | 示例             | 权威来源        |
| ------ | -------------- | ----------- |
| 客户事实   | 客户身份、联系方式、账户信息 | CRM         |
| 客户历史记忆 | 历史沟通中的需求与偏好    | 沟通记录及经确认的记忆 |
| 当前预测结果 | 当前转化概率、跟进优先级   | 决策模型的最新计算结果 |

例如：

客户三个月之前具有较高意向，并不代表他现在仍然具有较高意向。

历史意向可以作为预测特征或参考信息，但应该基于新的业务数据进行重新评估。

#### 销售意向的记忆更新示例

![图 5–4–20：销售 Agent 中的历史情景记忆与当前意向判断](svg/5-4-20.svg)

*图 5–4–20：销售 Agent 中的历史情景记忆与当前意向判断*

#### 与我们之前研究的 AI 外呼系统结合

一个完整的信息处理流程可以是：

```text
外呼通话
    ↓
ASR 语音转写
    ↓
LLM 抽取客户需求与历史沟通事实
    ↓
记忆写入策略判断
    ↓
CRM 跟进记录 / 客户长期记忆
    ↓
下次外呼前读取相关信息
    ↓
生成个性化跟进建议
```

如果涉及实际销售外呼，还应考虑用户明确表达的不再联系要求，并由业务系统强制执行，而不能仅将其作为模型可以选择忽略的普通记忆。

### 12.5 Coding Agent 的 Memory 设计

Coding Agent 是我们研究 Memory、Skills 和 Harness 时非常值得参考的场景。

一个复杂的软件项目，可能需要持续开发数天、数周甚至数月。

仅仅依靠聊天历史，很难保证 Coding Agent 长期稳定地参与开发。

#### 短期记忆设计

- 当前修改的文件。
- 当前任务目标。
- 代码执行结果。
- 测试失败详情。
- 当前开发计划。
- 已完成和未完成的任务。
- 调用工具返回的中间结果。

#### 长期记忆设计

- 项目目录结构。
- 团队开发规范。
- 技术栈与框架约定。
- 架构决策记录。
- 历史 Bug 的解决方案。
- 用户明确提出的代码风格要求。
- 经过验证的工程操作方法。

这里最值得研究的一个问题是：

**Coding Agent 的长期记忆，不一定需要专门的记忆数据库。**

对于代码工程而言，Git 仓库本身就可以承载大量长期有效的信息。

### 项目级记忆组织示例

enterprise-agent/

AGENTS.md

项目约束、开发规范

ARCHITECTURE.md

项目架构与模块边界

docs/adr/

架构决策记录及历史版本

skills/

可复用的程序性记忆

PLAN.md

阶段任务计划

PROGRESS.md

当前进度与恢复信息

tests/

经过验证的行为约束

artifacts/

运行结果与外部化产物

*图 5-4-21：Coding Agent 的文件化记忆组织方式*

需要注意，项目中的 `PLAN.md` 和 `PROGRESS.md` 可能主要承载某个任务的短期或阶段性工作记忆；`AGENTS.md` 与架构决策记录则通常具有更长的复用周期。

它们虽然都以 Markdown 文件保存，却属于不同性质的记忆。

另外，一份长期保存的项目说明也可能已经过时，因此 Coding Agent 在使用这些记忆时，仍然需要检查当前代码、配置与测试结果。

#### Coding Agent 如何恢复任务？

当一个任务中断时，可以按照下面的方式恢复：

1. 读取项目约定。
2. 读取当前任务计划。
3. 读取阶段进度。
4. 检查实际 Git diff。
5. 检查已有产物与测试状态。
6. 重新建立必要的工作上下文。
7. 从未完成的任务继续执行。

这实际上就是一种轻量级的文件化 Memory + Context Engineering。

未来我们研究 Harness 时，会进一步看到这些信息如何通过 Loader（加载器）、Hooks（生命周期钩子）和 Context Manager 自动进入智能体运行环境。

### 12.6 GEO 内容 Agent 的 Memory 设计

这一场景可以直接复用我们之前研究的 GEO/SEO 四技能体系。

GEO 内容生产并不是一次性的文章生成任务。

一个长期运行的内容生产系统，需要了解：

- 品牌在不同平台的表达方式。
- 之前生产过哪些主题。
- 哪些关键词已经覆盖。
- 哪些内容曾经获得有效曝光或转化。
- 文章在审核时出现过什么问题。
- 哪些写作规范已经形成明确要求。

#### 短期记忆设计

```json
{
  "task_id": "geo_task_001",
  "keyword": "企业AI智能获客",
  "target_platform": "zhihu",
  "article_status": "reviewing",
  "current_stage": "fact_check",
  "completed_steps": [
    "keyword_research",
    "outline_generation",
    "draft_generation"
  ],
  "draft_ref": "articles/draft-001.md"
}
```

#### 长期记忆设计

| 类型    | 具体内容             |
| ----- | ---------------- |
| 品牌记忆  | 品牌定位、配色、语言风格     |
| 内容资产  | 历史文章、已覆盖关键词      |
| 渠道经验  | 不同平台的内容表现        |
| 审核经验  | 历史失败原因和质量反馈      |
| 用户偏好  | 文章篇幅、输出格式、图文要求   |
| 程序性记忆 | 关键词研究、写作、审核与分发方法 |

例如，我们可以将风柳骑士的视觉规范组织为一项明确的长期语义记忆。

### 风柳骑士 · 品牌记忆示例

暖纸白

\#F5F4EF

深墨蓝

\#172B3A

焦橙

\#D96C37

石墨灰

\#56616C

视觉风格

编辑出版式网格、直角与留白

中文字体

Noto Sans CJK SC

文章交付格式

Markdown + HTML

图形原则

内容决定图形

这些长期记忆可以在每次内容生产任务运行时被按需加载，而不需要用户每次重新描述。

#### Memory 与 GEO 四技能体系的结合

![图 5–4–22：GEO 四技能体系与短期、长期记忆的组合架构](svg/5-4-22.svg)

*图 5–4–22：GEO 四技能体系与短期、长期记忆的组合架构*

这个架构中：

- Skills 负责描述不同阶段的工作方法。
- 短期记忆负责记录当前内容生产任务的进度。
- 长期记忆负责保存历史内容经验和品牌规范。
- Workflow 或 Orchestrator 负责组织运行。
- MCP 负责接入关键词平台、内容系统以及其他外部工具。

这五类能力之间存在非常明确的分工。

### 12.7 企业 Multi-Agent 的 Memory 设计

这一场景可以大量复用我们之前研究的销售、财务、风控多智能体协同平台。

在多智能体系统中，Memory 的设计比单个 Agent 更加复杂。

我们不仅需要保证每一个 Agent 的工作连续性，还要保证多个 Agent 之间能够交换必要的信息，同时避免上下文污染和权限泄漏。

#### 12.7.1 Shared State：共享任务状态

假设某个企业订单需要三个 Agent 协同审核。

- Sales Agent：分析订单与客户情况。
- Finance Agent：验证回款与财务条件。
- Risk Agent：进行风险分析。
- Orchestrator：进行任务分配与结果汇总。

它们可以共享一个统一的 State Schema。

```python
from typing import TypedDict

class MultiAgentState(TypedDict):
    task_id: str
    order_id: str
    customer_id: str

    sales_result: dict
    finance_result: dict
    risk_result: dict

    task_status: str
    approval_status: str

    completed_agents: list[str]
    artifact_refs: list[str]
    errors: list[str]
```

这种共享 State 能够让 Orchestrator 获得不同 Agent 的结构化执行结果。

但是，这并不意味着每一个子 Agent 都需要读取完整的 State，或者全部消息历史。

#### 12.7.2 Private Context：独立上下文

每个 Agent 应该拥有与职责相匹配的上下文。

| Agent         | 可以读取的典型信息           |
| ------------- | ------------------- |
| Sales Agent   | 客户需求、订单情况、授权的销售历史   |
| Finance Agent | 回款、应收账款、财务结算记录      |
| Risk Agent    | 风险模型结果、授权的风险信息      |
| Orchestrator  | 必要的任务状态、授权后的结构化汇总结果 |

这些访问权限应该由运行程序和数据服务共同控制。

![图 5–4–23：多智能体的私有上下文、共享状态与长期经验资产](svg/5-4-23.svg)

*图 5–4–23：多智能体的私有上下文、共享状态与长期经验资产*

#### 12.7.3 多智能体应该共享什么？

建议重点共享：

- 任务 ID。
- 当前业务对象。
- 当前任务的整体进度。
- 已验证的子任务输出。
- 当前审批状态。
- 必要的证据引用。
- 后续任务需要的数据。

不建议默认共享：

- 每一个 Agent 的全部历史消息。
- 全部工具调用明细。
- 不同部门的全部私有信息。
- 未经验证的中间推断。
- 不需要向其他 Agent 暴露的敏感数据。

这里我们可以使用一个非常重要的概念：**信息传递契约。**

例如，财务 Agent 最终返回给 Orchestrator 的结果可以是：

```json
{
  "agent": "finance_agent",
  "task_id": "order_review_001",
  "status": "completed",
  "result": {
    "payment_verified": true,
    "outstanding_balance": 0,
    "finance_review": "passed"
  },
  "evidence_refs": [
    "finance_record_001"
  ]
}
```

Orchestrator 可以根据这个结构化结果进行下一步业务判断。

它不一定需要获取财务 Agent 的全部中间执行信息。

#### 12.7.4 如何处理多个 Agent 同时修改 State？

并行运行时，多个 Agent 可能同时修改任务状态。

例如：

```text
Sales Agent   → 更新 sales_result
Finance Agent → 更新 finance_result
Risk Agent    → 更新 risk_result
```

如果三个 Agent 都替换整个 State，就可能产生数据覆盖的问题。

因此需要明确状态合并策略。

| 状态字段            | 建议策略          |
| --------------- | ------------- |
| sales_result    | 由销售节点独立维护     |
| finance_result  | 由财务节点独立维护     |
| risk_result     | 由风控节点独立维护     |
| errors          | 合并并进行去重       |
| artifact_refs   | 按标识追加和去重      |
| approval_status | 仅允许授权审批节点更新   |
| task_status     | 由任务控制器按照状态机更新 |

在 LangGraph 等状态图框架中，可以结合 Reducer（状态归并函数）来处理并行节点的状态更新。

但对于正式业务数据，仍然需要由后端业务系统负责并发控制、事务管理和权限校验。

## 12.8 如何为自己的业务选择 Memory 架构？

经过上述六个案例，我们可以形成一套相对清晰的判断逻辑。

![图 5–4–24：面向业务需求的 Memory 架构判断路径](svg/5-4-24.svg)

*图 5–4–24：面向业务需求的 Memory 架构判断路径*

### 六大业务场景 Memory 架构选型（图 5-4-25）

> 交互版见 [FDE-05-P4.html#tool-mem-arch](./FDE-05-P4.html#tool-mem-arch)

### 12.9 如何从零构建一个 Memory 模块？

综合前面研究的内容，我们可以将一个相对完整的 Memory 模块划分为八个核心组件。

![图 5–4–26：通用 Memory Service 参考架构](svg/5-4-26.svg)

*图 5–4–26：通用 Memory Service 参考架构*

一个可选的 TypeScript 工程目录结构如下。

```text
agent-memory/
├── src/
│   ├── types/
│   │   ├── memory.ts
│   │   └── state.ts
│   │
│   ├── short-term/
│   │   ├── state-manager.ts
│   │   └── checkpoint-store.ts
│   │
│   ├── long-term/
│   │   ├── memory-store.ts
│   │   ├── memory-extractor.ts
│   │   ├── memory-retriever.ts
│   │   └── memory-ranker.ts
│   │
│   ├── policies/
│   │   ├── access-policy.ts
│   │   ├── write-policy.ts
│   │   ├── conflict-policy.ts
│   │   └── retention-policy.ts
│   │
│   ├── context/
│   │   ├── context-builder.ts
│   │   └── context-compressor.ts
│   │
│   └── services/
│       └── memory-service.ts
│
├── tests/
│   ├── isolation.test.ts
│   ├── retrieval.test.ts
│   ├── conflict.test.ts
│   ├── checkpoint.test.ts
│   └── forgetting.test.ts
│
└── package.json
```

但这只是一套参考目录，不意味着所有 AI 应用都需要独立开发如此完整的 Memory Service。

#### 不同应用复杂度下的实现方案

| 应用复杂度          | 推荐实现                                      |
| -------------- | ----------------------------------------- |
| 简单 Chatbot     | 最近消息历史                                    |
| 多轮知识问答应用       | 消息历史 + 摘要 + RAG                           |
| 个性化 AI 助手      | 短期状态 + 结构化长期记忆                            |
| 长时间运行的 Agent   | Checkpointer + Context Manager + 长期 Store |
| 企业 Multi-Agent | 权限隔离的共享状态 + 独立上下文 + 跨任务记忆                 |
| 复杂智能体运行平台      | 完整记忆策略、检索、生命周期与治理体系                       |

我的建议是，优先判断现有 Agent Framework 或 Harness 已经提供了哪些能力，只有在这些能力无法满足实际业务需求时，再开发对应的 Memory 模块。

### 12.10 如何评估一个 Memory 系统的效果？

Memory 并不是记得越多越好。

如果长期记忆导致 Agent 召回错误的信息，反而可能降低任务成功率。

因此，一个记忆系统至少需要从以下几个维度进行评估。

| 评估维度                       | 核心问题                   |
| -------------------------- | ---------------------- |
| Write Precision（写入准确率）     | 被写入的记忆是否正确且值得保存？       |
| Retrieval Recall（召回率）      | 所需的记忆有没有被召回？           |
| Retrieval Precision（召回准确性） | 召回结果中是否包含大量无关信息？       |
| Temporal Accuracy（时效准确性）   | 是否使用了当前有效的信息？          |
| Conflict Resolution（冲突处理）  | 是否正确处理了新旧记忆冲突？         |
| Isolation（隔离性）             | 是否存在跨用户、跨项目、跨租户泄漏？     |
| Forgetting（遗忘有效性）          | 已撤销的信息是否仍然被使用？         |
| State Recovery（状态恢复）       | 任务中断后能否从正确的位置继续？       |
| Task Success（任务成功率）        | 引入 Memory 后是否真正改善业务结果？ |
| Cost & Latency（成本和延迟）      | 记忆机制带来的开销是否值得？         |

#### 建议的记忆系统测试集

| 测试案例            | 预期结果           |
| --------------- | -------------- |
| 同一用户开启新的对话      | 加载允许跨会话使用的长期偏好 |
| 不同用户提出相同问题      | 不召回其他用户的私有记忆   |
| 用户更新品牌配色        | 默认只使用最新有效版本    |
| 用户提出一个临时需求      | 不自动形成永久偏好      |
| 用户要求不再记住某项信息    | 后续召回不再使用该信息    |
| 工作流执行到一半发生故障    | 可以从正确的检查点恢复    |
| 外部工具执行成功后程序异常   | 不重复执行非幂等业务操作   |
| 多个 Agent 并行更新状态 | 不丢失各自的执行结果     |
| 历史工具结果包含恶意指令    | 不将其提升为高权限指令    |
| 当前权威数据与旧记忆冲突    | 按可信来源和有效性处理    |

对于有条件的项目，我们甚至可以进行 Memory Abstraction（记忆能力消融）实验，对比不同方案。

#### 记忆系统效果评估实验设计

下列为建议设置的对照组，不代表已经获得实验结果。

A

**无记忆基线**

每次推理只提供本次问题

B

**短期记忆**

保留线程状态和近期消息

C

**短期 + 长期记忆**

额外召回经过确认的历史记忆

D

**完整记忆治理**

增加有效性检查、冲突处理与上下文优化

**统一测试指标**

任务成功率

错误记忆使用率

平均 Token 消耗

P95 响应延迟

状态恢复成功率

权限隔离通过率

通过相同的任务集进行对比，我们才能判断：增加的记忆系统复杂度，到底有没有产生实际价值。

## 第四部分总结：重新理解 AI Agent 的记忆系统

经过这一部分的研究，我们可以对 Memory 建立一套更加完整的技术认知。

![图 5–4–27：AI Agent 上下文与记忆技术体系总结](svg/5-4-27.svg)

*图 5–4–27：AI Agent 上下文与记忆技术体系总结*

### 七个必须区分的核心概念

| 技术概念                | 本质          | 主要解决的问题    |
| ------------------- | ----------- | ---------- |
| Context Window      | 单次模型推理的信息容量 | 模型能看到多少信息  |
| Message History     | 历史消息序列      | 过去沟通过什么    |
| Working Memory      | 当前任务需要的临时信息 | 当前工作需要知道什么 |
| Agent State         | 结构化的任务运行状态  | 任务执行到哪里    |
| Checkpoint          | 可持久化的状态快照   | 如何中断、恢复与续跑 |
| Long-term Memory    | 可跨任务使用的信息   | 过去哪些信息值得复用 |
| Context Engineering | 上下文的选择与动态装配 | 当前模型应该看到什么 |

### 我认为关于 Memory 最重要的五个观点

**第一，记忆不等于上下文。**

记忆是可以保存和读取的信息，而上下文是模型在本次推理中实际能够访问的信息。

**第二，短期与长期记忆不是通过数据库类型进行划分的。**

真正的划分标准是记忆的作用范围、生命周期与复用目的。

**第三，历史信息不等于当前事实。**

特别是在企业应用中，涉及实时业务状态时，应该通过可信的数据源获取最新信息。

**第四，长期记忆系统必须具备更新、冲突处理、权限隔离与遗忘能力。**

如果只是不断向数据库中追加信息，最终可能形成越来越严重的记忆污染。

**第五，Memory 的目的并不是让 Agent 记住所有事情，而是帮助 Agent 在未来的任务中做出更加准确、连续和有效的判断。**

### 与下一部分 Skills 的衔接

我们已经知道，长期记忆可以被划分为三个典型类型。

Semantic Memory

我知道什么

Episodic Memory

我经历过什么

Procedural Memory

经过验证的工作方法与经验

### Skills

将知识、方法、脚本和工具组织成可复用能力

*图 5-4-28：从事实与历史经验到程序性记忆，再到技能封装的可能演进路径。需要经过验证与治理，并非自动转换。*

下一部分，我们将重点研究：

- 第13章：Skills 的本质与能力抽象。

- 第14章：如何从零开发和封装一个 Skill。

- 第15章：多 Skills 协同与技能管理。

它将进一步解决一个关键问题：如何将 Agent 已经掌握的知识、积累的经验和业务操作方法，转化成为能够稳定复用的工程能力。

### 参考资料

1. [LangChain — Memory Overview](https://docs.langchain.com/oss/python/concepts/memory)
2. [LangGraph — Persistence](https://docs.langchain.com/oss/python/langgraph/persistence)
3. [LangChain — Short-term Memory](https://docs.langchain.com/oss/python/langchain/short-term-memory)
4. [Anthropic — Effective Context Engineering for AI Agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)
5. [Lost in the Middle: How Language Models Use Long Contexts](https://aclanthology.org/2024.tacl-1.9/)
