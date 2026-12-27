# FDE 企业级 AI 交付实战系列 · 第四篇 PART 03 / 06（第 7–10 章）
# Ontology 企业业务本体建模

> **风柳骑士 · Knowledge Visualization（知识可视化）**  
> 从企业数据资产，到企业业务世界，再到 AI 可理解、可推理、可操作的业务基础设施。  
> [打开离线交互版](FDE-04-P3.html) ｜ [返回第四篇总览目录](../index.html)

---
在前两个部分中，我们主要解决了两个问题：第一，企业的数据到底从哪里来，如何快速了解一家企业的数字化系统和数据资产；第二，如何安全地获取这些数据，并完成数据质量诊断、数据清洗、数据标准化以及主数据管理。


但是，当我们真正完成这些工作之后，会发现一个新的问题。


**数据已经具备了较高的质量，但 AI 真的理解企业了吗？**


企业拥有 ERP、CRM、OA 等业务系统，拥有数据仓库、知识库、知识图谱，也拥有大量已经封装好的 API 接口。但是，这些资产往往是从不同系统、不同部门、不同技术架构的角度进行建设的。


它们并没有天然形成一个统一的企业业务世界。


从我对企业级 AI 项目的理解来看，Ontology（本体）真正值得研究的地方，就在于它有机会成为连接传统企业数字化系统、数据治理、RAG、知识图谱、智能问数、MCP、Skills 和 Agent Harness 的中间基础设施。


它所解决的，不再只是数据能不能被 AI 获取的问题，而是：


- AI 是否知道企业中有哪些业务对象？
- AI 是否理解这些对象的业务含义？
- AI 是否知道这些对象之间存在什么关系？
- AI 是否理解对象的状态、规则和生命周期？
- AI 是否知道自己可以对这些对象执行哪些操作？
- AI 是否能够在权限、审批和业务约束下完成实际工作？


![图 4.3-01 企业业务本体在 AI 应用与企业数据资产之间的位置（概念架构）](svg/4.3-01.svg)
*图 4.3-01　企业业务本体在 AI 应用与企业数据资产之间的位置（概念架构）*


如果说前两个部分是在整理企业的数字化资产，那么第三部分就是在尝试对企业的业务世界进行建模。


这一部分也是整篇文章的技术核心。我会围绕 Ontology、Object、Link 和 Action 四个核心概念展开，并以电力营销业务为贯穿案例，同时结合销售供应链、财务以及教育行业进行横向验证。


## 第 7 章：到底什么是 Ontology？


### 7.1 Ontology 并不是 AI Agent 时代才出现的概念


Ontology（本体）最早来源于哲学领域，研究的是存在的事物以及这些事物之间的关系。


后来，在计算机科学、人工智能、知识表示和语义网领域，本体逐渐成为一种对特定领域知识进行形式化表达的方法。


在经典的知识工程领域，Ontology 通常被理解为对某个领域的概念化进行明确、形式化的描述。


例如，我们要对教育行业进行本体建模，就需要回答：


什么是学生？什么是课程？什么是教师？什么是教育机构？学生与课程之间是什么关系？报名与购买课程是不是同一个概念？一个人是否可以同时是学生、教师和课程购买者？


这些问题看起来非常简单，但是当我们将其放到企业数字化系统中时，就会发现，不同系统对这些概念可能拥有完全不同的定义。


在 CRM 中，一个人可能是销售线索；在教务系统中，他可能是学员；在财务系统中，他可能是付款人；在合同系统中，他可能是合同签署人。


甚至付款人、学员和合同签署人可能根本不是同一个人。


如果没有统一的业务语义，AI 很容易将这些概念混为一谈。


因此，本体建模首先不是一个数据库设计问题，而是一个**业务认知和知识表示问题**。


### 7.2 本体技术的发展脉络


![图 4.3-02 本体思想与企业 AI 的结合路径。该图为概念演进示意，并非严格的技术发展时间线，各技术方向长期并行发展。](svg/4.3-02.svg)
*图 4.3-02　本体思想与企业 AI 的结合路径。该图为概念演进示意，并非严格的技术发展时间线，各技术方向长期并行发展。*


在传统知识表示领域，有几个非常重要的技术体系。


| 技术                | 中文解释     | 主要作用            |
| ----------------- | -------- | --------------- |
| RDF               | 资源描述框架   | 使用三元组表达知识       |
| RDFS              | RDF 模式   | 定义类别、属性和基础语义    |
| OWL               | Web 本体语言 | 表达更丰富的本体语义和逻辑公理 |
| SPARQL            | RDF 查询语言 | 查询 RDF 知识数据     |
| SHACL             | 形状约束语言   | 对 RDF 数据图进行约束验证 |
| Description Logic | 描述逻辑     | 为部分形式化本体提供逻辑基础  |
| Knowledge Graph   | 知识图谱     | 组织和应用实体、关系及相关知识 |


例如，使用 RDF 的三元组结构，可以表达如下业务知识：


```text
客户001 —— 拥有 —— 用电账户001

用电账户001 —— 产生 —— 电费账单001

电费账单001 —— 账单金额 —— 5800元
```


而 OWL 可以进一步表达概念之间的层级、属性特征以及逻辑关系。


例如：


```text
居民客户 属于 电力客户

企业客户 属于 电力客户

电力客户 属于 客户

居民客户 与 企业客户
在某个特定分类体系下互斥
```


这里需要注意，OWL 的逻辑推理与企业业务系统中的数据校验并不完全相同。例如 OWL 通常采用 Open World Assumption（开放世界假设），缺少某个属性并不自动意味着该属性不存在或者数据非法。


而企业系统往往需要明确判断一个字段是否缺失、一个操作是否满足条件。这类问题可以通过 SHACL、JSON Schema、数据库约束或者业务规则引擎来解决。


因此，在企业 AI 项目中，我们不一定要完整采用传统语义网技术体系，但需要理解这些技术背后的思想。


**本体是一种知识建模思想，RDF、OWL、图数据库和关系数据库则是可以参与实现这一思想的技术。**


不能将本体与某一种技术实现直接画等号。


### 7.3 从传统本体到企业操作型本体


在研究企业业务本体时，Palantir 的 Ontology 是一个非常值得参考的方向。


但是，我不希望我们将所有本体工程都等同于 Palantir，也不希望因为研究某一家公司的产品，而限制了我们对企业 AI 基础设施的理解。


传统本体更加关注概念、属性、关系、约束和逻辑语义。


企业操作型本体则在这些基础上，进一步强调企业业务对象与真实数据、业务状态、业务操作以及权限治理之间的连接。


我将这种面向企业业务执行的建模方式称为 Operational Ontology（操作型本体）。


![图 4.3-03 传统知识本体与企业操作型本体的关注点对比。两者并非互斥关系，传统本体同样可以描述动作与过程。](svg/4.3-03.svg)
*图 4.3-03　传统知识本体与企业操作型本体的关注点对比。两者并非互斥关系，传统本体同样可以描述动作与过程。*


举一个简单的例子。


传统的电力业务知识图谱可以告诉我们，某个客户拥有几个用电账户，这些账户关联了哪些计量设备，产生了哪些电费账单。


而一个面向企业操作的本体体系，还需要能够支持这样的业务问题：


某个企业客户的用电账户出现异常，AI 是否能够查询该账户的历史用电量、检查计量设备的状态、判断是否存在异常，并根据当前操作人员的权限创建一张核查工单？


这意味着，我们需要将业务语义与企业系统的操作能力连接起来。


这也是我认为本体建模在 Agent 时代值得重新研究的原因。


### 7.4 数据库、数据模型、知识图谱、本体与语义层的区别


在企业 AI 项目中，这几个概念非常容易混淆。


有时候，我们建设了一套知识图谱，就认为自己已经完成了本体建模；有时候，我们对数据库表进行了重新封装，就认为自己已经具备了企业级业务语义层。


实际上，它们解决的是不同层次的问题。


| 技术                          | 主要描述什么             | 典型产物           |
| --------------------------- | ------------------ | -------------- |
| Database（数据库）               | 数据如何存储             | 表、索引、记录        |
| Data Model（数据模型）            | 数据如何组织             | ER 模型、字段、主外键   |
| Knowledge Graph（知识图谱）       | 实体与实体之间如何关联        | 实体、关系、知识网络     |
| Ontology（本体）                | 业务世界有哪些概念、关系、约束和语义 | 概念体系、属性定义、语义规则 |
| Operational Ontology（操作型本体） | 如何将业务语义与状态、权限、动作连接 | 对象、关系、动作、策略    |
| Semantic Layer（语义层）         | 如何以统一业务语言访问数据和指标   | 维度、指标、查询模型     |


我们可以通过同一个电费账单案例来理解这些概念。


同一个电费账单在不同技术层次中的表现


**01**


**数据库**


electricity_bill


bill_id | account_id | amount | status


**02**


**数据模型**


ElectricityBill → ElectricityAccount


定义账单表结构、主键、外键与数据类型


**03**


**知识图谱**


账单001 ── 属于 ── 用电账户001


表达具体业务实体之间的关联


**04**


**本体**


ElectricityBill（电费账单）


定义账单的业务含义、属性、关系和约束


**05**


**企业操作型本体**


ElectricityBill.requestReview()


定义账单复核动作及其权限、状态和审批要求


**06**


**语义层**


未结清电费金额 = 应收余额的聚合


统一计算口径、时间维度、过滤条件与查询方式


![图 4.3-04 六种技术抽象的对比。它们可以相互配合，而非彼此替代。](svg/4.3-04.svg)
*图 4.3-04　六种技术抽象的对比。它们可以相互配合，而非彼此替代。*


需要特别强调的是，语义层和本体之间存在一定的能力重叠。


广义的语义层也可以描述业务实体、关系和业务术语，而不仅仅是指标。在本文的架构中，我将本体侧重于业务对象、关系和操作语义，将语义层侧重于数据访问、维度和指标计算。


这是一种工程职责划分，而不是所有行业都必须遵循的唯一标准。


### 7.5 本体不是把数据库表重新命名一遍


这是 FDE 在企业现场进行本体建模时，非常容易陷入的误区。


假设客户已经拥有以下数据库表：


```text
crm_customer
crm_customer_contact
marketing_account
metering_point
meter_asset
electricity_bill
payment_record
inspection_workorder
```


如果我们只是简单地将这些数据库表转换成：


```text
Customer
CustomerContact
MarketingAccount
MeteringPoint
MeterAsset
ElectricityBill
PaymentRecord
InspectionWorkOrder
```


然后再根据数据库中的外键建立一些关联关系，这还不能说明我们已经完成了真正的业务本体建模。


因为我们仍然在以数据库的视角理解企业。


数据库表的设计往往受到历史系统、性能优化、数据冗余、业务系统边界以及开发人员实现方式的影响。


而本体需要从业务世界出发。


例如，一个客户在真实的业务世界中可能具有以下信息：


| 业务属性   | 可能的数据来源 |
| ------ | ------- |
| 客户统一身份 | 主数据管理平台 |
| 客户名称   | CRM     |
| 客户联系方式 | CRM     |
| 用电账户   | 电力营销系统  |
| 当前欠费情况 | 电费系统    |
| 历史服务记录 | 客户服务系统  |
| 关联异常事件 | 风险分析系统  |
| 当前处理工单 | 工单系统    |


这些数据分布在多个系统中，但从业务人员的角度来看，它们共同描述的是同一个客户及其相关业务情况。


因此，业务对象与物理数据库表之间并不一定是一对一的关系。


一个对象可以由多个数据源共同构成；一张物理表也可能包含多个业务概念的数据。


**本体建模的起点应该是业务对象，而不是数据库表。**


### 7.6 本体是否必须使用图数据库？


答案是不必须。


这是一个非常重要的工程选型问题。


本体定义和本体实例的存储方式可以相互分离。


| 实现方式                       | 适合的场景         | 主要局限             |
| -------------------------- | ------------- | ---------------- |
| PostgreSQL / MySQL         | 结构化对象、事务、状态管理 | 复杂多跳关系查询可能较繁琐    |
| Neo4j 等属性图数据库              | 多跳关系查询、关系分析   | 仍需单独设计业务语义和操作规则  |
| RDF Triple Store（三元组存储）    | 标准语义表达、形式化本体  | 学习成本及工程集成成本      |
| Elasticsearch / OpenSearch | 对象搜索、全文检索     | 不适合作为所有业务事务的权威来源 |
| 向量数据库                      | 语义检索、非结构化知识召回 | 不适合独立承担精确关系与业务约束 |
| 联邦查询与 API 映射               | 数据不宜集中复制的企业环境 | 查询延迟、跨系统一致性复杂    |


在实际企业 AI 项目中，我更倾向于先考虑业务需求，再选择底层存储。


如果企业的主要业务数据已经存储在关系数据库中，且业务关系并不复杂，那么完全可以使用 PostgreSQL 加上一套声明式本体定义和对象访问服务，构建第一版本体平台。


只有当业务中存在大量复杂关系、多跳分析、路径搜索或者形式化语义推理需求时，再考虑引入相应的图数据库或者 RDF 技术。


不应该为了建设本体而重新建设一遍企业的数据基础设施。


### 7.7 企业本体的定义层、实例层与运行层


为了方便后续工程化实现，我将企业操作型本体划分为三个层次。


![图 4.3-05 企业本体的三层工程架构（本文提出的参考模型）](svg/4.3-05.svg)
*图 4.3-05　企业本体的三层工程架构（本文提出的参考模型）*


定义层解决的是企业业务世界应该如何描述的问题。


实例层解决的是具体企业数据如何成为业务对象的问题。


运行层解决的是应用程序和 AI 如何使用这些对象的问题。


例如，我们定义了 Customer（客户）这一对象类型，这属于定义层；某个编号为 C001 的真实客户属于实例层；AI 查询该客户的用电账户、获取账单或者申请创建工单，则属于运行层。


这样的分层能够让本体模型与具体 AI 应用相对解耦。


未来无论我们采用 LangGraph、其他 Agent 框架，还是自己开发 Agent Harness，都可以通过统一的本体运行层访问企业业务能力。


## 第 8 章：Object——如何抽象企业业务对象


### 8.1 什么是 Object？


Object（业务对象）是企业业务本体中最基础的组成单元。


它代表企业业务世界中具有明确业务含义、能够被识别、描述、关联或者操作的事物。


例如，在电力营销业务中，我们可以识别出客户、用电账户、计量点、计量设备、电费账单、缴费记录、异常事件和业务工单。


在销售与供应链业务中，我们可以识别出客户、销售订单、商品、仓库、库存、采购订单、发货单、发票和回款记录。


在教育业务中，我们可以识别出销售线索、学员、教师、课程、试听预约、报名合同和缴费记录。


这些对象共同构成了企业业务世界。


但是，在进行本体建模之前，我们需要区分三个概念。


| 概念                    | 含义         | 示例                 |
| --------------------- | ---------- | ------------------ |
| Object Type（对象类型）     | 某一类业务对象的定义 | ElectricityAccount |
| Object Instance（对象实例） | 具体存在的业务对象  | 用电账户 A001          |
| Property（对象属性）        | 描述对象的业务特征  | 账户状态、用电类别          |


如果从面向对象编程的角度来理解，Object Type 有点类似于 Class（类），Object Instance 有点类似于 Instance（实例）。


但是企业业务对象还需要考虑数据来源、业务权限、历史状态、数据血缘以及跨系统身份识别，因此不能简单地将其等同于程序中的类。


### 8.2 FDE 如何在企业现场识别业务对象？


我认为，FDE 在进入企业现场之后，不应该直接打开数据库开始寻找对象。


更合理的方式，是结合第三篇文章中研究的业务诊断与需求分析方法，从企业业务流程中寻找具有长期业务价值的对象。


例如，我们对电力营销业务进行简化拆解。


![图 4.3-06 电力营销业务对象发现示意。实际业务流程存在分支、并行和不同地区的业务差异。](svg/4.3-06.svg)
*图 4.3-06　电力营销业务对象发现示意。实际业务流程存在分支、并行和不同地区的业务差异。*


在业务访谈过程中，我通常会重点关注以下几类问题。


| 访谈问题           | 对应建模目标    |
| -------------- | --------- |
| 这个部门每天主要处理什么？  | 识别核心业务对象  |
| 业务人员通过什么编号找到它？ | 识别业务对象身份  |
| 它有哪些关键业务信息？    | 识别对象属性    |
| 它与哪些其他业务事物有关？  | 识别对象关系    |
| 它从产生到结束经历哪些阶段？ | 识别对象生命周期  |
| 业务人员能够对它做什么？   | 识别业务动作    |
| 哪些人可以查看或者修改它？  | 识别权限与责任边界 |
| 哪个系统对这些信息负责？   | 识别权威数据来源  |


当然，并不是业务访谈中出现的每一个名词，都需要被建模为一个独立的 Object。


例如，客户名称通常只是客户对象的属性，而不是一个独立的业务对象。


如果某项信息具有独立身份、独立生命周期、可被其他对象引用，或者拥有独立的业务规则和权限，那么它更有可能值得建模为独立对象。


### 8.3 Object、Property、Link、Event 与 Metric 如何区分？


这是实际建模过程中非常重要的一个判断。


同样是一项企业业务信息，我们可以将其设计为属性、独立对象、关系、事件或者指标。


不同设计方式会直接影响未来系统的扩展能力。


| 建模类型         | 判断依据        | 电力营销示例   |
| ------------ | ----------- | -------- |
| Object（对象）   | 具有独立业务身份    | 计量设备     |
| Property（属性） | 描述某个对象的特征   | 设备型号     |
| Link（关系）     | 描述两个对象之间的关联 | 设备安装于计量点 |
| Event（事件）    | 描述某个时间发生的事实 | 设备更换事件   |
| Metric（指标）   | 按业务口径计算的数值  | 月度用电量    |


例如，一个客户的联系方式应该建模为属性还是对象？


如果企业只需要记录客户当前的联系电话，那么它可以作为 Customer 的一个属性。


但是，如果企业需要管理多个联系人、联系人角色、授权范围、联系方式变更历史以及不同联系人的业务权限，那么 Contact（联系人）就值得被建模为独立对象。


同样，设备安装既可以是一条简单的 Link，也可以被建模为 MeterInstallation（计量设备安装记录）这一独立的关联对象。


如果安装记录需要维护安装人员、安装时间、拆除时间、设备读数、验收状态和安装工单，那么独立关联对象会更加合理。


本体建模不是追求对象越多越好，而是在当前业务复杂度与未来扩展能力之间寻找平衡。


### 8.4 电力营销领域的核心业务对象


结合电力营销业务，我们可以初步建立以下核心对象目录。


| 对象类型               | 中文名称 | 业务含义                 |
| ------------------ | ---- | -------------------- |
| Customer           | 客户   | 与供电业务发生关系的个人或组织      |
| ElectricityAccount | 用电账户 | 承载用电业务关系与相关计费信息      |
| MeteringPoint      | 计量点  | 用于确定电能计量位置及计量关系的业务对象 |
| MeterDevice        | 计量设备 | 具有独立资产身份的计量设备        |
| TransformerArea    | 供电台区 | 描述一定范围内的供电关系         |
| ConsumptionRecord  | 电量记录 | 特定时间范围内的用电量记录        |
| ElectricityBill    | 电费账单 | 根据相关计费规则生成的应收账单      |
| PaymentRecord      | 缴费记录 | 描述实际缴费业务的记录          |
| AnomalyEvent       | 异常事件 | 被检测或者报告的业务异常         |
| WorkOrder          | 业务工单 | 承载业务处理任务及其生命周期       |


这里的对象名称和业务边界属于本文用于讲解的简化模型。


真实电力企业可能进一步区分客户、合同主体、用电户、计费账户、用电地址、计量装置和计量点等概念。FDE 应当根据客户实际的业务制度、系统模型和术语字典进行调整，而不是直接照搬这张对象目录。


### 8.5 从多源数字化系统抽象统一业务对象


这是 Object 建模中最具有工程价值的部分之一。


假设企业希望建立一个统一的 Customer 对象。


客户的基础档案来自 CRM，客户统一身份来自 MDM（主数据管理），客户用电账户来自电力营销系统，客户服务记录来自客服系统，而客户相关账单来自电费系统。


![图 4.3-07 从多源数字化系统抽象统一业务对象（概念架构）](svg/4.3-07.svg)
*图 4.3-07　从多源数字化系统抽象统一业务对象（概念架构）*


在这个过程中，我们需要建立 Source Mapping（数据源映射）。


例如：


| 对象属性               | 来源系统 | 来源字段               | 更新策略      |
| ------------------ | ---- | ------------------ | --------- |
| customerId         | MDM  | global_customer_id | 主数据变更同步   |
| name               | CRM  | customer_name      | CDC 或 API |
| customerType       | CRM  | customer_type      | CDC 或 API |
| status             | CRM  | customer_status    | 事件同步      |
| contactPhone       | CRM  | mobile_phone       | 按权限实时查询   |
| accounts           | 营销系统 | customer_account   | 关系查询      |
| outstandingBalance | 电费系统 | receivable_balance | 实时或准实时计算  |


这里需要特别注意，权威数据来源并不一定是对象级别的，也可以是属性级别的。


例如，MDM 负责客户统一身份，CRM 负责客户联系方式，电费系统负责账单应收余额。


不能因为我们定义了统一的 Customer 对象，就认为所有客户信息都应该由 CRM 负责。


### 8.6 Object Identity：如何定义业务对象的唯一身份？


在企业级 AI 项目中，对象身份识别的重要性往往被低估。


假设同一个客户在三个系统中拥有不同的编号。


![图 4.3-08 跨系统业务对象的统一身份映射（模拟编号）](svg/4.3-08.svg)
*图 4.3-08　跨系统业务对象的统一身份映射（模拟编号）*


如果没有统一的业务身份，AI 在查询客户信息时可能会将同一个客户识别为三个不同的人。


更严重的是，也可能将两个不同客户错误地识别为同一个人。


因此，在本体定义中，我们至少需要区分以下几种身份。


| 身份类型               | 含义            |
| ------------------ | ------------- |
| Internal ID（内部标识）  | 本体平台中的稳定对象标识  |
| Business Key（业务主键） | 业务人员使用的业务编号   |
| Source ID（源系统标识）   | 对象在原始业务系统中的编号 |
| External ID（外部标识）  | 外部系统或合作方使用的编号 |


例如，我们可以使用 PostgreSQL 建立对象身份映射表。


```sql
CREATE TABLE object_identity_mapping (
    tenant_id       VARCHAR(64) NOT NULL,
    object_type     VARCHAR(100) NOT NULL,
    object_id       UUID NOT NULL,
    source_system   VARCHAR(100) NOT NULL,
    source_id       VARCHAR(200) NOT NULL,

    match_method    VARCHAR(50),
    match_score     DECIMAL(5, 4),
    verified        BOOLEAN DEFAULT FALSE,

    created_at      TIMESTAMPTZ DEFAULT NOW(),

    PRIMARY KEY (
        tenant_id,
        object_type,
        source_system,
        source_id
    ),

    CHECK (
        match_score BETWEEN 0 AND 1
    )
);
```


其中，`match_method` 用于记录对象是通过主数据编号、精确规则、模糊匹配还是人工确认完成对齐的。


`match_score` 用于记录匹配评分。


但是，匹配评分并不一定是经过校准的真实概率。对于客户合并、财务主体合并等高风险操作，不能仅凭模型给出的高评分就自动执行。


对于涉及真实企业身份的数据合并，需要建立人工复核、合并历史、错误拆分以及数据恢复机制。


这也是第二部分所研究的 Entity Resolution（实体消歧与对齐）在本体工程中的具体应用。


### 8.7 Property：业务对象属性的分类


一个完整的业务对象，通常不只是简单的字符串、数字和日期。


我倾向于将企业业务对象的属性划分为以下几类。


| 属性类型                    | 含义    | 示例                 |
| ----------------------- | ----- | ------------------ |
| Identity Property       | 身份属性  | customerId         |
| Basic Property          | 基础属性  | customerName       |
| Classification Property | 分类属性  | customerType       |
| State Property          | 状态属性  | accountStatus      |
| Temporal Property       | 时间属性  | createdAt          |
| Derived Property        | 派生属性  | outstandingBalance |
| Sensitive Property      | 敏感属性  | contactPhone       |
| Metadata Property       | 元数据属性 | sourceSystem       |
| Extension Property      | 扩展属性  | industryCategory   |


其中，派生属性尤其需要注意。


例如，客户当前欠费金额并不是一个永远不变的基础属性，它可能来自多张账单、部分缴费、账务调整和核销记录的计算结果。


如果将其作为 Customer 的派生属性，就需要明确其计算口径、数据来源、刷新频率以及计算时间。


否则，同一个对象在不同时间被查询时，可能出现数值不一致但无法解释的问题。


### 8.8 Object 的属性类型系统


如果我们要开发自己的企业本体平台，就需要设计一套 Type System（类型系统）。


例如：


| 类型         | 说明      | 示例         |
| ---------- | ------- | ---------- |
| string     | 字符串     | 客户名称       |
| integer    | 整数      | 设备数量       |
| decimal    | 精确十进制数  | 电费金额       |
| boolean    | 布尔值     | 是否启用       |
| date       | 日期      | 账单日期       |
| datetime   | 日期时间    | 缴费时间       |
| enum       | 枚举      | 账户状态       |
| money      | 金额与币种   | 5800 CNY   |
| quantity   | 数值与计量单位 | 1250 kWh   |
| reference  | 对象引用    | customerId |
| array      | 集合      | 标签集合       |
| structured | 结构化复合类型 | 联系地址       |


在企业业务中，金额、计量单位和时间尤其需要进行标准化。


例如，不能只定义：


```yaml
amount:
  type: number
```


更合理的方式是：


```yaml
amount:
  type: money
  currency: CNY
  precision: 18
  scale: 2
```


用电量也应该具有明确的计量单位。


```yaml
consumption:
  type: quantity
  unit: kWh
  precision: 18
  scale: 4
```


这样，AI 在处理电量、电价、账单金额时，就不需要通过自然语言猜测数值的真实含义。


当然，这里的 `money` 和 `quantity` 属于我们自定义的领域类型，需要由本体运行层转换为底层数据库类型和接口校验规则。


### 8.9 Object State：如何描述业务对象的状态？


企业业务对象通常具有自己的业务生命周期。


例如，用电账户可能具有待启用、正常、暂停和销户等状态。


这些状态不是普通的文本标签，而是会影响后续业务操作的业务条件。


![图 4.3-09 用电账户的简化状态机，并非真实电力企业的统一业务规范。](svg/4.3-09.svg)
*图 4.3-09　用电账户的简化状态机，并非真实电力企业的统一业务规范。*


在工程中，我们可以使用 FSM（Finite State Machine，有限状态机）描述这些状态之间的转换关系。


```yaml
lifecycle:
  initialState: pending

  states:
    - pending
    - active
    - suspended
    - closed

  transitions:
    - from: pending
      to: active
      action: activateAccount

    - from: active
      to: suspended
      action: suspendAccount

    - from: suspended
      to: active
      action: restoreAccount

    - from:
        - active
        - suspended
      to: closed
      action: closeAccount
```


这样，AI 就不能随意将一个已销户账户修改为正常账户。


它必须通过明确的业务动作，并且满足状态转换规则。


状态机也是我们后续研究 Workflow（工作流）与 Agent 协同时非常重要的基础。


Agent 可以负责理解用户意图、选择业务动作和组织执行步骤，但是企业业务状态的合法转换，应该由确定性的业务规则进行控制。


### 8.10 对象状态与数据存储生命周期不是同一个概念


在企业本体建模中，还需要区分两类生命周期。


第一类是 Business Lifecycle（业务生命周期），例如用电账户从待启用到正常，再到销户。


第二类是 Data Lifecycle（数据生命周期），例如数据创建、同步、归档、保留和删除。


一个账户已经销户，并不意味着我们可以立即删除这个账户的历史数据。


因为历史账单、缴费记录、审计记录以及业务纠纷处理，可能仍然需要引用这个账户。


因此，对象状态与数据保留策略需要分别设计。


例如：


```yaml
dataLifecycle:
  archivePolicy: account_archive_policy
  retentionPolicy: regulatory_retention_policy
  deletionPolicy: authorized_deletion_only
```


具体保留期限需要根据企业制度、业务要求和适用法律法规确定，而不能由 AI 或本体平台自行决定。


### 8.11 Object Permission：业务对象的访问权限


传统企业系统通常使用 RBAC（Role-Based Access Control，基于角色的访问控制）。


例如，销售人员可以查看客户，财务人员可以查看账单，客服人员可以查看服务记录。


但是，在企业 AI 场景中，仅仅进行角色级别的权限控制往往是不够的。


因为即使两个员工拥有相同的角色，他们能够访问的客户范围也可能不同。


因此，我们需要将权限细化到多个层次。


![图 4.3-10 企业业务对象的五层权限控制模型](svg/4.3-10.svg)
*图 4.3-10　企业业务对象的五层权限控制模型*


在实际工程中，可以结合 RBAC 与 ABAC（Attribute-Based Access Control，基于属性的访问控制）。


例如，一个客户经理只有在满足以下条件时，才能查看某个客户的完整联系方式：


```text
用户拥有 customer:read 权限

AND 用户与客户属于同一个租户

AND 用户负责该客户所在的业务区域

AND 用户具有 customer:contact:read 权限
```


如果用户没有联系方式的读取权限，本体运行层可以直接隐藏该属性，或者返回脱敏后的数据。


例如：


```json
{
  "customerId": "C000001",
  "customerName": "示例企业A",
  "contactPhone": "138****1234"
}
```


这里最重要的一点是：


**权限必须在服务端的数据访问层和业务执行层强制执行，而不能仅仅通过 Agent 的 Prompt（提示词）进行限制。**


因为 Prompt 无法作为企业系统的安全边界。


### 8.12 Object Provenance：业务对象的数据血缘


当 AI 告诉业务人员某个客户当前欠费 5800 元时，业务人员往往还会追问：


这个数据从哪里来的？是什么时候更新的？是实时数据还是昨天的数据？这个金额是哪个系统计算出来的？


因此，一个企业业务对象不仅应该提供属性值，还应该具备 Provenance（数据来源与溯源信息）。


例如：


```json
{
  "objectType": "Customer",
  "objectId": "C000001",
  "properties": {
    "name": {
      "value": "示例企业A",
      "source": "CRM",
      "sourceField": "customer_name",
      "sourceRecordId": "CRM-1024",
      "observedAt": "2026-12-17T09:00:00+08:00"
    },
    "outstandingBalance": {
      "value": "5800.00",
      "currency": "CNY",
      "source": "BillingSystem",
      "metricVersion": "1.0.0",
      "observedAt": "2026-12-17T09:05:00+08:00"
    }
  }
}
```


在实际系统中，不一定需要每一次查询都返回完整的属性级血缘信息。


我们可以设计不同的返回模式，例如普通查询模式、详细证据模式以及审计模式。


这样既能够满足 Agent 的业务理解需求，也能够避免大量不必要的上下文消耗。


### 8.13 Object Schema：一个完整的对象定义


综合上述内容，我们可以尝试设计一套声明式的 Object Schema（业务对象模式定义）。


这里以用电账户为例。


```yaml
namespace: electricity.marketing

objectType: ElectricityAccount
displayName: 用电账户
version: 1.0.0

description: >
  承载供用电业务关系、用电类别、
  账户状态及相关计费信息的业务对象。

identity:
  primaryKey: accountId
  strategy: canonical_id

properties:

  accountId:
    type: string
    required: true
    immutable: true

  accountNumber:
    type: string
    required: true

  electricityCategory:
    type: enum
    values:
      - residential
      - commercial
      - industrial

  status:
    type: enum
    values:
      - pending
      - active
      - suspended
      - closed

  createdAt:
    type: datetime

  outstandingBalance:
    type: money
    currency: CNY
    derived: true
    metricRef: outstanding_balance_v1

sourceMappings:

  - source: marketing_system
    resource: electricity_account
    key: account_no

    fields:
      accountNumber: account_no
      electricityCategory: category
      status: account_status
      createdAt: created_time

links:

  customer:
    target: Customer
    cardinality: many-to-one

  bills:
    target: ElectricityBill
    cardinality: one-to-many

  meteringPoints:
    target: MeteringPoint
    cardinality: one-to-many

policies:

  read:
    permission: account:read
    scope: assigned_region

  update:
    permission: account:update
    execution: action_only

provenance:
  enabled: true
  granularity: property

lifecycle:
  initialState: pending
  transitionPolicy: account_lifecycle_v1
```


通过这套定义，我们已经不再只是描述一张数据库表，而是在描述一个具有身份、业务属性、状态、关系、数据来源、权限和生命周期的业务对象。


后续的本体运行层可以读取这些定义，构建对象注册中心、数据映射服务、查询服务以及业务动作服务。


需要说明的是，这是一套用于后续工程实战的自定义 Schema 草案，并不是 OWL、Palantir 或者其他现有平台的标准配置格式。


## 第 9 章：Link——如何建立企业业务对象之间的关系


### 9.1 为什么业务关系比单个业务对象更加重要？


当我们完成 Object 建模之后，企业业务世界仍然是一个个相对孤立的对象。


客户是客户，账单是账单，计量设备是计量设备。


但是，真实企业业务的价值，往往存在于这些对象之间的关系中。


例如，一个企业客户当前出现了用电异常。


如果我们只查看异常事件本身，可能只能知道异常发生的时间、异常类型和异常数值。


但是，如果我们能够沿着业务关系继续查询，就可以进一步了解该异常关联哪个用电账户、哪个计量点、哪台计量设备、哪个供电台区，以及是否已经存在处理工单。


这就形成了一条完整的业务上下文。


因此，Object 解决的是企业中有什么，而 Link（业务关系）解决的是这些业务对象如何共同构成企业业务世界。


### 9.2 电力营销业务本体关系模型


下面我们通过一个简化的电力营销业务模型来观察 Object 和 Link 之间的关系。


### 交互式业务本体 · 电力营销简化模型

> **交互说明**（完整交互探索请在 [FDE-04-P3.html](FDE-04-P3.html#lab-ontology-graph) 中体验）：默认选中 **用电账户（ElectricityAccount）**——承载供用电业务关系与计费信息，关联关系包括：`客户 — 拥有 — 用电账户 (1:N)`、`用电账户 — 关联 — 计量点 (1:N)`、`用电账户 — 产生 — 电费账单 (1:N)`、`用电账户 — 关联 — 异常事件 (1:N)`。

![图 4.3-11 交互式电力营销业务本体](svg/4.3-11.svg)
*图 4.3-11　交互式电力营销业务本体。实际生产模型还需要考虑关系方向、有效时间、关系基数及中间业务对象。*


通过这张图，我们可以发现，一个企业的业务本体实际上可以逐步形成一张具有业务语义的对象网络。


但是，Link 建模并不是简单地在两个对象之间画一条线。


我们还需要进一步研究关系的方向、基数、有效期、关系属性、历史版本和业务约束。


### 9.3 Link Type 与 Link Instance


与 Object 类似，Link 也需要区分类型与实例。


Link Type（关系类型）描述两类业务对象之间允许存在什么关系。


例如：


```text
Customer —— owns —— ElectricityAccount
```


它定义客户与用电账户之间存在拥有关系。


Link Instance（关系实例）则描述两个具体业务对象之间的真实关联。


例如：


```yaml
Customer:C001
    —— owns ——
ElectricityAccount:A001
```


这种区分非常重要。


因为本体定义层负责规定哪些关系是合法的，而本体实例层负责记录哪些关系真实存在。


如果某个 Agent 试图建立如下关系：


```yaml
ElectricityBill:B001
    —— installedAt ——
MeteringPoint:MP001
```


本体运行层应该能够判断这种关系是否符合当前本体定义，而不是允许 AI 随意生成关系。


### 9.4 Link Cardinality：关系基数


Cardinality（关系基数）用于描述两个对象之间允许存在多少个关联对象。


![图 4.3-12 业务对象之间的三种基础关系基数](svg/4.3-12.svg)
*图 4.3-12　业务对象之间的三种基础关系基数*


在企业业务中，关系基数往往需要进一步描述最小数量与最大数量。


| 基数   | 含义            |
| ---- | ------------- |
| 0..1 | 可以没有，最多一个     |
| 1..1 | 必须存在且只有一个     |
| 0..N | 可以没有，也可以存在多个  |
| 1..N | 至少存在一个，可以存在多个 |


例如，在本文的简化模型中，一个客户可以拥有多个用电账户，而一个用电账户在某一有效时间内只关联一个主要客户主体。


那么我们可以定义：


```yaml
linkType: CustomerOwnsAccount

source: Customer
target: ElectricityAccount

cardinality:
  targetsPerSource:
    min: 0
    max: many

  sourcesPerTarget:
    min: 1
    max: 1
```


需要注意的是，关系基数必须与业务时间和对象状态结合。


例如，一个尚未完成建档的用电账户，可能暂时不存在完整的客户关联；一个账户在历史上也可能发生客户主体变更。


因此，基数规则不能脱离实际业务阶段进行机械校验。


### 9.5 Link Direction：关系方向与反向关系


业务关系通常具有方向性。


例如：


```text
Customer —— owns —— ElectricityAccount
```


其反向关系可以表达为：


```text
ElectricityAccount —— ownedBy —— Customer
```


在本体定义中，我们可以同时定义正向名称和反向名称。


```yaml
linkType: CustomerOwnsAccount

source: Customer
target: ElectricityAccount

forwardName: accounts
inverseName: customer
```


这样，当 Agent 从客户出发时，可以查询该客户的所有用电账户。


当 Agent 从用电账户出发时，也可以反向查询其所属客户。


工程上不一定需要在数据库中保存两份独立的关系数据。通常可以保存一条权威关系，并通过索引或者查询逻辑支持双向访问。


否则，正向关系与反向关系可能因为更新不同步而出现数据不一致。


### 9.6 Link Property：关系本身也具有属性


传统知识图谱中，我们经常使用主体、谓词、客体的三元组来表达关系。


但是，在企业业务中，关系本身往往还具有独立的业务属性。


例如：


```text
计量设备 M001 —— 安装于 —— 计量点 MP001
```


仅仅知道这两个对象存在安装关系是不够的。


我们还需要知道设备是什么时候安装的，由谁安装，安装时的初始读数是多少，是否已经完成验收，以及是否已经被拆除。


![图 4.3-13 计量设备安装关系及其业务属性（模拟数据）](svg/4.3-13.svg)
*图 4.3-13　计量设备安装关系及其业务属性（模拟数据）*


这种情况下，我们有两种常见的建模方式。


第一种方式是直接在 Link 上增加属性。


```yaml
linkType: MeterInstalledAtPoint

source: MeterDevice
target: MeteringPoint

properties:

  validFrom:
    type: datetime

  validTo:
    type: datetime

  installationReading:
    type: quantity
    unit: kWh

  acceptanceStatus:
    type: enum
    values:
      - pending
      - accepted
      - rejected
```


第二种方式是将安装关系本身建模为独立的关联对象。


```directory
MeterDevice
    │
    └── MeterInstallation
              │
              ├── MeteringPoint
              ├── InstallationWorkOrder
              ├── InstallationReading
              └── AcceptanceRecord
```


如果安装关系拥有独立的生命周期、审批流程、操作权限和审计要求，那么第二种方式往往更加适合。


这就是关联对象建模的价值。


### 9.7 Temporal Link：为什么时间维度如此重要？


我认为，在企业本体建模中，时间维度是一个特别值得深入研究的问题。


因为企业业务关系不是永远不变的。


某个计量设备今天安装在某个计量点，并不代表它过去也安装在这里。


某个客户今天属于某个客户经理，也不代表他去年就属于这个客户经理。


某个商品今天属于某个价格方案，也不代表它过去执行的就是同样的价格。


如果本体只保存当前关系，就很难支持历史业务分析。


下面通过一个设备更换案例来理解。


### 交互实验：计量设备的历史安装关系

> **交互说明**（完整交互实验请在 [FDE-04-P3.html](FDE-04-P3.html#lab-temporal-link) 中体验）：模拟 2026 年 7 月 1 日更换计量设备。默认查询月份为 **2026 年 8 月**，当时有效设备为 **M002**（安装有效期：7 月 1 日起）；切换至 1–6 月时返回历史有效设备 **M001**（1 月 1 日 – 6 月 30 日）。

![图 4.3-14 时间有效性与历史关系交互演示](svg/4.3-14.svg)
*图 4.3-14　时间有效性与历史关系交互演示。所有设备编号和日期均为模拟数据。*


如果 AI 在分析 2026 年 3 月的异常用电记录时，错误地使用了 2026 年 8 月的设备安装关系，那么整个分析过程就可能出现错误。


这种错误并不是大模型推理能力不足，而是业务本体没有正确表达时间语义。


### 9.8 Valid Time 与 Transaction Time


对于具有历史分析和审计要求的企业系统，我们还需要区分两个时间概念。


| 时间类型             | 中文含义   | 说明                 |
| ---------------- | ------ | ------------------ |
| Valid Time       | 业务有效时间 | 某项业务事实在真实业务世界中何时有效 |
| Transaction Time | 系统记录时间 | 系统何时知道或者记录了这一业务事实  |


例如，计量设备在 7 月 1 日完成更换，但是业务人员直到 7 月 3 日才将更换记录录入系统。


那么：


```text
Valid Time       = 2026-07-01

Transaction Time = 2026-07-03
```


这两个时间回答的是不同的问题。


如果我们问，7 月 2 日真实安装的设备是哪一台，应该根据业务有效时间查询。


如果我们问，7 月 2 日系统当时知道的设备是哪一台，则需要根据系统记录时间查询。


这种同时记录业务有效时间与系统记录时间的方式，通常被称为 Bitemporal Modeling（双时态建模）。


![图 4.3-15 双时态建模中的业务有效时间与系统记录时间](svg/4.3-15.svg)
*图 4.3-15　双时态建模中的业务有效时间与系统记录时间*


双时态建模并不意味着所有企业对象都必须维护两套完整的历史数据。


对于简单的知识查询场景，可能只需要当前状态。


但是，对于电费核算、金融交易、设备资产、合同变更、责任追溯以及审计等场景，双时态建模具有非常重要的价值。


### 9.9 如何在关系数据库中实现时态关系？


我们可以通过 PostgreSQL 建立一张通用的本体关系表。


```sql
CREATE TABLE ontology_links (
    tenant_id       VARCHAR(64) NOT NULL,
    link_id         UUID PRIMARY KEY,
    link_type       VARCHAR(100) NOT NULL,

    source_type     VARCHAR(100) NOT NULL,
    source_id       UUID NOT NULL,

    target_type     VARCHAR(100) NOT NULL,
    target_id       UUID NOT NULL,

    properties      JSONB DEFAULT '{}',

    valid_from      TIMESTAMPTZ NOT NULL,
    valid_to        TIMESTAMPTZ,

    recorded_from   TIMESTAMPTZ NOT NULL
                    DEFAULT NOW(),
    recorded_to     TIMESTAMPTZ,

    source_system   VARCHAR(100),

    CHECK (
        valid_to IS NULL
        OR valid_to > valid_from
    ),

    CHECK (
        recorded_to IS NULL
        OR recorded_to > recorded_from
    )
);
```


这里采用左闭右开的时间区间。


也就是说，`valid_from` 包含起始时间，而 `valid_to` 不包含结束时间。


这样，在旧设备拆除和新设备安装的时间完全相同时，可以避免两个有效时间区间在边界上发生重叠。


如果我们需要查询某个历史时间点真实有效、并且在指定系统记录时间已经被系统获知的关系，可以使用：


```sql
SELECT *
FROM ontology_links
WHERE tenant_id = :tenant_id

  AND link_type = 'MeterInstalledAtPoint'

  AND target_id = :metering_point_id

  AND valid_from <= :business_time

  AND (
      valid_to IS NULL
      OR valid_to > :business_time
  )

  AND recorded_from <= :knowledge_time

  AND (
      recorded_to IS NULL
      OR recorded_to > :knowledge_time
  );
```


其中：


`business_time` 表示我们想查询哪个业务时间点的事实。


`knowledge_time` 表示我们想以哪个时间点的系统认知来查询。


实际生产系统还需要增加索引、租户隔离策略、对象引用完整性校验、并发控制以及关系基数约束。


例如，在业务规则规定某个计量点同一时间只能存在一个主计量设备时，可以使用 PostgreSQL 的时间范围类型与排斥约束，或者由专门的关系写入服务在事务中完成重叠检查。


不能只依赖 Agent 在写入关系之前进行判断。


### 9.10 Link Traversal：如何让 AI 沿着业务关系查询？


当我们完成业务关系建模之后，就可以为 Agent 提供 Link Traversal（关系遍历）能力。


例如，用户提出：


> 帮我分析示例企业 A 最近一次异常用电事件，看看关联了哪些设备，以及是否已经创建核查工单。


Agent 可以先定位客户对象，再沿着业务关系获取相关数据。


![图 4.3-16 Agent 基于业务对象关系进行上下文查询的示意路径](svg/4.3-16.svg)
*图 4.3-16　Agent 基于业务对象关系进行上下文查询的示意路径*


我们可以将这种关系查询能力封装为统一的对象访问接口。


```json
{
  "root": {
    "objectType": "Customer",
    "objectId": "C001"
  },
  "traverse": [
    {
      "link": "accounts",
      "include": [
        {
          "link": "anomalies",
          "orderBy": "occurredAt DESC",
          "limit": 1,
          "include": [
            {
              "link": "workOrders"
            }
          ]
        },
        {
          "link": "meteringPoints"
        }
      ]
    }
  ]
}
```


在实际运行中，查询到异常事件之后，还需要根据异常发生时间和异常关联的计量点，进一步查询当时有效的设备安装关系。


这样才能避免将当前设备错误地关联到历史异常。


这类查询可以由 Agent 动态规划，也可以由预先设计好的业务 Skill（可复用业务技能）或者 Workflow 完成。


### 9.11 如何避免业务关系查询无限扩张？


在企业本体平台中，如果允许 Agent 任意遍历所有业务关系，很容易出现三个问题。


第一，关系查询数量不断膨胀，导致查询性能下降。


第二，大量无关业务数据进入模型上下文，导致 Token 消耗和推理成本增加。


第三，Agent 可能通过关系遍历访问原本没有权限访问的对象。


因此，本体运行层需要设计 Query Guardrails（查询护栏）。


| 控制项                 | 作用       | 示例配置           |
| ------------------- | -------- | -------------- |
| Max Depth           | 最大遍历深度   | 3 跳            |
| Max Fan-out         | 单层最大扩展数量 | 50 个对象         |
| Max Objects         | 最大返回对象数量 | 200 个          |
| Link Allowlist      | 允许访问的关系  | accounts、bills |
| Property Projection | 属性投影     | 仅返回必要字段        |
| Time Filter         | 时间过滤     | 最近 90 天        |
| Query Timeout       | 查询超时     | 3 秒            |
| Access Control      | 逐对象权限检查  | 租户、区域、属性权限     |


以上数值仅用于说明设计方式，不是通用的生产环境推荐值。


真正的限制需要根据企业数据规模、接口性能、业务需求和模型上下文容量进行压测与调整。


### 9.12 Link 建模的最终目标


Link 并不是为了让企业拥有一张看起来非常复杂的知识网络。


它的真正价值，是让企业业务关系变得明确、可查询、可验证、可追溯。


当 AI 需要理解一个业务对象时，不必将企业所有数据都放进 Prompt，而是可以根据业务关系获取当前任务所需要的上下文。


这实际上为后续 Agent Harness 的 Context Engineering（上下文工程）提供了一个非常重要的数据基础。


## 第 10 章：Action——如何让企业业务对象具备可操作能力


### 10.1 从理解企业到操作企业


如果说 Object 和 Link 解决的是企业业务世界的理解问题，那么 Action（业务动作）解决的就是企业业务世界的操作问题。


过去，我们建设 RAG 系统，主要希望 AI 能够理解企业知识并回答问题。


建设智能问数系统，希望 AI 能够获取企业业务数据。


建设知识图谱，希望 AI 能够理解业务实体之间的关系。


但是，当企业开始真正使用 Agent 时，业务人员的需求往往会进一步发生变化。


他们不再只是希望 AI 告诉自己发生了什么，而是希望 AI 能够协助完成后续业务处理。


例如：


| 业务对象 | 可查询能力     | 可执行业务动作  |
| ---- | --------- | -------- |
| 客户   | 查询档案、历史记录 | 申请修改联系方式 |
| 电费账单 | 查询金额、状态   | 发起账单复核   |
| 异常事件 | 查询异常原因    | 创建核查工单   |
| 销售订单 | 查询库存、订单进度 | 申请订单变更   |
| 教育线索 | 查询跟进记录    | 创建试听预约   |


因此，我认为 Action 是从知识表示走向企业业务操作的重要桥梁。


![图 4.3-17 从知识理解到企业业务执行的能力演进（概念模型）](svg/4.3-17.svg)
*图 4.3-17　从知识理解到企业业务执行的能力演进（概念模型）*


### 10.2 Action 与 API、Tool、Function Calling 有什么区别？


在研究企业操作型本体时，有一个问题必须讲清楚。


企业本来就有 API（应用程序编程接口），大模型也可以通过 Function Calling（函数调用）调用这些接口，为什么还需要 Action？


因为 API 描述的是技术系统提供的接口，而 Action 描述的是企业允许发生的业务行为。


两者之间可能是一对一，也可能是一对多或者多对一的关系。


| 概念       | 核心关注点            |
| -------- | ---------------- |
| API      | 技术系统如何提供访问接口     |
| Function | 程序如何执行某项逻辑       |
| Tool     | Agent 可以调用什么能力   |
| Action   | 企业允许对业务对象执行什么行为  |
| Workflow | 多个业务步骤如何按照规则完成   |
| MCP      | 如何标准化暴露和访问工具及上下文 |
| Skill    | 如何复用某类业务任务的处理方法  |


例如，企业已有一个工单系统 API：


```text
POST /api/v1/workorders
```


从技术角度来看，这个 API 可以创建工单。


但是从业务角度来看，创建工单还需要考虑工单类型、业务来源、关联对象、是否重复、是否满足前置条件、操作人员权限以及是否需要审批。


如果直接将这个 API 暴露给 Agent，Agent 就需要自己理解大量隐含的业务规则。


而 Action 可以将这些业务语义和约束封装起来。


例如：


```text
createInspectionWorkOrder
    创建异常核查工单
```


这个 Action 可以在内部调用多个 API，包括查询异常事件、检查现有工单、获取责任区域、提交审批和创建工单。


因此，Action 并不是 API 的替代品，而是对技术接口进行业务语义化和治理之后形成的业务操作契约。


### 10.3 Query 与 Command：区分读取与写入


在企业本体平台中，我建议明确区分两类能力。


Query（查询）主要负责读取业务对象和相关数据。


Command（命令）主要负责请求改变业务状态或者产生新的业务事实。


这种思想与 CQRS（Command Query Responsibility Segregation，命令查询职责分离）存在一定的联系。


但区分读写操作并不意味着必须完整采用 CQRS 架构，也不意味着必须建设两套独立的数据库。


| 能力       | 查询类型 | 命令类型 |
| -------- | ---- | ---- |
| 查询客户档案   | 是    | 否    |
| 查询电费账单   | 是    | 否    |
| 计算客户欠费   | 是    | 否    |
| 创建核查工单   | 否    | 是    |
| 修改客户联系方式 | 否    | 是    |
| 申请账单复核   | 否    | 是    |
| 提交订单变更   | 否    | 是    |


查询能力主要关注数据正确性、数据权限、查询性能和数据时效性。


命令能力则需要进一步关注业务状态、业务校验、审批、幂等性、事务一致性和审计。


因此，不能将所有 Tool 都按照同样的执行策略进行管理。


### 10.4 一个完整的 Action 应该包含什么？


我将企业 Action 的核心组成划分为十个部分。


![图 4.3-18 企业业务动作的十项核心契约](svg/4.3-18.svg)
*图 4.3-18　企业业务动作的十项核心契约*


其中，输入输出定义解决的是动作如何被调用的问题。


权限、前置条件、业务校验和审批解决的是动作能不能被执行的问题。


执行策略、幂等性和审计解决的是动作如何可靠执行，以及执行结果如何被追溯的问题。


### 10.5 Action Input：如何定义动作输入？


假设我们需要为电力营销业务定义一个创建异常核查工单的 Action。


它可能需要以下输入：


| 参数             | 类型     | 是否必填 | 业务含义   |
| -------------- | ------ | ---- | ------ |
| accountId      | string | 是    | 用电账户   |
| anomalyEventId | string | 是    | 异常事件   |
| inspectionType | enum   | 是    | 核查类型   |
| reason         | string | 是    | 核查原因   |
| priority       | enum   | 否    | 工单优先级  |
| evidenceIds    | array  | 否    | 相关证据编号 |


可以通过 JSON Schema（JSON 数据结构校验规范）定义动作输入。


```json
{
  "type": "object",
  "required": [
    "accountId",
    "anomalyEventId",
    "inspectionType",
    "reason"
  ],
  "additionalProperties": false,
  "properties": {
    "accountId": {
      "type": "string",
      "minLength": 1
    },
    "anomalyEventId": {
      "type": "string",
      "minLength": 1
    },
    "inspectionType": {
      "type": "string",
      "enum": [
        "meter_inspection",
        "consumption_review",
        "billing_review"
      ]
    },
    "reason": {
      "type": "string",
      "minLength": 5,
      "maxLength": 1000
    },
    "priority": {
      "type": "string",
      "enum": [
        "normal",
        "high"
      ],
      "default": "normal"
    },
    "evidenceIds": {
      "type": "array",
      "items": {
        "type": "string"
      },
      "maxItems": 20
    }
  }
}
```


这种结构化输入定义可以被业务服务使用，也可以被 Function Calling 或者 MCP Tool 的输入定义复用。


但是需要注意，JSON Schema 只能校验输入的结构和部分数据约束。


它不能单独判断异常事件是否真的属于该账户，也不能判断当前账户是否已经销户。


这些问题需要由业务规则引擎和对象访问服务进行校验。


### 10.6 Action Precondition：业务前置条件


在真实企业业务中，并不是所有业务对象在任何状态下都允许执行同样的操作。


例如，创建异常核查工单之前，可能需要满足以下条件：


```text
账户处于正常状态

异常事件真实存在

异常事件属于当前用电账户

异常事件尚未关闭

不存在同类型的有效核查工单

操作人员拥有相应的业务权限
```


我们可以将这些规则设计为 Precondition（前置条件）。


```yaml
preconditions:

  - rule: account.status == active
    errorCode: ACCOUNT_NOT_ACTIVE

  - rule: anomaly.accountId == account.accountId
    errorCode: ANOMALY_ACCOUNT_MISMATCH

  - rule: anomaly.status == open
    errorCode: ANOMALY_ALREADY_CLOSED

  - ruleRef: no_duplicate_open_workorder
    errorCode: DUPLICATE_WORKORDER
```


这里的表达式属于示意性 DSL（Domain-Specific Language，领域专用语言）。


实际实现时，应使用受限制的表达式解析器或者明确注册的规则函数，而不是直接使用 `eval()` 执行任意配置内容。


这是本体平台在可扩展性与安全性之间需要特别关注的地方。


### 10.7 Action Permission：业务动作的权限


企业 Agent 的权限应该来自当前真实用户及其授权上下文，而不是来自大模型自己生成的参数。


例如，Agent 可以提交如下业务动作：


```json
{
  "action": "createInspectionWorkOrder",
  "accountId": "A001",
  "anomalyEventId": "E001",
  "inspectionType": "meter_inspection"
}
```


但是，Agent 不应该能够通过传入以下参数自行提升权限：


```json
{
  "role": "administrator",
  "skipApproval": true
}
```


用户身份、租户身份、角色和授权范围，应该由可信的认证与授权服务提供。


![图 4.3-19 Agent 业务请求与可信授权上下文分离](svg/4.3-19.svg)
*图 4.3-19　Agent 业务请求与可信授权上下文分离*


这意味着，企业本体平台不能因为某个请求来自 AI，就赋予它比真实业务人员更大的权限。


相反，Agent 的权限通常应该受到用户授权、工具白名单、任务范围和企业业务策略的共同约束。


### 10.8 Action Risk：业务动作的风险分级


不同的企业业务动作具有不同的风险。


例如，查询账单与修改账单显然不能采用相同的执行策略。


我建议 FDE 在现场交付时，建立一份业务动作风险分级表。


| 等级 | 风险特征        | 示例          | 执行策略                 |
| -- | ----------- | ----------- | -------------------- |
| L0 | 只读查询        | 查询账单        | 权限校验后执行              |
| L1 | 低风险内部写入     | 创建草稿工单      | 规则校验与审计              |
| L2 | 影响实际业务流程    | 提交核查工单      | 根据规则确认或审批            |
| L3 | 涉及资金或重要业务状态 | 账务调整、订单取消   | 强制审批及职责分离            |
| L4 | 高影响、难以逆转    | 大额资金划转、批量销户 | 严格人工授权或禁止 Agent 自主执行 |


这套 L0—L4 分类是本文提出的参考模型，并不是某个行业的正式风险分级标准。


实际项目应结合企业内部控制制度、业务金额、影响范围、可逆性、合规要求和客户授权进行定义。


### 10.9 HITL：如何将人工审批融入 Action？


HITL（Human-in-the-Loop，人在回路）并不意味着每一步都需要人工参与。


如果所有 Agent 动作都必须由人工确认，那么 AI 自动化的价值就会大幅降低。


但是，如果所有动作都允许 Agent 自主执行，企业又很难接受由此产生的业务风险。


因此，我们需要基于风险设计人工介入机制。


![图 4.3-20 基于风险策略的业务动作人工审批流程。初始校验失败时直接拒绝，不进入后续流程。](svg/4.3-20.svg)
*图 4.3-20　基于风险策略的业务动作人工审批流程。初始校验失败时直接拒绝，不进入后续流程。*


需要注意的是，人工审批不能只是让审批人员点击一个同意按钮。


审批人员需要看到本次动作的目标对象、输入参数、执行原因、相关证据、预期影响以及风险等级。


审批通过后，还需要重新校验业务状态。


例如，在工单等待审批的过程中，其他业务人员可能已经创建了相同的核查工单。


如果审批通过后直接执行，就可能产生重复业务记录。


因此，审批结果应该与具体动作请求、参数摘要、审批人、有效期和业务对象版本绑定。


### 10.10 Action Idempotency：为什么幂等性如此重要？


Idempotency（幂等性）是企业 Agent 执行业务动作时非常重要的工程能力。


假设 Agent 调用工单系统创建工单。


工单系统实际上已经成功创建了工单，但是由于网络超时，Agent 没有收到返回结果。


如果 Agent 直接重试，就可能创建第二张完全相同的工单。


这类问题在 Agent 系统中尤其值得关注，因为 Agent 可能会自主重试工具调用。


### 交互实验：网络超时与重复创建工单

> **交互说明**（完整交互实验请在 [FDE-04-P3.html](FDE-04-P3.html#lab-idempotency) 中体验）：默认启用幂等保护，初始 API 调用次数 `0`、实际创建工单数量 `0`。多次点击「提交创建工单」模拟超时重试：开启幂等保护时仅创建 `1` 张工单；关闭幂等保护时每次重试都会重复创建新工单。

![图 4.3-21 幂等机制交互演示](svg/4.3-21.svg)
*图 4.3-21　幂等机制交互演示。真实系统还需要数据库唯一约束、并发控制及外部系统执行结果确认。*


在实际工程中，我们可以为每一个业务动作生成 Idempotency Key（幂等键）。


例如：


```yaml
tenant001:createInspectionWorkOrder:E001:request001
```


服务端需要持久化这个幂等键与对应的请求摘要、执行状态和执行结果。


如果再次收到相同幂等键、相同请求内容的请求，则返回已有结果。


如果幂等键相同但请求内容不同，则应该拒绝执行。


这里还需要区分两种重复问题。


第一种是同一个请求因为网络问题被重复提交，这可以通过幂等键解决。


第二种是不同请求试图创建相同业务含义的工单，这需要通过业务唯一性约束解决。


例如，同一个异常事件在同一种核查类型下，只允许存在一张未关闭的有效工单。


幂等键不能替代业务唯一性约束。


### 10.11 Action Execution：如何可靠执行企业业务动作？


当一个 Action 需要调用多个企业系统时，问题会进一步复杂化。


例如，创建异常核查工单可能涉及异常分析系统、工单系统、营销系统和消息通知系统。


如果工单已经创建成功，但消息通知发送失败，整个动作应该如何处理？


如果工单系统执行成功，但本体运行层没有收到结果，又应该如何恢复？


这涉及企业分布式系统中的一致性问题。


| 工程机制              | 中文解释     | 适用场景         |
| ----------------- | -------- | ------------ |
| Local Transaction | 本地事务     | 同一数据库中的原子操作  |
| Optimistic Lock   | 乐观锁      | 防止基于过期对象状态执行 |
| Outbox Pattern    | 事务发件箱模式  | 可靠发布业务事件     |
| Saga              | 长事务与补偿机制 | 跨多个系统的业务操作   |
| Retry             | 重试       | 可安全重试的暂时性故障  |
| Reconciliation    | 对账与结果核对  | 外部执行结果不确定    |
| Dead Letter Queue | 死信队列     | 无法正常处理的异步任务  |


在这里，我认为需要明确一个架构原则。


Agent 负责理解任务、选择业务动作、处理必要的业务上下文。


Action Engine（业务动作引擎）负责保证动作按照企业业务规则可靠执行。


不能让大模型自己承担分布式事务管理、幂等控制或者数据库一致性保证。


这些应该是确定性的工程基础设施。


### 10.12 Action Engine 的完整执行架构


![图 4.3-22 企业本体运行层中的 Action Engine 参考架构](svg/4.3-22.svg)
*图 4.3-22　企业本体运行层中的 Action Engine 参考架构*


在这套架构中，Action Registry（动作注册中心）负责管理所有业务动作的定义和版本。


Policy Engine（策略引擎）负责权限与风险判断。


Business Validator（业务校验器）负责判断业务对象是否满足执行条件。


Execution Manager（执行管理器）负责幂等性、并发控制、重试和异常恢复。


System Adapter（系统适配器）负责与企业已有的 ERP、CRM、营销系统和工单系统进行集成。


这些能力共同构成了企业业务动作的执行基础设施。


### 10.13 Action Engine 的 TypeScript 实现思路


如果后续我们开发自己的企业本体实战项目，可以使用 TypeScript 定义业务动作契约。


```typescript
interface ActionContext {
  tenantId: string;
  userId: string;
  roles: string[];
  permissions: string[];
  traceId: string;
}

interface ObjectReference {
  objectType: string;
  objectId: string;
  expectedVersion?: number;
}

interface ActionRequest<TInput> {
  actionType: string;
  actionVersion: string;
  target: ObjectReference;
  input: TInput;
  idempotencyKey: string;
}

type ActionStatus =
  | "rejected"
  | "pending_approval"
  | "executing"
  | "succeeded"
  | "failed"
  | "unknown";

interface ActionResult<TOutput> {
  executionId: string;
  status: ActionStatus;
  output?: TOutput;
  errorCode?: string;
  message?: string;
}
```


在这里，`ActionContext` 应该由服务端可信认证流程构建，而不是由 Agent 自行提供。


接下来，我们可以定义 Action 的执行接口。


```typescript
interface ActionDefinition<TInput, TOutput> {
  name: string;
  version: string;

  validateInput(input: unknown): TInput;

  authorize(
    context: ActionContext,
    target: ObjectReference
  ): Promise<void>;

  validateBusinessRules(
    context: ActionContext,
    request: ActionRequest<TInput>
  ): Promise<void>;

  requiresApproval(
    context: ActionContext,
    request: ActionRequest<TInput>
  ): Promise<boolean>;

  execute(
    context: ActionContext,
    request: ActionRequest<TInput>
  ): Promise<TOutput>;
}
```


然后由统一的 Action Engine 负责组织执行过程。


```typescript
async function submitAction<TInput, TOutput>(
  context: ActionContext,
  request: ActionRequest<TInput>
): Promise<ActionResult<TOutput>> {

  const definition = registry.get<TInput, TOutput>(
    request.actionType,
    request.actionVersion
  );

  const input = definition.validateInput(request.input);

  const normalizedRequest = {
    ...request,
    input
  };

  // 权限校验必须发生在读取执行结果之前
  await definition.authorize(
    context,
    request.target
  );

  // 原子化注册幂等请求，防止并发重复执行
  const execution = await executionStore.claim({
    context,
    request: normalizedRequest
  });

  if (!execution.isNew) {
    return execution.result;
  }

  try {
    await definition.validateBusinessRules(
      context,
      normalizedRequest
    );

    const needsApproval =
      await definition.requiresApproval(
        context,
        normalizedRequest
      );

    if (needsApproval) {
      return await approvalService.submit(
        execution.id,
        normalizedRequest,
        context
      );
    }

    // 持久化执行任务，由可靠执行器处理
    return await executionQueue.enqueue(
      execution.id,
      normalizedRequest
    );

  } catch (error) {
    return await executionStore.reject(
      execution.id,
      error
    );
  }
}
```


真正的执行器还需要在执行前重新获取可信授权上下文、校验业务对象版本和业务前置条件。


```typescript
async function executeClaimedAction(
  executionId: string
) {
  const execution =
    await executionStore.loadForExecution(
      executionId
    );

  const context =
    await authorizationService.revalidate(
      execution.actor
    );

  const definition = registry.get(
    execution.actionType,
    execution.actionVersion
  );

  await definition.authorize(
    context,
    execution.request.target
  );

  await approvalService.verifyIfRequired(
    execution
  );

  await definition.validateBusinessRules(
    context,
    execution.request
  );

  // Adapter 内部负责外部幂等键、
  // 并发控制与不确定结果处理
  return await reliableExecutor.execute(
    execution,
    definition,
    context
  );
}
```


上述代码的重点不是实现一个完整的生产级框架，而是明确职责边界。


大模型负责提交业务动作请求，而 Action Engine 负责权限、业务校验、审批和可靠执行。


在正式工程中，还需要实现持久化执行记录、原子任务认领、执行租约、审批恢复、Outbox、外部系统幂等和失败对账等能力。


### 10.14 Action Audit：如何让业务执行可追溯？


在企业级 AI 项目中，业务人员不仅需要知道 AI 做了什么，还需要知道为什么做、是谁授权的、依据是什么，以及最终执行结果是什么。


因此，每一个具有业务影响的 Action 都应该拥有可追溯的执行记录。


例如：


```json
{
  "executionId": "EXEC-20261217-001",
  "traceId": "TRACE-001",
  "actionType": "createInspectionWorkOrder",
  "actionVersion": "1.0.0",
  "actor": {
    "userId": "USER-001",
    "agentId": "electricity-inspection-agent"
  },
  "target": {
    "objectType": "ElectricityAccount",
    "objectId": "A001"
  },
  "evidenceRefs": [
    "AnomalyEvent:E001",
    "MeteringPoint:MP001"
  ],
  "policyVersion": "inspection-policy-v1",
  "approvalId": "APPROVAL-001",
  "status": "succeeded",
  "result": {
    "workOrderId": "WO001"
  },
  "executedAt": "2026-12-17T10:30:00+08:00"
}
```


在生产环境中，审计记录还需要进行敏感数据脱敏、访问权限控制和防篡改设计。


这里所记录的业务依据，应该是可验证的业务数据、规则结果、证据引用和必要的决策摘要，而不是依赖保存大模型内部的推理过程。


这样才能形成真正具有企业业务价值的审计体系。


### 10.15 完整的 Ontology Schema：Object + Link + Action


到这里，我们已经分别研究了 Object、Link 和 Action。


现在，可以将这三部分整合为一个相对完整的企业业务本体定义。


```yaml
namespace: electricity.marketing

objectType: ElectricityAccount
displayName: 用电账户
version: 1.0.0

description: >
  承载供用电业务关系与计费信息，
  支持账户查询、关系访问和异常处理。

# 01. 对象身份
identity:
  primaryKey: accountId

# 02. 对象属性
properties:

  accountId:
    type: string
    required: true
    immutable: true

  accountNumber:
    type: string
    required: true

  status:
    type: enum
    values:
      - pending
      - active
      - suspended
      - closed

  outstandingBalance:
    type: money
    currency: CNY
    derived: true
    metricRef: outstanding_balance_v1

# 03. 数据映射
sourceMappings:

  - source: marketing_system
    resource: electricity_account
    key: account_no

    fields:
      accountNumber: account_no
      status: account_status

# 04. 业务关系
links:

  customer:
    target: Customer
    cardinality: many-to-one

  bills:
    target: ElectricityBill
    cardinality: one-to-many

  meteringPoints:
    target: MeteringPoint
    cardinality: one-to-many

  anomalies:
    target: AnomalyEvent
    cardinality: one-to-many

# 05. 对象访问权限
policies:

  read:
    permission: account:read
    scope: assigned_region

  update:
    execution: action_only

# 06. 业务动作
actions:

  createInspectionWorkOrder:

    displayName: 创建异常核查工单

    description: >
      根据已确认的异常事件，
      创建对应的业务核查工单。

    version: 1.0.0

    inputSchema: InspectionRequest

    outputSchema: InspectionResult

    permission: workorder:create

    riskLevel: L2

    preconditions:

      - account.status == active

      - anomaly.status == open

      - anomaly.accountId == account.accountId

    validationRules:

      - no_duplicate_open_workorder

      - valid_inspection_type

    approvalPolicy: risk_based

    idempotency:
      required: true
      scope: tenant_action_request

    concurrency:
      expectedObjectVersion: required

    execution:
      adapter: workorder_system
      operation: createInspectionWorkOrder
      mode: asynchronous

    audit:
      required: true
      evidenceRequired: true

    result:
      objectType: WorkOrder

# 07. 数据血缘
provenance:
  enabled: true
  granularity: property

# 08. 生命周期
lifecycle:
  initialState: pending
  transitionPolicy: account_lifecycle_v1
```


这套 Schema 还不是一个现成的企业本体平台配置规范。


其中引用的对象类型、输入输出 Schema、规则函数、审批策略、数据适配器和生命周期定义，需要在后续工程中进行注册和实现。


但是，它已经能够清晰地表达我们希望构建的企业业务本体应该具备哪些能力。


## 第三部分综合实战：让 Agent 基于本体完成异常用电核查


为了将第 7 章到第 10 章连接起来，我们可以设计一个完整的模拟业务场景。


某个电力企业的业务人员向 AI 提出如下需求：


> 帮我检查示例企业 A 最近一次用电异常，分析关联的计量设备，看看是否已经存在核查工单。如果没有，并且满足业务条件，就帮我申请创建一张核查工单。


传统的 Agent 实现方式，可能是将大量 API 接口直接提供给模型，然后让模型根据用户意图自行选择接口。


而基于企业业务本体的方式，则可以让 Agent 围绕统一的业务对象进行操作。


### 一、完整业务处理链路


![图 4.3-23 基于企业本体的异常用电核查端到端业务流程](svg/4.3-23.svg)
*图 4.3-23　基于企业本体的异常用电核查端到端业务流程*


整个过程中，Agent 不需要直接理解每一个底层数据库表，也不需要自行构建所有企业业务规则。


它需要理解的是业务对象、业务关系以及允许执行的业务动作。


### 二、交互式企业本体执行实验


下面我们通过一个简化的模拟运行环境，观察对象状态、权限、历史关系和审批策略如何共同影响 Action 的执行。


### Ontology Runtime Lab（电力营销 · 异常核查工单模拟器）

> **交互说明**（完整交互模拟器请在 [FDE-04-P3.html](FDE-04-P3.html#lab-runtime) 中体验）：目标对象 `ElectricityAccount:A001`（示例企业 A · 异常事件 E001），默认参数为账户状态 `正常 Active`、异常发生月份 `2026 年 3 月`（通过 Temporal Link 自动定位历史设备 `MP001 → M001`）、拥有 `workorder:create` 权限、无重复工单、风险等级 `L2 · 需要业务人员确认`。

![图 4.3-24 企业本体运行层交互实验](svg/4.3-24.svg)
*图 4.3-24　企业本体运行层交互实验。该实验只模拟业务规则，不连接真实企业系统，也不会创建真实工单。*


这个实验虽然非常简单，但是它已经包含了企业操作型本体最重要的几个组成部分。


Object 提供目标业务对象及其状态。


Link 提供对象之间的业务关联。


Temporal Link 提供历史业务上下文。


Policy 提供权限和风险约束。


Action 提供受治理的业务执行入口。


这几项能力结合起来，就构成了一个可以被 Agent 理解和使用的企业业务环境。


## 第三部分延伸：企业本体如何实现跨行业复用？


### 1. 不同行业是否需要完全不同的本体平台？


在研究 FDE 的长期价值时，我一直在思考一个问题。


如果我们每进入一家企业，都需要重新开发一套 RAG、智能问数、Agent 和业务工作流，那么 FDE 的交付成本就很难持续下降。


但是，如果我们能够将企业业务理解沉淀为本体，将业务操作沉淀为 Action，将行业方法论沉淀为 Skills，那么每一次企业交付都有机会成为下一次企业交付的基础。


例如，电力营销、销售供应链和教育行业虽然业务不同，但它们之间仍然存在大量可以复用的基础概念。


| 通用业务概念         | 电力营销   | 销售供应链  | 教育行业   |
| -------------- | ------ | ------ | ------ |
| Party（业务主体）    | 用电客户   | 企业客户   | 学员、购买者 |
| Account（账户）    | 用电账户   | 客户业务账户 | 学员账户   |
| Contract（合同）   | 供用电合同  | 销售合同   | 课程服务合同 |
| Order（订单）      | 业务服务订单 | 销售订单   | 课程订单   |
| Receivable（应收） | 应收电费   | 应收货款   | 应收学费   |
| Payment（支付）    | 电费缴纳   | 客户回款   | 课程缴费   |
| Event（事件）      | 用电异常   | 履约异常   | 跟进异常   |
| Task（任务）       | 核查工单   | 业务处理任务 | 销售跟进任务 |


这些概念并不意味着不同行业中的业务对象完全等价，而是说明它们可能共享一部分基础语义和工程能力。


### 2. Core Ontology、Domain Ontology 与 Customer Extension


我倾向于将企业本体体系划分为三个可扩展层次。


![图 4.3-25 通用本体、行业本体与客户扩展的分层复用架构](svg/4.3-25.svg)
*图 4.3-25　通用本体、行业本体与客户扩展的分层复用架构*


Core Ontology（核心通用本体）主要负责沉淀跨行业的基础业务概念与工程规范。


Domain Ontology（领域本体）主要负责沉淀某个行业特有的业务对象、关系、规则和动作。


Customer Extension（客户扩展）主要负责适配某一家企业的特殊业务流程、系统字段、组织权限和个性化需求。


这种设计能够避免两个极端。


一个极端是每一家企业都完全从零开始建设。


另一个极端是试图使用一套完全相同的业务模型覆盖所有企业。


真正可复用的企业 AI 基础设施，应该允许行业差异和客户差异存在，同时将共性的能力持续沉淀下来。


### 3. 本体的版本管理与影响分析


企业业务不会永远保持不变。


新的业务系统会接入，旧系统会下线，业务字段会调整，业务规则会变化，组织权限也会发生变更。


因此，Ontology 必须具备版本管理能力。


例如：


```directory
ontology/
├── core/
│   ├── party.yaml
│   ├── organization.yaml
│   ├── contract.yaml
│   └── payment.yaml
│
├── domains/
│   ├── electricity/
│   │   ├── objects/
│   │   ├── links/
│   │   ├── actions/
│   │   └── policies/
│   │
│   ├── sales/
│   └── education/
│
├── customers/
│   ├── customer-a/
│   └── customer-b/
│
├── schemas/
├── migrations/
└── tests/
```


在本体版本管理中，可以借鉴 SemVer（语义化版本管理）的思想。


| 变更类型   | 示例          | 建议版本策略       |
| ------ | ----------- | ------------ |
| 修复性变更  | 修正说明文字      | Patch        |
| 兼容性扩展  | 新增可选属性      | Minor        |
| 不兼容变更  | 删除属性、修改业务主键 | Major        |
| 业务规则变更 | 调整审批要求      | 根据兼容性和风险单独评估 |
| 权限策略变更 | 收紧敏感数据访问范围  | 独立策略版本及安全评估  |


本体发生变化之后，还需要进行 Impact Analysis（影响分析）。


例如，当我们修改 ElectricityAccount 的某个状态枚举时，需要检查哪些 Action 使用了这个状态，哪些 MCP Tool 暴露了这个字段，哪些 Skills 依赖它，哪些 Workflow 使用它进行条件判断，以及哪些指标计算使用了这个状态。


![图 4.3-26 本体模型变更与下游 AI 能力的依赖影响分析](svg/4.3-26.svg)
*图 4.3-26　本体模型变更与下游 AI 能力的依赖影响分析*


这也是为什么我认为 Ontology 不应该只是某个 AI 应用中的临时配置文件。


当企业越来越多的 Agent、Skills、MCP Tools 和业务工作流开始依赖本体时，本体本身就成为了一项需要持续治理的企业数字化资产。


## 第三部分总结


### 1. Object、Link、Action 的统一理解


![图 4.3-27 企业操作型本体的三个核心组成部分](svg/4.3-27.svg)
*图 4.3-27　企业操作型本体的三个核心组成部分*


经过这一部分的研究，我们可以将企业业务本体的核心思想归纳为：


| 核心能力           | 解决的问题          |
| -------------- | -------------- |
| Object         | 企业业务世界中有什么     |
| Property       | 如何描述这些业务对象     |
| Identity       | 如何唯一识别业务对象     |
| Link           | 业务对象之间如何关联     |
| Temporal Model | 业务对象和关系如何随时间变化 |
| State          | 对象当前处于什么业务阶段   |
| Action         | 可以对业务对象执行什么操作  |
| Policy         | 谁可以访问和执行这些操作   |
| Provenance     | 业务事实来自哪里       |
| Audit          | 业务操作如何被追溯      |


### 2. FDE 在本体建模阶段应该交付什么？


站在 FDE 企业现场交付的角度，我认为第三部分不应该只停留在理论层面。


它应该形成一套明确的工程交付物。


| 编号 | 交付物                 | 核心内容           |
| -- | ------------------- | -------------- |
| 01 | 企业业务术语字典            | 统一业务概念与定义      |
| 02 | Object Catalog      | 业务对象目录         |
| 03 | Object Schema       | 对象属性、身份、状态定义   |
| 04 | Source Mapping      | 对象与企业数据源映射     |
| 05 | Link Catalog        | 业务对象关系目录       |
| 06 | Temporal Model      | 历史关系与时间有效性     |
| 07 | Action Catalog      | 企业业务动作目录       |
| 08 | Action Schema       | 动作输入输出与执行契约    |
| 09 | Policy Matrix       | 对象权限与业务动作权限矩阵  |
| 10 | Lifecycle Model     | 对象状态机与生命周期     |
| 11 | Ontology Registry   | 本体注册与版本管理      |
| 12 | Ontology Test Suite | 本体校验、权限和业务规则测试 |


这些交付物可以逐步沉淀为企业本体平台中的标准模块，也可以进一步沉淀为 FDE 的可复用 Skills。


例如 `ontology-modeling`（企业本体建模技能）、`object-discovery`（业务对象识别技能）、`action-design`（业务动作设计技能）以及 `ontology-impact-analysis`（本体变更影响分析技能）。


### 3. 本体在企业 AI 整体架构中的位置


![图 4.3-28 以企业本体为核心语义基础的企业 AI 参考架构](svg/4.3-28.svg)
*图 4.3-28　以企业本体为核心语义基础的企业 AI 参考架构*


这张架构图也将我们之前研究的 RAG、知识图谱、智能问数、MCP、Skills 和 Agent Harness 连接了起来。


在我看来，企业本体的价值并不是替代这些技术。


RAG 仍然负责企业非结构化知识的检索。


知识图谱仍然可以承担复杂实体关系的组织和查询。


语义层仍然负责统一业务指标和数据访问口径。


MCP 仍然负责标准化的工具与上下文访问。


Skills 仍然负责业务方法和任务处理经验的复用。


Agent Harness 仍然负责智能体的运行环境、上下文、工具治理、状态管理和任务编排。


而 Ontology 提供的是这些能力可以共同理解和使用的业务语义基础。


当然，对于简单的企业知识问答或者单一业务自动化场景，并不一定需要建设完整的企业本体平台。


本体建设也需要考虑 ROI（投资回报率）。只有当跨系统业务理解、业务关系复用、复杂权限治理以及多个 AI 应用共享业务能力的需求逐步出现时，其长期价值才会更加明显。


### 写在第三部分的最后


我认为，企业 AI 的发展正在推动我们重新思考传统企业软件的建设方式。


过去，我们更多地围绕系统进行建设。


销售部门建设 CRM，财务部门建设财务系统，供应链部门建设 ERP，行政部门建设 OA。


每一个系统都在解决自己领域内的问题。


但是，当 AI 开始进入企业，并且需要跨系统理解业务、分析问题和执行任务时，我们就需要一种能够超越单个系统边界的业务抽象。


Ontology 提供了一种值得深入研究的解决思路。


它让企业的数据不再只是数据，让企业的业务关系不再只是数据库中的外键，让企业的业务操作不再只是一个个缺少业务上下文的 API 接口。


它将这些能力重新组织成一个 AI 可以理解、访问、分析，并在企业授权范围内进行操作的业务世界。


对于 FDE 来说，这可能也是从一次性项目交付走向行业能力沉淀的重要路径。


**交付一个 Agent，是完成一个项目；沉淀一套行业本体、业务动作和行业 Skills，则有机会为未来的一系列项目建立共同的基础设施。**


下一部分，我们将正式进入 **RAG、知识图谱与智能问数融合**。


届时重点解决企业非结构化知识如何与 Object 建立关联，业务指标如何通过 Semantic Layer 统一治理，以及 Agent 如何在同一次任务中组合知识检索、对象查询、关系遍历和指标计算，最终形成具有证据支撑的企业业务分析能力。
