# V2.1 试点入库验收报告

**生成时间**: 2026-06-05

---

## 1. 目录与数据

- V2.1 目录：`v2_1_neo4j_pilot_import/` 已创建。
- 入库数据：已复制 `merged_triples_clean_v3.jsonl` 和 `.csv` 到 `import_data/`。
- 原始 V2.0 文件未修改。

## 2. 字段检查

- 原始字段齐全：`em1Text`、`em2Text`、`label`、`source_file`、`source_unit_id`、`sentText`、`priority_level`、`unit_type`、`extraction_method`、`confidence`。
- 字段映射已完成：
  - `head <- em1Text`
  - `relation <- label`
  - `tail <- em2Text`
  - `evidence_text <- sentText`
  - `priority <- priority_level`
  - `category <- unit_type`
  - `source_type <- source_doc_type`
- `chapter`、`page` 当前为空字符串。

## 3. 入库结果

| 指标 | 数值 |
|------|------|
| 入库三元组数量 | 1366 |
| Neo4j 节点数量 | 2148 |
| Neo4j 关系数量 | 1366 |
| 关系类型数量 | 25 |
| 导入失败数量 | 0 |
| 重复节点名称数量 | 0 |

## 4. 来源追溯字段完整率

- `source_file`：可查询
- `source_unit_id`：可查询
- `evidence_text`：可查询
- `chapter`：字段存在，当前为空
- `page`：字段存在，当前为空

综合判断：**来源追溯字段结构已保留，可支撑试点阶段追溯。**

## 5. 核心查询验证

- 图谱总节点数和关系数：成功
- Top 20 实体查询：成功
- `relation_cn` 分布查询：成功
- `priority` 分布查询：成功
- `source_type` 分布查询：成功
- 包含“顶管”的实体一跳关系：成功
- 包含“工作井”的实体一跳关系：成功
- 包含“地层”的实体一跳关系：成功
- 包含“沉降”的实体一跳关系：成功
- 包含“注浆”的实体一跳关系：成功
- 证据字段返回查询：成功

## 6. 路径查询验证

- “地层—风险—措施”路径：查询可执行，但当前未命中结果
- “周边环境—监测指标—控制措施”路径：查询可执行，但当前未命中结果
- “规范条文—约束参数”类关系：可通过 `relation_cn` 与一跳关系查询支撑

## 7. 图谱预览

已生成局部图谱预览图：

- `figures/neo4j_graph_preview.png`

该图基于 clean_v3 局部 CSV 数据绘制，重点覆盖：
- 顶管
- 地层
- 风险
- 措施
- 监测
- 规范

## 8. 是否通过

按照 V2.1 通过条件评估：

1. 1366 条 clean_v3 三元组成功导入 Neo4j：**通过**
2. 节点数量和关系数量合理：**通过**
3. `relation_cn` 正确保留：**通过**
4. `source_file`、`evidence_text` 等来源字段能够查询：**通过**
5. 至少 10 个核心 Cypher 查询可执行：**通过**
6. 不出现明显重复节点失控问题：**通过**
7. 路径查询具备执行能力：**通过（但部分路径当前未命中结果）**

**最终结论：V2.1 通过 Neo4j 试点入库验收，可进入 V2.2 图谱可视化与查询服务阶段。**
