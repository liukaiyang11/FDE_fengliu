/* 风柳骑士 · FDE_fengliu Unified Shell Script */
(function(){
  const SEARCH_INDEX = [{"tag": "术语", "title": "FDE (Forward Deployed Engineer)", "sub": "前线部署工程师，深入企业业务现场，打通业务诊断、数据治理、本体建模与智能体交付闭环的复合型 AI 工程角色。", "url": "FDE-04/index.html"}, {"tag": "术语", "title": "Ontology（企业业务本体）", "sub": "以统一语义抽象企业核心业务对象（Object）、对象关系（Link）与受控业务动作（Action），让 AI 可理解、可推理、可操作企业业务世界。", "url": "FDE-04/index.html"}, {"tag": "术语", "title": "SoR (System of Record)", "sub": "权威记录系统，指某项业务数据或特定属性在企业内的唯一业务权威出处，用于裁决跨系统数据冲突。", "url": "FDE-04/index.html"}, {"tag": "术语", "title": "Semantic Layer（指标语义层）", "sub": "统一企业核心经营指标的业务定义、计算口径、统计粒度与数据血缘，消除智能问数中的口径歧义。", "url": "FDE-04/index.html"}, {"tag": "术语", "title": "MCP (Model Context Protocol)", "sub": "模型上下文协议，用于标准化 AI 智能体与企业数据服务、API 工具之间的连接与调用契约。", "url": "FDE-04/index.html"}, {"tag": "术语", "title": "Skills（智能体技能）", "sub": "将可复用的交付方法论、工作流步骤、脚本模板与约束规则封装为模块化技能，支持渐进式按需加载。", "url": "FDE-04/index.html"}, {"tag": "术语", "title": "Agent Harness（智能体运行治理框架）", "sub": "位于大模型与企业系统之间的运行护栏层，负责权限边界、动作审批、幂等控制、状态管理与审计回放。", "url": "FDE-04/index.html"}, {"tag": "FDE-01", "title": "为什么 AI 时代需要 FDE？从大模型产业链到企业交付", "sub": "拆解产业价值链、企业落地鸿沟、FDE 能力模型，以及从单兵工程师到一人 AI 交付公司的演进路径。", "url": "FDE-01/FDE-01.html"}, {"tag": "FDE-01", "title": "一、FDE 并不是大模型时代的产物", "sub": "FDE 定位", "url": "FDE-01/FDE-01.html#一fde-并不是大模型时代的产物"}, {"tag": "FDE-01", "title": "二、从 AI 产业链的角度，理解 FDE 为什么会出现", "sub": "FDE 定位", "url": "FDE-01/FDE-01.html#二从-ai-产业链的角度理解-fde-为什么会出现"}, {"tag": "FDE-01", "title": "三、大模型越来越强，为什么企业落地依然困难？", "sub": "FDE 定位", "url": "FDE-01/FDE-01.html#三大模型越来越强为什么企业落地依然困难"}, {"tag": "FDE-01", "title": "四、FDE 到底是不是换了名字的外包工程师？", "sub": "FDE 定位", "url": "FDE-01/FDE-01.html#四fde-到底是不是换了名字的外包工程师"}, {"tag": "FDE-01", "title": "五、一个合格的 FDE，究竟需要具备什么能力？", "sub": "FDE 定位", "url": "FDE-01/FDE-01.html#五一个合格的-fde究竟需要具备什么能力"}, {"tag": "FDE-01", "title": "六、AI Coding 的发展，会不会让 FDE 变得更加重要？", "sub": "FDE 定位", "url": "FDE-01/FDE-01.html#六ai-coding-的发展会不会让-fde-变得更加重要"}, {"tag": "FDE-01", "title": "七、FDE 的职业发展路径是什么？", "sub": "FDE 定位", "url": "FDE-01/FDE-01.html#七fde-的职业发展路径是什么"}, {"tag": "FDE-01", "title": "八、一个人能不能成立一家 AI 交付公司？", "sub": "FDE 定位", "url": "FDE-01/FDE-01.html#八一个人能不能成立一家-ai-交付公司"}, {"tag": "FDE-01", "title": "九、我对 FDE 未来发展的几个判断", "sub": "FDE 定位", "url": "FDE-01/FDE-01.html#九我对-fde-未来发展的几个判断"}, {"tag": "FDE-01", "title": "十、写在最后", "sub": "FDE 定位", "url": "FDE-01/FDE-01.html#十写在最后"}, {"tag": "FDE-02", "title": "企业商业与项目立项：一个 AI 项目到底值不值得做？", "sub": "穿透技术可行性、企业采购与招投标逻辑、真实成本结构，建立项目利润与立项评估决策框架。", "url": "FDE-02/FDE-02.html"}, {"tag": "FDE-02", "title": "一、企业为什么购买 AI 产品？", "sub": "商业立项", "url": "FDE-02/FDE-02.html#ch1"}, {"tag": "FDE-02", "title": "二、理解企业级 AI 市场中的商业关系", "sub": "商业立项", "url": "FDE-02/FDE-02.html#ch2"}, {"tag": "FDE-02", "title": "三、企业内部的 AI 项目预算从哪里来？", "sub": "商业立项", "url": "FDE-02/FDE-02.html#ch3"}, {"tag": "FDE-02", "title": "四、谁是使用者、决策者和付费者？", "sub": "商业立项", "url": "FDE-02/FDE-02.html#ch4"}, {"tag": "FDE-02", "title": "五、企业采购与招投标：从需求到合同", "sub": "商业立项", "url": "FDE-02/FDE-02.html#ch5"}, {"tag": "FDE-02", "title": "六、AI 项目的真实成本结构", "sub": "商业立项", "url": "FDE-02/FDE-02.html#ch6"}, {"tag": "FDE-02", "title": "七、如何计算一个 AI 项目的 ROI？", "sub": "商业立项", "url": "FDE-02/FDE-02.html#ch7"}, {"tag": "FDE-02", "title": "八、如何设计一个真正有价值的 POC？", "sub": "商业立项", "url": "FDE-02/FDE-02.html#ch8"}, {"tag": "FDE-02", "title": "九、AI 项目应该如何报价？", "sub": "商业立项", "url": "FDE-02/FDE-02.html#ch9"}, {"tag": "FDE-02", "title": "十、项目风险、利润与现金流", "sub": "商业立项", "url": "FDE-02/FDE-02.html#ch10"}, {"tag": "FDE-02", "title": "十一、什么样的客户应该主动放弃？", "sub": "商业立项", "url": "FDE-02/FDE-02.html#ch11"}, {"tag": "FDE-02", "title": "十二、从 FDE 到 OPC：我应该如何经营自己的 AI 交付公司？", "sub": "商业立项", "url": "FDE-02/FDE-02.html#ch12"}, {"tag": "FDE-02", "title": "十三、FDE 项目立项实战工具箱", "sub": "商业立项", "url": "FDE-02/FDE-02.html#ch13"}, {"tag": "FDE-02", "title": "十四、从企业商业到 FDE 的长期价值", "sub": "商业立项", "url": "FDE-02/FDE-02.html#ch14"}, {"tag": "FDE-02", "title": "本篇知识体系回顾", "sub": "商业立项", "url": "FDE-02/FDE-02.html#ch15"}, {"tag": "FDE-02", "title": "下一篇的衔接", "sub": "商业立项", "url": "FDE-02/FDE-02.html#ch16"}, {"tag": "FDE-03", "title": "业务诊断与需求分析：从客户现场到可执行方案", "sub": "行业调研、客户深度访谈工具链、真实业务流程建模与北极星指标设计，形成可验收的项目蓝图。", "url": "FDE-03/FDE-03.html"}, {"tag": "FDE-03", "title": "一、建立 FDE 的业务诊断方法论", "sub": "业务诊断", "url": "FDE-03/FDE-03.html#ch1"}, {"tag": "FDE-03", "title": "二、行业调研：如何快速建立行业 Know-how？", "sub": "业务诊断", "url": "FDE-03/FDE-03.html#ch2"}, {"tag": "FDE-03", "title": "三、如何快速理解一家企业？", "sub": "业务诊断", "url": "FDE-03/FDE-03.html#ch3"}, {"tag": "FDE-03", "title": "四、客户访谈：如何获得真实的业务信息？", "sub": "业务诊断", "url": "FDE-03/FDE-03.html#ch4"}, {"tag": "FDE-03", "title": "五、AI 时代的客户访谈工具链", "sub": "业务诊断", "url": "FDE-03/FDE-03.html#ch5"}, {"tag": "FDE-03", "title": "六、业务流程绘制：从客户口述到真实业务模型", "sub": "业务诊断", "url": "FDE-03/FDE-03.html#ch6"}, {"tag": "FDE-03", "title": "七、业务诊断：如何识别真正的关键业务问题？", "sub": "业务诊断", "url": "FDE-03/FDE-03.html#ch7"}, {"tag": "FDE-03", "title": "八、组织诊断：如何识别客户内部的利益冲突？", "sub": "业务诊断", "url": "FDE-03/FDE-03.html#ch8"}, {"tag": "FDE-03", "title": "九、需求分析：如何将模糊需求转化为明确需求？", "sub": "业务诊断", "url": "FDE-03/FDE-03.html#ch9"}, {"tag": "FDE-03", "title": "十、如何设计北极星指标与 AI 项目指标体系？", "sub": "业务诊断", "url": "FDE-03/FDE-03.html#ch10"}, {"tag": "FDE-03", "title": "十一、如何判断哪些业务环节真正适合 AI？", "sub": "业务诊断", "url": "FDE-03/FDE-03.html#ch11"}, {"tag": "FDE-03", "title": "十二、人机协同：如何设计企业级 AI 业务流程？", "sub": "业务诊断", "url": "FDE-03/FDE-03.html#ch12"}, {"tag": "FDE-03", "title": "十三、如何编写一份真正可执行的 SOW？", "sub": "业务诊断", "url": "FDE-03/FDE-03.html#ch13"}, {"tag": "FDE-03", "title": "十四、FDE 进入客户现场的十天实战 SOP", "sub": "业务诊断", "url": "FDE-03/FDE-03.html#ch14"}, {"tag": "FDE-03", "title": "十五、将 FDE 业务诊断能力沉淀为 AI Skills", "sub": "业务诊断", "url": "FDE-03/FDE-03.html#ch15"}, {"tag": "FDE-03", "title": "十六、本篇实战工具箱与交付物总览", "sub": "业务诊断", "url": "FDE-03/FDE-03.html#ch16"}, {"tag": "FDE-03", "title": "十七、参考资料与进一步学习", "sub": "业务诊断", "url": "FDE-03/FDE-03.html#ch17"}, {"tag": "FDE-03", "title": "十八、本篇总结：FDE 的核心能力是理解问题并定义问题", "sub": "业务诊断", "url": "FDE-03/FDE-03.html#ch18"}, {"tag": "FDE-04", "title": "从企业数字化到 AI 原生化：数据治理与 Ontology 本体工程实战", "sub": "以电力营销 2.0、销售供应链与教育获客转化为主线，完整构建可被 AI 理解、推理和受控执行的企业业务世界。", "url": "FDE-04/index.html"}, {"tag": "04.1", "title": "企业数字化系统与数据资产诊断", "sub": "FDE-04 · 第 1–3 章", "url": "FDE-04/FDE-04-P1/FDE-04-P1.html"}, {"tag": "04.1", "title": "写在前面与全文导览", "sub": "企业数字化系统与数据资产诊断", "url": "FDE-04/FDE-04-P1/FDE-04-P1.html#preface"}, {"tag": "04.1", "title": "第 1 章：企业的数据到底从哪里来？", "sub": "企业数字化系统与数据资产诊断", "url": "FDE-04/FDE-04-P1/FDE-04-P1.html#ch1"}, {"tag": "04.1", "title": "第 2 章：FDE 如何快速完成企业数据资产盘点", "sub": "企业数字化系统与数据资产诊断", "url": "FDE-04/FDE-04-P1/FDE-04-P1.html#ch2"}, {"tag": "04.1", "title": "第 3 章：企业数据成熟度诊断", "sub": "企业数字化系统与数据资产诊断", "url": "FDE-04/FDE-04-P1/FDE-04-P1.html#ch3"}, {"tag": "04.1", "title": "工程实践：建立企业数据资产注册中心", "sub": "企业数字化系统与数据资产诊断", "url": "FDE-04/FDE-04-P1/FDE-04-P1.html#lab"}, {"tag": "04.1", "title": "第一部分总结", "sub": "企业数字化系统与数据资产诊断", "url": "FDE-04/FDE-04-P1/FDE-04-P1.html#summary"}, {"tag": "04.1", "title": "第一部分自测与实践作业", "sub": "企业数字化系统与数据资产诊断", "url": "FDE-04/FDE-04-P1/FDE-04-P1.html#quiz"}, {"tag": "04.1", "title": "下一部分导读与分册导航", "sub": "企业数字化系统与数据资产诊断", "url": "FDE-04/FDE-04-P1/FDE-04-P1.html#next"}, {"tag": "04.2", "title": "企业数据接入与数据治理工程", "sub": "FDE-04 · 第 4–6 章", "url": "FDE-04/FDE-04-P2/FDE-04-P2.html"}, {"tag": "04.2", "title": "写在前面", "sub": "企业数据接入与数据治理工程", "url": "FDE-04/FDE-04-P2/FDE-04-P2.html#sec-01"}, {"tag": "04.2", "title": "第 4 章：如何安全、合规地获取企业数据", "sub": "企业数据接入与数据治理工程", "url": "FDE-04/FDE-04-P2/FDE-04-P2.html#sec-02"}, {"tag": "04.2", "title": "第 5 章：如何判断企业的数据质量", "sub": "企业数据接入与数据治理工程", "url": "FDE-04/FDE-04-P2/FDE-04-P2.html#sec-03"}, {"tag": "04.2", "title": "第 6 章：数据清洗、标准化与主数据管理", "sub": "企业数据接入与数据治理工程", "url": "FDE-04/FDE-04-P2/FDE-04-P2.html#sec-04"}, {"tag": "04.2", "title": "第二部分工程实践：构建轻量级数据治理引擎", "sub": "企业数据接入与数据治理工程", "url": "FDE-04/FDE-04-P2/FDE-04-P2.html#sec-05"}, {"tag": "04.2", "title": "第二部分的 FDE Skills 沉淀", "sub": "企业数据接入与数据治理工程", "url": "FDE-04/FDE-04-P2/FDE-04-P2.html#sec-06"}, {"tag": "04.2", "title": "第二部分的现场交付方法论", "sub": "企业数据接入与数据治理工程", "url": "FDE-04/FDE-04-P2/FDE-04-P2.html#sec-07"}, {"tag": "04.2", "title": "第二部分总结", "sub": "企业数据接入与数据治理工程", "url": "FDE-04/FDE-04-P2/FDE-04-P2.html#sec-08"}, {"tag": "04.2", "title": "第二部分自测与实践作业", "sub": "企业数据接入与数据治理工程", "url": "FDE-04/FDE-04-P2/FDE-04-P2.html#sec-09"}, {"tag": "04.2", "title": "下一部分：Ontology 企业业务本体建模", "sub": "企业数据接入与数据治理工程", "url": "FDE-04/FDE-04-P2/FDE-04-P2.html#sec-10"}, {"tag": "04.3", "title": "Ontology 企业业务本体建模", "sub": "FDE-04 · 第 7–10 章", "url": "FDE-04/FDE-04-P3/FDE-04-P3.html"}, {"tag": "04.3", "title": "第 7 章：到底什么是 Ontology？", "sub": "Ontology 企业业务本体建模", "url": "FDE-04/FDE-04-P3/FDE-04-P3.html#sec-01"}, {"tag": "04.3", "title": "第 8 章：Object——如何抽象企业业务对象", "sub": "Ontology 企业业务本体建模", "url": "FDE-04/FDE-04-P3/FDE-04-P3.html#sec-02"}, {"tag": "04.3", "title": "第 9 章：Link——如何建立企业业务对象之间的关系", "sub": "Ontology 企业业务本体建模", "url": "FDE-04/FDE-04-P3/FDE-04-P3.html#sec-03"}, {"tag": "04.3", "title": "第 10 章：Action——如何让企业业务对象具备可操作能力", "sub": "Ontology 企业业务本体建模", "url": "FDE-04/FDE-04-P3/FDE-04-P3.html#sec-04"}, {"tag": "04.3", "title": "第三部分综合实战：让 Agent 基于本体完成异常用电核查", "sub": "Ontology 企业业务本体建模", "url": "FDE-04/FDE-04-P3/FDE-04-P3.html#sec-05"}, {"tag": "04.3", "title": "第三部分延伸：企业本体如何实现跨行业复用？", "sub": "Ontology 企业业务本体建模", "url": "FDE-04/FDE-04-P3/FDE-04-P3.html#sec-06"}, {"tag": "04.3", "title": "第三部分总结", "sub": "Ontology 企业业务本体建模", "url": "FDE-04/FDE-04-P3/FDE-04-P3.html#sec-07"}, {"tag": "04.4", "title": "RAG、知识图谱与智能问数融合", "sub": "FDE-04 · 第 11–13 章", "url": "FDE-04/FDE-04-P4/FDE-04-P4.html"}, {"tag": "04.4", "title": "第 11 章：企业知识如何转化为 AI 可使用的知识", "sub": "RAG、知识图谱与智能问数融合", "url": "FDE-04/FDE-04-P4/FDE-04-P4.html#sec-01"}, {"tag": "04.4", "title": "第 12 章：Semantic Layer 与指标口径治理", "sub": "RAG、知识图谱与智能问数融合", "url": "FDE-04/FDE-04-P4/FDE-04-P4.html#sec-02"}, {"tag": "04.4", "title": "第 13 章：企业统一智能检索与问数架构", "sub": "RAG、知识图谱与智能问数融合", "url": "FDE-04/FDE-04-P4/FDE-04-P4.html#sec-03"}, {"tag": "04.4", "title": "第四部分总结：企业 AI 的核心是统一业务语义", "sub": "RAG、知识图谱与智能问数融合", "url": "FDE-04/FDE-04-P4/FDE-04-P4.html#sec-04"}, {"tag": "04.4", "title": "本部分学习成果与自测", "sub": "RAG、知识图谱与智能问数融合", "url": "FDE-04/FDE-04-P4/FDE-04-P4.html#sec-05"}, {"tag": "04.5", "title": "MCP、Skills 与 Agent Harness", "sub": "FDE-04 · 第 14–16 章", "url": "FDE-04/FDE-04-P5/FDE-04-P5.html"}, {"tag": "04.5", "title": "写在第五部分之前", "sub": "MCP、Skills 与 Agent Harness", "url": "FDE-04/FDE-04-P5/FDE-04-P5.html#sec-01"}, {"tag": "04.5", "title": "第 14 章：企业业务能力的分层封装", "sub": "MCP、Skills 与 Agent Harness", "url": "FDE-04/FDE-04-P5/FDE-04-P5.html#sec-02"}, {"tag": "04.5", "title": "第 15 章：Skills 与 MCP 的选择方法论", "sub": "MCP、Skills 与 Agent Harness", "url": "FDE-04/FDE-04-P5/FDE-04-P5.html#sec-03"}, {"tag": "04.5", "title": "第 16 章：基于 Ontology 构建企业 Agent Harness", "sub": "MCP、Skills 与 Agent Harness", "url": "FDE-04/FDE-04-P5/FDE-04-P5.html#sec-04"}, {"tag": "04.5", "title": "第五部分总结：企业 AI 从能力连接走向运行环境建设", "sub": "MCP、Skills 与 Agent Harness", "url": "FDE-04/FDE-04-P5/FDE-04-P5.html#sec-05"}, {"tag": "04.5", "title": "FDE 实际交付物清单", "sub": "MCP、Skills 与 Agent Harness", "url": "FDE-04/FDE-04-P5/FDE-04-P5.html#sec-06"}, {"tag": "04.5", "title": "第五部分综合自测", "sub": "MCP、Skills 与 Agent Harness", "url": "FDE-04/FDE-04-P5/FDE-04-P5.html#sec-07"}, {"tag": "04.5", "title": "延伸阅读与开源工程研究", "sub": "MCP、Skills 与 Agent Harness", "url": "FDE-04/FDE-04-P5/FDE-04-P5.html#sec-08"}, {"tag": "04.5", "title": "下一部分预告", "sub": "MCP、Skills 与 Agent Harness", "url": "FDE-04/FDE-04-P5/FDE-04-P5.html#sec-09"}, {"tag": "04.6", "title": "FDE 现场交付 SOP 与轻量本体平台", "sub": "FDE-04 · 第 17–18 章", "url": "FDE-04/FDE-04-P6/FDE-04-P6.html"}, {"tag": "04.6", "title": "前言：从理解技术到具备企业交付能力", "sub": "FDE 现场交付 SOP 与轻量本体平台", "url": "FDE-04/FDE-04-P6/FDE-04-P6.html#sec-01"}, {"tag": "04.6", "title": "第 17 章：FDE 企业数据治理与本体建模 SOP", "sub": "FDE 现场交付 SOP 与轻量本体平台", "url": "FDE-04/FDE-04-P6/FDE-04-P6.html#sec-02"}, {"tag": "04.6", "title": "第 18 章：从零构建一个轻量级企业本体平台", "sub": "FDE 现场交付 SOP 与轻量本体平台", "url": "FDE-04/FDE-04-P6/FDE-04-P6.html#sec-03"}, {"tag": "04.6", "title": "第六部分综合实战自测", "sub": "FDE 现场交付 SOP 与轻量本体平台", "url": "FDE-04/FDE-04-P6/FDE-04-P6.html#sec-04"}, {"tag": "04.6", "title": "FDE 现场交付检查清单", "sub": "FDE 现场交付 SOP 与轻量本体平台", "url": "FDE-04/FDE-04-P6/FDE-04-P6.html#sec-05"}, {"tag": "04.6", "title": "延伸研究与开源技术参考", "sub": "FDE 现场交付 SOP 与轻量本体平台", "url": "FDE-04/FDE-04-P6/FDE-04-P6.html#sec-06"}, {"tag": "04.6", "title": "第四篇全文总结：数据治理与本体建模", "sub": "FDE 现场交付 SOP 与轻量本体平台", "url": "FDE-04/FDE-04-P6/FDE-04-P6.html#sec-07"}, {"tag": "04.6", "title": "写在第四篇的最后", "sub": "FDE 现场交付 SOP 与轻量本体平台", "url": "FDE-04/FDE-04-P6/FDE-04-P6.html#sec-08"}];
  const REPO = "liukaiyang11/FDE_fengliu";
  const rootPrefix = document.documentElement.getAttribute('data-root') || './';

  // 1. Light / Dark Theme Toggle
  const tBtn = document.getElementById('fl-theme-btn');
  function applyTheme(theme){
    if(theme === 'dark'){
      document.documentElement.setAttribute('data-theme','dark');
      if(tBtn){ tBtn.textContent='☀️'; tBtn.title='切换亮色暖纸模式'; tBtn.setAttribute('aria-pressed','true'); }
    } else {
      document.documentElement.removeAttribute('data-theme');
      if(tBtn){ tBtn.textContent='🌙'; tBtn.title='切换暗色护眼模式'; tBtn.setAttribute('aria-pressed','false'); }
    }
  }
  applyTheme(document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light');
  if(tBtn){
    tBtn.onclick = () => {
      const next = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      try{ localStorage.setItem('fengliu-theme', next); }catch(e){}
      applyTheme(next);
    };
  }

  // 2. Mobile Nav & Monograph Dropdown
  const mobBtn = document.getElementById('fsb-mob-btn'), mobMenu = document.getElementById('fsb-mob-menu');
  if(mobBtn && mobMenu){
    mobBtn.onclick = () => {
      const o = mobMenu.classList.toggle('open');
      mobBtn.setAttribute('aria-expanded', String(o));
      mobBtn.textContent = o ? '收起 ▴' : '篇目 ▾';
    };
  }
  document.querySelectorAll('.fsb-dd-btn').forEach(b => {
    b.onclick = e => {
      e.stopPropagation();
      const dd = b.closest('.fsb-dd');
      const o = dd.classList.toggle('open');
      b.setAttribute('aria-expanded', String(o));
    };
  });
  document.addEventListener('click', () => {
    document.querySelectorAll('.fsb-dd.open').forEach(d => d.classList.remove('open'));
  });

  // 3. GitHub Star Count (cached 10min, silent fallback to ★)
  const starEl = document.getElementById('fl-gh-stars');
  if(starEl && location.protocol.startsWith('http')){
    const ck = 'fl-stars-' + REPO;
    try{
      const cached = JSON.parse(sessionStorage.getItem(ck) || 'null');
      if(cached && Date.now() - cached.t < 600000){ starEl.textContent = cached.v; }
      else {
        fetch('https://api.github.com/repos/' + REPO)
          .then(r => r.ok ? r.json() : null)
          .then(d => {
            if(d && typeof d.stargazers_count === 'number'){
              starEl.textContent = d.stargazers_count;
              try{ sessionStorage.setItem(ck, JSON.stringify({t:Date.now(), v:d.stargazers_count})); }catch(e){}
            }
          }).catch(()=>{});
      }
    }catch(e){}
  }

  // 4. ⌘K / Ctrl+K Site-wide Search
  const dlg = document.getElementById('fl-search-dlg');
  const openBtn = document.getElementById('fl-open-search');
  const closeBtn = document.getElementById('fl-s-close');
  const inp = document.getElementById('fl-s-input');
  const listEl = document.getElementById('fl-s-list');
  const cntEl = document.getElementById('fl-s-count');
  let selIdx = 0, curRows = [];

  function resolveHref(p){ return rootPrefix + p; }
  function escHtml(s){ return String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])); }

  function renderResults(q){
    const kw = (q || '').trim().toLowerCase();
    const parts = kw ? kw.split(/\s+/) : [];
    curRows = !parts.length
      ? SEARCH_INDEX.slice(0, 14)
      : SEARCH_INDEX.filter(it => {
          const hay = (it.tag + ' ' + it.title + ' ' + (it.sub || '')).toLowerCase();
          return parts.every(p => hay.includes(p));
        }).slice(0, 24);
    selIdx = 0;
    if(cntEl) cntEl.textContent = curRows.length + ' 条结果';
    if(!curRows.length){
      listEl.innerHTML = '<div class="fl-s-empty">未找到匹配条目，换个关键词试试（如 Ontology / MCP / 成熟度 / ROI）</div>';
      return;
    }
    listEl.innerHTML = curRows.map((it, idx) =>
      `<a class="fl-s-item ${idx===0?'sel':''}" href="${escHtml(resolveHref(it.url))}" data-i="${idx}">` +
      `<span class="fl-s-tag">${escHtml(it.tag)}</span>` +
      `<span><span class="fl-s-t">${escHtml(it.title)}</span>` +
      `${it.sub ? `<span class="fl-s-sub">${escHtml(it.sub)}</span>` : ''}</span></a>`
    ).join('');
  }

  function openSearch(){
    if(!dlg) return;
    if(!dlg.open) dlg.showModal();
    inp.value = '';
    renderResults('');
    setTimeout(() => inp.focus(), 10);
  }
  if(openBtn) openBtn.onclick = openSearch;
  if(closeBtn) closeBtn.onclick = () => dlg && dlg.close();
  if(dlg) dlg.addEventListener('click', e => { if(e.target === dlg) dlg.close(); });
  if(inp){
    inp.oninput = () => renderResults(inp.value);
    inp.onkeydown = e => {
      if(e.key === 'ArrowDown'){ e.preventDefault(); selIdx = Math.min(selIdx + 1, Math.max(0, curRows.length - 1)); }
      else if(e.key === 'ArrowUp'){ e.preventDefault(); selIdx = Math.max(selIdx - 1, 0); }
      else if(e.key === 'Enter' && curRows[selIdx]){ e.preventDefault(); location.href = resolveHref(curRows[selIdx].url); return; }
      else return;
      listEl.querySelectorAll('.fl-s-item').forEach((el, i) => {
        el.classList.toggle('sel', i === selIdx);
        if(i === selIdx) el.scrollIntoView({block:'nearest'});
      });
    };
  }
  document.addEventListener('keydown', e => {
    if((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k'){
      e.preventDefault();
      if(dlg && dlg.open) dlg.close(); else openSearch();
    }
  });

  // 5. Silent Busuanzi UV/PV counter (only over http/https; stays hidden if blocked)
  if(location.protocol.startsWith('http') && document.getElementById('busuanzi_container_site_uv')){
    const s = document.createElement('script');
    s.async = true;
    s.src = 'https://busuanzi.ibruce.info/busuanzi/2.3/busuanzi.pure.mini.js';
    document.head.appendChild(s);
  }
})();
