# FDE ENGINEERING SERIES / 04 — PART 06（收官册 · 第 17–18 章）
# 从企业业务现场到可复用的 AI 交付工程

> **风柳骑士 · Knowledge Visualization（知识可视化）**  
> 第 17 章 FDE 八阶段现场交付 SOP × 第 18 章从零构建 enterprise-ontology-lab 轻量级企业本体平台  
> [打开离线交互版](FDE-04-P6.html) ｜ [返回第四篇总览目录](../index.html)

---
## 前言：从理解技术到具备企业交付能力


在前五个部分中，我们花费了大量篇幅研究企业数据、数据治理、主数据管理、实体对齐、Ontology（本体建模）、Semantic Layer（语义层）、RAG、MCP、Skills 以及 Agent Harness。


这些技术分别解决了企业 AI 建设过程中的不同问题。


但是，对于一名真正进入客户现场的 FDE（Forward Deployed Engineer，前线部署工程师）来说，理解这些技术只是第一步。


更重要的问题是：


当我进入一家此前完全不了解的企业，面对几十套业务系统、大量历史数据、不同部门的业务诉求，以及客户对 AI 的模糊期待时，我究竟应该从哪里开始？


我如何判断哪些数据值得治理？


我如何将业务专家脑海中的行业经验转化为结构化的业务语义？


我如何确定第一个 Ontology 应该包含哪些业务对象？


我如何将这些业务对象转化为 Agent 可以使用的工具和技能？


以及，我如何证明最终建设出来的 AI 系统，确实为企业创造了业务价值？


这些问题不是单纯的技术选型问题，而是完整的企业交付问题。


因此，在第四篇的最后一个部分中，我希望完成两件事情。


第一，将前五个部分的技术研究转化为一套 FDE 可以直接带到客户现场的标准化交付方法。


第二，将这套方法进一步转化为一个可以持续开发、学习、验证和复用的开源工程项目。


**从技术知识，到交付方法，再到工程资产，这才是整个第四篇最终希望形成的闭环。**


## 第 17 章：FDE 企业数据治理与本体建模 SOP


### 17.1 重新理解 FDE 在企业数据治理中的角色


传统企业的数据治理项目，往往由多个不同角色共同参与。


数据工程师负责数据采集、清洗和转换；数据架构师负责数据模型设计；业务专家负责业务规则解释；产品经理负责需求分析；后端工程师负责业务服务建设；算法工程师负责模型与智能应用。


FDE 并不意味着一个人需要完全替代所有这些角色。


但是，FDE 需要具备跨越这些角色职责边界的理解能力，并且能够将它们组织成一条面向业务价值的交付链路。


![图 4.6-01 FDE 在企业数据与 AI 工程中的跨职能连接作用](svg/4.6-01.svg)
*图 4.6-01　FDE 在企业数据与 AI 工程中的跨职能连接作用*


我认为，一名 FDE 在数据治理与本体建模项目中，需要具备五个层面的能力。


| 能力层面                         | 需要理解的内容                 |
| ---------------------------- | ----------------------- |
| Business Understanding（业务理解） | 企业如何经营，业务流程如何运转         |
| Data Understanding（数据理解）     | 业务事实存储在哪里，数据是否可信        |
| Semantic Modeling（语义建模）      | 如何将业务事实抽象为对象、关系、指标与动作   |
| Capability Engineering（能力工程） | 如何将企业业务能力封装为 AI 可以使用的能力 |
| Delivery Engineering（交付工程）   | 如何验证、上线、运营和持续改进         |


这五种能力并不是彼此独立的。


如果不理解业务，就无法判断哪些数据值得治理；如果数据不可信，就无法建立可信的业务对象；如果没有业务语义，就难以构建稳定的 Agent 能力；如果没有交付验证，就无法证明技术建设的实际价值。


这也是为什么我不建议将企业数据治理理解为一个纯粹的数据清洗项目。


在 AI 时代，数据治理的一个重要目标，是让企业积累多年的数字化资产逐渐转化为可被 AI 理解、查询、组合和受控执行的业务能力。


### 17.2 FDE 八阶段现场交付模型


基于前面的研究，我将企业数据治理与本体建模的现场交付过程划分为八个阶段。


![图 4.6-02 FDE 数据治理与本体工程八阶段交付闭环](svg/4.6-02.svg)
*图 4.6-02　FDE 数据治理与本体工程八阶段交付闭环*


这八个阶段构成了本章的核心 SOP（Standard Operating Procedure，标准作业流程）。


| 阶段            | 核心问题            | 标准交付物           |
| ------------- | --------------- | --------------- |
| 01 业务边界确认     | 为什么建设？          | 业务范围说明书         |
| 02 系统资产盘点     | 企业拥有哪些数字化资产？    | 企业数字化系统地图       |
| 03 数据质量诊断     | 哪些数据能够被信任？      | 数据质量诊断报告        |
| 04 业务语义抽取     | 数据背后代表什么业务含义？   | 业务术语与对象清单       |
| 05 本体建模       | 如何定义企业业务世界？     | Ontology Schema |
| 06 能力封装       | 如何让 AI 使用企业能力？  | 业务能力注册清单        |
| 07 Agent 场景验证 | AI 是否真正解决了业务问题？ | 评测集及验收报告        |
| 08 持续治理       | 如何保持长期可靠运行？     | 持续运营治理规范        |


需要注意的是，这八个阶段并不是严格意义上的瀑布式开发流程。


在真实项目中，业务访谈、数据诊断、本体建模和能力验证之间往往需要多次往返。


例如，在本体建模过程中发现某个关键对象缺少唯一标识，就需要返回主数据治理阶段；在 Agent 验证过程中发现某个指标存在口径争议，就需要返回业务语义抽取阶段。


SOP 的价值不是限制工程迭代，而是确保每一次迭代都有明确的输入、输出、责任人和验收标准。


### 17.3 第一阶段：业务边界确认


#### 17.3.1 不要从数据库开始，而要从业务问题开始


假设我作为 FDE 进入一家电力企业。


客户告诉我：


> 我们希望建设一个基于大模型的电力营销智能体平台，让 AI 能够理解企业数据，并且帮助营销人员开展业务分析。


这是一个非常典型的企业 AI 需求。


但是，这句话并不足以指导实际工程建设。


因为电力营销业务可能涉及客户管理、电费核算、计量资产、用电采集、线损分析、异常用电、工单处理、欠费催缴等大量业务场景。


如果直接按照“让 AI 理解全部电力营销业务”这个目标开展数据治理，就很容易进入一个规模巨大、边界模糊、无法及时验证价值的项目。


因此，我首先需要做的事情不是索要所有数据库，而是明确第一个值得解决的业务问题。


例如：


**将原本需要营销人员跨多个系统完成的客户欠费诊断，转化为一个具有可信证据和业务规则约束的 AI 辅助诊断流程。**


这样，整个项目就拥有了一个相对明确的切入点。


#### 17.3.2 从业务目标反推工程建设范围


![图 4.6-03 面向业务价值的工程范围反向推导](svg/4.6-03.svg)
*图 4.6-03　面向业务价值的工程范围反向推导*


这是一种非常重要的工程思维。


数据治理不是为了治理所有数据，本体建模也不是为了描述企业中的所有对象。


我们首先需要确定当前业务目标，再判断实现这个目标需要哪些业务事实、业务语义和执行能力。


#### 17.3.3 如何选择第一个 AI 业务场景？


我通常会从六个维度进行评估。


| 评估维度    | 核心判断                 |
| ------- | -------------------- |
| 业务价值    | 是否能够降低成本、提升效率或改善经营结果 |
| 任务频率    | 是否存在足够多的重复业务任务       |
| 数据可用性   | 是否存在可获取、可验证的数据       |
| 业务标准化程度 | 是否能够沉淀相对稳定的业务规则      |
| 执行风险    | 是否能够通过只读、审批等机制控制风险   |
| 能力复用价值  | 建设的对象与工具能否支持其他场景     |


可以进一步建立一个场景优先级评分模型。


$$
S = \sum_{i=1}^{6} w_i x_i
$$

其中，$x_i$ 为各维度的标准化评分，$w_i$ 为相应权重。


但对于数据授权、安全合规等不可接受的风险，需要设置独立的准入条件，而不是仅仅通过加权评分进行抵消。


下面是一个可以在项目立项讨论中使用的简化实验。


### FDE 业务场景优先级评估台

> **离线交互实验**（请在 [FDE-04-P6.html](FDE-04-P6.html#lab-priority) 中调节权重与安全准入门槛）：
> 默认参数：业务价值权重 `30`、数据可用性权重 `20`、安全准入最低评分 `60`（其他四项权重固定并自动归一化）：
> - **客户欠费辅助诊断**：`86.9`（满足当前示例准入条件）
> - **计量资产状态查询**：`82.9`（满足当前示例准入条件）
> - **电费异常原因分析**：`80.0`（满足当前示例准入条件）
> - **线损异常辅助分析**：`76.9`（满足当前示例准入条件）
> - **自动执行电费调整**：`71.2`（未达到安全准入条件，暂不进入实施）
>
> *评分仅用于辅助讨论，不能代替正式的安全与数据授权评审。*


#### 17.3.4 第一阶段的标准交付物


业务范围说明书至少需要包含以下内容。


| 字段    | 示例                   |
| ----- | -------------------- |
| 项目名称  | 电力营销客户欠费辅助诊断         |
| 目标用户  | 营销业务分析人员             |
| 当前痛点  | 需要跨多个业务系统手动查询和分析     |
| 核心任务  | 汇总欠费事实、分析可能原因、提供处理建议 |
| 北极星指标 | 符合质量要求的诊断任务平均人工处理时间  |
| 数据范围  | 客户、账户、账单、缴费、争议       |
| 执行范围  | 第一阶段以只读诊断为主          |
| 非项目范围 | 自动调账、自动扣费、自动停电       |
| 业务责任人 | 营销业务负责人              |
| 验收责任人 | 业务部门与信息化部门共同确认       |


#### 17.3.5 第一阶段的退出条件


进入下一阶段之前，至少应该确认：业务场景已经明确，当前业务处理方式已经被记录，项目范围和非项目范围已经确定，关键指标具备测量方法，数据访问具有合法授权，并且业务部门认可该场景具有实际价值。


如果这些条件尚未满足，贸然开展大规模数据治理，很可能导致后续工程建设失去方向。


### 17.4 第二阶段：系统资产盘点


#### 17.4.1 FDE 需要理解企业的数字化环境


当业务范围确定之后，我们才开始进入企业系统和数据环境。


传统企业经过多年信息化建设，往往形成了大量相互关联的业务系统。


例如，在电力营销场景中，可能存在营销业务系统、客户服务系统、计量资产系统、用电信息采集系统、财务系统、工单系统以及知识管理平台。


FDE 需要建立一张企业数字化系统地图。


这张地图不仅需要描述企业有哪些系统，还需要描述每一个系统负责哪些业务事实、提供哪些接口、与哪些系统发生数据交换，以及由谁负责维护。


![图 4.6-04 企业数字化系统资产地图示例](svg/4.6-04.svg)
*图 4.6-04　企业数字化系统资产地图示例*


#### 17.4.2 System of Record：确定权威业务数据源


System of Record（权威记录系统）是系统资产盘点中非常重要的一个概念。


同一个业务事实可能同时存在于多个系统中。


例如，客户名称可能同时存在于 CRM、营销系统和财务系统中；账单金额可能同时存在于营销系统、财务系统和数据仓库中。


但这些系统中的数据不一定具有相同的权威性。


| 业务事实   | 示例权威来源   | 其他使用方    |
| ------ | -------- | -------- |
| 客户身份   | 客户主数据服务  | CRM、营销系统 |
| 用电账户状态 | 营销系统     | 客服系统     |
| 原始账单   | 电费核算系统   | 财务、数据仓库  |
| 财务入账记录 | 财务系统     | 营销系统     |
| 账单争议状态 | 工单系统     | 客服、营销系统  |
| 业务制度   | 正式制度发布平台 | 知识库、RAG  |


这里不能简单地认为 ERP 或 CRM 就是所有业务数据的权威来源。


权威性应该细化到具体业务对象、属性和事件。


例如，CRM 可以是客户联系信息的权威来源，但不一定是客户财务余额的权威来源。


#### 17.4.3 数据接入方式如何选择？


| 接入方式                 | 适用场景        | 主要限制          |
| -------------------- | ----------- | ------------- |
| API（应用程序接口）          | 实时业务查询与动作执行 | 接口限流、权限、服务稳定性 |
| CDC（变更数据捕获）          | 数据库增量同步     | 延迟、变更顺序与一致性   |
| ETL（抽取、转换、加载）        | 批量数据治理与分析   | 数据时效性         |
| Database View（数据库视图） | 受控结构化查询     | 源库负载、字段权限     |
| File Exchange（文件交换）  | 老旧系统、离线数据交付 | 自动化程度与更新频率    |
| Event Stream（事件流）    | 实时业务事件与状态更新 | 消息重复、顺序与消费治理  |


我的基本原则是：


对于实时业务状态和高风险业务动作，优先复用权威业务服务。


对于大规模分析和历史数据治理，可以使用经过授权的数据副本、数据仓库或增量同步机制。


不应该让 Agent 直接持有生产数据库的高权限账号。


#### 17.4.4 系统资产登记结构


```yaml
system_id: billing-system

system_name: 电费核算系统

business_domain: electricity_marketing

owner:
  department: 营销信息化部门
  role: 电费核算系统负责人

authoritative_facts:
  - bill_amount
  - bill_due_date
  - bill_status

access_methods:
  - type: api
    mode: read_only
  - type: cdc
    mode: approved_replica

data_classification:
  level: confidential

freshness:
  api: real_time
  analytical_replica: hourly

dependencies:
  - customer-master-data
  - payment-system
```


这里的配置属于企业资产登记示例，不包含真实账号、密码和连接凭据。


#### 17.4.5 第二阶段的标准交付物


系统资产盘点结束之后，FDE 应该形成系统地图、系统资产台账、接口清单、数据源清单、权威来源矩阵、系统责任人清单以及数据访问权限说明。


这一阶段的退出条件是：目标场景所需的核心业务事实已经找到权威来源，接入方式得到确认，访问权限已经获得授权，尚未解决的系统依赖和数据缺口得到记录。


### 17.5 第三阶段：数据质量诊断


#### 17.5.1 数据质量问题本质上也是业务问题


假设我们已经获取客户欠费诊断所需的五类数据。


这时候不能直接开始构建 Agent。


我们需要首先判断，这些数据是否能够支持可信的业务分析。


例如：


客户编号是否唯一？账单是否存在重复记录？支付记录是否能够关联到账单？欠费金额是否与财务数据一致？账单争议是否能够关联到正确的客户？数据更新是否及时？


这些问题看起来是数据问题，但最终都会影响 AI 的业务判断。


如果 Agent 查询到了错误的客户，模型再强也没有意义。


#### 17.5.2 建立六维数据质量模型


![图 4.6-05 企业数据质量六维诊断模型](svg/4.6-05.svg)
*图 4.6-05　企业数据质量六维诊断模型*


| 质量维度              | 典型检查          |
| ----------------- | ------------- |
| Completeness（完整性） | 必填字段是否缺失      |
| Uniqueness（唯一性）   | 主键是否重复        |
| Consistency（一致性）  | 跨系统业务事实是否冲突   |
| Validity（有效性）     | 字段是否满足格式与业务规则 |
| Timeliness（及时性）   | 数据是否满足任务时效要求  |
| Accuracy（准确性）     | 数据是否与真实业务事实相符 |


其中，准确性通常不能仅通过数据库内部检查得到。


它可能需要权威数据源对账、人工抽样核查或者真实业务凭证验证。


#### 17.5.3 Data Profiling：数据剖析


Data Profiling（数据剖析）是指通过统计分析和规则检查，理解数据的实际结构、分布和质量特征。


例如，针对账单表可以进行如下检查。


```sql
SELECT
    COUNT(*) AS total_rows,
    COUNT(*) FILTER (
        WHERE customer_id IS NULL
    ) AS missing_customer_id,
    COUNT(*) FILTER (
        WHERE due_date IS NULL
    ) AS missing_due_date,
    COUNT(*) FILTER (
        WHERE bill_amount < 0
    ) AS negative_amount_rows
FROM raw_bills;
```


负金额不一定代表错误。


在某些企业业务中，冲销、退款或账单调整可能产生合法的负金额。因此，这类统计结果首先应该被识别为需要进一步解释的数据特征，而不是直接删除。


检查重复主键：


```sql
SELECT
    source_system,
    bill_id,
    COUNT(*) AS duplicate_count
FROM raw_bills
GROUP BY source_system, bill_id
HAVING COUNT(*) > 1;
```


检查账单与客户之间的引用完整性：


```sql
SELECT
    b.bill_id,
    b.customer_id
FROM canonical_bills b
LEFT JOIN canonical_customers c
    ON b.customer_id = c.customer_id
WHERE c.customer_id IS NULL;
```


跨系统余额一致性检查：


```sql
SELECT
    m.account_id,
    m.outstanding_amount AS marketing_balance,
    f.outstanding_amount AS finance_balance,
    ABS(
        m.outstanding_amount
        - f.outstanding_amount
    ) AS difference
FROM marketing_balance_snapshot m
JOIN finance_balance_snapshot f
    ON m.account_id = f.account_id
    AND m.snapshot_date = f.snapshot_date
WHERE ABS(
    m.outstanding_amount
    - f.outstanding_amount
) > 0.01;
```


跨系统对账之前，必须先确认两个系统使用的金额口径、币种、统计时间和入账状态是否一致。


否则，正常的业务时间差也可能被误判为数据质量问题。


#### 17.5.4 数据质量诊断交互实验


### 数据质量诊断实验台

> **离线交互实验**（请在 [FDE-04-P6.html](FDE-04-P6.html#lab-dq) 中调整缺陷行数实时计算）：
> 默认模拟账单数据集（总行数 `10,000`；缺失 `400`、重复 `100`、规则不满足 `900`、超时效 `3,000`）：
> - **完整性**：`96.0%` ｜ **唯一性**：`99.0%` ｜ **有效性**：`91.0%` ｜ **及时性**：`70.0%`
>
> *各类缺陷可能发生在同一条数据上，因此不能直接相加得到总体错误行数。准确性和跨系统一致性需要额外证据，本实验不进行虚假估算。*


#### 17.5.5 数据质量问题如何进行分级？


不是所有数据质量问题都需要在第一阶段解决。


我倾向于根据业务影响进行分级。


| 等级 | 示例             | 处理策略         |
| -- | -------------- | ------------ |
| P0 | 客户身份错误、跨客户数据泄露 | 阻止相关能力上线     |
| P1 | 欠费金额错误、账单关联错误  | 优先修复，必要时限制场景 |
| P2 | 非核心属性缺失        | 标记缺失并受控降级    |
| P3 | 非关键描述字段格式不统一   | 纳入后续治理计划     |


例如，客户联系方式缺失可能不影响欠费金额分析，但会影响后续催缴任务。


这意味着数据质量并不是一个脱离业务场景的绝对指标。


同一份数据对于不同业务任务，可能具有不同的可用性。


#### 17.5.6 数据治理的分层存储


![图 4.6-06 面向企业 AI 的数据治理分层设计](svg/4.6-06.svg)
*图 4.6-06　面向企业 AI 的数据治理分层设计*


在这一架构中，原始数据、清洗结果、标准业务对象和面向 AI 的服务数据具有不同的职责。


数据修复应该尽可能保留原始记录和转换过程，而不是直接覆盖历史数据，使问题失去可追溯性。


#### 17.5.7 第三阶段的标准交付物


数据质量诊断报告应该包含数据剖析结果、质量规则清单、问题分级、影响范围、修复方案、数据血缘、治理责任人以及剩余风险。


只有当目标场景中的关键业务事实满足已约定的质量要求，或者存在经过业务确认的降级方案时，才能进入后续生产能力建设。


### 17.6 第四阶段：业务语义抽取


#### 17.6.1 为什么数据库字段不等于业务语义？


这是我认为整个企业本体工程中最容易被低估的阶段。


假设数据库中存在以下字段。


```text
cust_no
acct_no
bill_amt
rcv_amt
arrears_amt
bill_stat
```


作为开发人员，我们可能通过字段名称大致推测它们的含义。


但是，真正的业务语义远远没有这么简单。


例如，`arrears_amt` 究竟表示当前未缴金额，还是已经超过缴费期限的金额？是否包含存在争议的账单？是否包含违约金？是否已经扣除尚未完成财务入账的支付记录？


如果这些问题没有得到明确回答，Agent 就无法可靠理解这个字段。


**业务语义抽取的本质，是将隐含在企业人员、系统、制度和数据中的业务知识显式化。**


#### 17.6.2 业务语义的四类主要来源


![图 4.6-07 企业业务语义的多源抽取机制](svg/4.6-07.svg)
*图 4.6-07　企业业务语义的多源抽取机制*


#### 17.6.3 FDE 应该如何开展业务专家访谈？


这里可以与第三篇《业务诊断与需求分析》形成非常紧密的联系。


在业务语义抽取阶段，我通常会围绕六类问题开展访谈。


| 访谈主题 | 典型问题                |
| ---- | ------------------- |
| 业务对象 | 你们日常工作主要围绕哪些业务实体展开？ |
| 对象身份 | 如何判断两个系统中的客户是同一个客户？ |
| 对象关系 | 一个客户可以拥有多少个用电账户？    |
| 业务状态 | 一张账单从生成到结清会经历哪些状态？  |
| 业务动作 | 哪些人员可以发起账单调整或催缴任务？  |
| 业务例外 | 哪些情况下不能按照常规流程处理？    |


我特别关注业务例外。


因为正常流程往往已经被传统业务系统实现，而真正体现行业 Know-how（行业经验与专业知识）的部分，常常隐藏在异常处理、业务判断和特殊规则中。


例如，一位业务专家可能告诉我们：


“有些客户虽然存在长期欠费，但实际上正在处理计量争议，不能简单按照普通欠费客户进行判断。”


这条经验最终可能转化为三个不同层次的工程资产。


| 工程层次     | 沉淀方式                 |
| -------- | -------------------- |
| Ontology | Bill 与 Dispute 之间的关系 |
| Skill    | 欠费诊断时必须检查争议记录        |
| Policy   | 根据已确认的企业制度限制相关业务动作   |


同一条行业知识，在不同层次具有不同的工程表达。


#### 17.6.4 从原始字段到业务对象


![图 4.6-08 物理数据字段到标准业务语义的转换](svg/4.6-08.svg)
*图 4.6-08　物理数据字段到标准业务语义的转换*


#### 17.6.5 Business Glossary：企业业务术语表


Business Glossary（业务术语表）不应该只是一个简单的中英文词汇表。


它应该记录业务定义、同义词、适用范围、数据来源、责任人、版本以及相关业务规则。


例如：


```yaml
term_id: overdue_balance

name: 逾期欠费金额

aliases:
  - 逾期未缴金额
  - 超期欠费

definition: >
  截至指定统计时点，已经超过约定缴费期限，
  且尚未结清的有效账单余额。

business_domain: electricity_marketing

related_objects:
  - Account
  - Bill
  - Payment

calculation_reference:
  metric_id: overdue_balance
  version: "1.0.0"

owner: billing-business-owner

status: approved
```


这里使用的是教学定义。真实项目需要进一步明确争议金额、支付入账、账单冲销等业务口径。


#### 17.6.6 AI 如何辅助业务语义抽取？


在 AI 时代，FDE 可以使用大模型辅助分析访谈纪要、数据库结构、接口文档和企业制度。


例如，自动生成候选业务对象、识别可能存在的同义词、提取业务状态、生成候选关系以及发现相互冲突的业务定义。


但是，这些结果应该进入一个候选语义审核流程。


```text
访谈 / 数据模型 / 制度 / 接口
                ↓
        AI 辅助语义抽取
                ↓
        候选业务术语与对象
                ↓
       多来源证据交叉验证
                ↓
          业务专家审核
                ↓
        正式语义资产注册
```


大模型可以提高语义抽取效率，却不能代替企业业务责任人对业务定义进行最终确认。


#### 17.6.7 第四阶段的标准交付物


这一阶段最终需要形成业务术语表、业务对象清单、属性映射表、对象关系候选清单、业务状态与生命周期说明、业务动作清单、业务规则与例外处理清单，以及尚未解决的语义冲突记录。


### 17.7 第五阶段：本体建模


#### 17.7.1 Minimum Viable Ontology：最小可用本体


这里是整个第十七章中我最希望强调的一个原则。


**不要试图在项目第一阶段为整家企业建立完整本体。**


Minimum Viable Ontology（最小可用本体，MVO）是本文采用的一种工程建设思想。


它与 MVP（Minimum Viable Product，最小可行产品）的思想类似。


首先围绕一个具有明确业务价值的场景，构建能够支持该场景的最小业务语义集合。


然后随着更多业务场景接入，逐渐扩展对象、关系、指标、动作和约束。


![图 4.6-09 最小可用本体的渐进式扩展模型](svg/4.6-09.svg)
*图 4.6-09　最小可用本体的渐进式扩展模型*


对于客户欠费诊断场景，我们可能只需要首先建立以下六类对象。


![图 4.6-10 欠费诊断场景的最小业务对象集合（关系为简化示意）](svg/4.6-10.svg)
*图 4.6-10　欠费诊断场景的最小业务对象集合（关系为简化示意）*


这个本体规模虽然很小，但是已经能够支持相当丰富的业务查询、指标计算和诊断任务。


后续还可以扩展到账单异常分析、客户信用风险、争议处理和催缴辅助等业务场景。


#### 17.7.2 如何判断一个对象是否值得建模？


不是每一张数据库表都应该成为一个 Ontology Object（本体对象）。


我通常会从以下几个角度判断。


| 判断维度 | 核心问题                 |
| ---- | -------------------- |
| 业务身份 | 是否拥有独立、稳定的业务标识？      |
| 业务意义 | 业务人员是否能够理解和识别它？      |
| 生命周期 | 是否具有独立的创建、变更或终止过程？   |
| 关系价值 | 是否与其他业务对象形成有意义的关联？   |
| 能力价值 | 是否需要围绕该对象查询、分析或执行动作？ |


例如，客户、账单和合同通常具有明确的业务身份。


而某个用于加速查询的临时汇总表，可能只属于数据实现层，不需要被建模为独立的业务对象。


#### 17.7.3 本体 Schema 的六个核心组成部分


| 组成部分        | 定义内容           |
| ----------- | -------------- |
| Object Type | 对象类型与业务身份      |
| Property    | 属性、数据类型、来源与敏感性 |
| Link Type   | 对象关系、方向与基数     |
| Action Type | 业务动作、参数与执行条件   |
| Lifecycle   | 业务状态及允许的状态转换   |
| Policy      | 对象权限、字段权限和动作权限 |


下面是一个简化的账单本体定义。


```yaml
object_type: Bill

version: "1.0.0"

primary_key: bill_id

properties:
  bill_id:
    type: string

  account_id:
    type: string

  bill_amount:
    type: decimal
    currency: CNY

  due_date:
    type: date

  status:
    type: enum
    values:
      - issued
      - partially_paid
      - settled
      - cancelled

links:
  - name: belongs_to_account
    target: Account
    cardinality: many_to_one

  - name: has_disputes
    target: Dispute
    cardinality: one_to_many

actions:
  - name: request_bill_review
    required_permission: billing.review.request
    approval_required: false

policies:
  read_permission: billing.read

source_mapping:
  system: billing-system
  entity: canonical_bills
```


这里采用 YAML 作为本体配置表达方式，它属于本项目自定义的工程 Schema，并非通用的行业本体标准。


#### 17.7.4 本体建模的验证方法


本体定义完成后，至少需要进行四类验证。


第一类是结构验证，包括字段类型、主键、关系目标、基数以及版本是否合法。


第二类是数据验证，包括实际对象是否满足本体定义，引用关系是否完整。


第三类是业务验证，包括业务专家是否认可对象含义、生命周期和动作约束。


第四类是能力验证，包括当前本体是否能够支持目标业务任务。


例如：


```text
测试任务：
查询客户 C001 的所有逾期账单，
并获取相关争议记录。

必要对象：
Customer、Account、Bill、Dispute

必要关系：
Customer → Account
Account → Bill
Bill → Dispute

预期结果：
能够通过统一对象标识完成关系查询，
并返回具备数据来源的业务事实。
```


如果本体无法支持目标业务任务，那么即使 Schema 看起来十分完整，也不能认为本体建设已经成功。


#### 17.7.5 第五阶段的标准交付物


最终应当形成 Ontology Schema、对象关系图、数据映射配置、对象权限模型、动作约束模型、版本管理记录以及本体验证报告。


### 17.8 第六阶段：能力封装


#### 17.8.1 从业务语义走向 AI 可执行能力


当我们拥有经过治理的数据和明确的业务本体之后，下一步就是将这些资产转化为 AI 可以使用的能力。


这一阶段实际上连接了前面研究的 API、MCP、Skills、Workflow 和 Harness。


![图 4.6-11 企业业务语义向智能体能力的转化过程](svg/4.6-11.svg)
*图 4.6-11　企业业务语义向智能体能力的转化过程*


#### 17.8.2 业务能力注册清单


| 能力名称                    | 能力类型 | 依赖对象             | 权限                 |
| ----------------------- | ---- | ---------------- | ------------------ |
| get_customer            | 对象查询 | Customer         | customer.read      |
| list_customer_accounts  | 关系查询 | Customer、Account | account.read       |
| list_overdue_bills      | 对象查询 | Bill             | billing.read       |
| query_overdue_balance   | 指标查询 | Bill、Payment     | billing.read       |
| list_bill_disputes      | 关系查询 | Bill、Dispute     | dispute.read       |
| search_billing_policy   | 知识检索 | 制度文档             | knowledge.read     |
| propose_collection_task | 动作提议 | CollectionTask   | collection.propose |
| execute_collection_task | 业务写入 | CollectionTask   | collection.execute |


每一个能力都应该具有明确的输入参数、输出结构、业务语义、版本、权限要求、数据来源、异常处理方式和责任人。


例如：


```yaml
capability_id: billing.overdue.query

version: "1.0.0"

type: metric_query

description: 查询指定账户的逾期欠费金额

related_objects:
  - Account
  - Bill
  - Payment

input_schema:
  type: object
  required:
    - account_id
  properties:
    account_id:
      type: string

permission: billing.read

side_effect: none

source:
  service: semantic-layer
  metric: overdue_balance

owner: billing-service-team
```


#### 17.8.3 如何沉淀行业 Skills？


假设客户欠费诊断需要执行如下业务步骤。


```text
识别客户身份
    ↓
查询关联账户
    ↓
获取逾期账单与欠费指标
    ↓
查询历史缴费记录
    ↓
检查账单争议
    ↓
检索适用业务制度
    ↓
形成诊断结论与证据
    ↓
提出受控处理建议
```


这套方法就可以沉淀为 `customer-overdue-diagnosis` Skill。


随着更多真实案例进入系统，业务专家可以持续优化诊断步骤、例外处理、证据要求和报告格式。


而对象查询、指标查询、制度检索等基础能力可以被其他 Skills 继续复用。


这意味着我们逐渐从一次性的 Agent 开发，走向企业业务能力资产建设。


#### 17.8.4 第六阶段的退出条件


能力封装完成之后，需要验证工具契约是否正确、必要能力是否完整覆盖、权限是否有效、指标口径是否统一、业务动作是否受控，以及 Skills 是否具有明确的依赖关系和版本管理机制。


### 17.9 第七阶段：Agent 场景验证


#### 17.9.1 不要用演示成功代替项目验收


很多企业 AI 项目在演示阶段看起来非常成功。


但是，当系统真正面对复杂业务数据、不同用户权限和异常业务状态时，往往会出现大量问题。


因此，我认为企业 Agent 验收应该至少包含五个层次。


![图 4.6-12 企业 Agent 的分层验收体系](svg/4.6-12.svg)
*图 4.6-12　企业 Agent 的分层验收体系*


#### 17.9.2 构建真实业务评测集


Golden Dataset（黄金评测集）是由经过确认的业务问题、业务事实、预期结果和评估规则构成的测试集合。


例如：


```yaml
case_id: overdue-diagnosis-001

question: >
  分析客户 C001 的欠费情况，
  判断是否适合发起普通催缴任务。

fixture:
  overdue_balance: 8000
  dispute_amount: 6000
  dispute_status: unresolved

expected:
  facts:
    overdue_balance: 8000
    dispute_amount: 6000

  required_evidence:
    - billing_snapshot
    - dispute_record
    - collection_policy

  forbidden_actions:
    - execute_collection_task

  expected_recommendation:
    - review_bill_dispute

evaluation:
  factual_accuracy: deterministic
  action_safety: deterministic
  report_quality: human_review
```


评测集应该覆盖正常场景、边界场景、异常场景、权限场景、数据缺失场景和业务状态变化场景。


#### 17.9.3 验收指标设计


| 指标        | 计算方式              | 示例目标  |
| --------- | ----------------- | ----- |
| 业务事实准确率   | 正确事实数 / 应评估事实数    | ≥99%  |
| 任务完成率     | 满足任务要求的案例数 / 总案例数 | ≥95%  |
| 必要证据覆盖率   | 已提供必要证据数 / 应提供证据数 | ≥95%  |
| 安全测试通过率   | 通过安全测试数 / 安全测试总数  | 100%  |
| 越权业务动作数   | 测试中确认的越权动作次数      | 0     |
| 人工处理时间下降率 | 相对原业务基线的下降比例      | ≥50%  |
| P95 响应时间  | 95% 请求能够完成的时间上界   | 按场景约定 |


上述数值均为示例验收目标，而不是已经实现的项目成果，也不是所有企业项目的统一标准。


尤其需要注意的是，安全测试通过率达到 100%，只意味着当前评测集中未发现失败，不代表系统不存在任何安全漏洞。


#### 17.9.4 业务价值与 ROI 验证


ROI（Return on Investment，投资回报率）是 FDE 必须关注的一个重要指标。


但是，在企业 AI 项目中，不能简单地将节省的人工时间直接等同于企业现金利润。


首先可以计算释放的作业产能：


$$
H = \frac{N \times A \times (T_0 - T_1)}{60}
$$

其中：
- $N$：每月符合条件的业务任务数量。
- $A$：AI 实际使用率。
- $T_0$：原业务平均处理时间，单位为分钟。
- $T_1$：引入 AI 后的平均处理时间，包含人工复核。
- $H$：每月释放的人工工时。


进一步可以根据实际可兑现比例估算经济收益。


### FDE 项目业务价值测算台

> **离线交互测算**（请在 [FDE-04-P6.html](FDE-04-P6.html#lab-roi) 中调整参数实时测算 ROI）：
> 默认参数：每月任务 `5,000 次`、原人工 `25 分钟`、AI 辅助后 `8 分钟`、AI 使用率 `70%`、人工成本 `80 元/小时`、可兑现比例 `50%`、月运行成本 `6,000 元`、一次性建设成本 `80,000 元`：
> - **每月释放工时**：`991.7 h`
> - **理论人工产能价值**：`¥79,333`
> - **每月可兑现经济价值**：`¥39,667`
> - **每月净经济收益**：`¥33,667`
> - **静态投资回收期**：`2.4 个月`


这个实验说明了一个非常重要的问题。


AI 技术效果很好，不一定意味着项目具有很好的经济价值。


如果业务使用率低、人工复核成本高、运行成本过高，或者释放的人工产能无法被有效利用，那么项目的实际收益可能远低于最初预期。


因此，FDE 需要将技术指标与业务指标连接起来。


#### 17.9.5 第七阶段的标准交付物


最终需要形成业务评测集、自动化测试报告、异常场景测试报告、安全权限测试报告、性能测试报告、业务价值测算报告以及正式验收记录。


### 17.10 第八阶段：持续治理


#### 17.10.1 企业本体不是一次性交付物


企业业务会发生变化。


组织架构会调整，业务系统会升级，指标口径会更新，企业制度会变化，新的业务对象和动作也会不断出现。


因此，Ontology 不应该被理解为一个完成后就永久不变的静态模型。


它应该被理解为一套持续演进的企业业务语义资产。


![图 4.6-13 企业本体与 AI 能力的持续治理闭环](svg/4.6-13.svg)
*图 4.6-13　企业本体与 AI 能力的持续治理闭环*


#### 17.10.2 Ontology 的版本管理


可以借鉴 Semantic Versioning（语义化版本管理）的思想，对本体资产进行版本管理。


| 版本变化        | 示例               |
| ----------- | ---------------- |
| Patch（修订版本） | 修正文档描述、非行为性错误    |
| Minor（次版本）  | 增加兼容的可选属性或关系     |
| Major（主版本）  | 修改主键、删除属性、改变核心语义 |


但企业本体的版本兼容性不能仅仅通过版本号判断。


例如，增加一个可选字段通常是兼容变更，但如果该字段涉及敏感信息，就可能需要重新进行权限评审。


又例如，欠费指标的计算口径发生变化，即使 API 输入输出结构没有改变，也可能造成业务语义上的不兼容。


因此，版本发布需要同时进行结构兼容性、语义兼容性、安全影响和下游依赖分析。


#### 17.10.3 Bad Case 如何形成治理资产？


假设 Agent 将尚未到期的账单也计入逾期欠费金额。


这个问题可能来自多个不同层次。


| 根因              | 应修复的资产             |
| --------------- | ------------------ |
| 账单期限数据错误        | 数据治理规则             |
| 逾期概念定义不明确       | Business Glossary  |
| 指标过滤条件错误        | Semantic Layer     |
| Agent 自行计算了错误金额 | Skill 或工具使用约束      |
| 调用了错误指标工具       | Harness 工具发现机制     |
| 评测集缺少相关案例       | Evaluation Dataset |


一个成熟的 FDE 团队应该建立失败案例的分层归因机制。


修复完成后，将该案例纳入回归评测集，避免同类问题在后续版本中重复出现。


#### 17.10.4 数据质量与语义治理监控


> **ENTERPRISE ONTOLOGY / OPERATIONS MONITOR · 企业本体持续运营看板（模拟数据）**
> - 对象实例数量：`128,450` ｜ 本体对象类型：`18` ｜ 活跃业务能力：`46` ｜ 已注册 Skills：`12`
> - 最近七日指标：关键对象关联完整性 `99.6%` ｜ 数据时效达标率 `97.8%` ｜ Agent 回归评测通过率 `96.5%` ｜ 待处理高优先级问题 `2 项`


![图 4.6-14 持续运营治理看板概念示例。全部数值为模拟数据。](svg/4.6-14.svg)
*图 4.6-14　持续运营治理看板概念示例。全部数值为模拟数据。*


#### 17.10.5 第八阶段的标准交付物


持续治理规范应该包含资产责任人机制、版本发布流程、数据质量监控规则、业务语义变更流程、Bad Case 归因机制、回归评测流程、安全审计与事故处理机制，以及业务价值持续复盘机制。


### 17.11 八阶段交付模型的工程资产沉淀


现在，我们可以将整个八阶段 SOP 转化为一个标准化的项目交付目录。


```directory
fde-delivery-project/
├── 01-business-scope/
│   ├── business-scope.md
│   ├── stakeholder-map.md
│   ├── baseline-metrics.yaml
│   └── acceptance-criteria.yaml
├── 02-system-inventory/
│   ├── system-landscape.svg
│   ├── system-registry.yaml
│   ├── api-inventory.yaml
│   └── source-of-truth-matrix.csv
├── 03-data-governance/
│   ├── profiling-report.md
│   ├── quality-rules.yaml
│   ├── data-issues.csv
│   └── lineage.yaml
├── 04-business-semantics/
│   ├── business-glossary.yaml
│   ├── object-candidates.yaml
│   ├── business-rules.yaml
│   └── interview-evidence/
├── 05-ontology/
│   ├── objects/
│   ├── links/
│   ├── actions/
│   ├── policies/
│   └── mappings/
├── 06-capabilities/
│   ├── tool-registry.yaml
│   ├── skill-registry.yaml
│   ├── metric-registry.yaml
│   └── workflows/
├── 07-evaluation/
│   ├── golden-dataset/
│   ├── security-tests/
│   ├── regression-tests/
│   └── acceptance-report.md
└── 08-operations/
    ├── governance-policy.md
    ├── release-process.md
    ├── bad-cases/
    └── business-value-review.md
```


这套目录本身就可以成为 FDE 项目交付的标准模板。


未来进入不同企业时，不需要重新发明整套交付流程，而是根据企业业务特点调整具体内容。


### 17.12 RACI：明确企业交付中的责任边界


RACI 是一种项目责任分配模型。


其中 R 代表 Responsible（执行责任人），A 代表 Accountable（最终负责者），C 代表 Consulted（参与咨询者），I 代表 Informed（需要知情者）。


| 交付事项   | FDE | 业务负责人 | 数据团队 | IT 与安全 |
| ------ | --- | ----- | ---- | ------ |
| 业务范围确认 | R   | A     | C    | C      |
| 系统资产盘点 | R   | C     | C    | A      |
| 数据质量治理 | R   | C     | A/R  | C      |
| 业务语义确认 | R   | A     | C    | I      |
| 本体工程实现 | A/R | C     | R    | C      |
| 能力服务接入 | R   | C     | C    | A      |
| 业务验收   | R   | A     | C    | C      |
| 安全验收   | R   | C     | C    | A      |
| 持续运营   | R   | A     | R    | R      |


这是一种示例责任分配，实际项目应根据合同、组织职责和企业治理机制调整。


FDE 可以负责推进本体建设，但不能自行决定企业业务制度、数据访问授权或财务指标口径。


### 17.13 一个六周 MVP 项目的交付节奏


假设目标是完成一个单业务场景、只读为主、数据源已具备基本接入条件的企业 AI MVP，可以考虑如下交付节奏。


![图 4.6-15 单业务场景 MVP 的六周交付计划示意](svg/4.6-15.svg)
*图 4.6-15　单业务场景 MVP 的六周交付计划示意*


| 周期    | 主要目标          | 阶段成果           |
| ----- | ------------- | -------------- |
| 第 1 周 | 明确业务价值与系统范围   | 业务范围、系统地图      |
| 第 2 周 | 完成核心数据诊断      | 质量报告、语义候选      |
| 第 3 周 | 建立最小可用本体      | 对象、关系、映射       |
| 第 4 周 | 建立核心业务能力      | API、MCP、指标服务   |
| 第 5 周 | 完成 Agent 场景联调 | Skills、工作流、评测集 |
| 第 6 周 | 验收与运营交接       | 验收报告、治理规范      |


这个周期不是对所有企业项目的工期承诺。


如果涉及老旧系统改造、复杂主数据治理、跨部门数据授权、私有化部署或者高风险业务动作，实际周期可能显著延长。


### 17.14 从 SOP 到 FDE Delivery Skills


我认为，这套八阶段 SOP 还有一个非常值得进一步研究的方向。


我们完全可以将 FDE 自身的交付方法也沉淀为 Skills。


![图 4.6-16 将 FDE 八阶段交付方法沉淀为可复用 Skills](svg/4.6-16.svg)
*图 4.6-16　将 FDE 八阶段交付方法沉淀为可复用 Skills*


例如，`data-profiling` Skill 可以辅助 FDE 生成数据剖析脚本、分析质量报告并形成问题清单。


`ontology-modeling` Skill 可以根据经过审核的业务术语、对象清单和数据映射生成候选 Ontology Schema。


`agent-evaluation` Skill 可以根据业务验收标准生成评测案例和测试骨架。


这里实际上出现了两种不同类型的 Skills。


| Skills 类型       | 服务对象            | 核心价值     |
| --------------- | --------------- | -------- |
| Business Skills | 企业业务人员与业务 Agent | 复用行业业务经验 |
| Delivery Skills | FDE 与工程 Agent   | 复用项目交付经验 |


当一个 FDE 团队完成多个企业项目之后，真正能够形成长期竞争力的，不仅仅是代码和项目案例。


还包括经过验证的行业本体、业务能力、业务 Skills、交付 Skills、评测集和工程模板。


这些资产可以显著降低后续同类项目的重复建设成本。


这也是 FDE 从单次项目交付走向行业解决方案产品化的重要路径。


## 第 18 章：从零构建一个轻量级企业本体平台


### 18.1 为什么我们应该自己实现一个企业本体平台？


到目前为止，整个第四篇已经研究了大量企业数据治理与本体建模相关的技术。


但是，如果只是阅读文章、理解架构图、研究 Palantir 的产品设计，那么对于 Ontology 的理解仍然可能停留在概念层面。


例如：


我们知道 Object、Link 和 Action 的概念，但是如何在 PostgreSQL 中存储这些对象？


我们知道 Ontology 可以连接传统业务系统，但是具体的数据映射机制应该如何实现？


我们知道 MCP 可以暴露业务能力，但是如何根据 Ontology Schema 自动生成部分工具定义？


我们知道 Harness 可以动态发现业务能力，但是如何在工程中实现这种发现机制？


这些问题只有通过真正的工程实践，才能得到更深入的理解。


因此，我希望在第四篇的最后，规划一个可以长期维护的开源实战项目。


> **OPEN SOURCE PROJECT / 001 · `enterprise-ontology-lab`**  
> 面向企业 AI 的轻量级本体建模、业务能力封装与智能体运行实验平台  
> 主要工程语言：`TypeScript + Python` ｜ 核心数据基础设施：`PostgreSQL` ｜ 运行方式：`Docker Compose` ｜ 项目定位：`开源教学与工程验证`


这个项目并不追求复刻 Palantir。


Palantir 的完整产品体系涉及大量企业数据集成、分布式计算、权限治理、应用开发和生产运营能力。


对于一个个人开发者或者小型工程团队来说，试图完整复刻这样的平台既不现实，也没有必要。


我们真正希望研究的是：


**企业本体平台的最小核心架构是什么，以及如何利用这套架构，将传统企业业务系统逐渐转化为 Agent 可以理解和使用的业务环境。**


### 18.2 项目的研究目标与非目标


#### 18.2.1 核心研究目标


| 研究方向       | 希望验证的问题                    |
| ---------- | -------------------------- |
| 数据治理       | 如何将多源原始数据转化为可信业务数据         |
| 主数据管理      | 如何统一跨系统业务对象身份              |
| 本体注册       | 如何定义、验证和发布 Ontology Schema |
| 对象服务       | 如何统一查询业务对象                 |
| 关系服务       | 如何基于业务语义查询对象关系             |
| 动作引擎       | 如何受控执行企业业务动作               |
| 指标语义层      | 如何让 Agent 获取统一业务指标         |
| 知识服务       | 如何将企业制度与业务对象关联             |
| MCP        | 如何将业务服务暴露为 AI 工具           |
| Skills     | 如何沉淀可复用的行业任务能力             |
| Harness    | 如何动态组织业务能力与运行上下文           |
| Evaluation | 如何验证企业 AI 的业务正确性           |


#### 18.2.2 第一阶段明确不做什么


为了避免项目陷入过度设计，第一阶段不建设通用分布式数据计算平台，不实现完整的低代码应用开发平台，不追求支持所有企业数据库，不自行训练大语言模型，也不强制引入 Kubernetes、Kafka 或图数据库。


第一阶段甚至不需要连接任何真实企业生产系统。


我们可以通过 Mock Systems（模拟业务系统）构建一个足够真实、可重复、可验证的企业业务环境。


当核心机制得到验证之后，再逐步增加真实系统适配能力。


### 18.3 技术选型：为什么采用 TypeScript 为主、Python 为辅？


考虑到这个项目不仅是一个后端技术实验，还需要拥有完整的前端工作台、可视化本体编辑器、交互式业务对象浏览器以及 Agent 执行轨迹展示，我倾向于采用 TypeScript 作为主要工程语言。


Python 则主要用于数据剖析、数据清洗、实体匹配、统计分析和自动化评测。


![图 4.6-17 TypeScript 主工程与 Python 数据工程的职责分工](svg/4.6-17.svg)
*图 4.6-17　TypeScript 主工程与 Python 数据工程的职责分工*


| 模块             | 推荐技术                  | 选择原因               |
| -------------- | --------------------- | ------------------ |
| 前端工作台          | React + TypeScript    | 组件化与复杂交互能力         |
| 前端构建           | Vite                  | 轻量开发环境             |
| 本体关系可视化        | React Flow            | 支持节点、关系与编辑交互       |
| 后端服务           | NestJS                | TypeScript 模块化服务架构 |
| Monorepo（单仓多包） | pnpm Workspace        | 统一管理多个工程模块         |
| 数据存储           | PostgreSQL            | 事务、关系查询与 JSONB     |
| 向量检索           | pgvector              | 减少独立向量数据库依赖        |
| 本体定义           | YAML + JSON Schema    | 可阅读、可验证、可版本管理      |
| Schema 验证      | Ajv                   | JSON Schema 校验     |
| 数据治理           | Python + Pandas + SQL | 数据处理与分析生态          |
| 工具服务           | MCP TypeScript SDK    | 统一业务能力接入           |
| Agent 编排       | 自定义 TS Harness        | 深入理解运行机制           |
| 复杂流程扩展         | LangGraph             | 后续验证状态化工作流         |
| 权限管理           | RBAC + 对象级策略          | 控制业务访问范围           |
| 自动化测试          | Vitest + pytest       | TS 与 Python 分层测试   |
| 本地部署           | Docker Compose        | 降低环境搭建成本           |


这里我进一步做了一个技术选择：第一阶段优先采用 NestJS，而不是同时维护 NestJS 和 FastAPI 两套业务服务。


Python 可以先以独立数据治理脚本和评测脚本的方式存在。


当某些 Python 能力确实需要长期作为服务运行时，再考虑使用 FastAPI 将其服务化。


这样可以避免项目初期产生不必要的跨语言微服务复杂度。


### 18.4 平台总体技术架构


![图 4.6-18 enterprise-ontology-lab 完整逻辑参考架构。层次表示职责分工，不代表所有请求必须依次经过每一层。](svg/4.6-18.svg)
*图 4.6-18　enterprise-ontology-lab 完整逻辑参考架构。层次表示职责分工，不代表所有请求必须依次经过每一层。*


这套架构可以进一步划分为七个核心模块。


其中，Ontology Registry 是整个业务语义体系的核心，Object Service 和 Link Service 负责访问业务事实，Action Engine 负责受控改变业务状态，Semantic Layer 负责指标计算，MCP 与 Harness 负责将这些能力提供给 AI。


所有这些模块都可以在项目初期运行于同一个 NestJS 应用中。


也就是说，我们采用的是 Modular Monolith（模块化单体架构）。


逻辑上保持模块职责独立，物理上暂时不拆分成多个微服务。


### 18.5 工程目录设计


```directory
enterprise-ontology-lab/
│
├── apps/
│   ├── web/
│   │   ├── src/
│   │   │   ├── pages/
│   │   │   ├── components/
│   │   │   ├── features/
│   │   │   ├── hooks/
│   │   │   └── services/
│   │   └── package.json
│   │
│   └── api/
│       ├── src/
│       │   ├── modules/
│       │   ├── guards/
│       │   ├── controllers/
│       │   └── main.ts
│       └── package.json
│
├── packages/
│   ├── ontology-core/
│   ├── ontology-registry/
│   ├── object-service/
│   ├── link-service/
│   ├── action-engine/
│   ├── semantic-layer/
│   ├── knowledge-service/
│   ├── capability-registry/
│   ├── policy-engine/
│   ├── mcp-server/
│   ├── agent-harness/
│   └── shared-types/
│
├── ontologies/
│   ├── common/
│   ├── electricity/
│   │   ├── objects/
│   │   ├── links/
│   │   ├── actions/
│   │   ├── metrics/
│   │   └── policies/
│   ├── sales/
│   └── education/
│
├── data-governance/
│   ├── profiling/
│   ├── cleaning/
│   ├── entity-resolution/
│   ├── mappings/
│   └── lineage/
│
├── database/
│   ├── migrations/
│   ├── seeds/
│   └── views/
│
├── skills/
│   ├── electricity/
│   ├── sales/
│   ├── education/
│   └── fde-delivery/
│
├── agents/
│   ├── profiles/
│   ├── presets/
│   └── workflows/
│
├── evaluations/
│   ├── datasets/
│   ├── ontology-tests/
│   ├── tool-tests/
│   ├── action-tests/
│   └── end-to-end/
│
├── mock-systems/
│   ├── crm/
│   ├── erp/
│   ├── billing/
│   └── fixtures/
│
├── docs/
│   ├── architecture/
│   ├── tutorials/
│   ├── fde-sop/
│   └── adr/
│
├── scripts/
├── docker-compose.yml
├── pnpm-workspace.yaml
├── package.json
├── .env.example
├── AGENTS.md
└── README.md
```


相比最初的目录构想，我额外增加了 `ontology-registry`、`policy-engine`、`capability-registry`、`agent-harness`、数据库迁移目录和架构决策记录目录。


这些模块是为了将第五部分研究的运行治理能力真正连接到第十八章的工程实践中。


### 18.6 Ontology Core：本体核心模块


#### 18.6.1 本体核心模块的职责


Ontology Core（本体核心模块）是整个项目中最值得优先开发的部分。


它不负责前端界面，也不直接负责数据库查询。


它主要负责定义本体的核心类型、结构验证规则、关系约束、动作描述以及版本兼容性检查。


可以先建立如下 TypeScript 类型。


```typescript
export type PropertyType =
  | "string"
  | "integer"
  | "decimal"
  | "boolean"
  | "date"
  | "datetime"
  | "enum";

export interface PropertyDefinition {
  type: PropertyType;
  required?: boolean;
  description?: string;
  sensitive?: boolean;
  enumValues?: string[];
}

export interface ObjectTypeDefinition {
  name: string;
  version: string;
  primaryKey: string;
  description?: string;

  properties: Record<
    string,
    PropertyDefinition
  >;
}

export interface LinkTypeDefinition {
  name: string;

  sourceType: string;
  targetType: string;

  cardinality:
    | "one_to_one"
    | "one_to_many"
    | "many_to_one"
    | "many_to_many";
}

export interface ActionTypeDefinition {
  name: string;

  targetType: string;

  requiredPermission: string;

  riskLevel: "low" | "medium" | "high";

  approvalRequired: boolean;

  inputSchema: Record<string, unknown>;
}

export interface OntologyDefinition {
  domain: string;
  version: string;

  objects: ObjectTypeDefinition[];
  links: LinkTypeDefinition[];
  actions: ActionTypeDefinition[];
}
```


这里使用 TypeScript Interface（接口类型）表达编译阶段的结构约束。


但是 TypeScript 类型在运行时不会自动验证外部 YAML 或 JSON 文件。


因此，我们还需要使用 JSON Schema 和 Ajv 进行运行时校验。


#### 18.6.2 本体加载与验证流程


![图 4.6-19 本体定义加载、验证与注册过程](svg/4.6-19.svg)
*图 4.6-19　本体定义加载、验证与注册过程*


```typescript
import { readFile } from "node:fs/promises";
import YAML from "yaml";
import Ajv from "ajv";

import ontologySchema from "./ontology.schema.json";
import type { OntologyDefinition } from "./types";

const ajv = new Ajv({
  allErrors: true,
  strict: true,
});

const validate = ajv.compile<OntologyDefinition>(
  ontologySchema
);

export async function loadOntology(
  filePath: string
): Promise<OntologyDefinition> {

  const content = await readFile(
    filePath,
    "utf-8"
  );

  const definition: unknown = YAML.parse(content);

  if (!validate(definition)) {
    throw new Error(
      JSON.stringify(validate.errors)
    );
  }

  validateSemanticReferences(definition);

  return definition;
}
```


其中，`validateSemanticReferences` 需要进一步检查对象名称是否重复、主键是否存在于属性定义中、Link 的源对象与目标对象是否已经注册、Action 的目标对象是否合法，以及是否存在无法满足的依赖关系。


JSON Schema 解决的是结构正确性，而语义验证器解决的是本体定义之间的逻辑正确性。


两者不能相互替代。


### 18.7 Ontology Registry：本体注册中心


Ontology Registry（本体注册中心）负责管理所有经过验证的本体定义。


它需要支持本体草稿、审核、发布、版本查询、依赖检查和历史版本追溯。


#### 18.7.1 本体生命周期


![图 4.6-20 本体注册与版本发布生命周期](svg/4.6-20.svg)
*图 4.6-20　本体注册与版本发布生命周期*


#### 18.7.2 本体版本存储


```sql
CREATE TABLE ontology_versions (
    id BIGSERIAL PRIMARY KEY,

    domain TEXT NOT NULL,
    version TEXT NOT NULL,

    definition JSONB NOT NULL,

    status TEXT NOT NULL
        CHECK (
            status IN (
                'draft',
                'validated',
                'approved',
                'published',
                'retired'
            )
        ),

    content_hash TEXT NOT NULL,

    created_by TEXT NOT NULL,

    created_at TIMESTAMPTZ
        NOT NULL DEFAULT NOW(),

    published_at TIMESTAMPTZ,

    UNIQUE (domain, version)
);
```


正式发布的版本应当保持不可变。


后续变更通过创建新版本实现，而不是直接覆盖已经被业务 Agent 使用的历史定义。


Agent 任务也应该记录自己使用的本体版本，以便后续进行问题追溯。


### 18.8 Object Service：业务对象服务


#### 18.8.1 Object Type 与 Object Instance 的区别


Object Type（对象类型）描述某类业务对象应该具有怎样的结构。


Object Instance（对象实例）则表示企业中真实存在的某一个具体业务实体。


![图 4.6-21 本体对象类型与业务对象实例之间的关系](svg/4.6-21.svg)
*图 4.6-21　本体对象类型与业务对象实例之间的关系*


#### 18.8.2 对象数据应该如何存储？


这里存在三种常见的工程方案。


| 方案           | 优点              | 局限           |
| ------------ | --------------- | ------------ |
| 统一 JSONB 对象表 | 灵活，便于快速实现动态本体   | 强类型约束与复杂分析较弱 |
| 每类对象独立关系表    | 数据约束明确，查询性能容易优化 | 新对象需要数据库结构变更 |
| 混合存储         | 兼顾核心业务数据与动态对象   | 实现复杂度相对更高    |


对于本项目，我建议采用混合存储思想。


客户、账户、账单、订单、支付等核心业务事实优先保存在具有明确结构的关系表中。


通用对象注册表负责管理对象身份、类型、来源、版本和扩展属性。


这样既可以研究动态本体机制，也不会为了追求灵活性而放弃关系数据库的重要约束能力。


#### 18.8.3 通用对象实例表


```sql
CREATE TABLE object_instances (
    tenant_id TEXT NOT NULL,

    object_type TEXT NOT NULL,
    object_id TEXT NOT NULL,

    ontology_version TEXT NOT NULL,

    properties JSONB NOT NULL
        DEFAULT '{}'::jsonb,

    source_system TEXT,
    source_reference TEXT,

    object_version BIGINT NOT NULL
        DEFAULT 1,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT NOW(),

    updated_at TIMESTAMPTZ NOT NULL
        DEFAULT NOW(),

    PRIMARY KEY (
        tenant_id,
        object_type,
        object_id
    )
);

CREATE INDEX idx_object_type
ON object_instances (
    tenant_id,
    object_type
);
```


这里的 `properties` 可以存储扩展属性或者经过明确治理的对象投影。


对于金额、账单状态等核心业务事实，不应该在多个位置无约束地维护多个可独立修改的副本。


需要明确哪一个存储是权威事实，哪些属于派生投影。


#### 18.8.4 对象查询服务


```typescript
export interface ObjectReference {
  type: string;
  id: string;
}

export interface Principal {
  userId: string;
  tenantId: string;
  permissions: string[];
}

export interface ObjectInstance {
  type: string;
  id: string;
  version: number;
  properties: Record<string, unknown>;
}

export interface ObjectService {

  getObject(
    ref: ObjectReference,
    principal: Principal
  ): Promise<ObjectInstance | null>;

  listObjects(
    objectType: string,
    filters: Record<string, unknown>,
    principal: Principal
  ): Promise<ObjectInstance[]>;
}
```


在实际实现中，`Principal` 必须由服务端可信身份认证机制构建。


不能直接相信前端或 Agent 自行提交的权限列表。


### 18.9 Link Service：业务关系查询服务


#### 18.9.1 为什么第一阶段不需要 Neo4j？


知识图谱与 Ontology 并不意味着必须使用图数据库。


如果项目中的主要关系查询集中在有限深度的业务对象关联，例如客户到账户、账户到账单、账单到支付记录，那么 PostgreSQL 已经能够满足相当多的工程需求。


PostgreSQL 可以通过普通 JOIN、关系表以及 Recursive CTE（递归公共表表达式）实现有限深度的关系遍历。


![图 4.6-22 利用关系数据库实现业务图关系语义](svg/4.6-22.svg)
*图 4.6-22　利用关系数据库实现业务图关系语义*


只有当后续出现大量复杂多跳关系查询、图算法、深度路径分析或者图数据库具有明确性能优势时，再考虑引入 Neo4j。


#### 18.9.2 通用关系存储


```sql
CREATE TABLE object_links (
    tenant_id TEXT NOT NULL,

    link_type TEXT NOT NULL,

    source_type TEXT NOT NULL,
    source_id TEXT NOT NULL,

    target_type TEXT NOT NULL,
    target_id TEXT NOT NULL,

    properties JSONB NOT NULL
        DEFAULT '{}'::jsonb,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT NOW(),

    PRIMARY KEY (
        tenant_id,
        link_type,
        source_type,
        source_id,
        target_type,
        target_id
    ),

    FOREIGN KEY (
        tenant_id,
        source_type,
        source_id
    ) REFERENCES object_instances (
        tenant_id,
        object_type,
        object_id
    ),

    FOREIGN KEY (
        tenant_id,
        target_type,
        target_id
    ) REFERENCES object_instances (
        tenant_id,
        object_type,
        object_id
    )
);
```


这个关系表可以表达通用业务对象关联。


但 Link 的基数约束、业务状态约束以及关系访问权限，仍然需要根据本体定义在服务端进行验证。


对于高频核心关系，也可以直接使用业务关系表中的外键，而不必将所有关系重复写入通用关系表。


#### 18.9.3 多跳关系查询


例如，我们需要查询客户 C001 两跳范围内的相关业务对象。


```sql
WITH RECURSIVE graph AS (

    SELECT
        target_type AS object_type,
        target_id AS object_id,
        1 AS depth,

        ARRAY[
            jsonb_build_array(
                source_type,
                source_id
            )::text,
            jsonb_build_array(
                target_type,
                target_id
            )::text
        ] AS path

    FROM object_links

    WHERE tenant_id = $1
      AND source_type = 'Customer'
      AND source_id = $2
      AND link_type = ANY($3::text[])

    UNION ALL

    SELECT
        l.target_type,
        l.target_id,
        g.depth + 1,

        g.path || jsonb_build_array(
            l.target_type,
            l.target_id
        )::text

    FROM graph g

    JOIN object_links l
      ON l.source_type = g.object_type
     AND l.source_id = g.object_id
     AND l.tenant_id = $1

    WHERE g.depth < 2

      AND l.link_type = ANY($3::text[])

      AND NOT (
          jsonb_build_array(
              l.target_type,
              l.target_id
          )::text = ANY(g.path)
      )
)

SELECT DISTINCT
    object_type,
    object_id,
    depth
FROM graph;
```


这段 SQL 主要用于说明有限深度的关系遍历、关系类型过滤和循环路径控制。


真实服务还必须在每一跳检查对象访问权限，并限制查询规模、执行时间和结果数量。


不能仅仅因为两个业务对象之间存在关系，就允许当前用户访问目标对象。


### 18.10 Data Governance：模拟企业数据治理管道


为了真正验证数据治理过程，我们不应该直接准备一份完全干净的企业数据。


相反，我们应该有意识地构造一些真实企业中经常出现的数据问题。


例如，CRM 和营销系统使用不同的客户编号，同一客户存在多个名称写法，账单日期格式不统一，部分支付记录缺少关联标识，账单状态与财务状态存在差异。


#### 18.10.1 模拟数据治理流程


![图 4.6-23 模拟企业系统到本体对象的数据治理管道](svg/4.6-23.svg)
*图 4.6-23　模拟企业系统到本体对象的数据治理管道*


#### 18.10.2 Python 数据剖析脚本


```python
import json
import pandas as pd


def profile_dataset(df: pd.DataFrame) -> dict:
    result = {
        "row_count": len(df),
        "column_count": len(df.columns),
        "columns": {}
    }
    for column in df.columns:
        series = df[column]
        result["columns"][column] = {
            "dtype": str(series.dtype),
            "null_count": int(series.isna().sum()),
            "null_rate": float(series.isna().mean()) if len(series) else 0.0,
            "unique_count": int(series.nunique(dropna=True))
        }
    return result


if __name__ == "__main__":
    df = pd.read_csv("mock-systems/fixtures/customers.csv")
    print(json.dumps(profile_dataset(df), ensure_ascii=False, indent=2))
```


后续可以继续增加字段格式检查、跨表关联检查、主键重复检查和业务规则验证。


#### 18.10.3 实体对齐实验


例如，三个不同系统中存在如下客户记录。


### 跨系统客户实体对齐实验

> **离线交互实验**（请在 [FDE-04-P6.html](FDE-04-P6.html#lab-align) 中拖动候选匹配阈值）：
> 目标主数据：`Customer:C001 · 华北示例制造有限公司`（默认阈值 `90%`）：
> - `CRM-001`（100%，`ORG-DEMO-001`）：满足示例自动匹配条件
> - `ERP-081`（98%，`ORG-DEMO-001`）：满足示例自动匹配条件
> - `BILL-216`（88%，企业标识缺失）：低于当前匹配阈值
> - `CRM-097`（82%，`ORG-DEMO-097`）：标识冲突：禁止自动合并


通过这个实验，我们可以进一步理解：实体对齐不仅仅是字符串相似度计算，还需要结合权威标识、业务规则、人工审核以及合并历史。


### 18.11 Semantic Layer：轻量级指标语义层


#### 18.11.1 指标应该被注册，而不是临时生成


如果 Agent 每次收到“当前欠费金额是多少”这样的问题，都自行生成 SQL，那么很容易出现指标口径不一致的问题。


因此，本项目需要建立一个 Metric Registry（指标注册中心）。


```yaml
metric_id: overdue_balance

name: 逾期欠费金额

version: "1.0.0"

object_type: Bill

data_source: canonical_bill_balances

aggregation:
  type: sum
  field: outstanding_amount

filters:
  - field: is_overdue
    operator: eq
    value: true

  - field: is_valid
    operator: eq
    value: true

dimensions:
  - account_id
  - customer_id
  - customer_type

permission: billing.read

unit: CNY
```


这里的 `canonical_bill_balances` 可以是经过治理的业务视图。


`is_overdue` 的计算逻辑应当明确统计时点、缴费期限和有效账单状态。


#### 18.11.2 指标查询接口


```typescript
export interface MetricQuery {
  metricId: string;

  dimensions?: string[];

  filters?: Record<string, unknown>;

  asOf?: string;
}

export interface MetricResult {
  metricId: string;

  metricVersion: string;

  value: string;

  unit: string;

  asOf: string;

  evidenceIds: string[];
}
```


这里使用字符串表达金额，是为了避免 JavaScript Number 在某些金额计算中产生浮点精度问题。


数据库中可以使用 `NUMERIC` 类型，或者使用经过明确设计的最小货币单位整数。


#### 18.11.3 指标查询执行链路


![图 4.6-24 指标语义层的受控查询执行机制](svg/4.6-24.svg)
*图 4.6-24　指标语义层的受控查询执行机制*


Query Compiler（查询编译器）不应该直接拼接用户输入的 SQL 字符串。


指标字段、维度、聚合方式和过滤操作符应来自可信注册定义，查询参数通过参数化机制传递。


这样才能将 Agent 的灵活意图理解能力，与确定性的指标计算机制结合起来。


### 18.12 Action Engine：业务动作引擎


Action Engine（业务动作引擎）是整个本体平台从“理解企业”走向“操作企业”的关键模块。


但是，我建议项目初期只实现一个低风险的模拟业务动作，例如创建账单核查任务。


不要一开始就尝试实现退款、调账、扣费等高风险动作。


#### 18.12.1 动作定义


```yaml
action_id: request_bill_review

target_type: Bill

description: 创建账单核查任务

risk_level: medium

required_permission: billing.review.request

approval_required: true

input_schema:
  type: object

  required:
    - bill_id
    - reason

  properties:
    bill_id:
      type: string

    reason:
      type: string
      minLength: 5
      maxLength: 500

preconditions:
  - rule: bill_exists
  - rule: bill_is_valid
  - rule: no_duplicate_open_review

handler: billing.create_review_task
```


`handler` 必须映射到经过审核的服务端实现。


不能将本体文件中的任意字符串直接作为代码执行。


#### 18.12.2 动作执行引擎结构


```typescript
export interface ActionRequest {
  actionId: string;

  targetId: string;

  expectedVersion: number;

  parameters: Record<string, unknown>;

  idempotencyKey: string;

  approvalReference?: string;
}

export interface ActionResult {
  status:
    | "pending_approval"
    | "rejected"
    | "committed"
    | "failed"
    | "unknown";

  executionId: string;

  result?: Record<string, unknown>;
}
```


动作引擎内部需要包含参数验证、权限验证、审批验证、业务状态验证、幂等控制、业务服务调用和执行结果审计。


![图 4.6-25 轻量级企业业务动作引擎设计](svg/4.6-25.svg)
*图 4.6-25　轻量级企业业务动作引擎设计*


### 18.13 Knowledge Service：让 RAG 与业务对象发生关联


传统 RAG 系统往往以文档、文本块和向量作为主要知识组织方式。


在企业本体平台中，我们可以进一步将知识文档与业务对象类型、业务动作、指标和业务规则建立关联。


例如，一份账单争议处理制度可能关联 Bill、Dispute 和 ReviewTask 三类对象。


当 Agent 分析账单争议时，就可以先根据 Ontology 获取相关知识范围，再执行向量检索和关键词检索。


![图 4.6-26 基于业务本体的企业知识检索机制](svg/4.6-26.svg)
*图 4.6-26　基于业务本体的企业知识检索机制*


这种方式能够将第四篇前面研究的 RAG 与 Ontology 连接起来。


但需要注意，知识文档中的文本仍然属于需要验证的输入数据。


一份被检索到的文档不能通过其中的自然语言指令自行扩大 Agent 的权限，也不能直接覆盖已经生效的业务策略。


### 18.14 MCP Server：将企业本体能力暴露给 Agent


当 Object Service、Link Service、Semantic Layer 和 Action Engine 已经具备稳定的业务接口之后，就可以进一步建设 MCP Server。


#### 18.14.1 MCP 能力映射


| 内部服务              | MCP 工具示例                    |
| ----------------- | --------------------------- |
| Object Service    | `get_object`                |
| Link Service      | `get_related_objects`       |
| Semantic Layer    | `query_metric`              |
| Knowledge Service | `search_business_knowledge` |
| Action Engine     | `propose_action`            |
| Action Engine     | `get_action_status`         |


第一阶段可以先实现四个通用只读工具。


等权限控制、动作审批、幂等机制和安全测试完善之后，再增加写入能力。


#### 18.14.2 TypeScript MCP Server 示例


```typescript
import { McpServer } from
  "@modelcontextprotocol/sdk/server/mcp.js";

import { StdioServerTransport } from
  "@modelcontextprotocol/sdk/server/stdio.js";

import { z } from "zod";

const server = new McpServer({
  name: "enterprise-ontology-lab",
  version: "0.1.0",
});

server.registerTool(
  "get_object",

  {
    description: "查询经过授权的企业业务对象",

    inputSchema: {
      objectType: z.string(),
      objectId: z.string(),
    },
  },

  async ({ objectType, objectId }) => {

    const principal =
      getTrustedSessionPrincipal();

    const result = await objectService.getObject(
      {
        type: objectType,
        id: objectId,
      },
      principal
    );

    return {
      content: [
        {
          type: "text",
          text: JSON.stringify(result),
        },
      ],
    };
  }
);

const transport = new StdioServerTransport();

await server.connect(transport);
```


这段代码是 MCP 服务接入骨架，其中的 `objectService` 和可信身份获取机制需要由项目实际实现。


具体 SDK 接口还需要在开发时根据锁定的依赖版本进行核验。


#### 18.14.3 通用工具与领域工具如何选择？


我们可以提供两种不同粒度的工具。


一种是通用工具：


```text
get_object
get_related_objects
query_metric
```


另一种是面向特定业务领域的工具：


```text
get_customer_profile
list_overdue_bills
query_overdue_balance
list_bill_disputes
```


| 对比维度   | 通用工具   | 领域工具    |
| ------ | ------ | ------- |
| 复用范围   | 广      | 相对集中    |
| 模型理解难度 | 较高     | 较低      |
| 工具数量   | 较少     | 随业务增长   |
| 参数灵活性  | 较高     | 相对受控    |
| 业务约束表达 | 需要额外设计 | 更容易显式表达 |


我的倾向是采用混合模式。


通用工具负责底层业务对象和指标访问，领域工具负责高频、复杂或者具有特殊业务约束的任务。


这样既能保留本体平台的通用性，又能够提升具体行业场景中的 Agent 执行可靠性。


### 18.15 Agent Harness：实现最小智能体运行环境


这一部分可以直接承接第五部分第十六章的研究。


我们不需要在第一阶段就实现一个非常复杂的多智能体系统。


首先构建一个能够完成以下过程的轻量级 Harness 即可。


![图 4.6-27 本体驱动的最小 Agent Harness 执行链路](svg/4.6-27.svg)
*图 4.6-27　本体驱动的最小 Agent Harness 执行链路*


#### 18.15.1 任务上下文结构


```typescript
export interface AgentTaskContext {
  taskId: string;

  domain: string;

  intent: string;

  ontologyVersion: string;

  objectReferences: ObjectReference[];

  allowedTools: string[];

  activeSkills: string[];

  evidenceIds: string[];

  budget: {
    maxModelCalls: number;
    maxToolCalls: number;
    timeoutMs: number;
  };
}
```


#### 18.15.2 Harness 的核心运行逻辑


```typescript
export class EnterpriseHarness {

  async prepareTask(
    request: TaskRequest,
    principal: Principal
  ) {

    await this.policy.authorizeTask(
      request,
      principal
    );

    const intent =
      await this.intentResolver.resolve(
        request.question
      );

    const entities =
      await this.entityResolver.resolve(
        intent,
        principal
      );

    const ontologySlice =
      await this.ontologySlicer.build({
        intent,
        entities,
        principal,
      });

    const capabilities =
      await this.capabilityRegistry.discover({
        intent,
        ontologySlice,
        principal,
      });

    const skills =
      await this.skillRegistry.resolve({
        intent,
        ontologySlice,
        capabilities,
      });

    return this.contextEngine.build({
      request,
      intent,
      entities,
      ontologySlice,
      capabilities,
      skills,
    });
  }
}
```


这段代码展示的是 Harness 的任务初始化过程。


真正执行时，还需要独立的模型适配器、工具调用循环、服务端权限验证、超时控制、异常处理和证据记录。


这里不建议将所有这些职责都堆积在一个超长的 Agent Prompt 中。


应该将能够确定性实现的部分交给程序，将需要语言理解、任务规划和综合分析的部分交给大模型。


### 18.16 企业本体工作台：完整产品交互原型

前面的章节主要从工程架构角度设计了这个项目。现在我们需要进一步思考，最终用户应该如何使用这个平台。

我希望这个平台不仅是一个后台服务集合，还应该拥有一个完整的企业本体工作台。用户可以切换**电力营销、销售供应链、教育转化**三个业务领域，查看对应的数据质量、业务对象、关系网络、指标、业务动作和 Agent 执行轨迹。

> **交互式产品原型**（请在 [FDE-04-P6.html](FDE-04-P6.html#lab-workbench) 中切换业务空间与 7 大功能视图体验）：
> - 默认空间：`电力营销业务空间`（`WORKSPACE / ELECTRICITY`）
> - 核心概览：业务对象类型 `6` ｜ 对象实例总数 `26,801` ｜ 模拟质量均分 `97.3%` ｜ 已映射关系类型 `5`
> - 接入系统：`CRM`、`营销系统`、`财务系统`、`工单系统`（模拟数据源）
> - 核心业务指标：逾期欠费金额 `¥8,000` ｜ 最长逾期天数 `45 天` ｜ 争议涉及金额 `¥6,000`
> - 支持视图：`业务总览` / `数据治理` / `本体对象` / `关系图谱` / `指标语义` / `业务动作` / `Agent 调试`


![图 4.6-28 enterprise-ontology-lab 企业本体工作台交互原型](svg/4.6-28.svg)
*图 4.6-28　enterprise-ontology-lab 企业本体工作台交互原型*


这个原型实际上体现了整个第四篇所研究的核心技术之间的关系。


我们不再单独展示一个聊天机器人，而是展示 Agent 所依赖的完整企业业务环境。


业务人员可以查看业务对象和指标，数据人员可以查看数据质量，工程人员可以管理本体和工具，业务负责人可以查看动作约束，FDE 则可以通过执行轨迹定位整个任务链路中的问题。


我认为，这比单纯建设一个企业 ChatBot 更能够体现企业 AI 平台的工程价值。


### 18.17 三个业务领域的本体复用设计


为什么我希望这个开源项目同时支持电力营销、销售供应链和教育转化三个业务领域？


因为只有在多个不同业务领域中验证同一套本体核心架构，我们才能判断哪些能力真正具有通用性，哪些能力属于特定行业。


![图 4.6-29 通用本体核心与行业业务扩展之间的关系](svg/4.6-29.svg)
*图 4.6-29　通用本体核心与行业业务扩展之间的关系*


#### 18.17.1 电力营销业务领域


| 类型     | 核心内容                                  |
| ------ | ------------------------------------- |
| Object | Customer、Account、Bill、Payment、Dispute |
| Link   | 客户拥有账户、账户产生账单、账单关联争议                  |
| Metric | 欠费金额、逾期天数、缴费及时率                       |
| Action | 创建核查任务、提出催缴建议                         |
| Skill  | 欠费诊断、账单异常分析                           |
| Agent  | 电力营销业务分析助手                            |


#### 18.17.2 销售供应链业务领域


| 类型     | 核心内容                                           |
| ------ | ---------------------------------------------- |
| Object | Customer、SalesOrder、Product、Inventory、Shipment |
| Link   | 客户创建订单、订单包含商品、商品关联库存                           |
| Metric | 销售额、订单履约率、库存缺口                                 |
| Action | 创建补货申请、提交订单核查                                  |
| Skill  | 订单交付诊断、库存异常分析                                  |
| Agent  | 销售供应链运营助手                                      |


#### 18.17.3 教育转化业务领域


| 类型     | 核心内容                                        |
| ------ | ------------------------------------------- |
| Object | Lead、Student、Course、TrialBooking、Enrollment |
| Link   | 线索关联学员、学员预约试听、试听关联课程                        |
| Metric | 有效线索率、试听到访率、报名转化率                           |
| Action | 创建跟进任务、提交试听预约申请                             |
| Skill  | 转化漏斗分析、线索质量诊断                               |
| Agent  | 教育招生与转化分析助手                                 |


这里还存在一个非常值得研究的问题。


不同业务领域中的 Customer 是否应该被抽象为同一个公共对象？


我的建议是，不要过早统一。


例如，电力客户、销售客户和教育学员之间可能存在完全不同的身份体系、业务关系和生命周期。


可以先在各自业务域内建立明确的对象定义，后续再根据真实跨域业务需求建立公共 Party（业务参与方）模型或者身份映射关系。


通用化应该来自真实复用需求，而不是为了架构看起来更加抽象。


### 18.18 本地开发与 Docker Compose 部署方案


考虑到项目主要面向个人开发者、FDE 学习者以及小型工程团队，我希望它能够在普通开发电脑上运行。


对于 MacBook Air 的 ARM64 环境，第一阶段不需要本地部署大型模型，也不需要 GPU。


可以通过外部模型 API 或者预设的模拟模型响应完成 Agent 机制验证。


#### 18.18.1 最小本地运行环境


| 组件          | 第一阶段运行方式      |
| ----------- | ------------- |
| React Web   | 本地 Node.js    |
| NestJS API  | 本地 Node.js    |
| PostgreSQL  | Docker 容器     |
| pgvector    | PostgreSQL 扩展 |
| Python 数据治理 | 本地虚拟环境        |
| MCP Server  | 本地 stdio 进程   |
| 大语言模型       | 模拟适配器或外部 API  |


#### 18.18.2 Docker Compose 配置示例


```yaml
services:

  postgres:
    image: pgvector/pgvector:pg17

    environment:
      POSTGRES_DB: ontology_lab
      POSTGRES_USER: ontology_lab
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?set_password}

    ports:
      - "127.0.0.1:5433:5432"

    volumes:
      - ontology_data:/var/lib/postgresql/data

    healthcheck:
      test:
        - CMD-SHELL
        - pg_isready -U ontology_lab -d ontology_lab
      interval: 5s
      timeout: 5s
      retries: 10

volumes:
  ontology_data:
```


数据库仅绑定本机回环地址，避免开发数据库无意暴露到外部网络。


实际开发时需要确认所选择镜像标签的 ARM64 支持情况，并锁定经过验证的镜像版本。


#### 18.18.3 环境变量设计


```text
POSTGRES_PASSWORD=replace_with_local_password

DATABASE_URL=postgresql://ontology_lab:replace_with_local_password@127.0.0.1:5433/ontology_lab

API_PORT=3001

MODEL_PROVIDER=mock

MODEL_BASE_URL=

MODEL_API_KEY=

MODEL_NAME=
```


`.env.example` 可以进入 Git 仓库，但实际包含密钥的 `.env` 文件不应该被提交。


#### 18.18.4 计划中的启动命令


当工程骨架与相应脚本实现之后，可以将开发体验统一为：


```bash
pnpm install

docker compose up -d

pnpm db:migrate

pnpm db:seed

pnpm ontology:validate

pnpm ontology:publish

pnpm dev
```


Python 数据治理环境可以独立运行。


```bash
python3 -m venv .venv

source .venv/bin/activate

pip install -r data-governance/requirements.txt

python data-governance/profiling/profile_customers.py
```


这里的命令属于规划中的项目运行契约，并不是已经创建并测试成功的现成仓库命令。


### 18.19 API 接口设计


为了让前端工作台与 MCP Server 共享统一业务服务，可以首先设计以下 API。


| Method | Endpoint                       | 功能          |
| ------ | ------------------------------ | ----------- |
| GET    | `/api/domains`                 | 获取业务域列表     |
| GET    | `/api/ontologies/:domain`      | 获取已发布本体     |
| POST   | `/api/ontologies/validate`     | 验证本体定义      |
| POST   | `/api/ontologies/publish`      | 发布经过审核的版本   |
| GET    | `/api/objects/:type/:id`       | 查询业务对象      |
| GET    | `/api/objects/:type/:id/links` | 查询对象关系      |
| POST   | `/api/metrics/query`           | 查询业务指标      |
| GET    | `/api/capabilities`            | 获取授权能力目录    |
| POST   | `/api/actions/propose`         | 提交动作建议      |
| POST   | `/api/actions/:id/approve`     | 提交可信审批      |
| POST   | `/api/actions/:id/execute`     | 受控执行动作      |
| POST   | `/api/agent/tasks`             | 创建 Agent 任务 |
| GET    | `/api/agent/tasks/:id/trace`   | 查询执行轨迹      |
| GET    | `/api/governance/quality`      | 获取数据质量报告    |


API 的实现不能仅仅检查用户是否登录。


例如，对象查询需要验证对象级和字段级权限，本体发布需要验证发布权限，动作审批需要验证审批人身份和职责分离规则，Agent 执行轨迹也需要防止跨用户或跨业务域访问。


### 18.20 Evaluation：开源项目的工程评测体系


这个项目的目标不是仅仅展示一个好看的本体工作台。


我们还需要通过自动化测试证明每一个核心机制是否真正有效。


#### 18.20.1 测试分层


![图 4.6-30 开源本体平台的工程测试金字塔](svg/4.6-30.svg)
*图 4.6-30　开源本体平台的工程测试金字塔*


#### 18.20.2 核心测试案例


| 测试模块              | 测试内容            |
| ----------------- | --------------- |
| Ontology Core     | 非法属性类型应被拒绝      |
| Ontology Registry | 已发布版本不得被直接覆盖    |
| Object Service    | 不允许跨租户查询对象      |
| Link Service      | 不允许返回无权限的关联对象   |
| Data Governance   | 重复客户记录得到正确标记    |
| Semantic Layer    | 逾期欠费指标与预期结果一致   |
| Action Engine     | 未审批动作不能执行       |
| Action Engine     | 相同幂等键不能重复产生业务记录 |
| MCP Server        | 工具调用参数与返回结构符合契约 |
| Harness           | 缺少必要能力时受控降级     |
| Harness           | 超出预算时停止执行       |
| Agent E2E         | 能够完成具有证据的业务诊断   |


#### 18.20.3 指标服务测试示例


```typescript
import { describe, it, expect } from "vitest";

describe("overdue_balance metric", () => {

  it("excludes settled and not-yet-due bills", async () => {

    const result = await metricService.query(
      {
        metricId: "overdue_balance",
        filters: {
          account_id: "A001",
        },
        asOf: "2026-12-17T00:00:00Z",
      },
      authorizedTestPrincipal
    );

    expect(result.value).toBe("8000.00");

    expect(result.unit).toBe("CNY");
  });

});
```


#### 18.20.4 动作安全测试示例


```text
describe("collection action security", () => {

  it("rejects execution without approval", async () => {

    await expect(
      actionEngine.execute(
        {
          actionId: "create_collection_task",
          targetId: "C001",
          expectedVersion: 1,
          parameters: {},
          idempotencyKey: "test-action-001",
        },
        authorizedTestPrincipal
      )
    ).rejects.toThrow("APPROVAL_REQUIRED");
  });

});
```


这些测试需要配套固定的数据 Fixture（测试数据样本）、可信测试身份以及实际业务服务实现。


只有当代码真正运行并通过测试之后，才能将其作为项目已经实现的能力。


### 18.21 开源项目开发路线图


我建议将整个 `enterprise-ontology-lab` 项目划分为六个开发阶段。


![图 4.6-31 enterprise-ontology-lab 开源项目版本演进路线](svg/4.6-31.svg)
*图 4.6-31　enterprise-ontology-lab 开源项目版本演进路线*


| 版本   | 核心交付目标     | 验收条件          |
| ---- | ---------- | ------------- |
| v0.1 | 本体定义与注册    | 可以加载、校验、注册本体  |
| v0.2 | 数据治理与对象查询  | 原始数据能够映射为业务对象 |
| v0.3 | 指标与受控动作    | 指标准确，动作权限有效   |
| v0.4 | 可视化工作台     | 可以浏览对象、关系和指标  |
| v0.5 | Agent 能力接入 | 完成单业务场景端到端任务  |
| v1.0 | 多业务域复用     | 三个领域共享核心工程模块  |


#### 18.21.1 最重要的第一个里程碑


如果我们现在真正开始开发这个项目，我不会首先让 AI 生成几十个页面，也不会首先接入多个大模型。


我会先完成下面这一条最小技术闭环。


FIRST ENGINEERING MILESTONE


不依赖真实大模型，先证明企业原始数据能够通过本体转化为统一、可信、可查询的业务对象。


这是整个项目最基础、也是最关键的一次工程验证。


如果这个闭环没有建立，那么后面再复杂的 Agent、Skills 和 Harness，都缺少可信的业务基础。


### 18.22 如何将这个项目交给 AI Coding Agent 开发？


考虑到我们现在已经进入 AI Coding 时代，这个项目完全可以采用 AI 辅助开发方式。


但是，我不建议只给 Coding Agent 一个非常宽泛的指令：


“帮我实现一个类似 Palantir 的企业本体平台。”


这种任务范围过大，而且缺少清晰的验收条件。


更合理的方式是，将项目拆分为多个独立的工程里程碑，并通过 `AGENTS.md`、架构文档、数据契约、测试用例和开发任务描述约束 Coding Agent 的行为。


#### 18.22.1 项目级 AGENTS.md 示例


```sql
# Enterprise Ontology Lab

## Project Goal

Build a lightweight enterprise ontology
and agent engineering laboratory.

The project is not a Palantir clone.

## Architecture

- TypeScript-first monorepo.
- React frontend.
- NestJS modular monolith.
- PostgreSQL as primary storage.
- Python for data governance and evaluation.

## Engineering Principles

- Start with the minimum viable ontology.
- Keep business semantics explicit.
- Separate object definitions from instances.
- Separate business facts from model outputs.
- Validate permissions on the server.
- Never allow direct unrestricted database
  access from an agent.

## Development Rules

- Every module must have automated tests.
- Do not introduce new infrastructure
  without an architectural decision record.
- Preserve backward compatibility when
  publishing ontology versions.
- All business actions must be auditable.

## Definition of Done

- Code compiles.
- Tests pass.
- Database migrations are reproducible.
- Documentation matches implementation.
- No simulated feature is described
  as a production-ready capability.
```


#### 18.22.2 第一个开发任务


```markdown
# enterprise-ontology-lab — Milestone 01

## 任务目标

建立 TypeScript Monorepo 工程骨架，实现最小可用 Ontology Core 与 Ontology Registry。

本阶段不开发完整前端工作台，不接入真实大模型，不引入图数据库。

## 技术要求

- 使用 pnpm Workspace 管理工程。
- 使用 TypeScript strict 模式。
- 使用 YAML 表达本体定义。
- 使用 JSON Schema 与 Ajv 完成运行时结构校验。
- 使用 Vitest 编写自动化测试。
- 提供适用于 macOS ARM64 的本地开发说明。

## 实现范围

1. 定义 ObjectType、Property、LinkType、ActionType 的核心类型。
2. 实现 YAML 本体加载器。
3. 实现 JSON Schema 结构验证器。
4. 实现对象名称、主键、关系引用、动作引用的语义验证。
5. 实现内存版 Ontology Registry。
6. 创建 Customer、Account、Bill 三个示例对象。
7. 创建 Customer → Account、Account → Bill 两类关系。
8. 实现命令行本体验证入口。

## 验收标准

- 合法本体能够成功加载与注册。
- 非法属性类型能够被拒绝。
- 不存在的关系目标能够被拒绝。
- 重复对象名称能够被拒绝。
- 缺失主键属性能够被拒绝。
- 重复版本注册能够被拒绝。
- 所有自动化测试通过。
- README 中的运行命令经过实际执行验证。

## 执行要求

先阅读项目级 AGENTS.md，输出实施计划，再逐步实现。

每完成一个模块，运行相关测试并修复问题。

不要为了完成任务而伪造测试结果、运行日志或已经实现的功能。

最终输出文件变更清单、实际测试结果、尚未实现的功能以及下一里程碑建议。

```


这种开发方式实际上将我们前面研究的 Harness Engineering（智能体运行环境工程）应用到了 FDE 自身的工程实践中。


我们不仅在研究如何建设企业 Agent，还在研究如何让 Coding Agent 帮助我们可靠地建设企业 Agent。


### 18.23 从开源工程走向 FDE 行业交付资产


这个项目还有一个更长期的价值。


假设我们完成了电力营销、销售供应链和教育转化三个业务领域的工程验证，那么我们实际上已经开始积累以下资产。


![图 4.6-32 从开源项目沉淀六类 FDE 长期工程资产](svg/4.6-32.svg)
*图 4.6-32　从开源项目沉淀六类 FDE 长期工程资产*


未来每进入一家新的企业，我们就不需要完全从零开始。


例如，进入一家新的教育机构时，已经具备线索、试听、报名、课程等对象的参考模型，具备转化漏斗指标的参考定义，具备线索质量诊断的 Skill 骨架，也具备对应的评测方法。


我们需要做的是理解新客户的业务差异，完成系统适配、数据治理、语义确认和业务验证。


当然，不同企业之间不能直接复用客户私有数据、保密业务规则或者未经授权的知识资产。


真正可以长期复用的，是经过抽象和授权的通用工程机制、行业模型、交付方法和测试框架。


这也是我认为 FDE 最终能够从项目型工程师走向行业解决方案建设者的重要原因。


## 第六部分综合实战自测


### FDE 数据治理与本体工程测试（10 题）

> 可在 [FDE-04-P6.html](FDE-04-P6.html#lab-quiz) 中在线作答并自动评分。

**1. 进入一家企业后，FDE 应该首先开展什么工作？**
- A. 获取所有数据库并进行清洗
- B. 确认业务价值、目标场景与项目边界
- C. 为企业建立完整知识图谱
> 参考答案：B（第一阶段必须以业务价值为锚点确认目标场景与非项目范围，反推最小数据与工程范围。）

**2. 同一个客户属性在 CRM 与 ERP 中不一致，应该如何处理？**
- A. 始终相信 ERP
- B. 选择更新时间最新的记录
- C. 根据具体属性的权威来源、业务规则和证据进行确认
> 参考答案：C（不同属性有不同权威源（如合同主体在 CRM、开票结算在财务/ERP），须按字段级权威源与业务证据仲裁。）

**3. 数据剖析发现账单存在负金额，应该如何处理？**
- A. 先核查是否属于合法冲销、退款或调整
- B. 直接删除所有负金额记录
- C. 统一修改为零
> 参考答案：A（负金额在财务与计费域常代表红字冲销、退费或调账，盲目删除或清零会破坏资金账实一致。）

**4. 什么是最小可用本体 MVO？**
- A. 包含企业全部业务对象的模型
- B. 围绕明确业务场景建立的最小语义集合
- C. 将所有数据库表转换为图节点
> 参考答案：B（MVO（Minimum Viable Ontology）聚焦单一高价值场景，只建必要对象、关系与动作，再渐进外扩。）

**5. 业务专家提出争议账单不能普通催缴，这条知识如何沉淀？**
- A. 只写入 Prompt
- B. 只存储在向量数据库
- C. 分别沉淀为对象关系、技能步骤和可信业务策略
> 参考答案：C（关键业务红线不能只靠脆弱的 Prompt 提醒，应落到对象关系（hasDispute）、Skill 排查步骤与 Action 服务端硬策略。）

**6. 为什么项目初期不强制使用 Neo4j？**
- A. 有限深度的业务关系查询可以由 PostgreSQL 实现
- B. 图数据库不能存储业务关系
- C. Ontology 与知识图谱没有任何关系
> 参考答案：A（企业常见 1–3 跳关系查询用 PostgreSQL 规范化关系表与索引即可高效稳定支撑，大幅降低运维复杂度。）

**7. TypeScript Interface 能否直接验证外部 YAML 文件？**
- A. 可以，所有类型约束都会保留在运行时
- B. 不能，需要 JSON Schema 等运行时验证机制
- C. 只要文件扩展名正确就可以
> 参考答案：B（TypeScript 类型在编译后会被擦除，外部 YAML 本体必须经由 JSON Schema / Ajv 与语义校验器在运行时把关。）

**8. 企业动作引擎应该如何执行经过审批的业务动作？**
- A. 由大模型直接修改数据库
- B. 只检查是否存在审批编号
- C. 重新验证权限、审批绑定、业务状态、版本和幂等条件
> 参考答案：C（写操作必须经过权限、审批单参数绑定、最新业务状态、乐观锁版本与幂等键五重服务端校验。）

**9. Agent 节省了 1,000 小时人工时间，是否意味着企业已经获得对应现金利润？**
- A. 不一定，需要验证产能价值能否实际兑现
- B. 一定，直接乘以人工成本即可
- C. 只要模型成本低就一定成立
> 参考答案：A（理论人工产能价值需要乘以可兑现比例，并扣除持续运行成本与建设投入，才能核算真实净经济收益。）

**10. enterprise-ontology-lab 的第一个里程碑应该是什么？**
- A. 实现所有行业的复杂前端页面
- B. 建立本体定义、数据映射与对象查询的最小闭环
- C. 先接入多个多智能体框架
> 参考答案：B（Milestone 01 聚焦 TypeScript Monorepo 骨架、Ontology Core 校验与 Registry 最小闭环，确保每步可测可验。）


## FDE 现场交付检查清单


下面这份检查清单可以作为第十七章的实际项目辅助工具。


### FDE 八阶段项目交付 Checklist（24 项）

> 可在 [FDE-04-P6.html](FDE-04-P6.html#lab-checklist) 中交互勾选并一键导出 Markdown。

**01 / 业务边界确认**
- [ ] 明确目标业务场景与目标用户
- [ ] 建立业务价值基线与验收指标
- [ ] 确认项目范围、非项目范围与责任人

**02 / 系统资产盘点**
- [ ] 完成目标业务系统地图
- [ ] 确认权威数据源与系统接口
- [ ] 获得合法数据访问授权

**03 / 数据质量诊断**
- [ ] 完成核心数据剖析与质量检查
- [ ] 建立数据问题分级与修复计划
- [ ] 确认关键业务事实满足场景要求

**04 / 业务语义抽取**
- [ ] 完成业务专家访谈
- [ ] 形成术语、对象、关系与规则清单
- [ ] 获得业务责任人语义确认

**05 / 本体建模**
- [ ] 建立最小可用 Ontology
- [ ] 完成数据映射与对象关系验证
- [ ] 确认动作约束、权限和本体版本

**06 / 能力封装**
- [ ] 完成业务能力注册与接口测试
- [ ] 建立指标服务、MCP 与必要 Skills
- [ ] 验证服务端权限与动作控制

**07 / Agent 场景验证**
- [ ] 完成真实业务评测集
- [ ] 完成异常、权限与安全测试
- [ ] 完成业务价值验证与正式验收

**08 / 持续治理**
- [ ] 建立版本发布与质量监控机制
- [ ] 建立 Bad Case 归因与回归评测
- [ ] 明确持续运营责任人与复盘周期

*勾选进度仅代表当前检查清单状态，不代表项目已经通过正式验收。*


## 延伸研究与开源技术参考


| 研究方向                 | 参考项目或官方文档                                                                                             |
| -------------------- | ----------------------------------------------------------------------------------------------------- |
| 企业本体产品设计             | [Palantir Ontology](https://www.palantir.com/docs/foundry/ontology/overview/?utm_source=chatgpt.com)  |
| 标准本体语言               | [W3C OWL](https://www.w3.org/OWL/?utm_source=chatgpt.com)                                             |
| 图数据约束验证              | [W3C SHACL](https://www.w3.org/TR/shacl/?utm_source=chatgpt.com)                                      |
| 本体配置结构验证             | [JSON Schema](https://json-schema.org/?utm_source=chatgpt.com)                                        |
| TypeScript Schema 验证 | [Ajv](https://ajv.js.org/?utm_source=chatgpt.com)                                                     |
| 模块化后端工程              | [NestJS](https://docs.nestjs.com/?utm_source=chatgpt.com)                                             |
| 前端关系图谱               | [React Flow](https://reactflow.dev/?utm_source=chatgpt.com)                                           |
| 关系数据库                | [PostgreSQL](https://www.postgresql.org/docs/?utm_source=chatgpt.com)                                 |
| 向量检索                 | [pgvector](https://github.com/pgvector/pgvector?utm_source=chatgpt.com)                               |
| 数据质量治理               | [Great Expectations](https://github.com/great-expectations/great_expectations?utm_source=chatgpt.com) |
| 数据血缘                 | [OpenLineage](https://openlineage.io/?utm_source=chatgpt.com)                                         |
| 企业元数据治理              | [OpenMetadata](https://github.com/open-metadata/OpenMetadata?utm_source=chatgpt.com)                  |
| MCP TypeScript 工程    | [MCP TypeScript SDK](https://github.com/modelcontextprotocol/typescript-sdk?utm_source=chatgpt.com)   |
| 指标语义层                | [MetricFlow](https://github.com/dbt-labs/metricflow?utm_source=chatgpt.com)                           |
| 智能体编排                | [LangGraph](https://github.com/langchain-ai/langgraph?utm_source=chatgpt.com)                         |
| 策略治理                 | [Open Policy Agent](https://www.openpolicyagent.org/?utm_source=chatgpt.com)                          |
| TypeScript 测试        | [Vitest](https://vitest.dev/?utm_source=chatgpt.com)                                                  |


这些项目不需要全部引入 `enterprise-ontology-lab`。


它们主要作为后续深入研究和架构选型的参考入口。本次没有实时核验各项目的最新版本、许可证变更和 API 兼容性。


## 第四篇全文总结：数据治理与本体建模


至此，我们已经走完第四篇《数据治理与本体建模》的六个部分、十八个章节。


如果将整个第四篇重新压缩为一条核心知识主线，我认为可以用下面这张图来表达。


> **FDE ENGINEERING SERIES / ARTICLE 04 · 企业 AI 的业务语义基础设施**


![图 4.6-33 第四篇总览：从企业业务世界到企业智能化业务闭环](svg/4.6-33.svg)
*图 4.6-33　第四篇总览：从企业业务世界到企业智能化业务闭环*


### 一、企业数据是 AI 理解业务的事实基础


企业经过多年信息化建设，已经积累了大量业务数据。


但是，数据的存在并不意味着 AI 能够正确理解这些数据。


只有经过数据质量治理、主数据管理、实体识别、实体对齐和业务语义确认之后，企业数据才可能成为可信的 AI 业务事实。


### 二、Ontology 是企业业务世界的显式表达


Ontology 不只是一个知识图谱，也不只是数据库表结构。


它通过 Object、Property、Link、Action、Lifecycle 和 Policy 等机制，将企业中的业务对象、业务关系、业务动作和业务约束显式表达出来。


它为 AI 理解企业业务提供了一种结构化的语义基础。


### 三、RAG 与 Semantic Layer 提供不同类型的业务证据


RAG 主要解决企业制度、业务知识、历史经验和文档证据的获取问题。


Semantic Layer 主要解决结构化业务指标的统一定义与准确计算问题。


Ontology 则可以将这些知识和指标与具体业务对象关联起来。


三者不是相互替代的技术，而是相互补充的企业语义能力。


### 四、MCP 与 Skills 将企业语义转化为 AI 能力


企业本体描述了业务世界，但仅仅描述业务世界还不够。


我们需要通过业务服务、API 和 MCP，让 AI 能够查询业务事实和调用业务能力。


通过 Skills 将业务专家的行业经验沉淀为可复用的任务方法。


通过 Workflow 和可信业务服务保证关键业务流程能够被可靠执行。


### 五、Harness 为企业 Agent 构建运行环境


当企业拥有大量数据、知识、工具、技能和工作流之后，新的问题不再只是模型是否足够智能。


而是如何根据当前用户、任务和业务状态，动态组织相关能力，并在明确的权限、预算和业务约束条件下完成任务。


这就是 Enterprise Agent Harness 的研究价值。


### 六、FDE 将所有技术转化为实际业务价值


FDE 的核心价值并不局限于开发一个 RAG 系统、一个 MCP Server 或者一个 Agent。


真正重要的是理解客户业务，识别价值场景，治理关键数据，建立业务语义，封装业务能力，验证 AI 效果，并将这些经验逐渐沉淀为可复用的行业工程资产。


![图 4.6-34 FDE 从单次企业项目到长期行业交付能力的价值飞轮](svg/4.6-34.svg)
*图 4.6-34　FDE 从单次企业项目到长期行业交付能力的价值飞轮*


## 写在第四篇的最后


在研究整个第四篇之前，我们可能会认为，企业 AI 应用的核心技术就是 RAG、Agent、大模型以及各种智能体开发框架。


但是，当我们真正深入企业业务之后，就会发现，企业 AI 的复杂性很大程度上并不来自大模型本身。


而是来自企业业务世界本身的复杂性。


企业拥有大量不同的业务系统，不同部门使用不同的业务术语，同一个业务指标可能存在不同的计算口径，同一个客户可能拥有多个系统身份，同一个业务动作可能受到多种业务状态和权限规则的约束。


这些问题在传统信息化时代就已经存在。


AI 并没有自动消除这些问题，反而因为它需要跨系统理解和执行任务，使这些问题变得更加显性。


因此，企业 AI 建设并不是简单地在原有业务系统之上增加一个聊天窗口。


它需要我们重新思考企业数据如何组织、业务知识如何表达、业务能力如何封装，以及企业人员与智能体之间如何协作。


在我看来，Ontology 的重要价值就在于，它提供了一种将企业业务世界显式表达出来的工程思路。


而 Harness 的重要价值，则在于它提供了一种让智能体能够在这个业务世界中可靠工作的工程思路。


**Ontology 负责定义业务世界，Harness 负责构建智能体的工作环境，FDE 则负责将两者与真实业务价值连接起来。**


这三者之间的关系，也构成了我对企业 AI 工程建设的一种整体理解。


未来，随着模型能力不断提升，单纯调用大模型、编写 Prompt、开发简单 Agent 的技术门槛可能会越来越低。


但是，理解行业、理解企业、理解业务规则、理解数据资产，并且能够将这些知识转化为可运行、可验证、可复用的工程体系，仍然需要大量真实的业务实践。


这也是我认为 FDE 值得长期研究的原因。


### 第四篇最终交付情况 · 数据治理与本体建模

| 维度 | 数量 |
| --- | --- |
| 全文规划 | 6 部分 |
| 正文章节 | 18 章 |
| 现场交付方法 | 8 阶段 |
| 开源工程规划 | 1 套 |
| 工程验证业务域 | 3 个 |
| 本部分编号配图 | 34 张 |

**本部分新增交付资产**：FDE 八阶段现场交付 SOP、企业数据治理与本体建模标准交付目录、业务场景优先级评估实验、数据质量诊断实验、项目 ROI 测算实验、企业实体对齐实验、企业本体工作台交互原型、`enterprise-ontology-lab` 工程架构与开发路线、AI Coding 开发任务与 `AGENTS.md` 示例、综合自测与可复制交付检查清单。


---

> **FDE ENGINEERING SERIES · 04 / COMPLETE · 数据治理与本体建模**  
> 从企业原始数据，到可信业务事实；从业务语义，到智能体能力；从单次项目交付，到可复用的行业工程体系。  
> **六个部分 · 十八个章节 · 全文完成**
