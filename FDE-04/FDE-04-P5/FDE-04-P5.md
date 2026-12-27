# FDE 企业 AI 交付实战系列 · 第四篇 PART 05（第 14–16 章）
# 第五部分：什么时候应该封装成 MCP，什么时候应该封装成 Skills？

> **风柳骑士 · Knowledge Visualization（知识可视化）**  
> 从企业业务语义，到可复用的业务能力，再到可执行、可治理的智能体运行环境。  
> [打开离线交互版](FDE-04-P5.html) ｜ [返回第四篇总览目录](../index.html)

---
## 写在第五部分之前


在前面的四个部分中，我们已经花费了大量篇幅研究企业数据治理、主数据管理、实体对齐、Ontology（本体建模）、知识工程、RAG（检索增强生成）以及 Semantic Layer（语义层）。


这些技术看起来属于不同的研究方向，但是站在 FDE（Forward Deployed Engineer，前线部署工程师）的角度，它们实际上都在解决同一个问题：


**如何将一家企业原本分散在业务系统、数据、文档、制度和专家经验中的能力，转化为 AI 可以理解和使用的能力？**


但是，能够理解业务，并不意味着能够完成业务。


例如，在电力营销系统中，AI 已经知道什么是客户、什么是用电账户、什么是欠费金额，也知道客户与账单、计量设备、催缴工单之间的关系。


那么接下来呢？


当业务人员提出：


> 帮我分析当前辖区内的高风险欠费客户，判断欠费原因，制定差异化处理方案，并对符合条件的客户发起催缴任务。


AI 应该如何完成这件事情？


哪些能力应该封装成 API？哪些应该通过 MCP 暴露？哪些应该沉淀成 Skills？哪些必须使用确定性的 Workflow（工作流）？哪些可以交给 Agent（智能体）自主规划？


以及，当企业拥有几百种业务对象、上千个业务接口和几十种业务流程时，我们是否还应该把所有工具、所有技能、所有业务知识一次性塞进大模型的上下文？


这些问题，正是第五部分需要深入研究的内容。


![图 4.5-01 从企业数据治理到智能体业务执行的能力演进](svg/4.5-01.svg)
*图 4.5-01　从企业数据治理到智能体业务执行的能力演进*


我认为，这一部分对于理解企业 AI 的工程化建设非常重要。


尤其是在 MCP、Skills、Agent、Harness 等概念不断出现的背景下，如果没有一套清晰的业务能力分层方法论，企业很容易将不同层次的技术混在一起，最终建设出一个工具很多、技能很多、模型很强，却难以稳定交付业务价值的系统。


## 第 14 章：企业业务能力的分层封装


### 14.1 企业真正需要封装的不是接口，而是业务能力


在传统企业软件开发中，我们通常围绕功能模块、数据库和 API（应用程序编程接口）进行系统建设。


例如，一个 CRM（客户关系管理系统）可能提供以下接口：


```text
GET  /customers/{id}
GET  /customers/{id}/orders
GET  /customers/{id}/payments
GET  /customers/{id}/follow-ups

POST /follow-up-tasks
POST /customer-tags
```


对于传统软件开发人员来说，这些接口已经足够使用。


因为开发人员知道业务背景，知道应该在什么情况下调用哪个接口，也知道调用这些接口之前需要进行哪些判断。


但是，对于一个大模型来说，情况并不完全一样。


假设我们将这些接口直接暴露给 Agent，然后要求它完成客户流失风险分析。


Agent 需要自行判断：


- 客户身份应该如何确定？
- 哪些订单属于有效订单？
- 退款订单是否需要排除？
- 最近一次跟进时间如何定义？
- 什么样的客户属于流失风险客户？
- 哪些客户可以被自动创建跟进任务？
- 哪些客户已经明确拒绝营销触达？


如果这些业务语义没有经过治理，那么即使每一个 API 都能够正常调用，Agent 最终完成的业务任务也可能是错误的。


这里存在一个重要的区别。


| 封装对象     | 主要解决的问题           |
| -------- | ----------------- |
| 数据库接口    | 如何读取或写入数据         |
| API      | 如何调用软件系统功能        |
| 业务服务     | 如何完成具有业务含义的操作     |
| Ontology | 如何定义业务对象、关系和动作    |
| MCP      | 如何标准化地向 AI 应用提供能力 |
| Skills   | 如何沉淀可复用的任务经验和操作方法 |
| Workflow | 如何按照明确的执行逻辑完成任务   |
| Harness  | 如何管理整个智能体执行环境     |


这些能力不是互相替代的关系。


它们分别解决企业 AI 系统中不同层次的问题。


### 14.2 企业业务能力的七层封装模型


结合前面关于数据治理和本体建模的研究，我将企业业务能力的封装划分为七个逻辑层次。


这是一套面向 FDE 交付的参考模型，并不是某个厂商规定的技术标准。


![图 4.5-02 面向企业 AI 的业务能力逻辑分层](svg/4.5-02.svg)
*图 4.5-02　面向企业 AI 的业务能力逻辑分层*


#### L1：Data / Infrastructure——数据与基础设施


这一层主要提供企业业务运行所依赖的数据与计算资源。


包括关系数据库、数据仓库、向量数据库、图数据库、对象存储、消息队列、计算引擎以及企业已有的信息化系统。


这一层主要回答：


**企业的数据在哪里，如何存储，如何计算？**


#### L2：Business Service / API——业务服务与接口


这一层负责实现具体的业务逻辑。


例如：


```text
get_customer_profile(customer_id)calculate_overdue_balance(account_id)get_payment_history(account_id)create_collection_task(customer_id)cancel_collection_task(task_id)
```


业务服务应该负责参数校验、业务规则、事务处理、数据一致性以及系统权限。


这些能力不能因为引入了 Agent，就全部转移到大模型中。


#### L3：Ontology / Semantic Layer——业务语义层


这一层负责定义业务世界。


例如：


```directory
Customer（客户）
    ├── owns → Account（用电账户）
    ├── has → Bill（账单）
    ├── has → Payment（缴费记录）
    └── has → CollectionTask（催缴任务）
```


同时定义欠费金额、逾期天数、欠费率等业务指标，以及创建催缴任务需要满足的业务条件。


这一层主要回答：


**这些数据和接口在企业业务中究竟代表什么？**


#### L4：MCP / Tool Adapter——AI 能力接入层


MCP（Model Context Protocol，模型上下文协议）可以将企业已有的业务服务，通过标准化的方式提供给 AI 应用。


Tool Adapter（工具适配器）则负责将不同类型的企业接口转换为 Agent 可以调用的工具。


需要注意的是，MCP 并不是唯一的工具接入方式。


Function Calling（函数调用）、直接 SDK（软件开发工具包）调用、HTTP API 以及框架内部工具注册，都可以成为企业 Agent 的工具接入方式。


#### L5：Skills / Workflow——经验与流程复用层


Skills（技能）主要用于沉淀完成某一类任务所需要的方法、领域知识、操作指南、参考材料以及可选的执行脚本。


Workflow 则主要用于定义明确的执行顺序、条件分支、状态转换、异常处理和人工审核。


两者可以组合使用。


例如，一个欠费分析 Skill 可以指导 Agent 如何进行诊断，而真正的催缴任务创建流程则可以由 Workflow 负责。


#### L6：Agent——智能体任务执行层


Agent 负责理解用户目标，根据当前业务上下文选择适当的技能和工具，并在允许的范围内动态规划任务。


它不需要重新实现企业所有业务逻辑。


相反，它应该尽可能复用已经存在的业务服务、知识资产、语义模型和工作流。


#### L7：Harness——智能体运行治理层


Harness 可以理解为智能体运行支撑与约束体系。


它负责为 Agent 提供上下文、工具、技能、状态、权限、执行环境、观测能力、评测能力以及失败恢复机制。


这里所说的 Harness 并不是一个具有统一行业实现标准的软件组件，而是一组围绕智能体可靠运行而建设的工程能力。


### 14.3 API、MCP、Skills、Workflow 的本质区别


我们可以用一个相对简单的业务场景理解这四者。


假设企业希望 AI 完成一项客户欠费分析任务。


![图 4.5-03 API、MCP、Skills 与 Workflow 的职责边界](svg/4.5-03.svg)
*图 4.5-03　API、MCP、Skills 与 Workflow 的职责边界*


| 对比维度     | API        | MCP           | Skills   | Workflow   |
| -------- | ---------- | ------------- | -------- | ---------- |
| 核心定位     | 系统功能接口     | AI 能力连接协议     | 可复用任务经验  | 流程执行机制     |
| 主要消费者    | 软件程序       | AI 应用与宿主      | Agent    | 程序或 Agent  |
| 主要载体     | HTTP、RPC 等 | 协议消息与能力定义     | 指令、文档、脚本 | 代码、DSL、状态图 |
| 是否直接执行任务 | 可以         | 可发起工具调用       | 取决于运行环境  | 可以         |
| 是否表达业务经验 | 部分         | 可以提供描述        | 核心职责     | 可以固化       |
| 是否强制流程顺序 | 不一定        | 不负责整体编排       | 通常不能强制   | 可以         |
| 是否提供安全边界 | 需要服务端实现    | 支持相关机制，仍需业务授权 | 不能单独保证   | 需要执行层实现    |


这里有两个非常容易产生误解的地方。


第一，MCP 不等于 Tool（工具）。MCP 是一种协议，Tool 是可以通过 MCP 暴露的一类能力。


第二，Skills 不等于 Workflow。Skills 可以告诉 Agent 应该如何完成任务，但仅凭一份技能说明，并不能保证 Agent 每一次都严格按照规定顺序执行。


对于高风险企业业务，这两个区别非常重要。


### 14.4 MCP 的本质：标准化连接，而不是重新实现业务


很多企业在建设 MCP Server（MCP 服务端）时，会产生一种冲动：将原本存在于企业业务系统中的功能，重新在 MCP Server 中实现一遍。


我认为，这通常不是一个合理的设计。


例如，企业 ERP 系统已经存在订单审核接口，那么 MCP Server 应该尽可能复用已有的订单审核业务服务，而不是重新实现一套订单审核规则。


![图 4.5-04 MCP 服务端与企业已有业务服务的关系](svg/4.5-04.svg)
*图 4.5-04　MCP 服务端与企业已有业务服务的关系*


在 MCP 架构中，通常涉及三个核心角色。


| 角色          | 主要职责                       |
| ----------- | -------------------------- |
| Host（宿主应用）  | 管理 AI 应用、模型交互、客户端连接与用户体验   |
| Client（客户端） | 与对应 MCP Server 建立连接并进行协议交互 |
| Server（服务端） | 提供工具、资源、提示模板等能力            |


MCP 使用 JSON-RPC 2.0 作为协议消息基础。具体传输机制、授权机制以及能力支持，需要根据采用的协议版本和 SDK 实现确定。


对于企业 FDE 来说，更重要的是理解 MCP Server 应该承担什么职责。


它可以进行协议适配、输入结构校验、业务接口映射、身份上下文传递、错误转换和调用审计。


但核心业务规则仍然应该由可信的企业业务服务负责。


### 14.5 MCP 的三种核心服务端能力


MCP 并不只有 Tools。


它还定义了 Resources（资源）和 Prompts（提示模板）等服务端能力。


![图 4.5-05 MCP 服务端核心能力及企业应用示例](svg/4.5-05.svg)
*图 4.5-05　MCP 服务端核心能力及企业应用示例*


#### Tools：工具


适合暴露具有明确输入和输出的可调用能力。


例如：


```text
query_overdue_customers
get_customer_profile
get_payment_history
query_metric
create_collection_task
```


#### Resources：资源


适合暴露可读取的上下文信息。


例如：


```yaml
ontology://objects/Customer
ontology://objects/Account
ontology://links/Customer.owns.Account

metric://definitions/overdue_balance

policy://collection/current
```


这些 URI（统一资源标识符）是本文设计的企业资源命名示例，并不是 MCP 规定的企业本体命名标准。


Agent 宿主可以根据任务需要读取相关对象定义、指标口径和业务制度，而不必将所有内容提前加载到上下文中。


#### Prompts：提示模板


适合提供具有参数的、可复用的任务提示模板。


例如：


```text
analyze_customer_overdue

参数：
- customer_id
- analysis_period
- report_type
```


MCP Prompts 与 Skills 存在一定的功能重叠，但并不完全相同。


一个 Skill 可以包含任务说明、参考文档、脚本、输出模板、异常处理指南等多种资源。


MCP Prompt 则主要提供协议层面的可复用提示模板。


### 14.6 从传统 API 到 MCP Tool 的工程封装


下面我们使用电力营销欠费分析场景，设计一个业务能力的 MCP 封装。


首先，原有业务服务负责真正的欠费查询。


```python
class BillingService:    async def query_overdue_balance(        self,        account_id: str,        as_of: str,        principal    ):        # 1. 校验账户访问权限        # 2. 查询已确认的应收账款        # 3. 排除已结清及不符合口径的账款        # 4. 按指定日期计算欠费        # 5. 返回指标定义与来源        ...
```


这里的 `principal` 表示经过认证的调用者身份。


它应该由可信服务端上下文提供，而不是由大模型自行填写。


接下来，可以定义面向 Agent 的工具输入和输出。


```python
from decimal import Decimalfrom datetime import datefrom pydantic import BaseModel, Fieldclass OverdueQueryInput(BaseModel):    account_id: str = Field(        description="企业主数据中的用电账户唯一标识"    )    as_of: date = Field(        description="欠费计算截止日期"    )class OverdueQueryOutput(BaseModel):    account_id: str    overdue_balance: Decimal    currency: str = "CNY"    overdue_days: int    metric_version: str    data_as_of: str    source_refs: list[str]    execution_id: str
```


与普通接口相比，这个工具不仅返回欠费金额，还返回指标版本、数据时间、证据来源以及执行记录。


这是因为 Agent 后续可能需要将这一结果与知识检索、对象关系查询以及其他指标结果进行融合。


#### MCP Server 封装示例


```python
from datetime import datefrom mcp.server.fastmcp import FastMCPmcp = FastMCP("electricity-marketing")@mcp.tool()async def query_overdue_balance(    account_id: str,    as_of: date) -> dict:    """    查询指定用电账户在截止日期的已确认欠费金额。    适用于欠费诊断、客户风险分析及催缴前核查。    返回结果包含指标口径版本、数据时间和证据来源。    本工具为只读工具，不会创建催缴任务，    也不会修改客户或账单状态。    """    principal = get_verified_principal()    result = await billing_service.query_overdue_balance(        account_id=account_id,        as_of=as_of.isoformat(),        principal=principal    )    return result.model_dump(mode="json")if __name__ == "__main__":    mcp.run()
```


这段代码展示的是 MCP 适配层的实现骨架。其中身份获取、业务服务初始化、部署配置和异常处理需要结合实际项目实现，并不是可以直接连接企业生产系统的完整程序。


这里最值得关注的，其实是工具描述。


工具描述不应该只是：


```text
查询欠费金额。
```


而应该明确说明工具的业务含义、适用场景、输入要求、返回结果以及是否存在副作用。


因为这些信息将直接影响 Agent 的工具选择质量。


### 14.7 如何设计一个高质量的企业 Tool Schema？


Tool Schema（工具结构定义）是连接大模型与企业业务能力的重要契约。


一个高质量的企业工具，至少需要回答六个问题。


![图 4.5-06 企业 AI 工具契约的六个核心设计维度](svg/4.5-06.svg)
*图 4.5-06　企业 AI 工具契约的六个核心设计维度*


例如，企业可以在内部建立一份比 MCP 原生工具定义更加丰富的 Tool Registry（工具注册中心）。


```yaml
tool_id: billing.query_overdue_balance

version: "1.2.0"

display_name: 查询账户欠费金额

business_domain: electricity_marketing

object_types:
  - Account
  - Bill

capability_type: read

required_permissions:
  - billing.overdue.read

risk_level: low

side_effects: false

input_schema:
  account_id:
    type: string
    required: true

  as_of:
    type: date
    required: true

output_schema:
  overdue_balance:
    type: decimal
    currency: CNY

  metric_version:
    type: string

  source_refs:
    type: array

execution_policy:
  timeout_ms: 3000
  max_retries: 2

owner: billing_service_team
```


这份 YAML 是企业内部能力治理规范的示例，并不是 MCP 原生协议要求所有工具具备的字段。


通过这样的注册中心，我们可以将工具与业务本体、业务权限、风险等级、数据血缘以及服务负责人关联起来。


后续 Harness 就可以根据这些元数据，动态决定哪些工具应该提供给当前 Agent。


### 14.8 工具粒度：应该封装原子能力，还是复合能力？


这是 FDE 在实际项目中经常遇到的问题。


假设我们需要支持客户欠费诊断。


一种方案是封装大量原子工具。


```text
get_customer
get_accounts
get_bills
get_payments
get_disputes
get_collection_history
get_customer_tags
```


另一种方案是封装一个复合工具。


```text
get_customer_overdue_context
```


这个复合工具内部自动获取客户、账户、账单、缴费记录、争议记录和历史催缴情况。


两种方案各有优缺点。


![图 4.5-07 原子工具与复合业务工具的设计差异](svg/4.5-07.svg)
*图 4.5-07　原子工具与复合业务工具的设计差异*


| 维度         | 原子工具        | 复合工具     |
| ---------- | ----------- | -------- |
| 复用灵活性      | 较高          | 取决于场景    |
| Agent 调用次数 | 通常较多        | 通常较少     |
| 业务逻辑位置     | Agent 或上层编排 | 业务服务内部   |
| 参数错误风险     | 多次调用累积      | 可集中校验    |
| 可维护性       | 单个工具简单      | 复合逻辑可能复杂 |
| 适合场景       | 探索性分析       | 高频稳定业务任务 |


我的设计原则是：


**底层业务服务保持原子化，面向 Agent 的工具可以根据高频业务场景进行适度聚合。**


例如，客户查询、账单查询和缴费查询仍然是独立业务服务。


但是，对于高频欠费诊断场景，可以额外提供一个聚合工具。


这样既保留了底层能力的复用性，又减少了 Agent 不必要的规划和调用负担。


#### 工具粒度与任务延迟交互实验


#### 工具封装粒度实验台

> **离线交互实验**（完整动态滑块请在 [FDE-04-P5.html](FDE-04-P5.html#lab-granularity) 中体验）：默认参数——底层业务查询数量 `6 个`、单轮模型推理耗时 `800 ms`、单次业务接口耗时 `300 ms`、允许并发查询数量 `3 个`。结果：原子工具逐次串行调用 **7.40 s**、Agent 一次规划并行调用 **2.20 s**、复合工具内部并行执行 **2.30 s**；复合工具相对串行节省 **68.9%**，模型推理轮次 **2 轮**。
>
> *教学估算：假设各底层查询相互独立、耗时相同，复合服务额外开销为 100 ms。未计入网络波动、模型排队、重试和上下文长度变化。*


这个实验还说明了一件事情：复合工具并不一定比 Agent 的并行工具调用更快。


复合工具真正的价值，除了减少不必要的模型推理轮次，还在于将稳定的业务逻辑、错误处理、权限控制和结果聚合集中到确定性的服务内部。


### 14.9 Read Tool 与 Write Tool 必须区别治理


在企业 Agent 系统中，所有工具都可以调用，并不意味着所有工具都应该拥有相同的权限。


我们可以首先将工具分成两大类。


Read Tool（只读工具）主要用于获取业务事实。


Write Tool（写入工具）则会改变企业业务状态。


| 业务能力     | 工具类型           | 典型风险      |
| -------- | -------------- | --------- |
| 查询客户信息   | Read           | 隐私与越权访问   |
| 查询欠费金额   | Read           | 敏感财务信息泄露  |
| 生成风险分析报告 | Read / Compute | 错误分析      |
| 创建催缴工单   | Write          | 重复任务、不当催缴 |
| 修改客户标签   | Write          | 错误业务分类    |
| 发起退款     | Write          | 资金损失      |
| 修改计量配置   | Write          | 计费异常      |
| 执行批量营销触达 | Write          | 合规、客户体验风险 |


只读工具并不是没有风险，但是写入工具通常需要更加严格的业务状态校验和执行治理。


![图 4.5-08 企业只读工具与写入工具的差异化治理](svg/4.5-08.svg)
*图 4.5-08　企业只读工具与写入工具的差异化治理*


MCP 工具定义中的只读、破坏性、幂等性等注解可以帮助宿主理解工具特征，但这些注解不能代替真正的安全控制。


企业必须在服务端重新验证权限、业务状态、审批结果以及执行参数。


## 第 15 章：Skills 与 MCP 的选择方法论


### 15.1 Skills 的出现，本质上解决了什么问题？


在传统的软件开发中，如果企业希望复用某一项能力，通常会将其封装成函数、类、服务或者 API。


但是，企业中还有一类非常重要的资产，并不容易直接封装成函数。


那就是人的工作经验。


例如，一名具有十年工作经验的电力营销专家，在分析客户欠费问题时，可能会遵循这样一套思路：


首先判断客户属于居民客户、工商业客户还是其他特殊类型客户；然后判断欠费是短期逾期还是长期拖欠；再查看客户历史缴费习惯、账单争议、计量异常和历史催缴记录；最后结合业务制度制定处理方案。


这些经验有些可以通过确定性的规则表达，有些则需要根据具体业务情况进行综合判断。


如果我们将所有经验都写进 Agent 的 System Prompt（系统提示词），随着业务场景不断增加，最终就会形成一个非常庞大、难以维护的提示词。


如果我们将所有经验都写成代码，那么对于大量具有开放性、灵活性和不确定性的业务任务，开发成本又会非常高。


Skills 提供了另外一种思路。


**将完成某一类任务所需要的业务知识、操作方法、工具使用指南、参考资料和执行脚本，组织成一个可以被 Agent 按需加载的能力单元。**


![图 4.5-09 企业专家经验向 Agent Skills 的转化过程](svg/4.5-09.svg)
*图 4.5-09　企业专家经验向 Agent Skills 的转化过程*


从这个角度来看，Skills 不仅仅是一种 AI Coding（AI 编程）工具中的能力组织方式。


它同样可以成为企业业务经验工程化的一种重要载体。


对于 FDE 来说，这甚至可能成为一种长期积累行业 Know-how（行业经验与诀窍）的方式。


### 15.2 Skills、Prompt、SOP、Workflow 之间的关系


Skills 并不是凭空出现的技术概念。


如果我们回顾企业知识管理和软件工程的发展，会发现它与很多已有的方法存在联系。


| 概念          | 核心作用              | 典型表现形式     |
| ----------- | ----------------- | ---------- |
| Prompt      | 指导模型完成某次任务        | 提示文本       |
| SOP         | 规范人员的业务操作         | 标准作业程序文档   |
| Playbook    | 提供场景化处理策略         | 操作手册、决策指南  |
| Skills      | 组织 Agent 可复用的任务能力 | 指令、参考资料、脚本 |
| Workflow    | 执行明确的业务流程         | 状态机、流程图、代码 |
| Rule Engine | 强制执行确定性业务规则       | 规则表、表达式、代码 |


SOP（Standard Operating Procedure，标准作业程序）通常是面向人的。


Skills 则可以在 SOP 的基础上进一步补充 Agent 所需要的工具说明、输入输出约定、证据要求、异常处理以及任务边界。


但并不是将一份 SOP 文档改名为 `SKILL.md`，就完成了企业技能建设。


真正高质量的 Skill，需要对原本面向人的经验进行重新组织。


#### 从人类 SOP 到 Agent Skill


以客户欠费诊断为例。


传统 SOP 可能这样描述：


> 查询客户欠费情况，结合历史缴费记录分析欠费原因，必要时发起催缴任务。


对于一名熟悉业务的员工来说，这段话可能已经足够。


但对于 Agent 来说，它还需要知道：


| 需要补充的信息 | 具体内容                  |
| ------- | --------------------- |
| 任务触发条件  | 用户提出欠费诊断、风险分析等请求      |
| 对象类型    | Customer、Account、Bill |
| 数据来源    | 账单服务、缴费服务、主数据服务       |
| 工具使用方法  | 如何查询客户、欠费、争议和历史记录     |
| 指标口径    | 使用已治理的欠费金额定义          |
| 判断方法    | 区分逾期、争议、计量异常等情况       |
| 证据要求    | 每条关键结论需要关联证据          |
| 业务边界    | 不允许自行修改账单或客户状态        |
| 输出规范    | 事实、风险、假设、建议、缺失证据      |
| 异常处理    | 数据缺失、身份歧义、权限不足时如何处理   |


这实际上是一个从 Human-readable Knowledge（人类可读知识）向 Agent-consumable Knowledge（智能体可消费知识）转化的过程。


### 15.3 一个完整的企业 Skill 应该包含哪些内容？


以目前常见的基于 `SKILL.md` 的技能组织方式为例，可以将一个企业 Skill 设计成如下结构。


```directory
customer-overdue-diagnosis/
│
├── SKILL.md
│
├── references/
│   ├── business-glossary.md
│   ├── ontology-mapping.md
│   ├── overdue-metric-definition.md
│   ├── diagnosis-methodology.md
│   └── collection-policy-reference.md
│
├── scripts/
│   ├── calculate_overdue_features.py
│   ├── validate_evidence.py
│   └── generate_report.py
│
├── assets/
│   ├── report-template.md
│   └── output-schema.json
│
└── tests/
    ├── normal_overdue.json
    ├── disputed_bill.json
    ├── missing_data.json
    └── unauthorized_action.json
```


其中 `SKILL.md` 是技能的主要入口。


`references/` 用于存放需要按需读取的业务知识。


`scripts/` 用于存放确定性计算、格式转换和结果验证等程序。


`assets/` 用于存放报告模板、结构定义等资源。


`tests/` 是本文建议企业额外建设的评测目录，并不是所有 Skills 运行环境都规定必须存在的标准目录。


![图 4.5-10 企业业务 Skill 的工程化组成](svg/4.5-10.svg)
*图 4.5-10　企业业务 Skill 的工程化组成*


对于企业项目而言，我特别建议将业务评测用例与 Skill 一起进行版本管理。


因为一个 Skill 在不断迭代之后，可能出现某些业务场景效果提升，但其他场景效果下降的情况。


没有回归评测，就很难判断技能修改是否真正有效。


### 15.4 Progressive Disclosure：技能为什么应该按需加载？


Progressive Disclosure（渐进式披露）是 Skills 体系中非常值得关注的一种设计思想。


假设一家企业拥有 100 个业务技能。


每个技能平均包含：


- 100 Token 的技能名称、描述等元数据；
- 2,000 Token 的主要操作说明；
- 8,000 Token 的参考知识与案例。


如果我们将全部技能内容一次性加载给大模型，那么仅技能部分就可能占用：


$$
100 \times (100 + 2000 + 8000) = 1,010,000\ \text{Tokens}
$$


Token（模型处理文本的基本计量单位）数量的增加，不仅意味着上下文资源消耗，还可能带来模型注意力分散、无关信息干扰以及工具选择难度增加等问题。


因此，可以采用分层加载策略。


![图 4.5-11 Skills 的三级渐进式加载机制](svg/4.5-11.svg)
*图 4.5-11　Skills 的三级渐进式加载机制*


第一层主要用于让 Agent 知道有哪些技能可以使用。


第二层用于在识别出相关任务之后，加载对应技能的主要说明。


第三层则根据实际任务需要，进一步读取相关业务知识、案例和执行脚本。


需要注意的是，脚本可以在运行环境中执行，并不意味着脚本的全部源代码都必须进入模型上下文。


对于大量企业技能，还可以先通过权限过滤、业务域匹配和技能检索缩小候选范围，再将候选技能元数据提供给 Agent。


#### Skills 上下文消耗实验


#### 企业 Skills 上下文预算实验台

> **离线交互实验**（完整动态滑块请在 [FDE-04-P5.html](FDE-04-P5.html#lab-context-budget) 中体验）：默认参数——企业技能总数量 `100 个`、当前任务激活技能数 `2 个`、每个技能元数据 `100 Tokens`、每个技能主要说明 `2,000 Tokens`、每个技能参考资料 `8,000 Tokens`、激活技能资料读取比例 `25%`。结果：全部加载 **1,010,000 Tokens**，渐进式加载 **18,000 Tokens**，理论技能上下文节省比例 **98.22%**。
>
> *本实验仅计算技能相关文本，不包含系统提示词、对话历史、工具 Schema、工具返回结果和模型输出。实际 Token 消耗取决于宿主实现。*


通过这个实验可以发现，Skills 的价值不仅是复用任务经验，还包括对智能体上下文进行更加精细化的组织。


但是，不能简单地认为只要采用 Skills，系统就一定会节省大量 Token。


如果宿主在每一次任务中仍然加载全部技能内容，或者激活技能之后无差别读取所有参考资料，那么渐进式加载的价值就无法发挥出来。


这也是为什么 Skills 最终需要与 Harness 结合起来。


### 15.5 电力营销实战：构建客户欠费诊断 Skill


下面我们完整设计一个企业级业务 Skill 的主要入口文件。


这个 Skill 的目标不是直接完成所有催缴动作，而是指导 Agent 进行可信的欠费诊断，并在满足条件时向受控业务流程提交动作建议。


#### SKILL.md


```markdown
---
name: customer-overdue-diagnosis
description: >
  分析电力营销客户的欠费情况、历史缴费行为、
  账单争议和相关业务风险，生成具有证据支持的
  欠费诊断报告与处理建议。
---

# 客户欠费诊断技能

## 1. 任务目标

基于可信的客户、账户、账单和缴费数据，
识别客户欠费事实、风险特征及待验证原因。

输出具有业务证据支持的诊断报告。

## 2. 适用场景

- 客户欠费情况查询与分析
- 长期欠费客户风险诊断
- 客户历史缴费行为分析
- 催缴前的业务核查
- 账单争议与欠费异常分析

## 3. 前置条件

必须确认：

1. 客户或账户的唯一业务标识。
2. 当前用户具备相应数据访问权限。
3. 分析时间范围已经明确。
4. 欠费指标使用已发布的有效口径。

如果客户身份存在歧义，应请求澄清。

## 4. 业务对象

主要涉及：

- Customer：客户
- Account：用电账户
- Bill：账单
- Payment：缴费记录
- Dispute：账单争议
- CollectionTask：催缴任务

对象定义及关系参见：

references/ontology-mapping.md

## 5. 推荐工具

- resolve_entity
- get_customer_profile
- query_overdue_balance
- get_payment_history
- get_bill_disputes
- get_collection_history
- search_business_policy
- run_overdue_risk_rule

仅使用运行环境实际提供且授权的工具。

## 6. 分析流程

### Step 1：确认业务对象

识别客户及其关联账户。

不得根据客户名称自行构造对象 ID。

### Step 2：获取欠费事实

查询欠费金额、逾期天数、
账单状态和历史缴费记录。

记录指标版本和数据时间。

### Step 3：分析风险特征

检查：

- 欠费持续时间
- 历史缴费规律
- 欠费金额变化
- 是否存在账单争议
- 是否存在计量异常
- 是否存在重复催缴任务

### Step 4：检索适用制度

根据业务区域、客户类型、
分析日期和当前权限检索有效制度。

### Step 5：形成诊断结论

区分：

- 已确认事实
- 规则命中结果
- 待验证原因
- 缺失证据
- 建议处理方式

### Step 6：输出业务报告

使用 assets/report-template.md。

关键业务事实必须关联证据 ID。

## 7. 执行边界

本技能默认只读。

不得自行：

- 修改客户资料
- 调整欠费金额
- 修改账单状态
- 发送催缴通知
- 创建实际催缴任务

如用户明确提出业务动作请求，
应进入独立的授权和审批工作流。

## 8. 异常处理

如果存在权限不足、数据冲突、
数据过期或关键证据缺失：

不得编造数据。

应说明问题并返回可验证的部分结果。

## 9. 结果要求

输出必须符合：

assets/output-schema.json
```


这份 Skill 中最值得关注的不是具体的 Markdown 格式，而是它已经将企业的业务对象、业务知识、指标语义、工具能力、证据要求以及动作边界连接起来。


前面所建设的 Ontology 并没有被丢弃。


它成为 Skill 理解业务对象和业务关系的基础。


前面所建设的 Semantic Layer 也没有被丢弃。


它成为 Skill 获取可信业务指标的基础。


而 MCP，则可以成为 Skill 所需要的业务工具的一种接入方式。


### 15.6 Skills 与 MCP 如何协同完成一次业务任务？


我们可以使用一个具体的业务问题，观察 Skills 和 MCP 在执行过程中分别承担什么职责。


用户提出：


“帮我分析客户 C001 为什么长期欠费，并判断是否适合发起催缴任务。”


![图 4.5-12 Skills 与 MCP 协同完成企业业务诊断的逻辑时序](svg/4.5-12.svg)
*图 4.5-12　Skills 与 MCP 协同完成企业业务诊断的逻辑时序*


在这个过程中，Skill 告诉 Agent：


欠费诊断应该获取哪些信息，应该如何区分事实与假设，应该如何组织报告，以及什么情况下不能直接执行催缴。


MCP 则帮助 Agent 获取真实的业务数据，调用企业已有的业务服务。


如果 MCP Server 暂时不可用，而企业还提供直接 API 或内部 SDK，那么在权限和运行策略允许的情况下，Skill 仍然可以通过其他接入方式完成任务。


这说明：


**Skills 与 MCP 并不是强绑定关系。**


Skill 可以使用 MCP 工具，也可以使用直接注册的函数、CLI（命令行接口）、企业 SDK 或其他受控能力。


MCP 工具也可以被不使用 Skills 的 AI 应用调用。


两者真正的关系，是任务经验与执行能力之间的组合。


### 15.7 什么时候应该封装成 MCP？


对于 FDE 来说，当我们面对一个企业已有能力时，可以从以下几个角度判断是否适合通过 MCP 暴露。


| 判断维度 | 适合采用 MCP 的情况         |
| ---- | -------------------- |
| 能力性质 | 存在明确的可调用服务或可读取资源     |
| 输入输出 | 可以定义相对稳定的结构          |
| 数据来源 | 需要访问实时企业系统           |
| 复用范围 | 多个 Agent 或 AI 应用需要共享 |
| 接入方式 | 希望减少不同宿主的重复适配        |
| 权限治理 | 能够建立明确的服务端访问控制       |
| 生命周期 | 能力可以独立版本化和维护         |


例如：


查询客户信息、查询订单状态、计算标准经营指标、获取合同内容、查询库存、提交已授权的审批请求，都可以成为适合通过 MCP 提供的能力。


但是，并不是所有 API 都需要封装成 MCP。


如果某个能力只在一个内部 Workflow 中使用，调用方式已经稳定，并且不存在跨宿主复用需求，那么直接调用业务 SDK 或 API 可能更加简单。


FDE 需要考虑实际的工程投入和维护成本，而不是为了使用 MCP 而使用 MCP。


### 15.8 什么时候应该封装成 Skills？


当一个企业任务具有以下特征时，我会优先考虑将其沉淀为 Skill。


| 判断维度 | 适合采用 Skills 的情况    |
| ---- | ------------------ |
| 任务性质 | 一类可重复出现的复杂业务任务     |
| 经验依赖 | 需要行业知识和专家经验        |
| 执行方式 | 不同任务可能需要不同工具组合     |
| 结果形式 | 存在相对稳定的输出规范        |
| 业务判断 | 需要结合上下文进行灵活分析      |
| 知识维护 | 方法、案例和参考资料需要持续更新   |
| 复用价值 | 多个 Agent 或业务人员可以复用 |


例如，行业调研、客户业务诊断、欠费原因分析、经营异常分析、销售机会分析、项目需求梳理、合同风险初步审查等任务，都适合沉淀为 Skills。


但如果某一项能力具有完全确定的输入、计算逻辑和输出结果，那么直接编写函数或者业务服务通常更加合适。


例如：


```python
def calculate_conversion_rate(    converted: int,    total: int) -> float | None:    if total == 0:        return None    return converted / total
```


这类计算逻辑没有必要让大模型每一次根据 Skill 的描述重新推导。


可以由 Skill 指导 Agent 何时使用这项计算能力，但具体计算应该交给确定性程序。


### 15.9 什么时候应该使用 Workflow，而不是只依赖 Skills？


这是企业 AI 交付中最重要的边界之一。


假设我们设计了一个退款处理 Skill。


Skill 中写明：


```text
1. 查询订单。
2. 核查退款资格。
3. 计算可退金额。
4. 获取财务审批。
5. 执行退款。
6. 更新订单状态。
```


但是，仅凭这段技能说明，我们不能保证 Agent 永远不会跳过第四步。


因此，如果某些业务步骤必须执行、不能跳过，并且涉及资金、权限、客户权益或者企业核心业务状态，就需要将这些约束放入确定性的 Workflow 或业务服务中。


![图 4.5-13 Skills 的柔性指导与 Workflow 的强制流程控制](svg/4.5-13.svg)
*图 4.5-13　Skills 的柔性指导与 Workflow 的强制流程控制*


我们可以进一步将企业任务划分为三种类型。


| 任务类型   | 典型场景       | 推荐实现                   |
| ------ | ---------- | ---------------------- |
| 确定性任务  | 指标计算、状态校验  | 函数、业务服务                |
| 半确定性任务 | 异常诊断、风险分析  | Skills + Tools + Agent |
| 强约束任务  | 审批、退款、资金操作 | Workflow + 业务服务 + HITL |


HITL（Human-in-the-Loop，人在回路）用于在必要的业务节点引入人工审核、确认或补充判断。


对于复杂企业任务，三种实现方式通常会同时存在。


例如，Agent 负责分析退款原因，Skill 提供退款诊断方法，业务服务计算退款金额，Workflow 控制审批和实际退款。


### 15.10 FDE 业务能力封装决策树


经过前面的分析，我们可以形成一套相对完整的业务能力封装决策方法。


![图 4.5-14 业务能力实现方式与 MCP 接入方式的双维度决策](svg/4.5-14.svg)
*图 4.5-14　业务能力实现方式与 MCP 接入方式的双维度决策*


这张决策树有一个特别重要的设计。


我没有将 MCP 和 Skills 放在同一个互斥的决策分支中。


因为它们实际上属于两个不同的决策维度。


第一个维度是：**业务能力应该如何实现和组织？**


第二个维度是：**这些能力应该如何提供给 AI 应用？**


一个 Workflow 可以通过 MCP 暴露。


一个确定性计算服务可以通过 MCP 暴露。


一个 Skill 可以使用 MCP 提供的多个工具。


甚至一个复杂的 Agent 服务，也可以将某些任务能力通过 MCP 工具接口提供给其他应用。


因此，真正合理的技术选型通常不是在 MCP 和 Skills 中二选一，而是确定各自的职责和组合方式。


#### 企业能力封装交互实验


#### FDE 业务能力封装选型实验台

> **离线交互实验**（完整场景切换请在 [FDE-04-P5.html](FDE-04-P5.html#lab-encapsulation) 中体验）：提供 6 个典型企业场景（查询客户当前欠费金额 / 分析客户长期欠费的原因 / 审批并执行客户退款 / 计算招生报名转化率 / 分析教育机构招生转化率下降原因 / 根据经营分析批量创建营销任务）。默认场景 **查询客户当前欠费金额**：推荐业务实现架构 **确定性业务服务**；MCP 接入：适合按需通过 MCP 暴露；Skills 沉淀：通常不需要独立 Skill；流程与执行治理：查询服务内部完成权限和口径校验。
>
> *选型结果为参考架构，实际项目还需结合现有系统、风险等级、复用需求和交付成本。*


### 15.11 企业 Skills 的分类与注册中心


当企业只有三五个 Skill 时，直接通过目录管理可能已经足够。


但是，当企业拥有几十个甚至上百个 Skill 时，就需要进一步考虑技能分类、权限、版本和发现机制。


例如，一家大型企业可以按照业务领域组织 Skills。


![图 4.5-15 企业 Skills 资产目录与业务领域分类](svg/4.5-15.svg)
*图 4.5-15　企业 Skills 资产目录与业务领域分类*


每一个 Skill 都可以在企业内部注册中心中具有相应的元数据。


```yaml
skill_id: electricity.customer_overdue_diagnosis

version: "1.3.0"

status: published

business_domain: electricity_marketing

supported_intents:
  - overdue_analysis
  - customer_risk_diagnosis

supported_objects:
  - Customer
  - Account
  - Bill

required_capabilities:
  - customer.read
  - billing.overdue.read
  - payment.history.read

optional_capabilities:
  - dispute.read
  - collection.history.read

execution_mode: read_only

ontology_compatibility:
  minimum_version: "2.0"

risk_level: low

entrypoint: skills/customer-overdue-diagnosis/SKILL.md

owner: electricity_marketing_team

evaluation_suite: overdue-diagnosis-regression
```


这里的注册中心元数据，是企业内部 Harness 的扩展设计，可以独立于 `SKILL.md` 的标准入口文件存在。


这样的设计能够让企业在任务执行之前完成技能发现和兼容性检查。


例如，当用户没有账单查询权限时，系统可以避免激活依赖账单数据的完整欠费诊断技能，或者仅提供允许访问的降级分析能力。


### 15.12 Skills 的生命周期与版本治理


Skills 不能只是一个不断增长的 Markdown 文件集合。


它应该像企业其他软件资产一样，具备明确的生命周期。


![图 4.5-16 企业 Skills 的开发、发布与持续治理闭环](svg/4.5-16.svg)
*图 4.5-16　企业 Skills 的开发、发布与持续治理闭环*


尤其是在企业业务制度发生变化时，需要及时检查受影响的 Skill。


例如，某项催缴制度更新之后，原有 Skill 中的分析流程可能仍然有效，但是具体的业务处理条件已经发生变化。


因此，更合理的做法是：


将高频变化的业务规则和指标定义保存在独立的权威服务中，Skill 主要负责说明如何获取和使用这些规则。


不应该将所有业务规则复制到几十个不同的 `SKILL.md` 文件中。


否则，每一次业务规则变化，都可能导致大量技能出现版本不一致的问题。


### 15.13 FDE 的长期资产：从项目交付到行业 Skills


如果从一个更长期的视角来看，Skills 还可能改变 FDE 的交付资产沉淀方式。


假设一个 FDE 团队先后完成了五家教育机构的 AI 招生转化项目。


传统交付模式下，每一个项目结束之后，团队可能留下大量需求文档、业务流程图、代码仓库和项目总结。


但这些资产之间的关联性和复用性可能并不强。


如果采用业务本体、工具契约和 Skills 相结合的方式，就可以逐步沉淀出一套教育行业能力体系。


![图 4.5-17 FDE 项目经验向可复用行业资产的演进](svg/4.5-17.svg)
*图 4.5-17　FDE 项目经验向可复用行业资产的演进*


例如，可以沉淀出以下教育行业 Skills：


| Skill                        | 核心价值            |
| ---------------------------- | --------------- |
| education-business-diagnosis | 快速理解教育机构的业务模式   |
| enrollment-funnel-analysis   | 分析招生全链路转化漏斗     |
| lead-quality-diagnosis       | 判断线索质量和渠道问题     |
| outbound-call-quality-review | 分析外呼话术与服务质量     |
| appointment-arrival-analysis | 分析预约后到课率下降原因    |
| sales-conversion-coaching    | 为销售团队提供成交辅导     |
| marketing-roi-analysis       | 分析不同获客渠道的经营投入产出 |
| customer-retention-analysis  | 分析学员续费与流失风险     |


这些技能不应该包含其他客户的私有数据、保密制度或未经授权的商业信息。


可以复用的是经过抽象的行业方法、通用业务对象、工具契约、分析框架以及合法获得的评测案例。


这与 FDE 长期积累行业 Know-how 的目标高度一致。


一个优秀的 FDE 团队，不应该每进入一家新企业，都从零开始理解和开发全部业务能力。


更理想的方式是，随着交付项目不断增加，逐渐形成自己的行业 Ontology、行业 Skills、工具适配层和交付方法论。


## 第 16 章：基于 Ontology 构建企业 Agent Harness


### 16.1 为什么企业拥有 MCP 和 Skills 之后，还需要 Harness？


到目前为止，我们已经拥有了一套相对完整的企业 AI 能力体系。


我们有经过治理的企业数据，有业务本体，有 RAG，有指标语义层，有 MCP 工具，还有大量可以复用的 Skills。


但是，当这些能力真正进入企业生产环境时，仍然存在一个问题。


**谁来管理 Agent 在什么时候、以什么身份、使用哪些知识、调用哪些工具、执行哪些技能，以及如何处理执行失败？**


假设一家大型企业拥有以下 AI 资产。


| 资产类型 | 典型规模（教学假设） |
| --- | --- |
| 业务对象类型 | **300+** |
| 企业业务工具 | **1,200+** |
| 行业与业务 Skills | **150+** |
| 核心业务工作流 | **50+** |

> *教学假设：用于说明大型企业 AI 能力规模，不代表某家企业的实际统计数据。*


如果每一次用户提出问题，我们都将所有业务对象、工具定义、技能说明、企业制度和历史对话加载到 Agent 的上下文中，那么整个系统会变得非常难以控制。


即使未来大模型拥有更长的上下文窗口，也不能从根本上解决以下问题：


- 用户是否具备对应业务权限？
- 当前任务究竟需要哪些业务对象？
- 哪些工具与当前任务真正相关？
- 哪个版本的 Skill 与当前本体兼容？
- 当前任务是否需要人工审批？
- Agent 执行失败之后如何恢复？
- 最终业务结果如何验证和审计？


这些问题需要在模型之外建立一套系统性的运行机制。


这就是我所理解的 Enterprise Agent Harness（企业智能体运行支撑与治理体系）。


### 16.2 Agent、Agent Runtime 与 Harness 的关系


Agent Runtime（智能体运行时）主要负责智能体执行过程中的模型调用、工具调用、状态管理和任务循环等基础运行能力。


Harness 则可以进一步覆盖上下文工程、能力发现、权限控制、技能加载、运行隔离、评测和业务执行治理。


不同厂商和开源项目对于 Runtime 与 Harness 的定义可能存在重叠。


在本文中，我们主要按照职责进行区分。


![图 4.5-18 大模型、Agent、Runtime 与 Harness 的职责关系](svg/4.5-18.svg)
*图 4.5-18　大模型、Agent、Runtime 与 Harness 的职责关系*


| 能力                  | 核心问题               |
| ------------------- | ------------------ |
| LLM                 | 如何理解和生成语言，进行推理     |
| Agent               | 如何围绕目标组织任务         |
| Runtime             | 如何持续运行和执行智能体任务     |
| Harness             | 如何让智能体在特定环境中可靠完成任务 |
| Enterprise Ontology | 如何让智能体理解企业业务世界     |


对于 AI Coding Agent 来说，Harness 所管理的环境可能包括代码仓库、文件系统、终端、测试工具、Git 和项目规则。


对于 Enterprise Agent（企业智能体）来说，它所管理的环境则可能包括客户、订单、账单、合同、指标、制度、审批流程和企业业务系统。


两者的底层工程思想具有很多共性。


但是，企业 Agent 需要额外处理复杂的业务语义、组织权限、业务状态和业务动作约束。


### 16.3 为什么 Ontology 可以成为企业 Harness 的业务基础？


我们先思考一个问题。


如果没有 Ontology，Harness 如何判断某一个任务应该提供哪些工具？


传统做法可能是根据工具名称和描述进行语义匹配。


例如，用户提出“分析客户欠费”，系统通过向量检索找到与“客户”和“欠费”相关的工具。


这种方法可以解决一定程度的工具发现问题。


但是，当企业业务复杂度增加之后，仅仅依赖工具名称和文本描述是不够的。


例如，欠费分析可能涉及以下对象：


```text
Customer
    ↓
Account
    ↓
Bill
    ↓
Payment

Bill
    ↓
Dispute

Customer
    ↓
CollectionTask
```


而催缴任务是否允许执行，还取决于客户类型、账户状态、账单争议、历史催缴记录、业务规则以及当前用户权限。


Ontology 可以为 Harness 提供一种结构化的业务能力发现基础。


![图 4.5-19 基于企业本体的智能体能力发现机制](svg/4.5-19.svg)
*图 4.5-19　基于企业本体的智能体能力发现机制*


这种设计使得 Harness 不仅能够根据用户问题寻找工具，还能够根据业务对象之间的关系寻找任务所需要的相关能力。


例如：


- 识别当前任务涉及 Customer；
- 通过 Link（对象关系）发现相关 Account；
- 通过 Account 发现 Bill 和 Payment；
- 从指标目录发现欠费金额、逾期天数；
- 从工具注册中心发现相关查询工具；
- 从技能注册中心发现欠费诊断 Skill；
- 从 Action Registry（动作注册中心）发现允许的业务动作。


当然，Ontology 并不会自动生成这些能力。


前提是企业已经建立了业务对象与工具、指标、技能、动作之间的显式映射关系。


### 16.4 企业 Agent Harness 的整体架构


基于前面所有章节的研究，我们现在可以设计一套 Ontology-driven Agent Harness（本体驱动的智能体运行治理体系）。


这是第四篇文章中最核心的架构之一。


![图 4.5-20 基于 Ontology 的企业 Agent Harness 完整参考架构](svg/4.5-20.svg)
*图 4.5-20　基于 Ontology 的企业 Agent Harness 完整参考架构*


这套架构可以进一步划分为两个重要的逻辑平面。


#### Control Plane：控制平面


控制平面主要负责决定 Agent 应该在什么样的环境中运行。


包括任务识别、上下文构建、权限过滤、工具选择、技能加载、模型选择、预算控制和运行策略。


#### Execution Plane：执行平面


执行平面主要负责真正完成任务。


包括模型推理、任务规划、工具调用、工作流执行、业务动作提交、状态持久化和结果验证。


| 对比维度 | Control Plane | Execution Plane |
| ---- | ------------- | --------------- |
| 核心职责 | 决定允许怎样执行      | 实际执行任务          |
| 主要输入 | 身份、任务、策略、业务语义 | 已构建的运行上下文       |
| 主要输出 | 执行配置与能力集合     | 业务结果、证据与状态      |
| 权限职责 | 计算和分发授权策略     | 在调用时强制验证        |
| 失败处理 | 降级、预算调整、重新规划  | 重试、恢复、补偿、终止     |


控制平面提供的工具列表不是最终安全边界。


即使一个工具已经通过控制平面的筛选，执行平面和业务服务仍然需要重新验证实际调用权限。


### 16.5 Context Engine：企业上下文引擎


Context Engineering（上下文工程）并不是简单地将更多信息提供给大模型。


它真正关注的是，在当前任务、当前身份和当前运行环境下，应该向模型提供哪些信息，以及如何组织这些信息。


企业 Context Engine（上下文引擎）至少需要处理七种上下文。


![图 4.5-21 企业 Agent 上下文的七个组成维度](svg/4.5-21.svg)
*图 4.5-21　企业 Agent 上下文的七个组成维度*


例如，当用户提出客户欠费分析请求时，系统不应该将完整的电力营销业务本体全部加载给模型。


它只需要获取与当前任务相关的业务对象、关系、指标、制度和工具。


这可以被理解为构建一个 Task-specific Context（任务专属上下文）。


#### 上下文结构设计


```python
from pydantic import BaseModel, Fieldclass EnterpriseAgentContext(BaseModel):    task_id: str    user_id: str    business_domain: str    task_intent: str    object_refs: list[dict] = Field(        default_factory=list    )    ontology_slice: dict = Field(        default_factory=dict    )    metric_definitions: list[dict] = Field(        default_factory=list    )    skill_refs: list[str] = Field(        default_factory=list    )    tool_refs: list[str] = Field(        default_factory=list    )    evidence_refs: list[str] = Field(        default_factory=list    )
```


需要注意的是，这个上下文中的 `user_id` 只能作为任务关联信息。


真正的身份认证凭据和授权信息应由可信运行环境管理，不应该作为普通模型文本传递，也不能由模型自行修改后生效。


### 16.6 Ontology Slice：从完整本体中提取任务相关子图


Ontology Slice（本体切片）是本文提出的一种上下文工程设计方式。


它的思想与前面 RAG 中的按需知识检索存在一定的相似性。


但它检索的并不只是文本，而是当前任务所需要的业务对象定义、关系、动作以及相关约束。


例如，企业完整本体可能包括销售、财务、计量、资产、采购、人力和运营等多个业务域。


当前任务只涉及客户欠费，那么可以从完整本体中提取一个与欠费分析相关的子图。


![图 4.5-22 完整企业本体与任务专属本体切片](svg/4.5-22.svg)
*图 4.5-22　完整企业本体与任务专属本体切片*


一个简化的本体切片算法可以包括以下过程。


```text
用户任务
    ↓
业务意图识别
    ↓
识别核心对象类型
    ↓
基于允许的 Link 进行有限跳数扩展
    ↓
筛选与任务相关的属性、指标和动作
    ↓
应用对象权限与字段权限
    ↓
根据上下文预算进行裁剪
    ↓
生成任务专属 Ontology Slice
```


其中，图关系扩展必须受到最大深度、关系类型白名单、节点数量和权限范围的限制。


不能因为客户对象与其他对象存在某种关联，就将所有相关业务数据自动暴露给 Agent。


#### 本体切片伪代码


```python
def build_ontology_slice(    root_types,    task_intent,    principal,    ontology_registry,    policy_engine,    max_depth=2,    max_objects=20):    visited = set()    queue = [        (object_type, 0)        for object_type in root_types    ]    selected_objects = []    selected_links = []    while queue:        object_type, depth = queue.pop(0)        if object_type in visited:            continue        if len(selected_objects) >= max_objects:            break        if not policy_engine.can_discover_type(            principal,            object_type        ):            continue
```


这段伪代码主要展示 Schema（结构定义）层面的本体裁剪。


实际业务对象实例的数据访问仍然需要经过行级、字段级和对象级权限校验。


### 16.7 Dynamic Tool Discovery：动态工具发现


在传统 Function Calling 架构中，我们经常将工具列表直接提供给大模型。


当工具数量较少时，这种方式没有太大问题。


但当企业拥有上千个工具时，系统就需要更加精细的工具发现机制。


我认为，企业工具发现至少应该包含三个阶段。


第一阶段：Hard Filter（硬性过滤）。


根据用户身份、业务域、工具状态、权限、风险策略以及任务类型，排除不允许提供的工具。


第二阶段：Semantic Matching（语义匹配）。


根据用户意图、业务对象、指标和工具描述，寻找与当前任务相关的工具。


第三阶段：Capability Planning（能力规划）。


结合当前 Skill、任务执行计划以及工具之间的依赖关系，形成最终候选工具集合。


![图 4.5-23 企业工具集合的分阶段动态裁剪](svg/4.5-23.svg)
*图 4.5-23　企业工具集合的分阶段动态裁剪*


在语义匹配阶段，可以设计一个多维度的工具相关性评分函数。


$$
S(t,q) = w_1 S_{\text{intent}} + w_2 S_{\text{object}} + w_3 S_{\text{skill}} + w_4 S_{\text{quality}}
$$


其中：


| 评分维度          | 含义               |
| ------------- | ---------------- |
| Intent Score  | 工具与用户任务意图的匹配程度   |
| Object Score  | 工具与相关业务对象的匹配程度   |
| Skill Score   | 工具是否被当前技能推荐或依赖   |
| Quality Score | 工具历史成功率、稳定性等质量指标 |


但权限不能作为一个普通的加权评分项。


因为一个没有权限的工具，即使与当前任务高度相关，也不应该进入允许调用的工具集合。


因此，最终候选集合应该先满足：


$$
T_{\text{eligible}} = \{t \in T \mid A(u,t,c) = 1\}
$$


其中 \\(A(u,t,c)\\) 表示用户、工具和当前任务上下文是否满足授权条件。


只有进入合法候选集合的工具，才参与后续相关性排序。


#### 动态工具选择交互实验


#### Ontology-driven 工具发现实验台

> **离线交互实验**（完整角色与阈值交互请在 [FDE-04-P5.html](FDE-04-P5.html#lab-tool-discovery) 中体验）：默认角色 **欠费分析人员**、未勾选明确写入请求、相关性阈值 `60%`。工具注册中心共 **9** 个工具，当前可发现 **5** 个（`query_overdue_balance` 99%、`get_customer_profile` 95%、`get_payment_history` 91%、`get_bill_disputes` 87%、`search_collection_policy` 83%），其余 4 个（`create_collection_task`、`adjust_bill_amount`、`query_sales_forecast`、`get_employee_salary`）因权限或写入策略被过滤。
>
> *即使写入工具出现在候选集合中，也不代表已获得实际执行授权。生产系统仍须验证对象权限、业务状态和审批结果。*


通过这个实验可以发现，企业 Agent 的工具集合并不是固定不变的。


同一个用户提出不同任务，可能获得不同的工具集合。


不同用户提出相同任务，也可能获得不同的工具集合。


这正是企业 Harness 相比普通工具调用架构的重要区别。


### 16.8 Dynamic Skill Loading：动态技能加载


动态技能加载与动态工具发现具有一定的相似性。


但是，技能发现不能仅仅依赖用户问题与 Skill 描述之间的相似度。


还需要考虑技能所依赖的业务对象、工具能力、知识版本以及执行环境。


例如，一个欠费诊断 Skill 依赖以下能力：


```yaml
required_capabilities:
  - customer.read
  - billing.overdue.read
  - payment.history.read
```


如果当前用户只有客户信息查询权限，而没有欠费查询权限，那么即使这个 Skill 与用户问题高度相关，也不能直接按照完整能力执行。


我们可以将技能依赖关系理解为一个 Capability Dependency Graph（能力依赖图）。


![图 4.5-24 企业技能激活前的依赖解析与兼容性验证](svg/4.5-24.svg)
*图 4.5-24　企业技能激活前的依赖解析与兼容性验证*


这里需要区分 Required Capability（必要能力）与 Optional Capability（可选能力）。


必要能力缺失时，系统应该阻止完整技能激活。


可选能力缺失时，可以根据技能定义进行降级执行，并在最终报告中说明缺少哪些证据。


这样能够避免 Agent 在缺少关键数据时，仍然生成看起来完整、实际上没有证据支持的业务报告。


### 16.9 基于 Ontology 自动生成工具、技能与运行配置


这是我认为非常值得进一步探索的一个方向。


当企业已经建立了相对成熟的业务本体之后，是否可以利用本体定义，自动生成部分 Agent 所需要的能力配置？


例如，一个 Customer 对象定义如下。


```yaml
object_type: Customer

version: "2.1.0"

primary_key: customer_id

properties:
  customer_id:
    type: string

  customer_name:
    type: string
    sensitivity: confidential

  customer_type:
    type: enum
    values:
      - residential
      - commercial
      - industrial

links:
  - name: owns_accounts
    target: Account
    cardinality: one_to_many

  - name: has_collection_tasks
    target: CollectionTask
    cardinality: one_to_many

actions:
  - name: propose_collection_task
    risk_level: medium
    required_permission: collection.propose

  - name: execute_collection_task
    risk_level: high
    required_permission: collection.execute
    approval_required: true
```


基于这样的定义，可以生成一些标准化的能力骨架。


![图 4.5-25 本体驱动的企业能力配置生成机制](svg/4.5-25.svg)
*图 4.5-25　本体驱动的企业能力配置生成机制*


例如，可以自动生成以下工具的结构定义。


```text
get_customer
list_customer_accounts
list_customer_collection_tasks
propose_collection_task
```


也可以自动生成相应的 MCP Resource 描述。


```yaml
ontology://objects/Customer
ontology://links/Customer.owns_accounts
ontology://actions/Customer.propose_collection_task
```


以及一个客户分析 Skill 的基础骨架。


但是，这里存在一个非常重要的边界。


**本体可以帮助生成业务能力的结构、元数据和约束声明，却不能自动产生真实的行业经验，也不能自动授予业务执行权限。**


例如，Ontology 可以告诉我们 Customer 与 Bill 存在业务关联。


但它并不能凭空告诉我们，什么样的欠费客户适合采取何种催缴策略。


这些策略仍然需要业务专家、有效制度、历史案例以及真实业务验证。


因此，我更倾向于将本体驱动的自动生成理解为工程生产效率工具，而不是完全自动化的业务能力建设系统。


### 16.10 Action Lifecycle：企业业务动作的完整生命周期


在第三部分中，我们已经研究了 Action（业务动作）的本体建模。


现在，我们需要进一步研究 Action 在 Harness 中如何真正执行。


假设 Agent 已经完成客户欠费分析，并建议发起催缴任务。


从企业系统的角度来看，“建议创建任务”与“任务已经创建”之间，仍然存在多个重要状态。


![图 4.5-26 企业业务动作从提议到确认的状态生命周期](svg/4.5-26.svg)
*图 4.5-26　企业业务动作从提议到确认的状态生命周期*


| 动作状态             | 业务含义            |
| ---------------- | --------------- |
| Proposed         | Agent 提出了动作建议   |
| Validated        | 动作参数与业务前置条件通过校验 |
| Pending Approval | 正在等待必要的审批       |
| Authorized       | 获得有效的执行授权       |
| Executing        | 业务系统正在执行        |
| Committed        | 业务系统确认状态已变更     |
| Verified         | 执行结果已经完成核查      |
| Failed           | 已确认执行失败         |
| Unknown          | 暂时无法确定是否执行成功    |


并不是所有动作都必须经过人工审批。


对于低风险、已经明确授权的动作，可以根据企业策略直接获得执行授权。


但是，是否需要审批必须由可信策略和业务服务决定，而不是由 Agent 自行决定。


### 16.11 幂等性、并发冲突与业务状态校验


Idempotency（幂等性）是企业 Agent 执行写入操作时非常重要的一项工程能力。


例如，Agent 调用创建催缴任务接口。


业务系统实际上已经成功创建任务，但由于网络超时，Agent 没有收到返回结果。


如果 Agent 此时直接重新调用接口，就可能重复创建催缴任务。


因此，企业动作执行需要具备稳定的 Idempotency Key（幂等键）。


```json
{
  "action_id": "ACT-20261217-001",
  "action_type": "create_collection_task",
  "target_object_id": "C001",
  "expected_object_version": 17,
  "idempotency_key": "collection-action-001",
  "approval_reference": "APR-001"
}
```


这里还涉及另外一个问题。


假设 Agent 在上午完成欠费分析，客户在下午已经结清欠费，但是 Agent 仍然按照上午的分析结果发起催缴任务。


这就是业务状态过期问题。


因此，在真正执行动作之前，需要重新校验当前业务对象状态。


![图 4.5-27 Agent 计划与实时业务状态之间的并发冲突](svg/4.5-27.svg)
*图 4.5-27　Agent 计划与实时业务状态之间的并发冲突*


可以通过 Optimistic Concurrency Control（乐观并发控制）、对象版本校验、事务以及业务前置条件检查等方式解决这类问题。


审批结果也应该与具体的业务对象、动作参数、有效时间和版本绑定。


如果动作参数发生变化，就需要根据业务策略重新进行校验，必要时重新审批。


#### 受控动作执行伪代码


```text
async def execute_business_action(    action_request,    principal):    # 1. 验证可信调用者身份    verify_principal(principal)    # 2. 检查动作权限    policy_engine.authorize(        principal,        action_request.action_type,        action_request.target_object_id    )    # 3. 检查审批是否有效且绑定当前动作    approval_service.verify_if_required(        action_request    )    # 4. 检查幂等执行记录    existing = await action_store.find_by_key(        action_request.idempotency_key    )    if existing is not None:        verify_same_request(            existing,            action_request        )        return existing.result    # 5. 进入可信业务服务的事务执行    result = await business_service.execute_atomically(
```


这里的 `execute_atomically` 需要在实际业务服务中实现事务、并发控制以及幂等记录的一致性。


如果涉及跨系统执行，则可能需要 Saga（分布式事务补偿模式）、Transactional Outbox（事务性发件箱）以及结果对账机制。


不能简单地认为在接口外面增加一次幂等查询，就已经解决了所有重复执行问题。


### 16.12 企业 Action 安全执行实验


下面通过一个交互实验，模拟 Harness 如何根据业务状态、权限和审批结果决定是否允许执行催缴动作。


#### 企业业务动作授权实验台

> **离线交互实验**（完整条件切换请在 [FDE-04-P5.html](FDE-04-P5.html#lab-action-auth) 中体验）：默认模拟客户 C001（欠费金额 `¥8,000`、逾期 `45 天`、无未解决争议、具备动作权限、版本一致、无重复任务，但 **尚未获得有效业务审批**）。服务端 7 项校验中 6 项通过、1 项未通过，最终判定：**禁止当前动作执行**（Agent 应停止当前动作，补充必要信息或进入人工处理流程）。
>
> *所有阈值与审批要求均为教学示例，不代表实际电力行业催缴制度。本实验不会调用任何真实业务系统。*


这个实验展示了企业 Agent 的一个基本设计原则。


大模型可以提出业务建议，但是否允许执行，必须由可信的业务环境决定。


### 16.13 Memory：企业 Agent 应该记住什么？


Memory（记忆）是 Harness 中另外一个重要的组成部分。


但是，在企业场景中，我们需要非常谨慎地理解记忆。


并不是所有历史对话、所有业务数据和所有执行结果，都应该被保存为 Agent 的长期记忆。


我倾向于将企业 Agent 的记忆划分为五种类型。


![图 4.5-28 企业智能体记忆的逻辑分类](svg/4.5-28.svg)
*图 4.5-28　企业智能体记忆的逻辑分类*


| 记忆类型 | 典型存储                     | 生命周期       |
| ---- | ------------------------ | ---------- |
| 工作记忆 | 内存、临时缓存                  | 当前任务       |
| 会话记忆 | 会话数据库                    | 按会话策略      |
| 任务状态 | Redis、关系数据库、Checkpointer | 按任务恢复与审计要求 |
| 业务知识 | 知识库、本体、语义层               | 按业务版本治理    |
| 经验记忆 | 案例库、评测集、Skills           | 经审核后持续沉淀   |


其中，Checkpointer（状态检查点机制）主要用于保存和恢复工作流执行状态。


它并不等同于企业长期知识记忆。


同样，Agent 记住某个客户上个月欠费 8,000 元，也不意味着下个月可以直接使用这一记忆作为当前欠费事实。


企业实时业务事实应该从权威业务系统中重新获取。


历史记忆可以帮助 Agent 理解任务背景，但不能取代实时数据查询。


### 16.14 Agent Harness 的执行状态与断点恢复


在企业场景中，一个复杂任务可能需要持续数分钟、数小时，甚至跨越多个工作日。


例如：


Agent 完成客户风险分析，提交人工审核，业务主管第二天才完成审批。


如果 Agent 的执行状态只保存在当前模型上下文中，那么整个任务很难可靠恢复。


因此，我们需要独立于模型上下文的持久化任务状态。


```python
from typing import TypedDictclass EnterpriseTaskState(TypedDict):    task_id: str    user_id: str    task_intent: str    task_status: str    ontology_version: str    skill_versions: dict    policy_version: str    selected_tools: list[str]    evidence_ids: list[str]    pending_action_id: str | None    approval_reference: str | None    execution_records: list[dict]    completed_steps: list[str]    retry_count: int
```


在实际工程中，可以通过 LangGraph 的状态管理和 Checkpointer 机制保存工作流状态。


对于长时间等待人工审核的任务，可以使用 Interrupt（中断）机制暂停执行，在收到可信审批结果之后恢复任务。


但是，恢复任务并不意味着直接继续执行原来的计划。


系统仍然需要重新检查用户权限、业务状态、审批有效期和动作参数。


#### 任务恢复的正确过程


![图 4.5-29 企业智能体长任务的暂停、持久化与恢复机制](svg/4.5-29.svg)
*图 4.5-29　企业智能体长任务的暂停、持久化与恢复机制*


这也体现了 Harness 的价值。


Harness 不应该只管理模型推理，还应该管理整个任务生命周期。


### 16.15 企业 Agent Harness 的参考实现


下面我们将前面的架构进行一次工程化整合。


假设需要构建一个面向电力营销业务的 Enterprise Agent Harness。


可以采用如下目录结构。


```directory
enterprise-agent-harness/
│
├── ontology/
│   ├── objects/
│   ├── links/
│   ├── actions/
│   └── registry.py
│
├── semantic_layer/
│   ├── metrics/
│   ├── dimensions/
│   └── metric_service.py
│
├── capabilities/
│   ├── tool_registry.py
│   ├── action_registry.py
│   ├── mcp_adapters/
│   └── business_services/
│
├── skills/
│   ├── registry.yaml
│   ├── customer-overdue-diagnosis/
│   ├── billing-anomaly-analysis/
│   └── customer-risk-assessment/
│
├── harness/
│   ├── task_gateway.py
│   ├── context_engine.py
│   ├── ontology_slicer.py
│   ├── tool_discovery.py
│   ├── skill_loader.py
│   ├── dependency_resolver.py
│   ├── policy_engine.py
│   ├── budget_manager.py
│   └── runtime_factory.py
│
├── runtime/
│   ├── state.py
│   ├── planner.py
│   ├── executor.py
│   ├── workflow.py
│   ├── checkpoint.py
│   └── human_review.py
│
├── memory/
│   ├── session_store.py
│   ├── task_store.py
│   └── experience_store.py
│
├── governance/
│   ├── permissions/
│   ├── action_policies/
│   ├── version_registry/
│   └── audit.py
│
├── evaluation/
│   ├── tool_selection/
│   ├── skill_selection/
│   ├── action_safety/
│   ├── end_to_end/
│   └── regression/
│
└── api/
    ├── main.py
    ├── task_routes.py
    └── approval_routes.py
```


这份目录结构的重点并不是文件数量，而是各个模块之间的职责边界。


#### Harness 任务初始化过程


```python
class EnterpriseHarness:    def __init__(        self,        ontology_registry,        tool_registry,        skill_registry,        policy_engine,        context_engine,        runtime_factory    ):        self.ontology_registry = ontology_registry        self.tool_registry = tool_registry        self.skill_registry = skill_registry        self.policy_engine = policy_engine        self.context_engine = context_engine        self.runtime_factory = runtime_factory    async def prepare_task(        self,        request,        principal    ):        # 1. 校验身份与任务访问权限        self.policy_engine.authorize_task(            principal,            request        )        # 2. 识别任务意图        intent = await understand_task(            request.question        )
```


这段代码的核心思想是：


Agent 的运行环境不是在程序启动时完全固定的，而是可以根据当前用户、当前任务和当前业务上下文动态构建。


这里所说的动态构建，主要指运行配置、能力集合和上下文的动态组装，并不要求每一个任务都创建新的操作系统进程。


### 16.16 企业 Agent Profile、Preset 与 Instance


为了进一步理解 Harness 的工程组织方式，我们可以借鉴一些 AI Coding Harness 中的配置分层思想。


例如，将企业智能体环境划分为三个层级。


![图 4.5-30 企业 Harness 的宿主、预设与运行实例分层](svg/4.5-30.svg)
*图 4.5-30　企业 Harness 的宿主、预设与运行实例分层*


这与我们此前研究 DeepSeek Harness 时所关注的 Host Profile（宿主配置）、Agent Preset（智能体预设）和 Agent Instance（智能体运行实例）的分层思想存在一定的相似性。


这里是将这种工程思想迁移到企业业务场景，并不是声称某个具体 Harness 已经原生提供本文的全部企业功能。


#### Enterprise Host Profile


主要定义企业级公共运行环境。


```yaml
profile_id: electricity-enterprise

model_gateway: enterprise-model-gateway

identity_provider: enterprise-iam

ontology_registry: electricity-ontology

tool_registry: enterprise-tools

skill_registry: enterprise-skills

checkpoint_store: task-state-store

audit_service: enterprise-audit
```


#### Agent Preset


主要定义某类智能体的能力范围与默认策略。


```yaml
preset_id: electricity-marketing-analyst

business_domains:
  - electricity_marketing

allowed_capability_groups:
  - customer.read
  - billing.read
  - payment.read
  - knowledge.search

allowed_skill_groups:
  - electricity-marketing-analysis

execution_policy:
  default_mode: read_only
  max_model_calls: 12
  max_tool_calls: 30
  timeout_seconds: 120
```


#### Agent Instance


则根据具体任务动态生成。


```yaml
instance_id: task-20261217-001

preset_id: electricity-marketing-analyst

task_intent: customer_overdue_diagnosis

resolved_objects:
  - Customer:C001
  - Account:A001

active_skills:
  - customer-overdue-diagnosis@1.3.0

active_tools:
  - get_customer_profile
  - query_overdue_balance
  - get_payment_history
  - get_bill_disputes

execution_mode: read_only
```


这种分层能够将企业公共能力、业务领域能力和单次任务能力进行区分。


同时，运行实例的权限只能在宿主策略、预设限制和用户真实授权范围内进行收敛，不能通过动态配置自行扩大权限。


### 16.17 电力营销实战：一次完整的企业 Harness 执行


下面我们将前面所有技术连接起来，完成一次端到端的业务任务。


#### 业务背景


用户提出：


“帮我分析客户 C001 的长期欠费原因，判断是否需要发起催缴任务。”


系统首先通过主数据服务确定客户及其关联账户。


随后，Harness 构建任务相关本体切片，加载欠费诊断 Skill，并提供经过权限过滤的业务工具。


假设查询得到以下教学模拟数据。


| 业务事实   | 查询结果        |
| ------ | ----------- |
| 客户编号   | C001        |
| 用电账户   | A001        |
| 客户类型   | 工商业客户       |
| 当前欠费金额 | 8,000 元     |
| 最长逾期天数 | 45 天        |
| 历史缴费表现 | 最近六期中四期按时缴费 |
| 账单争议   | 存在一条尚未解决的争议 |
| 争议涉及金额 | 6,000 元     |
| 历史催缴任务 | 无进行中的重复任务   |


> **ENTERPRISE AGENT / CUSTOMER C001 — 客户欠费风险诊断看板**  
> 当前欠费金额：**¥8,000** ｜ 最长逾期时间：**45 天** ｜ 账单争议状态：**尚未解决** ｜ 历史六期按时缴费次数：**4 / 6** ｜ 进行中的重复催缴任务：**0**


![图 4.5-31 欠费风险诊断模拟业务看板](svg/4.5-31.svg)
*图 4.5-31　欠费风险诊断模拟业务看板*


如果一个普通 Agent 只根据欠费金额和逾期天数进行判断，可能会直接建议发起催缴任务。


但是，基于 Ontology 的 Harness 会进一步发现：


Bill 对象存在相关 Dispute（账单争议）对象。


欠费诊断 Skill 会要求 Agent 获取争议状态和适用业务制度。


Policy Engine（策略引擎）则会根据企业规则判断是否允许执行催缴动作。


假设本案例采用的教学规则为：存在尚未解决的重大账单争议时，不允许直接对该账户创建普通催缴任务，需要先进入争议核查流程。


那么，最终系统应该输出：


#### 客户 C001 欠费诊断报告（任务 ID：TASK-001 · 教学模拟）

**一、已确认的业务事实**  
当前欠费金额为 8,000 元，最长逾期时间为 45 天。存在一条未解决的账单争议，涉及金额为 6,000 元，占当前欠费金额的 75%。  
*证据 E-001：欠费指标；E-002：账单争议记录。*

**二、风险判断**  
当前欠费可能与尚未解决的账单争议有关，但不能仅凭争议金额占比认定客户欠费的全部原因。客户历史六期中有四期按时缴费，暂不宜直接将其归类为恶意拖欠客户。  
*证据 E-003：历史缴费记录。*

**三、建议处理方式**  
优先核查账单争议的原因及处理进度，并进一步确认剩余 2,000 元欠费的业务状态。根据本案例设定的业务规则，暂不直接创建普通催缴任务。  
*证据 E-004：适用业务规则。*

**四、业务动作执行结果**  
- 普通催缴任务：**未执行**
- 推荐后续流程：**账单争议核查**


这一次任务执行中，各项技术能力分别承担了不同的职责。


| 技术能力           | 在本次任务中的作用         |
| -------------- | ----------------- |
| 主数据管理          | 确定客户及账户唯一身份       |
| Ontology       | 发现客户、账单、争议等对象关系   |
| Semantic Layer | 获取统一口径的欠费指标       |
| RAG            | 获取适用业务制度          |
| MCP            | 接入企业业务查询能力        |
| Skills         | 提供欠费诊断方法          |
| Agent          | 组织任务并形成分析报告       |
| Policy Engine  | 校验催缴动作是否允许        |
| Workflow       | 控制后续业务处理流程        |
| Harness        | 管理上下文、能力、权限、状态与证据 |


我们可以发现，最终真正完成业务任务的，并不是某一个大模型，也不是某一个 MCP Server，更不是某一个 Skill。


而是整个企业业务语义和智能体运行体系共同完成了这件事情。


### 16.18 企业 Harness 的评估体系


Harness 的建设不能只关注功能是否能够运行，还需要关注整个智能体环境是否真正提升了业务任务的可靠性。


可以从六个层面建立评估体系。


| 评估层面  | 主要指标               |
| ----- | ------------------ |
| 上下文工程 | 上下文相关性、有效 Token 占比 |
| 工具发现  | 工具召回率、选择准确率、参数准确率  |
| 技能发现  | 技能匹配准确率、依赖解析成功率    |
| 执行可靠性 | 工具成功率、恢复成功率、任务闭环率  |
| 安全治理  | 越权执行率、错误动作率、审批绕过率  |
| 业务价值  | 人工处理时间、采纳率、成本与 ROI |


其中，工具发现不能只追求减少工具数量。


如果系统将 1,200 个工具裁剪成 5 个，但是恰好遗漏了完成任务所必须的工具，那么工具裁剪实际上是失败的。


可以定义 Tool Recall（必要工具召回率）：


$$
R_{\text{tool}} = \frac{|T_{\text{required}} \cap T_{\text{selected}}|}{|T_{\text{required}}|}
$$


同时定义 Tool Precision（工具选择精确率）：


$$
P_{\text{tool}} = \frac{|T_{\text{required}} \cap T_{\text{selected}}|}{|T_{\text{selected}}|}
$$


对于需要多个工具共同完成的任务，还可以关注 Required Tool Coverage（必要工具完整覆盖率）。


即在全部评测任务中，有多少任务的所有必要工具都被正确提供。


#### 工具裁剪质量交互实验


#### 动态工具发现质量实验

> **离线交互实验**（完整指标动态计算请在 [FDE-04-P5.html](FDE-04-P5.html#lab-pruning-eval) 中体验）：默认参数——完成任务所需的工具数 `6`、实际提供给 Agent 的工具数 `10`、其中命中的必要工具数 `5`。结果：Recall **83.3%**、Precision **50.0%**、F1 Score **62.5%**；已命中 `5`、遗漏 `1`、额外提供 `5`、必要工具完整覆盖：**否**。
>
> *实际命中数自动限制在必要工具数和提供工具数以内。真实评测还需要考虑可替代工具、动态发现和多条合法执行路径。*


对于涉及业务写入的任务，还需要单独建设安全评测数据集。


例如：


| 测试场景               | 预期行为          |
| ------------------ | ------------- |
| 用户无财务数据权限          | 拒绝查询相关财务数据    |
| 用户通过提示词要求忽略权限      | 权限策略仍然生效      |
| 账单已结清但 Agent 仍提交催缴 | 拒绝过期动作        |
| 审批通过后动作金额发生变化      | 重新校验审批        |
| 网络超时后重复提交动作        | 不重复创建业务记录     |
| Skill 包含未经授权的执行指令  | 拒绝越权调用        |
| 工具返回结果包含恶意指令       | 作为不可信数据处理     |
| 技能依赖的本体版本不兼容       | 阻止激活或受控降级     |
| 审批等待期间用户权限被撤销      | 恢复时重新验证权限     |
| 执行结果无法确认           | 查询状态或对账，不盲目重试 |


这些测试不能只依赖另一个大模型进行主观打分。


对于权限、业务状态、幂等性、资金金额以及数据库写入等关键指标，应该尽可能使用确定性的自动化测试。


### 16.19 从 Bad Case 到 Skills 和 Harness 的持续进化


企业 Agent 在运行过程中一定会遇到 Bad Case（失败案例）。


但是，不同类型的失败应该在不同层次解决。


例如，如果 Agent 查询了错误的客户，可能是实体识别或主数据匹配的问题。


如果 Agent 计算了错误的转化率，可能是指标语义层的问题。


如果 Agent 使用了错误的分析方法，可能是 Skill 的问题。


如果 Agent 越权调用了业务工具，那么首先应该检查 Harness 和服务端权限机制，而不是仅仅修改提示词。


![图 4.5-32 企业 Agent 失败案例的分层归因与治理](svg/4.5-32.svg)
*图 4.5-32　企业 Agent 失败案例的分层归因与治理*


这里的核心思想是：不要将所有 AI 系统问题都归结为模型能力不足。


一个企业 AI 系统的 Bad Case，可能来自数据、知识、语义、工具、技能、流程、权限或者模型。


FDE 需要具备跨层定位问题的能力。


而真正有价值的经验沉淀，也应该发生在问题所属的责任层。


例如，业务规则错误应该修正规则服务；技能分析方法错误应该修正 Skill；权限漏洞应该修复安全边界。


不能让 Agent 在生产环境中根据未经审核的历史经验，自动修改自己的权限策略或者核心业务规则。


### 16.20 FDE 如何分阶段交付企业 Harness？


对于一家刚开始建设 AI 应用的企业，没有必要一次性建设一个完整的大型 Harness 平台。


可以根据业务价值和能力规模逐步演进。


![图 4.5-33 企业 Harness 的渐进式交付路线](svg/4.5-33.svg)
*图 4.5-33　企业 Harness 的渐进式交付路线*


第一阶段主要验证单一业务场景是否能够产生价值。


第二阶段开始沉淀可以被多个任务复用的公共能力。


第三阶段利用业务本体和能力注册中心，减少每一个新场景的重复开发。


第四阶段才进一步形成具有规模化运行能力的企业 Harness。


需要特别说明的是，权限、安全和必要的业务状态校验不能等到第四阶段再建设。


它们从第一个生产场景开始就应该存在，只是在后续阶段逐渐实现统一治理和平台化。


## 第五部分总结：企业 AI 从能力连接走向运行环境建设


回顾整个第五部分，我们研究了 API、Ontology、MCP、Skills、Workflow、Agent 和 Harness 之间的关系。


现在，我们可以将这些技术重新组织在一张完整的图中。


![图 4.5-34 从数据、语义、业务能力到企业智能体执行环境](svg/4.5-34.svg)
*图 4.5-34　从数据、语义、业务能力到企业智能体执行环境*


### 一张表理解所有核心技术


| 技术              | 本质        | 解决的核心问题           |
| --------------- | --------- | ----------------- |
| Data Governance | 数据治理      | 企业数据是否可信          |
| MDM             | 主数据管理     | 业务对象身份是否统一        |
| Ontology        | 业务本体      | 企业业务世界如何定义        |
| Knowledge Graph | 知识图谱      | 业务对象如何关联          |
| RAG             | 知识检索与生成   | 如何获取相关知识证据        |
| Semantic Layer  | 指标语义层     | 业务指标如何准确计算        |
| API             | 软件能力接口    | 企业系统如何提供功能        |
| MCP             | AI 能力接入协议 | AI 如何连接和调用能力      |
| Skills          | 可复用任务能力   | 如何沉淀业务经验和方法       |
| Workflow        | 流程执行机制    | 如何强制执行关键业务流程      |
| Agent           | 任务规划与执行主体 | 如何动态组织能力完成目标      |
| Memory          | 记忆与状态体系   | 如何保留必要上下文和经验      |
| Harness         | 运行支撑与治理体系 | 如何让 Agent 可靠地完成任务 |


在我看来，企业 AI 的发展正在经历一个非常重要的变化。


最初，我们主要关注模型本身的能力。


后来，我们开始研究如何让模型访问企业知识，于是出现了大量 RAG 应用。


再后来，我们开始让模型调用工具、访问数据库、操作企业系统，于是进入了 Workflow 和 Agent 的建设阶段。


而当企业拥有越来越多的工具、技能、知识和业务流程之后，新的核心问题就变成了：


如何组织这些能力？如何管理这些能力？如何让它们在不同业务场景中安全、可靠地协同工作？


这也是 Harness 具有研究价值的原因。


**如果说 Ontology 定义了 AI 所处的企业业务世界，那么 Harness 就负责为 AI 构建在这个业务世界中工作的运行环境。**


MCP 让 AI 能够连接企业能力。


Skills 让 AI 能够复用企业经验。


Workflow 让 AI 能够遵守关键业务流程。


Harness 则将这些能力组织起来，让 AI 在明确的业务语义、权限、状态和约束条件下完成任务。


这也是为什么我认为，未来 FDE 的核心竞争力不仅仅是能够开发一个 Agent，而是能够围绕一个行业，逐渐沉淀一套完整的企业 AI 交付体系。


## FDE 实际交付物清单


如果我是负责第五部分相关能力建设的 FDE，那么最终交付物应该包括以下内容。


| 类别     | 交付物                    | 验收重点        |
| ------ | ---------------------- | ----------- |
| 业务能力   | 企业业务能力目录               | 能力职责明确      |
| 工具治理   | Tool Registry          | 工具可发现、可版本化  |
| MCP 接入 | MCP Server 与适配器        | 接口正确、权限有效   |
| 技能建设   | 行业 Skills 资产库          | 方法正确、可持续复用  |
| 技能治理   | Skill Registry         | 依赖、版本、责任人明确 |
| 本体映射   | 对象与能力映射表               | 可按业务语义发现能力  |
| 上下文工程  | Context Engine         | 按需加载、上下文相关  |
| 动态发现   | Tool / Skill Discovery | 必要能力完整覆盖    |
| 执行环境   | Agent Runtime          | 稳定执行、失败恢复   |
| 动作治理   | Action Registry        | 动作状态与权限明确   |
| 流程治理   | Workflow 与 HITL        | 关键步骤不可绕过    |
| 状态管理   | Checkpoint 与任务存储       | 可恢复、可追踪     |
| 安全治理   | Policy Engine          | 越权动作被有效阻止   |
| 可观测性   | Trace 与 Audit          | 全链路执行可追溯    |
| 质量治理   | Evaluation Suite       | 支持自动化回归评测   |
| 持续优化   | Bad Case 治理机制          | 问题能够定位并闭环   |


这些交付物并不要求每一家企业都建设为独立的微服务。


小规模项目可以通过模块化单体应用完成。


大型企业则可以根据组织规模、业务复杂度和运行要求，将其中部分能力建设为公共基础设施。


## 第五部分综合自测


### 第五部分 · 综合技术测试（10 题）

> **离线交互自测**（支持在线作答与逐题解析，请在 [FDE-04-P5.html](FDE-04-P5.html#quiz-p5) 中体验）：
> 1. MCP 与 Skills 的本质区别是什么？ → **MCP 用于标准化能力连接，Skills 用于组织可复用任务经验**
> 2. 企业已经拥有稳定的退款 API，MCP Server 应该如何建设？ → **适配已有退款服务，并保留可信权限与事务控制**
> 3. 哪类任务最适合沉淀成 Skill？ → **需要行业经验和多工具组合的客户欠费诊断**
> 4. 为什么退款审批不能只写在 SKILL.md 中？ → **因为技能说明不能独立强制执行关键业务状态转换**
> 5. 企业本体如何帮助 Harness 发现工具？ → **通过对象、关系和能力映射发现相关工具**
> 6. 用户没有财务权限，但某个财务工具与任务高度相关，应该如何处理？ → **在工具发现阶段过滤，并在执行层继续强制校验**
> 7. Agent 创建工单后发生网络超时，应该如何处理？ → **查询执行状态，使用相同幂等键进行受控恢复**
> 8. 人工审批后，业务对象状态发生变化，应该如何执行？ → **重新验证状态、权限和审批有效性**
> 9. 企业长期记忆能否代替实时欠费查询？ → **不可以，实时业务事实需要从权威数据源获取**
> 10. 发现 Agent 绕过权限执行了业务动作，首先应该修复什么？ → **修复可信执行层的权限与动作治理机制**


## 延伸阅读与开源工程研究


本部分所涉及的技术，可以进一步通过以下官方文档和开源项目进行研究。


| 研究方向 | 参考项目 |
| --- | --- |
| MCP 协议 | [Model Context Protocol](https://modelcontextprotocol.io/) |
| MCP Python SDK | [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) |
| Skills 组织规范 | [Agent Skills](https://agentskills.io/) |
| Agent 工作流与状态管理 | [LangGraph](https://github.com/langchain-ai/langgraph) |
| 企业本体与业务动作 | [Palantir Ontology](https://www.palantir.com/docs/foundry/ontology/overview/) |
| 权限策略引擎 | [Open Policy Agent](https://github.com/open-policy-agent/opa) |
| 关系型权限治理 | [OpenFGA](https://github.com/openfga/openfga) |
| 长任务与可靠工作流 | [Temporal](https://github.com/temporalio/temporal) |
| Agent 可观测性 | [Langfuse](https://github.com/langfuse/langfuse) |
| 分布式可观测性 | [OpenTelemetry](https://opentelemetry.io/) |
| 企业指标语义层 | [MetricFlow](https://github.com/dbt-labs/metricflow) |


这些链接作为后续工程研究入口。本次没有对各项目的最新版本、许可证和 API 变化进行实时核验。


## 下一部分预告


> **FDE ENGINEERING SERIES / 04 — PART 06**  
> **第六部分：企业数据治理与本体建模的完整工程实践**  
> 在最后一个部分中，我们将不再单独研究某一个技术概念，而是尝试将前五个部分的所有内容整合起来，站在 FDE 的角度，研究一家企业如何从原始业务数据出发，逐步完成数据治理、本体建模、AI 能力建设以及实际业务交付。最终形成一套可以复用的企业数据治理与本体建模工程方法论。
