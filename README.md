# V2.2 图谱查询模板与可视化服务

## 目标

V2.2 旨在在 V2.1 Neo4j 试点入库成功基础上，构建：

- 面向工程知识图谱的 Cypher 查询模板；
- 典型工程路径查询模板；
- 图谱统计分析图；
- 主题子图可视化结果；
- 查询分析与来源追溯报告。

## 数据来源

当前图谱基于 V2.1 已导入的 Neo4j 数据库：

- 节点数：2148
- 关系数：1366
- 三元组来源：`V2.0 clean_v3`

## 查询模板说明

目录：`cypher_queries/`

- `engineering_query_templates.cypher`：工程实体、关系、统计查询模板
- `path_query_templates.cypher`：工程路径与扩展路径查询模板

## 查询结果说明

目录：`query_results/`

- 每个查询结果均单独导出为 CSV 和 JSON
- 包含统计类、实体类、路径类、证据类结果
- `query_execution_summary.csv` 汇总全部查询命中情况
- `evidence_sample_50.csv` 提供 50 条可追溯证据样例

## 可视化图说明

目录：`figures/`

已生成：

- `kg_overview_preview.png`
- `subgraph_pipejacking_geology_parameter.png`
- `subgraph_shaft_support_measure.png`
- `subgraph_pipeline_protection_monitoring.png`
- `subgraph_settlement_alarm_control.png`
- `subgraph_standard_design_parameter.png`
- `relation_distribution.png`
- `priority_distribution.png`
- `source_type_distribution.png`
- `top_entities_frequency.png`

## 如何运行查询

```powershell
$env:NEO4J_PASSWORD="你的密码"
python scripts/run_neo4j_queries.py
```

## 如何生成图

```powershell
python scripts/generate_visualizations.py
```

## 当前限制

1. `source_type` 当前全为 `Unknown`。
2. `chapter`、`page` 字段已保留，但源数据尚未补充。
3. 风险关系数量偏少，导致严格风险路径不够丰富。
4. 某些子图需要通过宽松路径查询扩展命中，不能完全依赖严格三跳模式。

## 下一步建议

- 进入 V2.3：图谱查询接口封装（FastAPI / Flask / Neo4j API）
- 或进入 V3.0：面向智能设计/施工应用的问题检索与问答层
