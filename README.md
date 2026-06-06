# V2.3 图谱查询接口与路径质量复核

## 目标

V2.3 在 V2.2 图谱查询模板与可视化能力的基础上，进一步完成：

- source_type 规范化映射并写回 Neo4j；
- 轻量级 Python 查询接口封装；
- 工程问题查询样例输出；
- 路径质量抽样复核；
- 风险候选关系补强分析；
- 面向 V3.0 应用层的查询服务准备。

## 与 V2.2 的区别

相比 V2.2，V2.3 新增了：

1. `source_type_norm` 映射字段；
2. `kg_query_service.py` 查询接口层；
3. 查询接口测试脚本；
4. 路径质量复核样本与质量标签；
5. 风险关系候选生成，不直接写图谱；
6. 工程问题样例导出与流程图。

## 查询接口说明

目录：`api/`

核心接口函数：

- `connect_neo4j()`
- `query_entity(entity_name)`
- `query_relation(relation_cn)`
- `query_by_keyword(keyword)`
- `query_by_priority(priority)`
- `query_by_source_type(source_type_norm)`
- `query_evidence(keyword)`
- `query_pipejacking_crossing()`
- `query_settlement_alarm()`
- `query_grouting_measures()`
- `query_pipeline_protection()`
- `query_standard_constraints()`
- `query_risk_paths()`

接口统一返回：

- head
- relation
- tail
- source_file
- source_type
- priority
- category
- evidence_text
- confidence

## source_type 规范化说明

目录：`config/`、`scripts/`

- 规则文件：`config/source_type_mapping.json`
- 规范化脚本：`scripts/normalize_source_type.py`

映射后写回 Neo4j 关系属性：

- `r.source_type_norm`

当前映射结果：

- CONSTRUCTION_PLAN: 974
- MONITORING_DOCUMENT: 95
- DESIGN_DOCUMENT: 92
- GEOTECHNICAL_REPORT: 9
- UNKNOWN: 196

## 路径质量复核说明

目录：`path_review/`

已输出：

- `path_sample_100.jsonl`
- `path_sample_100.csv`
- `path_quality_distribution.csv`

自动质量标签：

- VALID
- WEAK
- WRONG
- NEED_REVIEW

当前结果：

- VALID: 75
- WEAK: 35
- WRONG: 0
- NEED_REVIEW: 4
- 有效路径率（VALID + WEAK）: 96.49%

## 风险关系候选说明

目录：`reports/`、`query_results/`

当前仅生成候选，不直接写入 Neo4j。

候选关系类型主要包括：

- 监测指标
- 诱发风险
- 影响
- 采用措施
- 报警值
- 存在风险

## 如何运行查询服务

```powershell
$env:NEO4J_PASSWORD="你的密码"
python scripts/test_kg_query_service.py
```

## 如何查看输出结果

- 查询样例：`query_results/engineering_question_examples.json`
- 接口测试：`reports/kg_query_service_test_report.md`
- 路径复核：`reports/path_quality_review_report.md`
- 风险候选：`reports/risk_relation_candidate_report.md`
- 规范化报告：`reports/source_type_normalization_report.md`

## 当前限制

1. `chapter`、`page` 仍为空，待后续补充。
2. 风险关系仍以候选生成和人工复核为主，未自动入图。
3. 部分工程查询虽然命中，但仍有弱路径，需要工程人员抽样确认。
4. `UNKNOWN` 仍有 196 条，说明部分 source_file 无法仅凭文件名完成类型判定。

## 下一步建议

建议进入 V3.0：智能设计/施工知识服务应用层，优先做：

- 工程问题问答接口；
- 风险识别与措施推荐；
- 规范参数约束检索；
- 图谱驱动的设计/施工知识服务。
