# 第五篇：AI 应用架构与开发（PART 01）：AI 应用开发的基础能力

> **副标题**：从知识检索、工具调用到智能体的工程化技术体系（第 1–3 章：RAG / Function Calling / MCP）  
> **作者**：风柳骑士  
> **离线交互阅读版**：[FDE-05-P1.html](./FDE-05-P1.html)

---

在前一篇《数据治理与本体建模》中，我研究了如何将企业的数据、知识、业务对象以及业务规则，转化为 AI 能够理解和使用的信息。

但是，AI 能够理解企业，并不意味着 AI 能够在企业中完成工作。

如果希望构建真正具有业务价值的 AI 应用，首先需要解决三个基础问题：

- **知识获取：** AI 如何获取模型训练之外的企业知识？
- **能力调用：** AI 如何查询数据、操作业务系统并执行任务？
- **标准化接入：** 如何让不同的 AI 应用共享企业已有的工具与资源？

这三个问题，分别对应 RAG、Function Calling 和 MCP。

![图 5-1-01：AI 应用开发的三项基础能力（概念示意）](svg/5-1-01.svg)

*图 5-1-01：AI 应用开发的三项基础能力（概念示意）*

这三项技术也是后续研究 Workflow、Agent、Multi-Agent、Skills 和 Harness 的基础。

## 第 1 章：RAG——检索增强生成

### 1.1 为什么需要 RAG？

大语言模型在训练过程中，将大量知识以模型参数的形式进行编码。但是，这种知识获取方式存在几个天然的局限性：

- 模型无法自动获取企业内部的私有知识。
- 模型参数中的知识存在时效性限制。
- 模型生成的信息不一定具备可靠的证据来源。
- 企业知识发生变化时，没有必要每次都重新训练模型。

例如，在一个教育行业的智能销售系统中，用户可能会提出以下问题：

> 某个职业教育课程目前的收费标准是什么？是否支持分期？报名之后可以申请退费吗？

这些问题依赖的是企业最新的课程政策、收费标准和合同规定，而不是大模型训练过程中学习到的通用知识。

RAG（Retrieval-Augmented Generation，检索增强生成）的基本思想，就是在大模型生成答案之前，先从外部知识源中检索相关信息，再将这些信息作为上下文交给大模型。

2020 年发表的 RAG 研究，将模型参数中的知识与可检索的外部知识结合起来，为知识密集型生成任务提供了一种技术路径。

> 参考来源：[Lewis et al. (2020) · RAG 原始论文（doi.org）](https://doi.org/10.48550/arXiv.2005.11401)

从工程角度来看，可以将现代 RAG 应用简化为：

$$
D=\operatorname{Retrieve}(q,K)
$$

$$
A=\operatorname{LLM}(q,D)
$$

其中：

| 符号      | 含义             |
| ------- | -------------- |
| $q$ | 用户提出的问题        |
| $K$ | 外部知识库          |
| $D$ | 检索获得的相关证据      |
| $A$ | 模型基于问题和证据生成的答案 |

**RAG 的本质不是向量数据库，而是在模型生成过程中引入外部知识和证据。**

向量数据库只是实现检索的一种技术方式。

### 1.2 RAG 的完整运行机制

一个完整的 RAG 系统通常可以分为两条工程链路。

第一条是离线知识构建链路，负责将企业文档转化为可检索的知识资产。

第二条是在线检索生成链路，负责在用户提出问题之后获取相关知识，并组织模型生成答案。

![图 5-1-02：RAG 离线知识构建与在线检索生成的完整链路](svg/5-1-02.svg)

*图 5-1-02：RAG 离线知识构建与在线检索生成的完整链路*

这两条链路中，任何一个环节出现问题，都可能导致最终的回答质量下降。

因此，我认为 RAG 更接近一个信息检索与生成相结合的工程系统，而不是一个简单的大模型应用。

### 1.3 文档解析、清洗与 Chunk 切分

在企业项目中，原始知识通常来自不同的数据载体。

| 数据来源    | 主要处理方式         |
| ------- | -------------- |
| Word 文档 | 标题、段落、表格解析     |
| PDF     | 版面分析、文本提取、OCR  |
| Excel   | 表格结构、字段及行列关系保留 |
| HTML 网页 | DOM 解析、正文提取    |
| 企业数据库   | 结构化查询、业务字段映射   |
| 图片与扫描件  | OCR、多模态识别      |
| 音视频     | ASR 语音转写、时间戳对齐 |

完成文档解析之后，需要将内容切分为适合检索的知识单元，这就是 Chunking（文本分块）。

#### 常见的五种切分方式

![图 5-1-03：五种典型的知识切分方式（概念示意）](svg/5-1-03.svg)

*图 5-1-03：五种典型的知识切分方式（概念示意）*

不存在适合所有企业文档的固定切分策略。

| 切分策略 | 优势            | 局限性       | 适用场景       |
| ---- | ------------- | --------- | ---------- |
| 固定长度 | 实现简单          | 可能破坏完整语义  | 基础知识库      |
| 滑动窗口 | 保留边界信息        | 存储与检索存在冗余 | 连续文本       |
| 文档结构 | 保留原始章节关系      | 依赖文档结构质量  | 制度、合同、技术文档 |
| 语义切分 | 知识块内部相对完整     | 增加模型计算开销  | 长篇知识内容     |
| 父子块  | 兼顾召回精度与上下文完整性 | 需要管理父子映射  | 复杂企业知识库    |

对于销售知识库、企业政策和产品说明书，我通常会优先考虑文档结构切分和父子块检索，而不是单纯按照固定字数切分。

知识块太小，可能无法提供完整的业务语义；知识块太大，又可能降低检索的精确程度。

### 1.4 Embedding 与向量数据库

Embedding（向量嵌入）的作用，是将文本等信息映射到一个多维向量空间中，使语义相关的内容能够通过数学计算进行匹配。

例如：

- 如何申请退款？
- 购买课程后可以退费吗？
- 已经交钱了，不想继续学习怎么办？

这三个问题的文字表达不同，但是在合适的 Embedding 模型中，其向量之间可能具有较高的相似性。

![图 5-1-04：Embedding 语义向量空间示意，非真实模型测量结果](svg/5-1-04.svg)

*图 5-1-04：Embedding 语义向量空间示意，非真实模型测量结果*

常见的向量相似度计算方式包括：

**余弦相似度（Cosine Similarity）：**

$$
\cos(\mathbf a,\mathbf b)= \frac{\mathbf a\cdot\mathbf b} {\|\mathbf a\|\|\mathbf b\|}
$$

**欧氏距离（Euclidean Distance）：**

$$
d(\mathbf a,\mathbf b)= \sqrt{\sum_{i=1}^{n}(a_i-b_i)^2}
$$

此外，还有点积等计算方式。实际使用哪一种，应与 Embedding 模型的训练目标和索引配置保持一致。

当知识数量较大时，通常会使用 ANN（Approximate Nearest Neighbor，近似最近邻）索引来提高向量检索效率。

#### 常见向量检索技术

| 技术或产品                      | 主要定位               |
| -------------------------- | ------------------ |
| FAISS                      | 向量相似性搜索与索引库        |
| pgvector                   | PostgreSQL 的向量检索扩展 |
| Qdrant                     | 向量数据库              |
| Milvus                     | 面向向量数据的检索系统        |
| Elasticsearch / OpenSearch | 全文检索及向量检索平台        |

需要注意，FAISS 是向量检索库，并不是一个完整的企业级数据库。

在业务规模不大的情况下，如果企业原本就采用 PostgreSQL，使用 pgvector 可能比引入一套独立向量数据库更加简单。

### 1.5 向量检索、关键词检索与混合检索

向量检索并不能解决所有检索问题。

例如，员工需要查询：

> 编号为 EDU-2026-032 的课程合同条款。

这里的合同编号属于精确标识符。对于这类查询，关键词检索或结构化数据库查询通常更加合适。

| 检索方式        | 匹配依据    | 优势          | 常见局限        |
| ----------- | ------- | ----------- | ----------- |
| 关键词检索       | 词项匹配    | 专有名词、编号、术语  | 同义表达处理能力有限  |
| 向量检索        | 语义相似性   | 自然语言、语义理解   | 精确编号匹配不一定稳定 |
| 混合检索        | 多种结果融合  | 兼顾精确匹配和语义匹配 | 增加工程复杂度     |
| SQL / 结构化查询 | 明确字段与条件 | 精确、可计算      | 依赖结构化数据     |
| 图检索         | 实体与关系   | 关系查询、路径分析   | 图谱构建与维护成本   |

#### BM25 关键词检索

BM25 是常见的词项相关性排序算法，综合考虑词频、逆文档频率和文档长度等因素。

其典型形式为：

$$
\operatorname{BM25}(q,d)= \sum_{t\in q} \operatorname{IDF}(t) \frac{f(t,d)(k_1+1)} {f(t,d)+k_1(1-b+b|d|/\operatorname{avgdl})}
$$

在实际企业项目中，没有必要亲自实现 BM25，但需要理解它与向量检索的区别。

#### RRF 混合检索

RRF（Reciprocal Rank Fusion，倒数排名融合）是一种常见的多路检索结果融合方法。

$$
\operatorname{RRF}(d)= \sum_{j=1}^{m}\frac{1}{k+r_j(d)}
$$

其中，$r_j(d)$ 表示文档在第 $j$ 路检索结果中的排名，未出现的文档在对应检索路中不贡献分数。

相比直接相加不同检索器的原始分数，使用排名进行融合可以减少不同评分尺度造成的影响。

### 混合检索交互演示

> 请在离线交互版 [FDE-05-P1.html#tool-rrf](./FDE-05-P1.html#tool-rrf) 中体验向量检索、关键词检索与 RRF 融合排序切换。

### 1.6 Query Rewrite、HyDE 与 Multi-Query

许多 RAG 系统的问题，不在于知识库没有答案，而在于用户的问题并不适合直接检索。

例如，在连续的销售对话中：

> 那这个能退吗？

如果直接使用这句话进行知识检索，系统很难判断“这个”到底指什么。

#### 三种常见查询优化方式

![图 5-1-05：Query Rewrite、HyDE 与 Multi-Query 的区别](svg/5-1-05.svg)

*图 5-1-05：Query Rewrite、HyDE 与 Multi-Query 的区别*

#### Query Rewrite（查询改写）

将不完整、口语化或者依赖上下文的问题，转化为相对独立、明确的检索语句。

适合多轮问答、智能客服等场景。

#### HyDE（Hypothetical Document Embeddings，假设文档嵌入）

先让模型生成一份可能与问题相关的假设性文档，然后对假设文档进行向量化，再到真实知识库中检索相似文档。

> 参考来源：[Gao et al. (2023) · HyDE 原始论文（ACL Anthology）](https://aclanthology.org/2023.acl-long.99/)

需要特别强调：**假设文档只是检索手段，并不是真实证据，不能直接作为最终答案的事实来源。**

#### Multi-Query（多查询扩展）

将用户的原始问题扩展为多种相关问题，分别进行检索，再融合检索结果。

适合表达方式多样、单次召回覆盖不足的场景。

这三种方法都可能增加模型调用次数、Token 消耗以及系统响应时间，因此需要根据真实的检索评测结果决定是否启用。

### 1.7 Rerank——重新排序

在 RAG 系统中，检索召回和相关性排序是两个可以相对独立的阶段。

第一阶段追求从大量文档中快速找到候选内容。

第二阶段则需要从候选内容中，进一步判断哪些内容真正能够回答用户的问题。

![图 5-1-06：粗召回与精排序的两阶段检索架构](svg/5-1-06.svg)

*图 5-1-06：粗召回与精排序的两阶段检索架构*

一种常见的实现方式是：

1. 使用向量检索和关键词检索获取候选知识。
2. 对候选结果进行融合与去重。
3. 使用 Reranker 计算用户问题与候选文档的相关性。
4. 选择排名靠前的文档。
5. 将最终结果传递给大模型。

Embedding 模型通常将问题和文档分别编码，再进行相似度计算。而采用 Cross-Encoder 架构的 Reranker，可以将问题和文档一起输入模型，进行更加细粒度的相关性判断。

当然，精排也会增加计算开销，并且无法找回第一阶段没有召回的文档。

### 1.8 父子块检索与上下文构建

在企业知识库中，一个非常典型的矛盾是：检索时需要精确，生成时需要完整。

父子块检索可以缓解这一问题。

![图 5-1-07：使用子块完成精确召回，使用父块补全上下文](svg/5-1-07.svg)

*图 5-1-07：使用子块完成精确召回，使用父块补全上下文*

工程上，可以为每一个子块保存对应父块的 ID。

```json
{
  "chunk_id": "child_002",
  "parent_id": "parent_001",
  "content": "课程退费申请条件……",
  "metadata": {
    "document_id": "refund_policy",
    "version": "2026.12",
    "department": "sales",
    "section": "退费申请条件"
  }
}
```

当系统检索到 `child_002` 后，可以根据 `parent_id` 获取父块，再根据上下文预算决定是否补充相邻段落。

此外，上下文构建还需要考虑：

- 相似内容去重。
- 多文档证据整合。
- 文档版本与时间有效性。
- 引用位置与来源标识。
- Context Window（上下文窗口）限制。
- 证据之间是否存在冲突。

不是将越多内容塞给模型越好，而是将最有价值、最相关且具有可靠来源的内容交给模型。

### 1.9 Metadata 元数据与权限过滤

一个企业级知识库，不应该只有文本和向量。

还需要保存能够描述知识业务属性的 Metadata（元数据）。

| 字段           | 作用      |
| ------------ | ------- |
| document_id  | 文档唯一标识  |
| source       | 文档来源    |
| department   | 所属部门    |
| tenant_id    | 所属企业或租户 |
| access_level | 可访问权限   |
| version      | 文档版本    |
| effective_at | 生效时间    |
| expires_at   | 失效时间    |
| product_id   | 关联业务产品  |
| parent_id    | 父知识块标识  |

如果一个销售人员询问当前的退款政策，系统应当限制在该用户有权访问、当前有效的政策范围内进行检索。

权限条件必须来自可信的认证和授权系统，而不能由模型自行生成。

这一区别非常重要。RAG 不会自动解决企业的数据权限问题，权限过滤必须作为检索系统本身的约束。

### 1.10 GraphRAG 与 Agentic RAG

随着业务场景逐渐复杂，传统文档检索架构可能无法充分满足需求。

#### GraphRAG（图结构增强检索）

GraphRAG 是一类结合图结构与检索生成的方法，通常可以利用实体、关系、图社区或者相关文本证据增强回答能力。

例如，一个销售订单涉及：

- 客户。
- 销售人员。
- 产品。
- 合同。
- 发票。
- 回款记录。

如果问题是“这个客户的哪些合同尚未完成回款”，仅依赖文档相似度检索可能不够准确。

此时可以考虑使用图关系查询、企业 Ontology 或结构化业务查询，再结合文档知识生成答案。

#### Agentic RAG（智能体驱动的检索增强生成）

传统 RAG 的检索路径往往由工程人员预先定义。而 Agentic RAG 可以让模型根据问题和中间结果，判断后续需要检索哪些知识、是否需要补充证据以及何时停止检索。

**传统 RAG**

固定检索流程，成本与延迟相对可控。

**Agentic RAG**

根据中间证据动态决定下一步检索。

![图 5-1-08a：传统固定 RAG](svg/5-1-08a.svg)

![图 5-1-08b：Agentic RAG](svg/5-1-08b.svg)

*图 5-1-08：固定 RAG 与智能体驱动 RAG 的执行方式对比*

| 架构              | 建议使用场景         |
| --------------- | -------------- |
| Basic RAG       | 基础文档问答         |
| Hybrid RAG      | 产品、制度与专业知识库    |
| GraphRAG        | 实体关系、跨文档分析     |
| Agentic RAG     | 多步骤、开放式知识调查    |
| RAG + SQL / API | 文档知识与实时业务数据相结合 |

这些技术并不存在严格的升级关系。对于简单问题，Basic RAG 就可能满足需求。

### 1.11 RAG 的评估体系与拒答机制

RAG 系统不能只通过人工体验几个问题，就判断系统是否能够上线。

我更倾向于将评估拆分为检索、生成和系统三个层面。

| 评估层面 | 指标                 | 主要判断内容        |
| ---- | ------------------ | ------------- |
| 检索   | Recall@K          | 正确证据是否被召回     |
| 检索   | Precision@K       | 召回结果中相关内容的比例  |
| 检索   | MRR                | 首个相关结果是否靠前    |
| 检索   | NDCG               | 整体排序质量        |
| 生成   | Faithfulness       | 答案是否忠于原始证据    |
| 生成   | Answer Correctness | 最终回答是否正确      |
| 生成   | Citation Accuracy  | 引用是否支持对应结论    |
| 生成   | Refusal Accuracy   | 无法回答的问题是否正确拒答 |
| 系统   | P95 Latency        | 较慢请求的响应时间     |
| 系统   | Cost per Query     | 每次问答的运行成本     |

其中：

$$
\operatorname{Recall@K}= \frac{\text{前 K 个结果中的相关文档数}} {\text{全部已标注的相关文档数}}
$$

$$
\operatorname{Precision@K}= \frac{\text{前 K 个结果中的相关文档数}}{K}
$$

### RAG 检索指标演示

> 请在离线交互版 [FDE-05-P1.html#tool-rag-eval](./FDE-05-P1.html#tool-rag-eval) 中切换 Top-3 / Top-5 / Top-10 体验 Recall@K 与 Precision@K 变化。

#### 如何定位 RAG 系统的 Bad Case？

| 实际问题       | 优先排查                |
| ---------- | ------------------- |
| 找不到应该存在的知识 | 文档覆盖、切分、召回          |
| 查询结果与问题不相关 | Embedding、查询改写、混合检索 |
| 正确文档排名过低   | 检索融合、Reranker       |
| 找对文档却回答错误  | 上下文构建、生成模型          |
| 使用已经失效的政策  | 版本与时间过滤             |
| 泄露其他部门的资料  | 权限过滤                |
| 没有证据却生成答案  | 证据约束、拒答机制           |

拒答机制也不应该仅依赖一个固定的向量相似度阈值。

更可靠的做法是结合检索相关性、证据完整性、业务规则和实际评测，判断当前系统是否具备回答问题的充分条件。

### 1.12 RAG 的工程实现

下面通过一段 Python 风格的伪代码，组织前面研究过的技术。

```python
def rag_pipeline(question, user_context):

    # 1. 根据历史会话改写查询
    query = rewrite_query(
        question,
        user_context.history
    )

    # 2. 获取可信的权限及版本条件
    filters = build_access_filters(
        principal=user_context.principal
    )

    # 3. 多路检索
    dense_results = vector_search(
        query=query,
        filters=filters,
        top_k=30
    )

    keyword_results = bm25_search(
        query=query,
        filters=filters,
        top_k=30
    )

    # 4. 结果融合与去重
    candidates = reciprocal_rank_fusion(
        dense_results,
        keyword_results
    )

    # 5. 重排序
    ranked_documents = rerank(
        query=query,
        documents=candidates
    )

    # 6. 父块扩展及上下文构建
    evidence = build_context(
        ranked_documents[:5],
        filters=filters,
        token_budget=6000
    )

    # 7. 证据充分性检查
    if not sufficient_evidence(question, evidence):
        return {
            "answer": "当前知识库没有足够的有效证据。",
            "status": "insufficient_evidence"
        }

    # 8. 基于证据生成答案
    return generate_with_citations(
        question=question,
        evidence=evidence
    )
```

这是一套参考流程，其中的召回数量、上下文预算和各个组件需要根据真实业务数据进行调整。

### 1.13 RAG 与企业知识库、Ontology 的关系

最后，我希望将 RAG 与第四篇研究的数据治理、本体建模进行关联。

| 技术        | 核心职责            |
| --------- | --------------- |
| 企业知识库     | 存储企业知识及相关元数据    |
| RAG       | 检索知识并辅助模型生成     |
| 知识图谱      | 表达实体之间的关系       |
| Ontology  | 定义业务对象、关系、规则与语义 |
| SQL / API | 获取实时、精确的业务数据    |

![图 5-1-09：RAG 与企业业务语义、实时数据查询的关系](svg/5-1-09.svg)

*图 5-1-09：RAG 与企业业务语义、实时数据查询的关系*

当 AI 需要回答企业制度时，RAG 可能是合适的选择。

当 AI 需要查询客户实际支付了多少钱时，更适合调用业务 API 或查询数据库。

当 AI 需要理解客户、合同、订单和回款之间的关系时，本体建模与语义查询能够提供更清晰的业务语义基础。

**企业知识、业务事实和业务语义，应当分别采用合适的技术来组织，而不是全部放进向量数据库。**

## 第 2 章：Function Calling——函数调用

### 2.1 从知识问答到业务执行

RAG 解决的是 AI 如何获取知识的问题，但企业应用中还有大量任务不能仅通过知识检索完成。

例如：

- 查询某个客户的历史订单。
- 查询某门课程是否还有剩余名额。
- 创建一条销售跟进记录。
- 计算某个订单的优惠金额。
- 发起退款申请。
- 预约一场试听课程。

这些任务不仅要求 AI 理解业务，还要求 AI 能够调用真实的企业系统。

Function Calling（函数调用）的出现，使大语言模型能够将自然语言中的任务需求，转换为结构化的工具调用请求。

![图 5-1-10：普通模型问答与具备工具调用能力的应用对比](svg/5-1-10.svg)

*图 5-1-10：普通模型问答与具备工具调用能力的应用对比*

Function Calling 最重要的一点是：

**大模型负责选择工具和生成调用参数，真正执行函数的是外部应用程序或运行环境。**

模型不会因为知道了某个 API 的地址，就自动获得操作企业系统的权限。

### 2.2 Function Calling 的运行机制

一次完整的函数调用通常包含以下过程：

![图 5-1-11：Function Calling 的完整调用时序](svg/5-1-11.svg)

*图 5-1-11：Function Calling 的完整调用时序*

从工程角度看，这是一次模型与应用程序之间的多轮交互，而不是一次简单的函数执行。

> 参考来源：[OpenAI API · Function Calling 官方文档](https://developers.openai.com/api/docs/guides/function-calling)

其中涉及三个重要角色：

| 角色                    | 职责                    |
| --------------------- | --------------------- |
| LLM                   | 理解需求、选择工具、生成参数、解释结果   |
| Application / Runtime | 参数校验、权限判断、执行工具、管理调用状态 |
| Business System       | 实际执行企业业务逻辑            |

### 2.3 Tool Definition 与 JSON Schema

如果需要让模型调用一个业务接口，首先必须告诉模型：

- 工具叫什么名字？
- 工具可以解决什么问题？
- 需要传入哪些参数？
- 参数是什么类型？
- 哪些参数必须提供？
- 工具返回什么结果？

下面以查询订单为例，定义一个适用于 OpenAI Responses API 风格的函数工具。

```json
{
  "type": "function",
  "name": "get_order",
  "description": "根据订单编号查询当前用户有权访问的订单状态",
  "parameters": {
    "type": "object",
    "properties": {
      "order_id": {
        "type": "string",
        "description": "企业系统中的订单唯一编号"
      }
    },
    "required": ["order_id"],
    "additionalProperties": false
  },
  "strict": true
}
```

其中 JSON Schema 的作用，是定义模型生成参数时应遵循的数据结构。

部分模型服务提供严格结构化输出机制。例如 OpenAI 的严格工具参数模式，对必填字段及额外属性都有明确的 Schema 约束。

> 参考来源：[OpenAI API · Function Calling 官方文档](https://developers.openai.com/api/docs/guides/function-calling)

但是，结构正确并不意味着业务正确。

模型可能生成一个格式正确、实际上不存在的订单编号，也可能尝试查询不属于当前用户的订单。

因此需要区分三种校验。

| 校验类型 | 示例                |
| ---- | ----------------- |
| 结构校验 | order_id 必须是字符串   |
| 业务校验 | order_id 必须对应真实订单 |
| 权限校验 | 当前用户有权访问该订单       |

后两种校验必须由业务系统或者可信的执行层完成。

### 2.4 如何设计一个高质量的 Tool？

我认为在工具设计过程中，一个非常重要的问题是工具的业务语义，而不是简单地将企业所有 API 原封不动地暴露给模型。

例如，某个 CRM 系统存在以下接口：

```text
GET  /api/v1/entity/query
POST /api/v1/entity/update
POST /api/v1/entity/create
```

从普通软件开发角度来看，这些接口可能没有问题。但对于 AI 应用而言，其业务语义过于宽泛。

经过重新设计之后，可以形成：

```text
get_customer_profile
get_customer_order_history
get_customer_followup_history
create_followup_record
get_available_trial_slots
create_trial_booking
```

这样能够降低模型的工具选择难度，也更容易控制单个工具的权限。

#### Tool 的粒度选择

![图 5-1-12：工具封装的业务粒度对比](svg/5-1-12.svg)

*图 5-1-12：工具封装的业务粒度对比*

一个高质量的 Tool 通常具备以下特征：

- 名称具有明确的业务语义。
- 参数能够被模型正确理解。
- 输入与输出结构相对稳定。
- 功能边界清晰。
- 权限可独立控制。
- 异常结果能够被上层应用识别。
- 不需要模型理解大量底层技术细节。

### 2.5 参数校验与结构化输出

可以使用 Pydantic 等工具，对模型生成的参数进行运行时校验。

```python
from pydantic import BaseModel, Field, ConfigDict


class GetOrderInput(BaseModel):

    model_config = ConfigDict(extra="forbid")

    order_id: str = Field(
        min_length=1,
        description="企业订单唯一编号"
    )


class GetOrderOutput(BaseModel):

    order_id: str
    status: str
    amount: float
    currency: str
```

执行层可以进一步设计为：

```python
def execute_get_order(arguments, principal):

    # 数据结构校验
    params = GetOrderInput.model_validate(arguments)

    # 查询当前用户有权访问的订单
    order = order_repository.find_authorized(
        order_id=params.order_id,
        principal=principal
    )

    if order is None:
        raise OrderNotAvailableError()

    # 输出结构校验
    return GetOrderOutput.model_validate(order)
```

这里的 `principal` 应来自应用认证上下文，而不是模型生成的参数。

如此一来，模型可以决定查询哪个订单，但不能决定自己具有哪个用户的身份。

### 2.6 单次调用、并行调用与连续调用

Function Calling 并不局限于一次模型调用对应一个工具。

在实际应用中，可以根据任务之间的依赖关系，采用不同的执行方式。

![图 5-1-13：三种典型的函数调用执行模式](svg/5-1-13.svg)

*图 5-1-13：三种典型的函数调用执行模式*

| 调用模式 | 适用场景          | 注意事项          |
| ---- | ------------- | ------------- |
| 单次调用 | 查询订单、计算价格     | 简单直接          |
| 并行调用 | 同时查询多个独立业务系统  | 并发限制、部分失败处理   |
| 连续调用 | 后一工具依赖前一工具的结果 | 状态传递、依赖管理     |
| 循环调用 | 根据中间结果继续寻找信息  | 设置最大调用次数和终止条件 |

单纯的 Function Calling 负责提出工具调用请求。当系统需要管理复杂的调用路径、条件分支和任务状态时，就逐渐涉及后面要研究的 Workflow 与 Agent。

### 2.7 工具异常、超时、重试与幂等性

企业业务系统并不能保证每一次工具调用都成功。

因此，在 Tool 执行层需要考虑常见异常。

| 异常情况   | 建议处理方式             |
| ------ | ------------------ |
| 参数缺失   | 返回结构化参数错误，必要时向用户询问 |
| 数据不存在  | 返回明确的业务结果          |
| 权限不足   | 拒绝执行，不暴露敏感信息       |
| 网络超时   | 根据操作性质判断能否重试       |
| 服务限流   | 退避等待、并发限制          |
| 部分调用失败 | 保留成功结果并标记失败项       |
| 重复写入   | 使用幂等键或业务唯一约束       |
| 高风险操作  | 在执行之前进行授权及人工确认     |

例如，创建课程预约属于具有业务副作用的操作。

假设模型调用工具之后没有收到响应，它并不能直接判断预约是否已经成功。

如果不加判断地重新执行，可能造成重复预约。

因此，具有写入行为的工具应该考虑 Idempotency Key（幂等键），以及能够确认原始请求执行状态的机制。

```json
{
  "customer_id": "C10086",
  "course_id": "COURSE001",
  "slot_id": "SLOT2026122801",
  "idempotency_key": "booking_request_0001"
}
```

在真实系统中，幂等键需要由可信的应用执行层生成并维护，不能完全依赖模型在每次调用时自行构造。

### 2.8 工具权限与安全控制

从业务影响角度，可以对工具进行简单分类。

| 类型    | 工具示例        | 控制方式        |
| ----- | ----------- | ----------- |
| 只读查询  | 查询公开课程信息    | 常规授权        |
| 敏感查询  | 查询客户合同、联系方式 | 行级权限、数据脱敏   |
| 普通写入  | 创建销售跟进记录    | 写入授权、操作审计   |
| 重要写入  | 提交订单、预约课程   | 参数确认、幂等控制   |
| 高风险操作 | 发起退款、修改财务记录 | 专门审批、业务规则校验 |

![图 5-1-14：模型工具请求与企业业务执行之间的安全边界](svg/5-1-14.svg)

*图 5-1-14：模型工具请求与企业业务执行之间的安全边界*

一个 Tool 是否能够被模型发现，与它是否能够被当前用户执行，是两个不同的问题。

同时，工具返回的文本也应该被视为外部输入，而不是能够覆盖系统权限和安全规则的指令。

### 2.9 如何将普通 REST API 封装为 Tool

假设一个企业已有如下订单查询接口：

```http
GET /api/v1/orders/{order_id}
```

它返回：

```json
{
  "order_id": "ORD001",
  "status": "shipped",
  "amount": 299,
  "currency": "CNY"
}
```

可以在 AI 应用中将其封装为一个 Python 函数。

```python
import httpx


async def get_order(order_id: str, access_token: str):

    async with httpx.AsyncClient(
        base_url="https://api.example.com",
        timeout=5.0
    ) as client:

        response = await client.get(
            f"/api/v1/orders/{order_id}",
            headers={
                "Authorization": f"Bearer {access_token}"
            }
        )

        response.raise_for_status()

        return response.json()
```

其中 `access_token` 应当由执行层根据用户身份注入，不应作为可由模型自由填写的工具参数。

再通过工具注册表管理这些函数。

```python
TOOL_REGISTRY = {
    "get_order": get_order,
    "get_inventory": get_inventory,
    "create_followup": create_followup
}
```

理论上的执行逻辑如下：

```python
async def execute_tool(call, principal):

    tool_name = call.name

    if tool_name not in TOOL_REGISTRY:
        raise ToolNotAllowedError()

    check_permission(principal, tool_name)

    arguments = validate_tool_arguments(call)

    execution_context = build_context(principal)

    return await dispatch_tool(
        tool_name,
        arguments,
        execution_context
    )
```

通过这种方式，企业已有的业务接口就能够转化为模型可以使用的工具。

但是，如果我开发了多个 AI 应用，每一个应用都需要对这些企业接口重新定义、注册和维护，那么又会产生新的问题。

**企业业务能力能否通过一种标准化的方式，被多个 AI 应用共同使用？**

这就是接下来需要研究 MCP 的原因。

## 第 3 章：MCP——模型上下文协议

### 3.1 为什么会出现 MCP？

在没有统一接入协议的情况下，不同的 AI 应用往往需要分别实现工具集成。

例如，我开发了三个 AI 应用：

- 智能销售助手。
- 企业经营分析 Agent。
- 智能客服系统。

这三个应用都需要访问 CRM、企业知识库和订单系统。

如果每个应用都独立进行接口适配，就会产生大量重复集成工作。

![图 5-1-15：传统独立集成与 MCP 标准化接入的对比](svg/5-1-15.svg)

*图 5-1-15：传统独立集成与 MCP 标准化接入的对比*

MCP（Model Context Protocol，模型上下文协议）的价值，在于为 AI 应用与外部工具、资源之间建立相对统一的通信和能力描述方式。

这里可以类比 USB-C。

USB-C 并没有创造显示器、硬盘或者手机，但它能够通过标准接口连接支持相应协议的不同设备。

MCP 也没有创造企业的 CRM、ERP 或数据库，而是提供 AI 应用接入这些外部能力的标准方式。

### 3.2 MCP Host、Client 与 Server

MCP 的基本架构涉及三个重要角色。

| 角色         | 核心职责                     |
| ---------- | ------------------------ |
| MCP Host   | 承载模型交互、任务执行及用户界面的应用      |
| MCP Client | 负责与特定 MCP Server 建立连接并通信 |
| MCP Server | 暴露外部工具、资源和提示词模板等能力       |

![图 5-1-16：MCP Host、Client、Server 的基本架构](svg/5-1-16.svg)

*图 5-1-16：MCP Host、Client、Server 的基本架构*

一个重要的理解是：MCP Server 并不一定需要包含大语言模型。

例如，一个 CRM MCP Server 可以只是普通的 Python 或 TypeScript 服务，它负责接受标准协议请求，并访问 CRM 系统。

模型理解、任务规划、工具选择等行为，通常由 Host 中的模型与运行层承担。

### 3.3 Tools、Resources 与 Prompts

MCP Server 可以暴露三类核心能力：Tools、Resources 和 Prompts。

> 参考来源：[Model Context Protocol · 官方协议规范](https://modelcontextprotocol.io/specification/2025-03-26/basic/index)

#### Tools：可执行的工具

用于查询数据、调用业务逻辑或执行具体操作。

```text
get_customer
get_order
query_inventory
create_booking
create_followup_record
```

#### Resources：可读取的资源

用于向 AI 应用提供上下文，例如：

```text
crm://customer/10086/profile
catalog://courses/python
policy://refund/latest
file://knowledge/product-manual.md
```

#### Prompts：可复用的提示词模板

用于提供结构化的人机交互模板，例如：

```text
customer_analysis(customer_id)
summarize_sales_record(record_id)
generate_followup_report(date)
```

**Tools**

可执行能力

查询订单

创建预约

写入记录

**Resources**

可读取上下文

企业文档

课程目录

业务数据

**Prompts**

交互模板

分析模板

报告模板

提示词模板

| 能力        | 典型使用方式     |
| --------- | ---------- |
| Tools     | 调用并获取执行结果  |
| Resources | 发现并读取资源内容  |
| Prompts   | 获取并使用提示词模板 |

这三种能力并不是每个 MCP Server 都必须同时实现的。

对于一个只负责查询订单的 MCP Server，仅提供 Tools 也完全合理。

### 3.4 MCP 的通信机制

MCP 在协议层使用 JSON-RPC 进行消息表达，并包含连接初始化、能力协商及相应服务能力的调用机制。

下面以一个典型的会话式 MCP 交互流程为例。

![图 5-1-17：典型会话式 MCP 的初始化、发现与工具调用流程；具体生命周期取决于协商的协议版本。](svg/5-1-17.svg)

*图 5-1-17：典型会话式 MCP 的初始化、发现与工具调用流程；具体生命周期取决于协商的协议版本。*

工具发现让 Client 可以获得 Server 当前提供的工具名称、描述与参数定义。

例如，一个简化的工具调用请求：

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "tools/call",
  "params": {
    "name": "get_order",
    "arguments": {
      "order_id": "ORD001"
    }
  }
}
```

MCP Server 接收到请求后，执行对应的业务逻辑，并返回协议定义的执行结果。

### 3.5 stdio 与 Streamable HTTP

MCP 的传输机制与业务能力定义是两个不同的层面。

一个业务 Tool 可以通过本地进程通信暴露，也可以通过网络服务暴露。

![图 5-1-18：stdio 与 Streamable HTTP 的部署形态对比](svg/5-1-18.svg)

*图 5-1-18：stdio 与 Streamable HTTP 的部署形态对比*

| 维度    | stdio                  | Streamable HTTP |
| ----- | ---------------------- | --------------- |
| 连接方式  | 标准输入与标准输出              | HTTP 网络请求       |
| 服务形态  | 通常由 Host 启动子进程         | 独立运行的网络服务       |
| 典型场景  | 本地开发、文件处理、Coding Agent | 企业共享服务、远程部署     |
| 权限管理  | 本地进程与操作系统权限            | 网络认证、用户授权、服务权限  |
| 部署复杂度 | 较低                     | 相对较高            |

需要区分 Streamable HTTP 与早期的 HTTP+SSE 传输。

较新的 Streamable HTTP 传输已经替代早期 HTTP+SSE 传输方案，但它本身仍可以使用 SSE 实现流式通信。

> 参考来源：[Model Context Protocol · 官方协议规范](https://modelcontextprotocol.io/specification/2025-03-26/basic/index)

对于新的远程 MCP 服务，应根据已选 MCP SDK 和客户端所支持的协议版本选择传输方式。

另外，在 stdio 模式中，不应该将普通调试日志写入 stdout，因为 stdout 用于协议消息传输。调试日志可以写入 stderr。

> 参考来源：[Model Context Protocol · 官方协议规范](https://modelcontextprotocol.io/specification/2025-03-26/basic/index)

### 3.6 什么情况下应该封装 MCP？

在实际开发过程中，我不认为所有 API 都应该被封装为 MCP。

首先需要判断它是否值得被标准化接入和复用。

| 企业能力                  | 建议封装方式              |
| --------------------- | ------------------- |
| 单个应用内部的简单函数           | 普通 Function Calling |
| 多个 Agent 需要调用的 CRM 接口 | MCP Tool            |
| 多个应用共享的企业知识检索服务       | MCP Tool            |
| 需要按 URI 读取的产品资料       | MCP Resource        |
| 可以被复用的交互模板            | MCP Prompt          |
| 稳定的复杂业务计算             | 独立服务，必要时通过 MCP 暴露   |
| 低延迟、高频率的核心交易链路        | 优先使用原生 API 或服务调用    |
| 必须固定顺序执行的业务过程         | Workflow，必要时调用 MCP  |
| 企业的业务经验与操作 SOP        | Skills              |

### 企业能力封装选型演示

> 请在离线交互版 [FDE-05-P1.html#tool-mcp-select](./FDE-05-P1.html#tool-mcp-select) 中切换 5 类企业业务场景查看推荐封装方案。

归纳下来，判断一个业务接口是否值得封装 MCP，可以考虑五个维度：

1. 是否具有明确且稳定的业务语义？
2. 是否存在多个 AI 应用复用的需求？
3. 是否需要独立部署与版本维护？
4. 是否能够定义可靠的输入与输出契约？
5. 是否具备相应的认证、授权及业务安全机制？

如果只是一个应用内部的计算函数，没有必要为了使用 MCP 而增加额外复杂度。

### 3.7 MCP Server 实战：封装企业订单查询能力

下面通过一个完整的小型示例，理解如何从零开发 MCP Server。

这里采用 Python，并使用具备 Streamable HTTP 支持的 MCP Python SDK 1.x API 风格。选择这一版本是为了将示例集中在基础封装机制上，而不是展开 SDK 迁移问题。

#### 第一步：创建项目

```bash
mkdir enterprise-mcp
cd enterprise-mcp

uv init
uv add "mcp[cli]>=1.9,<2" httpx
```

项目目录如下：

```text
enterprise-mcp/
├── server.py
├── pyproject.toml
├── uv.lock
└── README.md
```

#### 第二步：编写 MCP Server

先使用模拟数据，避免依赖真实企业系统及其认证服务。

```python
import os
from mcp.server.fastmcp import FastMCP


mcp = FastMCP(
    "enterprise-order-service",
    host="127.0.0.1",
    port=8000
)


ORDERS = {
    "ORD001": {
        "order_id": "ORD001",
        "status": "shipped",
        "amount": 299,
        "currency": "CNY"
    },
    "ORD002": {
        "order_id": "ORD002",
        "status": "pending",
        "amount": 499,
        "currency": "CNY"
    }
}


@mcp.tool()
def get_order(order_id: str) -> dict:
    """根据订单编号查询模拟订单的状态及金额。"""

    order = ORDERS.get(order_id)

    if order is None:
        return {
            "found": False,
            "message": "订单不存在"
        }

    return {
        "found": True,
        "order": order
    }


@mcp.resource("policy://order/status")
def order_status_policy() -> str:
    """读取订单状态说明。"""

    return (
        "pending：等待处理；"
        "shipped：已发货；"
        "completed：已完成。"
    )


@mcp.prompt()
def analyze_order(order_id: str) -> str:
    """生成订单分析任务的提示词。"""

    return (
        f"请查询订单 {order_id}，"
        "说明其当前业务状态。"
        "只能根据实际查询结果回答。"
    )


if __name__ == "__main__":

    transport = os.getenv(
        "MCP_TRANSPORT",
        "stdio"
    )

    mcp.run(transport=transport)
```

在这段代码中，分别实现了 MCP Server 的三类能力。

| 代码                | MCP 能力  |
| ----------------- | ------- |
| `@mcp.tool()`     | 暴露业务工具  |
| `@mcp.resource()` | 暴露上下文资源 |
| `@mcp.prompt()`   | 暴露提示词模板 |

FastMCP 会依据函数签名和类型信息生成相应的工具描述，开发者不需要手动编写所有底层 JSON-RPC 处理逻辑。

#### 第三步：使用 MCP Inspector 进行测试

可以通过 MCP SDK 的开发命令启动 MCP Inspector（调试与测试工具）。

```bash
uv run mcp dev server.py
```

在 Inspector 中，可以测试：

- Tools 列表是否正确。
- 输入参数 Schema 是否正确。
- 工具能否正常执行。
- Resources 能否正常读取。
- Prompts 是否能够获取。
- 异常输入能否得到合理的处理。

MCP Inspector 也可以独立使用，支持工具发现、工具调用及资源、提示词等协议交互的调试。

> 参考来源：[Model Context Protocol · 官方协议规范](https://modelcontextprotocol.io/specification/2025-03-26/basic/index)

#### MCP 工具调试（教学模拟界面）

> 请在离线交互版 [FDE-05-P1.html#tool-mcp-debug](./FDE-05-P1.html#tool-mcp-debug) 中输入 `ORD001` / `ORD002` / `ORD999` 模拟运行 `get_order`。

#### 第四步：以 stdio 方式接入 AI 应用

对于支持相应配置形式的 MCP Host，可以参考以下配置。

```json
{
  "mcpServers": {
    "enterprise-order-service": {
      "command": "uv",
      "args": [
        "--directory",
        "/absolute/path/enterprise-mcp",
        "run",
        "server.py"
      ]
    }
  }
}
```

实际的配置文件路径和字段，需要根据所使用的 AI 应用或 Harness 的配置规范进行调整。

此时 Host 可以通过 MCP Client 连接这个本地 Server，发现 `get_order` 工具，并根据用户任务调用它。

#### 第五步：以 HTTP 方式运行

```bash
MCP_TRANSPORT=streamable-http uv run server.py
```

在上述示例的配置下，服务使用本地地址：

```text
http://127.0.0.1:8000/mcp
```

可以使用支持 Streamable HTTP 的 MCP Client 或 Inspector 连接并测试。

这里绑定的是本机回环地址，适合开发测试。正式部署到企业网络之前，还需要完成认证、权限、TLS、安全配置和业务访问控制。

### 3.8 如何将企业 REST API 封装为 MCP

前面的代码使用模拟数据，实际企业项目中的 MCP Server 更可能承担 Adapter（适配器）的角色。

![图 5-1-19：通过 MCP Adapter 接入企业既有业务系统](svg/5-1-19.svg)

*图 5-1-19：通过 MCP Adapter 接入企业既有业务系统*

假设企业已有一个订单接口：

```http
GET /api/v1/orders/{order_id}
```

可以将模拟数据查询模块替换为类似下面的 API 适配代码。

```python
import os
import httpx


API_BASE_URL = os.environ["CRM_API_BASE_URL"]
CRM_API_TOKEN = os.environ["CRM_API_TOKEN"]


@mcp.tool()
async def get_order(order_id: str) -> dict:
    """查询已授权业务范围内的订单信息。"""

    async with httpx.AsyncClient(
        base_url=API_BASE_URL,
        timeout=5.0,
        headers={
            "Authorization": f"Bearer {CRM_API_TOKEN}"
        }
    ) as client:

        response = await client.get(
            f"/api/v1/orders/{order_id}"
        )

        if response.status_code == 404:
            return {
                "found": False,
                "message": "订单不可用"
            }

        response.raise_for_status()

        data = response.json()

        return {
            "found": True,
            "order": {
                "order_id": data["order_id"],
                "status": data["status"]
            }
        }
```

这个例子展示的是单一服务身份下的接口适配机制。

如果要用于多用户的企业应用，不能简单地通过一个共享高权限 Token 为所有用户提供服务，而需要将用户身份、授权范围与企业接口访问权限正确关联起来。

#### REST API 与数据库封装方式的区别

| 数据来源         | 推荐封装方式                  |
| ------------ | ----------------------- |
| 企业 REST API  | 使用适配函数映射参数与返回值          |
| 固定数据库查询      | 定义明确的只读查询工具             |
| 企业文件系统       | URI Resource 或受限读取 Tool |
| 内部计算服务       | 使用业务输入输出进行封装            |
| 复杂业务系统       | 优先调用企业已有服务层             |
| 具有实时交易副作用的系统 | 严格授权、审批、幂等及审计           |

对于数据库，通常不应该直接提供一个可以执行任意 SQL 的高权限 MCP Tool。

更稳妥的方式是：

```text
get_customer_orders(customer_id)

get_monthly_revenue(year, month)

get_course_availability(course_id)
```

通过明确的业务查询参数，限制模型能够访问的数据和操作范围。

### 3.9 如何利用 AI 快速封装 MCP

在 AI Coding 的开发环境下，编写 MCP Server 的语法本身已经不是最困难的问题。

真正需要工程人员明确的是：

- 哪些接口值得封装？
- 一项 Tool 应该具备怎样的业务粒度？
- 输入输出如何定义？
- 权限和业务副作用如何控制？
- 最终生成的 MCP Server 是否真的可用？

我会将整个 MCP 封装过程拆分为八个阶段。

![图 5-1-20：利用 AI 快速完成 MCP 封装的八阶段开发流程](svg/5-1-20.svg)

*图 5-1-20：利用 AI 快速完成 MCP 封装的八阶段开发流程*

在拥有一份相对完整的 OpenAPI 文档之后，可以将下面这套任务提示词交给 Coding Agent。

#### MCP 快速封装提示词

```text
你是一名企业 AI 应用开发工程师。请读取提供的 OpenAPI / REST API 文档，完成 MCP Server 封装。

1. 分析接口的业务语义、输入输出与业务副作用。
2. 筛选值得暴露的接口，区分只读与写入操作。
3. 设计清晰的 Tool 名称、描述及参数 Schema。
4. 使用 MCP SDK 实现服务端与 API Adapter。
5. 从可信上下文注入身份与凭据。
6. 实现参数校验、权限校验、超时与异常处理。
7. 对高风险写操作设计人工审批及授权机制。
8. 生成单元测试、接口测试和协议测试。
9. 提供两种传输方式的部署说明，并锁定 SDK 版本。
10. 输出源码、工具清单、测试结果、README 与部署配置。

未验证的真实接口必须明确标记，不得伪造测试结果。
```

进一步来说，这套封装方法本身也可以沉淀为一个 MCP 开发 Skill。

后续每次遇到新的企业接口时，可以复用这一 Skill，辅助完成接口分析、代码生成、测试与部署。

### 3.10 MCP 的认证、权限与生产部署

在个人开发环境中，一个简单的 MCP Server 可以直接运行起来。

但是，从本地开发过渡到多用户的企业生产环境时，需要解决以下问题：

| 工程问题 | 核心要求             |
| ---- | ---------------- |
| 身份认证 | 确认调用者身份          |
| 用户授权 | 判断调用者可以执行哪些 Tool |
| 数据权限 | 判断能够访问哪些业务对象     |
| 凭据管理 | 防止密钥进入模型上下文及日志   |
| 租户隔离 | 避免不同客户之间的数据泄露    |
| 流量限制 | 控制异常频率及资源消耗      |
| 版本管理 | 避免工具变更破坏已有调用者    |
| 监控审计 | 记录调用状态与重要业务操作    |
| 服务安全 | TLS、网络访问控制、安全检查  |

在较大规模的企业应用中，也可以考虑使用 MCP Gateway（MCP 网关）统一管理多个服务端的接入。

![图 5-1-21：企业 MCP 网关及共享能力体系（参考架构，并非 MCP 协议的必选组件）](svg/5-1-21.svg)

*图 5-1-21：企业 MCP 网关及共享能力体系（参考架构，并非 MCP 协议的必选组件）*

网关主要提供集中管理能力，但不能替代企业各个业务系统内部的权限校验。

如果企业目前只有一个 MCP Server 和一个内部 AI 应用，也没有必要过早引入 MCP Gateway。

### 3.11 MCP、Function Calling 与 Skills 的关系

这三个概念非常容易被混淆，因此有必要在第一部分的最后进行一次比较。

| 对比维度     | Function Calling | MCP            | Skills         |
| -------- | ---------------- | -------------- | -------------- |
| 核心定位     | 模型工具调用机制         | 外部能力接入协议       | 可复用任务能力        |
| 解决问题     | 如何调用函数           | 如何标准化接入工具与资源   | 如何完成一类任务       |
| 主要内容     | 工具定义、调用参数        | 协议、服务、能力描述     | 指令、规则、脚本、资料、模板 |
| 是否必须独立部署 | 否                | 否，可以本地运行       | 否              |
| 典型产物     | Tool Definition  | MCP Server     | SKILL.md 及相关资源 |
| 典型示例     | 查询客户函数           | CRM MCP Server | 客户分析 Skill     |

![图 5-1-22：Function Calling、MCP 与 Skills 的典型组合关系](svg/5-1-22.svg)

*图 5-1-22：Function Calling、MCP 与 Skills 的典型组合关系*

例如，当用户提出：

> 帮我分析这位客户的销售意向，并生成下一次跟进建议。

系统可以采用这样的执行方式：

1. Agent 加载客户分析 Skill，获得分析方法与判断标准。
2. 模型根据任务选择客户查询工具。
3. Host 将模型的工具调用请求转化为 MCP 请求。
4. CRM MCP Server 查询实际客户信息。
5. MCP Client 将结果返回给 Host。
6. 模型结合 Skill 中的规则与真实业务数据完成分析。
7. 如果需要将结果写入 CRM，再进行授权并执行相应工具。

在这个过程中：

**Skills 解决的是怎么做事，Function Calling 解决的是怎样提出工具调用请求，MCP 解决的是如何接入和复用外部能力。**

三者可以同时存在，也可以分别使用。

## 第一部分总结

经过前面三个章节的研究，可以发现，RAG、Function Calling、MCP 并不是三种相互竞争的 AI 应用架构，而是三个不同层面的基础能力。

![图 5-1-23：AI 应用基础能力总结](svg/5-1-23.svg)

*图 5-1-23：AI 应用基础能力总结*

| 技术               | 最需要掌握的能力              |
| ---------------- | --------------------- |
| RAG              | 知识构建、检索优化、上下文组织、评测与拒答 |
| Function Calling | 工具抽象、参数定义、执行机制与安全控制   |
| MCP              | 协议理解、能力封装、服务接入、测试及部署  |

从 FDE 的角度来看，我并不需要为了实现某项企业需求而将所有技术全部使用一遍。

真正需要掌握的是这些技术各自的能力边界，以及它们之间的组合关系。

当一个企业 AI 应用已经能够获取知识、调用工具以及接入外部系统之后，接下来需要解决的问题就是：

**如何将这些独立的能力组织起来，使 AI 能够完成一个完整的业务任务？**

这将进入第二部分的研究。

### 下一部分：AI 任务编排与执行架构

- **第 4 章：Workflow——确定性工作流**
- **第 5 章：Agent——智能体**
- **第 6 章：Workflow 与 Agent 的混合架构**

第二部分将重点研究 DAG、状态机、Agent Loop、ReAct、任务规划、LangGraph，以及确定性流程和动态任务执行之间的架构关系。
