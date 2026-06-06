# V2.1 Neo4j 试点入库

## 目标

将 V2.0 clean_v3 的 1,366 条高质量三元组导入 Neo4j，验证：
- 入库链路是否通畅；
- 关系属性与来源追溯字段是否可查询；
- 能否支撑后续智能设计/施工模块调用。

## 数据来源

- `import_data/merged_triples_clean_v3.jsonl`
- `import_data/merged_triples_clean_v3.csv`

## 数据模型

节点：
- `(:Entity {name: "实体名称"})`

关系：
- `(:Entity)-[:RELATES_TO]->(:Entity)`

关系属性：
- relation_cn、triple_id、source_unit_id、source_file、source_type、chapter、page、evidence_text、priority、category、extraction_method、confidence

## 如何运行

1. 启动本地 Neo4j（默认 `bolt://localhost:7687`）。
2. 安装依赖：`pip install neo4j`。
3. 运行导入：
   - Windows PowerShell：
     - `$env:NEO4J_PASSWORD="你的密码"; python scripts/import_triples_to_neo4j.py`
   - 或直接修改脚本中的 `NEO4J_PASSWORD`。
4. 查看报告：
   - `reports/neo4j_import_report.md`

## 当前限制

- `chapter`、`page` 字段在 clean_v3 中缺失，当前为空字符串。
- 关系类型使用统一 `RELATES_TO`，具体关系保存在 `relation_cn` 中。
- 若 Neo4j 未启动，导入脚本会连接失败并重试。

## 下一步建议

- 若导入成功，建议进入 V2.2：图谱可视化与查询服务。
