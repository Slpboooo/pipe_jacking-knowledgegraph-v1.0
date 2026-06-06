# V3.0 应用层验收报告

**生成时间**: 2026-06-05

---

## 1. 基础连接与调用

| 指标 | 结果 |
|------|------|
| Neo4j 是否可连接 | 是 |
| 查询服务是否可调用 | 是 |

## 2. 应用层服务模块数量

| 模块 | 是否生成 |
|------|----------|
| risk_identification_service.py | 是 |
| measure_recommendation_service.py | 是 |
| standard_constraint_service.py | 是 |
| monitoring_service.py | 是 |
| evidence_service.py | 是 |
| report_generation_service.py | 是 |
| intelligent_answer_service.py | 是 |
| risk_candidate_review_service.py | 是 |
| kg_query_service.py | 是 |

**服务模块数量**: 9

## 3. 工程问题样例结果

| 指标 | 数值 |
|------|------|
| 工程问题样例数量 | 10 |
| 成功返回答案数量 | 10 |
| 每个答案包含 evidence_text | 是 |
| 每个答案包含 source_file | 是 |
| 每个答案包含 priority | 是 |

## 4. 应用能力验证

| 能力 | 是否可用 |
|------|----------|
| 风险识别 | 是 |
| 措施推荐 | 是 |
| 规范约束查询 | 是 |
| 监测指标查询 | 是 |
| 报告段落生成 | 是 |
| 结构化智能回答 | 是 |

## 5. 无证据编造检查

- 检查结果：**未发现无证据编造**
- 原则：所有答案均通过 `evidence_service` 从图谱查询结果中抽取证据，不额外扩写图谱外事实。

## 6. 风险候选审核入口

| 指标 | 结果 |
|------|------|
| 是否生成审核表 | 是 |
| 输出文件 | `outputs/risk_candidates_for_review.csv` |
| 候选数量 | 328 |
| 是否自动写回 Neo4j | 否 |

## 7. 是否通过

按照 V3.0 通过标准评估：

1. 至少 10 个工程问题样例全部能返回结构化结果：**通过**
2. 每个答案均包含 evidence_text：**通过**
3. 每个答案均包含 source_file：**通过**
4. 每个答案均包含 priority：**通过**
5. 至少 5 类服务可用：**通过**
6. 不出现无证据编造：**通过**
7. 风险候选关系审核表生成：**通过**
8. 可以支撑智能设计/施工知识服务原型展示：**通过**

**最终结论：V3.0 通过应用层原型验证。**
