# 第五篇：AI 应用架构与开发（PART 02）：AI 任务编排与执行架构

> **副标题**：Workflow、Agent 与混合架构的运行机制及工程实践（第 4–6 章）  
> **作者**：风柳骑士  
> **离线交互阅读版**：[FDE-05-P2.html](./FDE-05-P2.html)

---

在第一部分，我们解决了 AI 应用的三个基础问题：如何通过 RAG 获取知识，如何通过 Function Calling 调用工具，以及如何通过 MCP 标准化接入外部系统。

但拥有知识和工具，并不意味着 AI 已经具备完成复杂业务任务的能力。

假设企业已经开放了客户查询、订单查询、库存查询、合同检索、财务审核等业务接口，那么接下来需要解决的问题就是：谁来组织这些能力？按照什么顺序执行？如何根据执行结果决定下一步操作？任务失败之后如何恢复？

这实际上就是 AI 应用中的任务编排与执行架构问题。

在这一部分，我希望重点研究三种架构：Workflow、Agent，以及两者的混合架构。

![图 5–2–01：AI 应用的三种任务编排与执行架构（概念示意）](svg/diagram-01.svg)

*图 5–2–01：AI 应用的三种任务编排与执行架构（概念示意）*

## 第 4 章：Workflow——确定性工作流

### 4.1 到底什么是 Workflow？

Workflow（工作流）并不是 AI 时代才出现的技术。

在传统企业软件中，订单处理、采购审批、财务报销、供应链管理、人力资源审批等业务场景，本身就大量使用工作流。

工作流的本质是：**将一个复杂任务拆解为多个执行节点，并通过预先定义的流程、条件和状态变化，组织这些节点完成业务目标。**

例如，一个企业订单处理流程通常包括：

1. 接收订单。
2. 查询客户信息。
3. 检查商品库存。
4. 校验客户信用与业务规则。
5. 判断是否需要人工审批。
6. 创建订单。
7. 返回执行结果。

这些节点之间存在明确的依赖关系，并不是由系统临时决定要做什么。

![图 5–2–02：传统企业订单处理工作流](svg/diagram-02.svg)

*图 5–2–02：传统企业订单处理工作流*

即使不使用任何大模型，这依然是一个完整的 Workflow。

AI Workflow 与传统 Workflow 的区别，主要在于工作流中的部分节点可以由大模型承担。

例如：

- 对合同进行语义理解。
- 对客户需求进行分类。
- 对销售记录进行信息抽取。
- 对供应链异常进行原因分析。
- 根据结构化数据生成经营报告。

但是整个流程仍然可以由程序预先定义和控制。

因此，理解 Workflow 有两个重要的前提：

- Workflow 不一定需要大模型。
- 使用了大模型的 Workflow，也不一定就是 Agent。

### 4.2 DAG 与状态机

在研究工作流引擎时，经常会遇到两个基础概念：DAG 和 State Machine。

#### 4.2.1 DAG：有向无环图

DAG（Directed Acyclic Graph，有向无环图）是一种描述任务依赖关系的图结构。

其中：

- 有向，意味着节点之间存在明确的执行方向。
- 无环，意味着无法沿着边从某个节点重新回到自身。

例如，在生成一份企业销售分析报告时，可以先查询销售数据、库存数据和财务数据，再将三个结果聚合起来。

![图 5–2–03：基于 DAG 的并行数据查询与聚合](svg/diagram-03.svg)

*图 5–2–03：基于 DAG 的并行数据查询与聚合*

DAG 特别适合任务依赖明确、能够进行拓扑排序的场景。

例如：

| 业务场景     | DAG 的作用          |
| -------- | ---------------- |
| 数据处理     | 定义数据清洗、转换和计算顺序   |
| RAG 知识构建 | 组织文档解析、切分、向量化与索引 |
| 经营报告生成   | 并行查询多个数据源并聚合     |
| 内容生产     | 组织选题、写作、审核与发布    |
| 模型评测     | 批量执行测试任务并汇总结果    |

但是，从数学定义上来说，DAG 无法表达真正的循环边。

如果一个任务需要反复执行、等待外部事件或者退回之前的节点，就需要借助状态机、外层调度机制或支持循环的图执行引擎。

#### 4.2.2 State Machine：状态机

状态机描述的是系统处于什么状态，以及在什么条件下可以转换到另一个状态。

以合同审批为例：

![图 5–2–04：合同审批状态机：允许驳回、修改和重新提交](svg/diagram-04.svg)

*图 5–2–04：合同审批状态机：允许驳回、修改和重新提交*

状态机特别适合具有明确业务生命周期、循环、暂停和恢复需求的场景。

DAG 与状态机并不是相互替代的技术。

| 对比维度   | DAG       | 状态机               |
| ------ | --------- | ----------------- |
| 核心关注点  | 任务依赖关系    | 状态变化与转换条件         |
| 是否允许环  | 不允许       | 可以                |
| 执行方式   | 按依赖顺序调度   | 按事件与状态进行转换        |
| 典型任务   | 数据处理、批量计算 | 审批、订单生命周期         |
| 是否支持回退 | 需要外部机制    | 可以显式定义            |
| AI 应用  | 检索生成流水线   | 多轮任务执行、Agent Loop |

实际工程中，一个状态机的内部可以包含 DAG，一个工作流也可以同时使用任务依赖与状态转换机制。

LangGraph 采用图与共享状态的编程模型，支持条件路由和循环，因此不能简单地将 LangGraph 理解为一个 DAG 调度框架。

### 4.3 Workflow 的四个核心组成部分

从工程角度来看，一个图结构的 Workflow 通常可以抽象为四个部分。

![图 5–2–05：Workflow 的四个核心抽象](svg/diagram-05.svg)

*图 5–2–05：Workflow 的四个核心抽象*

#### 4.3.1 Node：节点

节点是工作流中实际执行任务的单元。

一个节点可以是：

- 普通 Python 或 TypeScript 函数。
- 数据库查询。
- HTTP API 调用。
- MCP Tool。
- RAG 检索。
- LLM 推理。
- 规则引擎。
- 人工审批。
- 一个独立的子工作流。

节点通常接收当前状态，并返回需要更新的状态字段。

```python
def check_inventory(state):
    inventory = query_inventory(
        state["product_id"]
    )

    return {
        "inventory": inventory,
        "stock_enough": (
            inventory >= state["quantity"]
        )
    }
```

这里的节点不需要了解整个系统的执行过程，只需要负责自己的业务职责。

#### 4.3.2 Edge：边

Edge（边）定义任务执行节点之间的连接关系。

最简单的情况是：

```plaintext
Node A → Node B → Node C
```

当 A 执行完成之后，系统进入 B，再进入 C。

在代码中可以表现为：

```python
workflow.add_edge("query_order", "check_inventory")
workflow.add_edge("check_inventory", "generate_report")
```

#### 4.3.3 State：状态

State 是工作流运行过程中需要保存和传递的数据。

例如：

```python
from typing import TypedDict

class OrderState(TypedDict, total=False):
    task_id: str
    order_id: str

    customer_id: str
    product_id: str
    quantity: int

    inventory: int
    stock_enough: bool

    credit_passed: bool
    approval_required: bool
    approval_result: str

    status: str
    result: dict
    errors: list[str]
```

不同节点可以读取同一个 State，并更新属于自己的字段。

这样，整个工作流就不再依赖一连串难以维护的函数参数。

#### 4.3.4 Conditional Router：条件路由

条件路由根据当前状态决定下一步进入哪个节点。

```python
def route_order(state):
    if not state["stock_enough"]:
        return "out_of_stock"

    if not state["credit_passed"]:
        return "manual_review"

    return "create_order"
```

这里虽然存在多个可能的执行路径，但路由条件仍然是由程序预先定义的。

因此，具有分支、循环和条件判断的工作流，依然可以是确定性控制架构。

### 4.4 Workflow 的五种基础执行模式

不论使用什么工作流框架，大部分复杂业务流程都可以通过几种基本结构组合出来。

![图 5–2–06：任务编排的五种基础执行模式](svg/diagram-06.svg)

*图 5–2–06：任务编排的五种基础执行模式*

#### 4.4.1 串行执行（Sequence）

任务 B 依赖任务 A 的执行结果，必须依次完成。

```python
customer = await query_customer(customer_id)
orders = await query_orders(customer["id"])
report = await generate_report(customer, orders)
```

适合有明确前后依赖关系的任务，如文档抽取、数据校验与报告生成。

#### 4.4.2 并行执行（Parallel）

多个任务之间没有直接依赖关系，可以同时执行。

```python
import asyncio

sales, inventory, finance = await asyncio.gather(
    query_sales(),
    query_inventory(),
    query_finance()
)
```

例如，三个独立接口分别耗时 2 秒、3 秒和 4 秒。

### 串行与并行执行的理论耗时对比

> 交互版见 [FDE-05-P2.html#tool-parallel](./FDE-05-P2.html#tool-parallel)

并行编排是企业 AI 应用中非常常见的性能优化方法。

但需要注意，并行不是无条件提高性能。如果多个任务竞争数据库连接、模型配额或外部 API 的并发额度，反而可能导致限流与失败。

#### 4.4.3 条件分支（Branch）

根据预先设置的判断条件选择不同的执行路径。

例如：

```python
if intent == "order_query":
    return "query_order"

elif intent == "product_consultation":
    return "knowledge_retrieval"

elif intent == "refund":
    return "refund_workflow"

else:
    return "request_clarification"
```

这里的 `intent` 可以来自规则分类器，也可以来自大模型。

即使分类由大模型完成，只要后续可选路径由程序预先定义，这依然可以看作是 Workflow 的条件路由。

#### 4.4.4 循环执行（Loop）

当任务不能一次性完成时，可以通过循环进行重复处理。

例如内容生成与审核：

```python
for attempt in range(3):
    article = generate_article(feedback)
    review = review_article(article)

    if review["passed"]:
        break

    feedback = review["issues"]
else:
    return {"status": "manual_review"}
```

循环执行必须具有明确的结束条件，例如：

- 达到质量要求。
- 达到最大执行次数。
- 超过时间或成本预算。
- 人工取消。
- 无法继续产生有效进展。

循环并不是 Agent 独有的能力，固定规则控制的 Workflow 同样可以具有循环结构。

#### 4.4.5 结果聚合（Aggregation）

多个节点完成任务之后，需要将结果汇总为一个统一的数据结构。

```python
return {
    "sales": sales_result,
    "inventory": inventory_result,
    "finance": finance_result,
    "data_timestamp": timestamp,
    "missing_sources": failed_sources,
}
```

尤其在企业数据分析场景中，聚合不能仅仅是把几段文本交给大模型。

还应该考虑数据时间范围、统计口径、单位、数据完整性以及相互冲突的结果。

### 4.5 确定性节点与 LLM 节点

AI Workflow 与传统 Workflow 最大的不同，是在原有执行流程中引入了非确定性的模型能力。

但在实际应用中，我认为应当尽量将确定性逻辑与非确定性逻辑分离。

| 对比维度  | 确定性节点     | LLM 节点        |
| ----- | --------- | ------------- |
| 执行机制  | 程序、规则、算法  | 模型推理          |
| 适合任务  | 计算、查询、校验  | 理解、分类、生成      |
| 输出稳定性 | 相同条件下通常一致 | 可能存在波动        |
| 测试方式  | 单元测试、断言   | 评测集、质量指标      |
| 运行成本  | 通常较低      | 受模型与 Token 影响 |
| 典型案例  | 金额计算、库存检查 | 客户意向识别、合同抽取   |

![图 5–2–07：通过确定性业务节点与 LLM 节点共同完成企业任务](svg/diagram-07.svg)

*图 5–2–07：通过确定性业务节点与 LLM 节点共同完成企业任务*

例如，企业需要回答：

> 上个月哪些产品的销量下降了？为什么下降？应该采取什么措施？

这里涉及不同类型的能力。

- 理解用户问题：LLM。
- 查询销量数据：SQL 或 API。
- 计算环比：代码或数据库。
- 判断是否超过异常阈值：规则引擎。
- 分析潜在原因：LLM 结合业务证据。
- 生成经营建议：LLM。

我不会让大模型直接承担精确的销售额计算，也不会尝试使用传统规则穷举所有自然语言表达。

**确定性问题交给代码，开放性问题交给模型。**

这是一条非常实用的 AI 应用架构设计原则。

### 4.6 State 状态管理

在简单的 AI 应用中，状态管理可能只是一份对话历史。

但是在复杂 Workflow 中，状态还包括业务数据、执行进度、中间结果和控制信息。

#### 4.6.1 状态的数据分类

| 状态类型 | 示例                |
| ---- | ----------------- |
| 任务状态 | task_id、任务目标、当前阶段 |
| 业务状态 | 客户信息、订单信息、库存      |
| 对话状态 | 用户消息、模型回复         |
| 控制状态 | 执行次数、路由条件、预算      |
| 中间结果 | 工具返回值、检索结果        |
| 运行状态 | 错误信息、审批结果、恢复位置    |

例如，一个销售与供应链智能运营 Workflow，可以维护以下 State：

```python
from typing import Annotated, TypedDict
import operator

class BusinessState(TypedDict, total=False):
    # 请求与执行控制
    task_id: str
    user_id: str
    query: str
    intent: str

    # 业务实体与查询结果
    customer_id: str
    order_id: str
    sales_data: dict
    inventory_data: dict
    finance_data: dict

    # 模型分析与业务判断
    analysis: dict
    approval_required: bool

    # 运行历史
    errors: Annotated[list[str], operator.add]
    execution_logs: Annotated[list[str], operator.add]

    # 最终结果
    status: str
    final_answer: str
```

#### 4.6.2 Reducer：状态更新与合并

当多个节点并行执行并写入同一个 State 时，就会产生状态更新冲突。

例如两个节点分别返回：

```python
{"execution_logs": ["销售数据已查询"]}
```

```python
{"execution_logs": ["库存数据已查询"]}
```

如果采用简单的覆盖策略，就可能丢失其中一个结果，或者被工作流引擎视为非法并发更新。

Reducer（状态归并函数）就是用来定义多个状态更新应当如何进行合并的。

```python
execution_logs: Annotated[list[str], operator.add]
```

在这个示例中，列表通过追加式合并保留两份日志。

LangGraph 的 State Schema 可以为不同字段定义不同的归并策略，也支持通过专门的输入、输出及内部状态结构限制数据传递范围。

#### 4.6.3 State 应该保存什么？

并不是所有节点输出都应该放进全局 State，更不应该把所有 State 都交给大模型。

例如：

- 大型订单明细可以保存到数据库，State 只保留引用 ID。
- 文件可以保存在对象存储，State 保存文件路径或对象标识。
- 业务事实应当以企业业务系统为准。
- 当前任务的执行进度可以保存在 Workflow State 中。
- 模型只应该接收当前节点完成任务所需的信息。

这里实际已经涉及 Context Engineering（上下文工程），我们将在后续 Memory 部分进一步展开。

### 4.7 Checkpoint：检查点与断点恢复

假设有一个工作流包含八个节点，在执行第七个节点时，外部 API 突然超时。

如果没有检查点机制，系统可能需要从头重新执行整个任务。

对于长时间运行的企业 AI 应用，这会带来大量重复调用、Token 消耗和业务风险。

Checkpoint（检查点）用于在运行过程中保存必要的执行状态，使系统可以从已持久化的执行边界恢复任务。

### Checkpoint 任务恢复演示（图 5.2-08）

> 交互版见 [FDE-05-P2.html#tool-checkpoint](./FDE-05-P2.html#tool-checkpoint)

#### 4.7.1 Checkpoint 的数据结构

一个检查点在概念上可能包含：

```json
{
  "thread_id": "sales-operation-001",
  "checkpoint_id": "CP-03",
  "completed_nodes": [
    "parse_request",
    "query_sales",
    "query_inventory"
  ],
  "next_nodes": [
    "generate_report"
  ],
  "state": {
    "intent": "sales_analysis",
    "sales_data": {},
    "inventory_data": {}
  },
  "status": "running"
}
```

这只是概念性数据结构，不代表特定框架的内部数据库格式。

#### 4.7.2 Checkpoint 的存储选择

| 存储方式       | 适用场景                  |
| ---------- | --------------------- |
| 内存         | 本地开发、功能验证             |
| SQLite     | 单机应用、小型项目             |
| Redis      | 低延迟状态访问，需配置符合要求的持久化策略 |
| PostgreSQL | 生产任务、持久化执行记录          |

在 LangGraph 中，可以利用 Checkpointer 和 `thread_id` 管理某一任务线程的状态，并支持暂停、恢复及故障恢复。

但这里有一个工程细节必须注意：

**Checkpoint 并不意味着程序一定能从发生异常的那一行代码继续执行。**

恢复时可能重新进入失败节点，或者从一定的执行边界进行重放。因此，涉及外部系统写入的操作必须考虑重复执行。

### 4.8 异常处理与失败补偿

企业 Workflow 不仅需要能够正常运行，更需要在异常情况下保持业务一致性。

常见异常包括：

| 异常类型     | 处理策略           |
| -------- | -------------- |
| API 超时   | 有限重试、退避策略      |
| API 限流   | 降低并发、延迟重试      |
| 模型输出格式错误 | Schema 校验、有限修复 |
| 数据缺失     | 补充信息或返回部分结果    |
| 权限不足     | 终止操作、请求授权      |
| 业务规则不通过  | 转入对应业务分支       |
| 外部系统写入失败 | 状态核对、补偿或人工介入   |
| 工作流长时间运行 | 超时终止、检查点恢复     |

#### 4.8.1 Retry：重试机制

不是所有错误都值得重试。

例如网络超时可能是暂时性的，而权限不足、参数错误、业务规则不通过通常不适合原样重复调用。

```python
for attempt in range(3):
    try:
        return await query_external_api()

    except TemporaryNetworkError:
        if attempt == 2:
            raise

        await asyncio.sleep(2 ** attempt)
```

#### 4.8.2 Idempotency：幂等性

幂等性是指同一个操作执行多次，与执行一次产生的目标业务效果一致。

例如创建订单时：

```python
idempotency_key = f"{task_id}:create_order"

result = create_order(
    order_data=order_data,
    idempotency_key=idempotency_key
)
```

当工作流因为超时或断点恢复而重新调用接口时，服务端应该能够识别这是不是已经执行过的业务操作。

仅生成一个幂等键并不足够，目标业务系统还必须实际支持相应的去重与并发控制机制。

#### 4.8.3 Compensation：失败补偿

企业业务经常跨越多个系统，无法全部放在一个数据库事务中。

例如创建销售订单：

![图 5–2–09：跨系统业务执行与反向补偿示意](svg/diagram-08.svg)

*图 5–2–09：跨系统业务执行与反向补偿示意*

如果财务记录创建失败，需要先核对该操作是否实际成功，再按照企业业务规则执行取消订单、释放库存等补偿操作。

这类设计可以借鉴 Saga（长事务补偿模式）的思想。

需要注意的是，补偿操作本身也可能失败，因此仍然需要独立的状态管理、幂等机制和人工介入通道。检查点无法代替业务事务，也无法单独保证外部操作只发生一次。

### 4.9 基于 LangGraph 实现一个完整 Workflow

下面以销售订单与库存查询为例，实现一个包含并行执行、状态管理、条件路由和检查点的工作流。

示例采用模拟业务接口，以便理解架构，而不依赖真实企业系统。

#### 第一步：安装依赖

```bash
pip install -U langgraph
```

#### 第二步：定义 State 与业务节点

```python
from typing import TypedDict

class State(TypedDict, total=False):
    task_id: str
    order_id: str

    order: dict
    inventory: int

    approved: bool
    result: str


def query_order(state: State):
    return {
        "order": {
            "order_id": state["order_id"],
            "product_id": "P001",
            "quantity": 20,
            "customer": "示例客户"
        }
    }


def query_inventory(state: State):
    return {"inventory": 100}


def check_order(state: State):
    return {
        "approved": (
            state["inventory"]
            >= state["order"]["quantity"]
        )
    }


def route(state: State):
    if state["approved"]:
        return "success"

    return "exception"


def success(state: State):
    return {"result": "库存校验通过，订单可继续处理"}


def exception(state: State):
    return {"result": "库存不足，转入异常处理"}
```

#### 第三步：构建工作流

```python
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver

workflow = StateGraph(State)

workflow.add_node("query_order", query_order)
workflow.add_node("query_inventory", query_inventory)
workflow.add_node("check_order", check_order)
workflow.add_node("success", success)
workflow.add_node("exception", exception)

# 两个独立查询并行执行
workflow.add_edge(START, "query_order")
workflow.add_edge(START, "query_inventory")

# 等待两个查询均完成，再进行业务校验
workflow.add_edge(
    ["query_order", "query_inventory"],
    "check_order"
)

# 根据业务状态进行路由
workflow.add_conditional_edges(
    "check_order",
    route,
    {
        "success": "success",
        "exception": "exception"
    }
)

workflow.add_edge("success", END)
workflow.add_edge("exception", END)

graph = workflow.compile(
    checkpointer=InMemorySaver()
)
```

#### 第四步：执行工作流

```python
config = {
    "configurable": {
        "thread_id": "order-task-001"
    }
}

result = graph.invoke(
    {
        "task_id": "TASK001",
        "order_id": "ORDER001"
    },
    config=config
)

print(result["result"])
```

该示例对应的预期输出是：

```plaintext
库存校验通过，订单可继续处理
```

![图 5–2–10：LangGraph 订单库存校验工作流代码对应的执行结构](svg/diagram-09.svg)

*图 5–2–10：LangGraph 订单库存校验工作流代码对应的执行结构*

这里使用的是内存检查点，适用于开发和教学演示。生产环境需要替换为合适的持久化实现。

LangGraph 的核心价值在于，它允许开发者在同一张图中组合模型推理、普通业务节点、状态持久化和人工干预等能力。

### 4.10 代码式 Workflow 与低代码 Workflow

实际开发中，并不是所有工作流都需要使用 LangGraph。

不同的业务需求可以通过不同的工程工具实现。

| 实现方式     | 代表工具              | 适用场景            |
| -------- | ----------------- | --------------- |
| 原生编程     | Python、TypeScript | 简单且明确的业务流程      |
| AI 状态图   | LangGraph         | Agent 与复杂有状态工作流 |
| AI 低代码平台 | Dify、Coze         | 快速构建模型应用        |
| 通用集成自动化  | n8n               | 跨系统集成与自动化       |
| 数据任务调度   | Airflow、Prefect   | 数据处理、周期性任务      |
| 持久化业务工作流 | Temporal          | 长时间执行、业务任务调度    |

如果企业只是需要一个固定的知识问答或文档抽取流程，低代码平台可能已经能够满足需求。

如果涉及复杂业务状态、动态任务执行、多级审批以及大量自定义逻辑，就需要考虑更灵活的代码开发方式。

## 第 5 章：Agent——智能体

### 5.1 到底什么是 Agent？

在 AI 应用的技术演进过程中，Agent 是一个非常重要，同时也容易被过度使用的概念。

我更倾向于从系统的行为方式来定义 Agent，而不是从它使用了哪些技术来定义。

**Agent（智能体）是一种能够围绕任务目标观察环境、选择行动、执行任务，并根据执行反馈调整后续行为的系统。**

这里主要涉及五个要素：

- 任务目标（Goal）
- 感知与观察（Perception / Observation）
- 决策（Decision）
- 行动（Action）
- 反馈与状态更新（Feedback）

大模型驱动的 Agent，通常将 LLM 作为理解目标与选择行动的重要决策组件，但实际的工具执行、状态保存、安全控制仍然由程序与运行环境负责。

![图 5–2–11：LLM 驱动的 Agent 基本运行机制](svg/diagram-10.svg)

*图 5–2–11：LLM 驱动的 Agent 基本运行机制*

Agent 的核心不在于它能够进行对话，而在于它可以根据任务需要，在一定的权限与执行边界内动态决定下一步行动。

### 5.2 Agent 与普通 Chatbot 的区别

一个普通 Chatbot（聊天机器人）通常接收用户输入，然后返回自然语言结果。

```plaintext
用户输入 → 模型推理 → 文本回答
```

而一个 Agent 可能需要经过多次模型推理与工具执行。

例如，同样接收一个任务：

> 帮我分析昨天销售额下降的原因。

普通 Chatbot 如果没有外部数据，可能只能给出通用解释。

而具备工具能力的 Agent，可以：

1. 查询昨天的销售数据。
2. 查询历史同期数据。
3. 发现某个商品销售下降。
4. 进一步检查该商品库存。
5. 检查商品价格或者推广变化。
6. 根据实际数据形成分析结论。

**普通 Chatbot**

![图 5–2–11a：普通 Chatbot：单轮生成回复模式](svg/diagram-11.svg)

*图 5–2–11a：普通 Chatbot：单轮生成回复模式*

主要目标：生成回复

**Agent**

![图 5–2–11b：Agent：目标驱动的闭环任务执行模式](svg/diagram-12.svg)

*图 5–2–11b：Agent：目标驱动的闭环任务执行模式*

主要目标：完成任务

当然，Chatbot 也可以作为 Agent 的交互入口，两者并不是互斥的产品形态。

| 对比维度 | 普通 Chatbot | Agent      |
| ---- | ---------- | ---------- |
| 核心目标 | 回答问题       | 完成任务       |
| 执行方式 | 通常以对话为主    | 可进行多步行动    |
| 工具使用 | 非必需        | 通常具有外部行动能力 |
| 环境反馈 | 有限         | 根据行动结果调整   |
| 执行状态 | 主要是对话状态    | 对话与任务运行状态  |
| 自主性  | 相对有限       | 在约束范围内动态执行 |

### 5.3 Agent 与 Workflow 的本质区别

很多 AI 应用在产品层面都被称为 Agent，但是从工程实现来看，其中相当一部分实际上是 Workflow。

我认为理解两者最好的方式，是判断：

**下一步执行什么，由谁决定？**

![图 5–2–12：Workflow 与 Agent 的执行控制权对比](svg/diagram-13.svg)

*图 5–2–12：Workflow 与 Agent 的执行控制权对比*

| 对比维度 | Workflow | Agent       |
| ---- | -------- | ----------- |
| 任务路径 | 预先定义     | 运行中动态选择     |
| 控制主体 | 程序与工作流引擎 | 模型参与行动决策    |
| 工具调用 | 由流程或规则决定 | 根据目标动态选择    |
| 执行步骤 | 相对可预测    | 可能发生变化      |
| 灵活性  | 较低或中等    | 较高          |
| 成本   | 较容易估算    | 随任务步骤变化     |
| 评测难度 | 相对较低     | 需要评测执行轨迹与结果 |
| 典型场景 | 固定业务流程   | 开放式任务探索     |

这个区分也与 Anthropic 对工作流和智能体的工程化分类相符：一个重要区别在于行动路径主要是由程序预先组织，还是由模型根据任务动态决定。

不过，这并不是一道绝对的技术分界线。

Workflow 可以包含 Agent 节点，Agent 也可以调用预先定义的 Workflow。甚至一个 Agent 的运行循环本身，也可以通过状态图实现。

### 5.4 Agent Loop：智能体执行循环

Agent Loop 是 Agent 最核心的运行机制。

如果去掉外部框架和各种复杂组件，一个基础 Agent 的运行过程可以概括为：

```python
while not task_finished:

    context = build_context(state)

    decision = model.decide(
        context=context,
        tools=available_tools
    )

    if decision.type == "final_answer":
        return decision.answer

    result = execute_tool(decision)

    state = update_state(state, result)
```

这几行伪代码实际上已经表达了一个 Agent 的核心思想：

- 准备当前上下文。
- 由模型进行行动选择。
- 执行模型选择的工具。
- 获取外部反馈。
- 更新任务状态。
- 继续下一轮决策。

### Agent Loop 运行模拟（图 5.2-13）

> 交互版见 [FDE-05-P2.html#tool-agent-loop](./FDE-05-P2.html#tool-agent-loop)

在这个案例中，程序没有预先规定查询完销售数据之后必须检查库存。

检查库存是 Agent 根据当前观察结果所选择的下一步行动。

如果查到的是价格异常，它也可以转而查询价格变化；如果发现的是推广渠道异常，它又可以查询推广数据。

这种根据中间结果动态调整行动的能力，就是 Agent 相对于固定 Workflow 的主要价值。

### 5.5 ReAct 架构

ReAct（Reasoning and Acting，推理与行动）是大模型智能体中非常有代表性的执行模式。

2022 年发表的 ReAct 研究探讨了如何将语言模型的推理过程与外部行动交替组织，使模型能够利用环境返回的信息调整后续行动。

它的主要循环可以概括为：

![图 5–2–14：ReAct 推理、行动与观察的循环机制](svg/diagram-14.svg)

*图 5–2–14：ReAct 推理、行动与观察的循环机制*

现代工程实现并不一定采用早期 ReAct 论文中的文本格式。也可以通过结构化 Tool Calling 表达行动选择，通过工具消息传递观察结果。

例如：

```json
{
  "action": "query_inventory",
  "arguments": {
    "product_id": "P001"
  }
}
```

工具执行结果：

```json
{
  "product_id": "P001",
  "available_stock": 0,
  "warehouse_count": 2
}
```

下一轮模型调用根据这些新获得的证据选择后续工具或生成最终回答。

系统可以保存行动选择、工具参数、执行结果及必要的决策摘要用于审计，并不需要依赖模型输出完整的内部推理过程。

#### ReAct 的适用边界

ReAct 特别适合：

- 企业数据探索。
- 开放式知识研究。
- 多轮工具调用。
- 故障排查。
- 根据中间结果动态调整的任务。

但是如果任务涉及大量具有明确依赖关系的步骤，完全依靠逐轮决策可能带来更多调用次数、上下文膨胀和局部决策错误。

这就引出了另一种执行模式：Plan-and-Execute。

### 5.6 Plan-and-Execute 架构

Plan-and-Execute（规划与执行）将任务的整体规划和具体执行进行一定程度的分离。

ReAct 更强调根据当前观察选择下一步行动；Plan-and-Execute 则会先生成一个任务计划，再组织子任务实施，并在必要时重新规划。

![图 5–2–15：Plan-and-Execute 任务规划、执行与重新规划](svg/diagram-15.svg)

*图 5–2–15：Plan-and-Execute 任务规划、执行与重新规划*

例如，需要生成一份某行业的市场研究报告。

Planner（规划器）可以先生成如下计划：

```json
{
  "goal": "生成行业市场研究报告",
  "tasks": [
    {
      "id": "T1",
      "description": "收集行业基本资料",
      "dependencies": []
    },
    {
      "id": "T2",
      "description": "分析行业竞争格局",
      "dependencies": ["T1"]
    },
    {
      "id": "T3",
      "description": "分析市场需求与增长因素",
      "dependencies": ["T1"]
    },
    {
      "id": "T4",
      "description": "综合证据生成报告",
      "dependencies": ["T2", "T3"]
    }
  ]
}
```

Executor（执行器）负责逐个或并行完成这些子任务。

如果执行过程中发现资料不足、假设不成立或原有计划存在问题，还可以由 Replanner（重新规划器）更新计划。

| 对比维度 | ReAct     | Plan-and-Execute |
| ---- | --------- | ---------------- |
| 规划方式 | 逐步选择行动    | 先生成整体计划          |
| 主要优势 | 灵活适应环境    | 复杂任务组织更清晰        |
| 任务依赖 | 多在运行中形成   | 可以显式定义           |
| 并行执行 | 需要额外支持    | 更容易识别独立子任务       |
| 主要风险 | 局部决策、重复循环 | 初始计划错误或过度规划      |
| 适用场景 | 在线查询、动态探索 | 长任务、行业研究、复杂开发    |

两种机制也可以组合使用。例如，先由 Planner 生成整体研究计划，再让每一个复杂子任务通过 ReAct 循环完成。

### 5.7 Reflection：反思与结果改进机制

Reflection（反思）主要解决的问题是：Agent 第一次生成的结果不一定满足任务要求，系统如何利用反馈进行检查与改进？

一个基本的 Reflection 流程包括：

1. 生成初始结果。
2. 对结果进行评估。
3. 识别错误或者缺失。
4. 根据反馈重新执行。
5. 达到通过标准后结束。

![图 5–2–16：基于评估反馈的结果迭代机制](svg/diagram-16.svg)

*图 5–2–16：基于评估反馈的结果迭代机制*

例如在 GEO 内容生产场景中：

- Generator 生成文章。
- Evaluator 检查关键词、事实依据、品牌规范和内容质量。
- 不符合要求时，返回具体修改意见。
- Generator 根据意见进行修改。

这里还需要区分两类机制。

| 机制                               | 主要特征                  |
| -------------------------------- | --------------------- |
| Reflection / Evaluator-Optimizer | 对当前执行结果检查并修改          |
| Reflexion                        | 将任务反馈形成语言经验，保存并影响后续尝试 |

Reflexion 是一个具有代表性的研究框架，强调使用语言反馈与情景记忆改进后续任务表现，而不是通过更新模型权重实现学习。

在企业系统中，Reflection 不应该仅仅依赖大模型自己判断自己是否正确。

更可靠的评估方式是组合使用：

- JSON Schema 校验。
- SQL 结果验证。
- 代码测试。
- 企业规则检查。
- 引用与数据来源核对。
- LLM 语义评估。
- 人工审核。

因为如果生成模型和评估模型共享相似的错误倾向，评估结果并不能保证答案真正正确。

### 5.8 动态工具选择与任务拆解

在第一部分，我们已经研究过 Function Calling 和 MCP。

从 Agent 的角度来说，Function Calling 和 MCP 主要解决的是工具的表达、调用和标准化接入问题。

但是 Agent 还需要根据当前任务决定：

- 应该调用哪个工具？
- 工具参数是什么？
- 是否需要调用多个工具？
- 当前任务是否可以拆解？
- 已经获得的信息是否足够？

例如定义以下工具：

| 工具名称              | 业务能力     |
| ----------------- | -------- |
| `query_customer`  | 查询客户资料   |
| `query_order`     | 查询订单     |
| `query_inventory` | 查询库存     |
| `query_payment`   | 查询付款情况   |
| `retrieve_policy` | 查询企业业务政策 |
| `generate_report` | 生成结构化报告  |

如果用户询问订单未交付的原因，Agent 可以先查询订单，再根据订单状态选择继续查询库存、付款或物流。

如果用户询问企业退货政策，则可能只需要检索企业知识库。

#### 工具选择的工程设计

当 Agent 拥有大量工具时，不建议无条件将所有工具描述都注入模型上下文。

可以考虑：

- 根据业务场景筛选工具。
- 根据用户权限设置工具白名单。
- 利用工具检索机制选择相关工具。
- 根据任务加载对应的 Skills。
- 将复杂业务操作封装为更高层的工具或子工作流。
- 对工具参数执行严格校验。

工具越多，并不意味着 Agent 的业务能力越强。

如果工具描述不清晰、功能高度重复或者接口粒度不合理，模型反而更容易选择错误的工具。

### 5.9 Agent 的上下文管理

Agent 的每一次决策，都取决于模型当前能够获得什么信息。

上下文通常由多类信息共同构成。

![图 5–2–17：Agent 上下文的主要信息来源与装配过程](svg/diagram-17.svg)

*图 5–2–17：Agent 上下文的主要信息来源与装配过程*

这里有一个特别重要的区别：

- State 是系统保存的任务运行信息。
- Context 是当前这一次模型调用实际接收到的信息。
- Memory 是可以在相关时间范围内被保存和重新提取的信息。

它们存在联系，但不是同一个概念。

随着 Agent Loop 不断执行，如果把全部历史、所有工具返回结果以及所有业务数据都直接塞进上下文，模型的推理成本会不断增加，也可能受到无关信息干扰。

因此，需要使用上下文裁剪、任务摘要、结构化状态、按需检索和渐进式技能加载等机制控制上下文规模。

### 5.10 任务终止条件与 Agent 失控问题

Agent 的自主程度越高，意味着系统越需要明确的运行边界。

常见的 Agent 失控并不一定表现为危险操作，也可能只是：

- 不断调用相同的查询工具。
- 在多个工具之间反复切换。
- 持续修改已经满足要求的结果。
- 未完成任务却过早结束。
- 在缺少信息时不断尝试。
- Token 消耗超过预算。
- 重复执行具有业务副作用的操作。

因此，一个 Agent 不能只有循环，还需要一套终止机制。

| 终止条件 | 判断依据           |
| ---- | -------------- |
| 正常完成 | 满足任务目标及验收条件    |
| 最大步数 | 达到允许的模型决策次数    |
| 时间限制 | 超过任务运行时间       |
| 费用限制 | 达到 Token 或金额预算 |
| 重复行动 | 连续或累计执行无效重复操作  |
| 缺少信息 | 必须等待用户补充       |
| 权限限制 | 触及未授权的操作       |
| 人工接管 | 系统无法可靠继续执行     |

### Agent Loop 推理成本估算

> 交互版见 [FDE-05-P2.html#tool-agent-cost](./FDE-05-P2.html#tool-agent-cost)

从工程角度来看，终止机制不能完全依靠 Prompt 告诉模型：

> 请不要无限循环。

系统应该在模型外部真正限制执行次数、运行时间、工具调用次数以及操作权限。

### 5.11 如何从零实现一个 Agent Runtime？

Agent Runtime（智能体运行时）是组织模型决策与工具执行的程序运行环境。

为了理解其本质，我认为没有必要一开始就使用完整的 Agent Framework。

可以首先用一个最小化的实现理解其工作机制。

#### 5.11.1 Runtime 的核心模块

![图 5–2–18：最小 Agent Runtime 的工程组成](svg/diagram-18.svg)

*图 5–2–18：最小 Agent Runtime 的工程组成*

#### 5.11.2 定义工具注册表

```python
from typing import Callable
from pydantic import BaseModel

class InventoryArgs(BaseModel):
    product_id: str


def query_inventory(product_id: str):
    return {
        "product_id": product_id,
        "available_stock": 0
    }


TOOLS = {
    "query_inventory": {
        "description": "查询指定商品的库存",
        "schema": InventoryArgs,
        "handler": query_inventory
    }
}
```

Tool Registry（工具注册表）不仅保存工具函数，还需要保存工具的名称、用途与参数定义。

#### 5.11.3 定义模型决策结构

```python
from typing import Literal

class Decision(BaseModel):
    type: Literal["tool_call", "final_answer"]
    tool_name: str | None = None
    arguments: dict | None = None
    answer: str | None = None
```

模型的行动指令需要经过结构化解析与校验，而不是直接执行任意文本。

#### 5.11.4 实现工具执行器

```python
def execute_tool(
    decision: Decision,
    allowed_tools: set[str]
):
    name = decision.tool_name

    if name not in allowed_tools:
        raise PermissionError("工具未授权")

    if name not in TOOLS:
        raise ValueError("工具不存在")

    tool = TOOLS[name]

    args = tool["schema"].model_validate(
        decision.arguments or {}
    )

    return tool["handler"](
        **args.model_dump()
    )
```

在这里，模型只能提出工具调用请求，真正负责权限校验、参数校验和函数执行的是运行时程序。

#### 5.11.5 实现 Agent Loop

```python
import json
from collections import Counter
from time import monotonic


def run_agent(
    goal: str,
    model_decide: Callable,
    max_steps: int = 10,
    max_seconds: int = 60
):
    state = {
        "goal": goal,
        "observations": [],
        "status": "running"
    }

    allowed_tools = {"query_inventory"}
    repeated_actions = Counter()
    start_time = monotonic()

    for step in range(max_steps):

        if monotonic() - start_time >= max_seconds:
            return {
                "status": "timeout",
                "state": state
            }

        context = {
            "goal": state["goal"],
            "observations": state["observations"],
            "tools": [
                {
                    "name": name,
                    "description": TOOLS[name]["description"],
                    "parameters": (
                        TOOLS[name]["schema"]
                        .model_json_schema()
                    )
                }
                for name in allowed_tools
            ]
        }

        raw = model_decide(context)
        decision = Decision.model_validate(raw)

        if decision.type == "final_answer":
            return {
                "status": "completed",
                "answer": decision.answer
            }

        action_key = (
            decision.tool_name,
            json.dumps(
                decision.arguments or {},
                sort_keys=True
            )
        )

        repeated_actions[action_key] += 1

        if repeated_actions[action_key] > 2:
            return {
                "status": "repeated_action",
                "state": state
            }

        try:
            result = execute_tool(
                decision,
                allowed_tools
            )

        except (PermissionError, ValueError) as error:
            result = {
                "status": "error",
                "message": str(error)
            }

        state["observations"].append({
            "step": step + 1,
            "tool": decision.tool_name,
            "result": result
        })

    return {
        "status": "step_limit_reached",
        "state": state
    }
```

这段代码没有依赖一个完整的 Agent Framework，而是通过模型适配函数 `model_decide` 将模型与 Agent Loop 分离。

#### 5.11.6 模拟模型执行

为了不依赖真实模型 API，可以先编写一个模拟模型适配器。

```python
def mock_model(context):
    if not context["observations"]:
        return {
            "type": "tool_call",
            "tool_name": "query_inventory",
            "arguments": {
                "product_id": "P001"
            }
        }

    return {
        "type": "final_answer",
        "answer": "商品 P001 当前可用库存为 0。"
    }


result = run_agent(
    goal="查询商品 P001 当前库存",
    model_decide=mock_model
)

print(result)
```

这个示例的预期结果为：

```python
{
    "status": "completed",
    "answer": "商品 P001 当前可用库存为 0。"
}
```

将模拟适配器替换为真实大模型接口，就可以进一步验证动态工具选择能力。

需要说明的是，这个最小 Runtime 主要用于理解执行机制，并不是生产级实现。它仍然需要增加真实模型协议适配、单次工具调用硬超时、成本控制、持久化、结果验收和完整安全机制。

这些工程组件逐渐组织在一起，就会形成我们后续需要重点研究的 Agent Harness。

## 第 6 章：Workflow 与 Agent 的混合架构

### 6.1 为什么企业 AI 应用需要混合架构？

当我们理解 Workflow 与 Agent 之后，很容易陷入一个问题：

一个企业 AI 系统到底应该选择 Workflow，还是应该选择 Agent？

但实际情况往往不是二选一。

如果业务全部采用 Workflow，系统可能缺少处理未知情况的灵活性。

如果所有业务全部交给 Agent 动态决定，那么确定性的业务规则、系统操作权限、执行成本和异常处理就会变得难以控制。

因此，在我看来，企业 AI 架构设计的重点应该是：

**明确哪些任务需要确定性的流程约束，哪些任务值得交给模型进行动态判断。**

从任务编排方式来看，我将常见 AI 应用归纳为以下五种架构。

![图 5–2–19：五种典型 AI 应用任务编排架构。排列表示模型控制程度，不代表架构优劣或必然演进顺序。](svg/diagram-19.svg)

*图 5–2–19：五种典型 AI 应用任务编排架构。排列表示模型控制程度，不代表架构优劣或必然演进顺序。*

### 6.2 五种典型架构

#### 6.2.1 纯 Workflow

```plaintext
Start → Node A → Node B → Node C → End
```

全部业务逻辑由代码、规则或工作流引擎控制。

适合：

- 数据同步。
- 订单处理。
- 固定审批。
- 财务数据计算。
- 库存校验。

如果传统软件能够稳定地解决这些问题，其实没有必要引入大模型。

#### 6.2.2 Workflow + LLM

```plaintext
Start → 业务节点 → LLM 节点 → 业务校验 → End
```

工作流的执行顺序相对固定，大模型负责其中的语义理解、信息抽取或者内容生成。

这是非常实用的一类 AI 应用架构。

例如：

- 企业知识问答。
- 合同信息抽取。
- 客户意向分类。
- 通话内容质检。
- 销售报告生成。

在这种架构中，LLM 本质上是一个具有语言理解和生成能力的计算节点。

#### 6.2.3 Workflow + Agent

这是在固定的主工作流中嵌入一个或者多个 Agent 节点。

![图 5–2–20：Workflow + Agent：由外层流程约束内部智能体](svg/diagram-20.svg)

*图 5–2–20：Workflow + Agent：由外层流程约束内部智能体*

例如销售异常分析：

1. Workflow 接收用户任务。
2. 查询基础经营数据。
3. Agent 根据异常情况探索原因。
4. Workflow 检查报告格式与引用。
5. 如果有高风险操作，进行人工审批。
6. 返回最终结果。

Agent 仅在需要动态探索的部分拥有执行控制权。

这类模式特别适合已经具有明确主业务流程，但其中存在复杂语义判断和未知异常的企业应用。

#### 6.2.4 Agent + Workflow

在这种结构中，Agent 位于外层，根据用户目标选择调用不同的预定义工作流。

![图 5–2–21：Agent + Workflow：将预定义子工作流作为可调用能力](svg/diagram-21.svg)

*图 5–2–21：Agent + Workflow：将预定义子工作流作为可调用能力*

例如一个企业通用智能助手，可以同时具备：

- 查询客户。
- 查询订单。
- 创建业务报告。
- 申请退款。
- 提交审批。
- 生成采购申请。

Agent 负责识别用户目标、选择正确的业务流程，必要时组合多个流程。

但真正涉及业务写入的操作仍然由相应 Workflow 进行参数校验、权限检查和业务规则判断。

这种模式还有一个非常重要的优势：已有的企业工作流可以直接作为 Agent 的高级工具使用，而不需要全部重新开发。

#### 6.2.5 自主 Agent

自主 Agent 主要针对无法提前确定具体执行路径的开放性任务。

例如：

> 研究某行业的发展趋势，收集不同来源的证据，比较竞争产品，最后生成研究报告。

这类任务很难预先定义每一次检索什么、需要读取多少资料、发现什么矛盾后应该继续研究什么内容。

因此可以给予 Agent 更大的任务规划和行动选择空间。

但所谓自主，并不意味着无限制。

自主 Agent 仍然应该具备：

- 明确的任务目标。
- 工具权限与沙箱。
- 最大执行步数。
- 资源预算。
- 任务终止条件。
- 结果评测与人工干预能力。

### 6.3 如何选择五种不同的任务执行架构？

### 五类架构的能力特征对比（图 5.2-22）

![图 5.2-22：五类架构的能力特征五维对比](svg/diagram-22.svg)

> 交互版见 [FDE-05-P2.html#tool-arch-radar](./FDE-05-P2.html#tool-arch-radar)

选择架构时，我主要会从以下几个维度进行判断：

| 判断维度 | 倾向 Workflow | 倾向 Agent     |
| ---- | ----------- | ------------ |
| 任务步骤 | 可以提前定义      | 无法提前确定       |
| 业务规则 | 明确且稳定       | 需要动态分析       |
| 外部信息 | 已知、结构化      | 需要不断探索       |
| 操作风险 | 高风险写入、审批    | 低风险探索和分析     |
| 运行频率 | 高频重复任务      | 低频复杂任务       |
| 成本要求 | 固定、可预测      | 可为复杂任务投入额外成本 |
| 验收方式 | 明确的结果与状态    | 需要综合评估任务质量   |

这里尤其需要关注任务频率。

同样是销售分析，一份每天固定生成的经营日报，与一次针对突发销售异常的深度调查，可能需要完全不同的架构。

前者更适合 Workflow，后者可能适合 Agent 或混合架构。

### 6.4 实战案例：销售与供应链智能运营平台

结合我之前研究过的销售与供应链智能运营平台，可以进一步理解这些技术如何在企业项目中进行组合。

假设企业已经具备以下系统：

- CRM：客户关系管理系统。
- ERP：企业资源计划系统。
- OMS：订单管理系统。
- WMS：仓储管理系统。
- 财务系统。
- 企业知识库。

企业希望构建一个能够查询销售订单、分析库存异常、提供经营建议的智能运营平台。

#### 6.4.1 基于业务能力进行架构拆分

| 业务需求      | 技术方案                   | 选择原因         |
| --------- | ---------------------- | ------------ |
| 理解用户业务问题  | LLM + 结构化输出            | 自然语言表达具有不确定性 |
| 查询客户信息    | Function Calling / MCP | 调用已有业务接口     |
| 查询销售订单    | API / SQL              | 需要精确业务数据     |
| 检索销售政策    | RAG                    | 获取企业非结构化知识   |
| 查询订单与库存   | 并行 Workflow            | 独立数据源可并行获取   |
| 判断库存是否充足  | 规则引擎                   | 业务判断条件明确     |
| 调查销售异常原因  | Agent                  | 查询路径可能动态变化   |
| 生成经营分析报告  | LLM                    | 综合证据与自然语言生成  |
| 执行高风险业务操作 | Workflow + HITL        | 需要程序约束、审批与审计 |

#### 6.4.2 整体系统架构

![图 5–2–23：销售与供应链智能运营平台混合架构参考设计](svg/diagram-23.svg)

*图 5–2–23：销售与供应链智能运营平台混合架构参考设计*

在这个架构中，整个系统并不需要全部 Agent 化。

订单查询可以直接调用固定工作流，销售分析可以采用 Workflow + LLM，复杂异常诊断才使用 Agent Loop。

业务操作则通过确定性 Workflow 与 HITL 保障执行安全。

#### 6.4.3 核心状态模型

```python
from typing import Annotated, TypedDict
import operator

class OperationState(TypedDict, total=False):
    request_id: str
    user_id: str
    query: str

    intent: str
    entities: dict

    sales_data: dict
    inventory_data: dict
    order_data: dict

    evidence: list[dict]
    findings: list[dict]

    proposed_action: dict
    approval_result: str

    result: str
    errors: Annotated[list[str], operator.add]
```

通过统一 State Schema，可以实现不同业务节点间的数据传递和状态共享。

在具体实现中，还可以使用子图隔离订单查询、库存分析和异常诊断的内部状态，避免所有中间信息都进入全局上下文。

#### 6.4.4 业务路由设计

```python
def business_router(state):
    intent = state["intent"]

    routes = {
        "order_query": "order_workflow",
        "sales_analysis": "sales_workflow",
        "inventory_analysis": "inventory_workflow",
        "exception_analysis": "diagnostic_agent",
        "business_operation": "approval_workflow"
    }

    return routes.get(
        intent,
        "clarify_requirement"
    )
```

第一层由结构化意图识别完成任务分类，第二层再选择相应架构。

对于固定业务任务，不需要每次都启动复杂 Agent。

#### 6.4.5 不同任务的架构执行模拟

### 企业智能运营架构演示（图 5.2-24）

> 交互版见 [FDE-05-P2.html#tool-ops-demo](./FDE-05-P2.html#tool-ops-demo)

这个案例反映了一个重要的工程思想：不能仅仅因为系统被称为 Agent 平台，就让所有请求都通过自主 Agent 处理。

真正合理的架构应该允许系统根据任务性质选择不同的执行模式。

### 6.5 混合架构中的成本、延迟与可靠性

在企业 AI 应用中，技术选型不能只考虑模型是否具有某项能力，还应该考虑调用这项能力需要付出什么成本。

例如，假设某类简单查询采用两种不同架构：

- 方案 A：使用固定 Workflow，进行一次模型意图识别。
- 方案 B：使用自主 Agent，平均进行五次模型决策。

### Workflow 与 Agent 运行成本比较（图 5.2-25）

> 交互版见 [FDE-05-P2.html#tool-cost-cmp](./FDE-05-P2.html#tool-cost-cmp)

但是不能因此直接得出 Workflow 一定比 Agent 更经济的结论。

如果一个复杂问题使用 Workflow 需要预先开发大量业务分支，而且仍然无法覆盖未知情况，那么 Agent 所增加的推理成本可能是值得的。

所以还需要综合比较：

| 评估指标                     | 具体含义           |
| ------------------------ | -------------- |
| Task Success Rate        | 任务完成率          |
| First-pass Success       | 一次执行成功率        |
| P95 Latency              | 95% 的请求在该延迟内完成 |
| Cost per Successful Task | 每个成功完成任务的平均成本  |
| Tool Call Accuracy       | 工具选择与参数正确率     |
| Policy Violation Rate    | 违反业务规则或权限约束的比例 |
| Human Intervention Rate  | 需要人工介入的任务比例    |

其中，我尤其关注 **Cost per Successful Task（单次成功任务成本）**，而不是单纯关注 Token 单价或者模型调用次数。

因为便宜但无法解决问题的系统，同样会产生重试、人工补救和业务损失。

### 6.6 混合架构的设计原则

结合上述技术，我将 AI 应用中的任务编排设计归纳为以下几个原则。

#### 原则一：优先使用最简单的架构

如果一个普通函数能够解决问题，就不需要 Workflow。

如果一个 Workflow 能够解决问题，就不一定需要 Agent。

如果一个 Agent 能够解决问题，就不一定需要 Multi-Agent。

#### 原则二：确定性业务逻辑由程序控制

金额、库存、权限、审批、业务状态等关键逻辑，应当尽可能由代码和业务系统负责。

大模型可以帮助理解、抽取、分析与解释，但不应该绕过既有业务约束。

#### 原则三：将 Agent 自主性限制在必要范围内

可以通过 Workflow、工具白名单、Schema、Skills、执行预算以及人工审批限制 Agent 的行为范围。

#### 原则四：将复杂业务封装为高级能力

与其让 Agent 每次调用五个底层 API 来完成一个标准任务，不如将这套成熟业务流程封装为：

- Workflow。
- MCP Tool。
- 独立业务服务。
- 带有脚本和参考资料的 Skill。

具体封装方式取决于该能力是确定性业务操作、标准化外部能力，还是可复用的方法与经验。

#### 原则五：持续使用评测结果验证架构

不依靠技术流行程度判断架构优劣，而是通过完成率、业务准确率、任务成本、运行延迟和风险指标进行比较。

## 第二部分总结

在这一部分，我主要研究了 AI 应用中如何组织任务、管理执行状态，以及如何将模型能力与传统软件工程进行结合。

![图 5–2–26：AI 任务编排与执行架构知识全景](svg/diagram-24.svg)

*图 5–2–26：AI 任务编排与执行架构知识全景*

如果将这一部分的核心知识进行进一步压缩，可以形成这样一张技术能力表：

| 技术能力             | 解决的核心问题           |
| ---------------- | ----------------- |
| DAG              | 如何描述任务依赖          |
| 状态机              | 如何控制业务状态变化        |
| Workflow         | 如何组织预定义任务流程       |
| State            | 如何保存和传递任务状态       |
| Reducer          | 如何合并多个节点的状态更新     |
| Checkpoint       | 如何恢复中断的任务         |
| Agent            | 如何动态理解并执行任务       |
| Agent Loop       | 如何持续决策、行动和反馈      |
| ReAct            | 如何根据环境反馈选择行动      |
| Plan-and-Execute | 如何组织复杂任务整体规划      |
| Reflection       | 如何利用反馈改进任务结果      |
| Agent Runtime    | 如何组织模型、工具、状态与执行循环 |
| 混合架构             | 如何平衡灵活性与确定性       |

在我看来，企业 AI 应用的发展，并不是从传统 Workflow 单向升级为 Agent，也不是所有 Agent 最终都必须发展为 Multi-Agent。

不同的业务任务需要不同的控制方式。

Workflow 提供确定性的流程组织能力，Agent 提供动态决策与任务探索能力，混合架构则允许我们根据业务需求，在两者之间寻找最合适的工程平衡点。

### 参考资料

1. Yao et al. — [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629)
2. Shinn et al. — [Reflexion: Language Agents with Verbal Reinforcement Learning](https://arxiv.org/abs/2303.11366)
3. Anthropic — [Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)
4. LangGraph — [Graph API](https://docs.langchain.com/oss/python/langgraph/use-graph-api)
5. LangGraph — [Persistence](https://docs.langchain.com/oss/python/langgraph/persistence)
6. LangGraph — [Functional API](https://docs.langchain.com/oss/python/langgraph/functional-api)

### 下一部分：Multi-Agent 多智能体架构

- 第 7 章：多智能体的基本原理
- 第 8 章：主流多智能体架构模式
- 第 9 章：企业多智能体系统的工程实现

第三部分将在当前 Workflow 与 Agent 的基础之上，进一步研究 Supervisor、Sequential、Parallel、Handoff、Hierarchical、Debate / Review 等协作模式，以及不同业务场景下如何选择多智能体架构。
