# V4.1b 运行命令

## 检查 Neo4j 连接

```bash
python v4_1b_real_neo4j_review_writeback/scripts/check_neo4j_connection.py
```

## 检查关系属性完整性

```bash
python v4_1b_real_neo4j_review_writeback/scripts/check_relationship_properties.py
```

## 执行真实匹配

```bash
python v4_1b_real_neo4j_review_writeback/scripts/run_real_matching.py
```

## Dry-run

```bash
python v4_1b_real_neo4j_review_writeback/scripts/run_real_dry_run.py
```

## 样本写回（2条）

```bash
python v4_1b_real_neo4j_review_writeback/scripts/write_back_sample.py
```

## 验证写回

```bash
python v4_1b_real_neo4j_review_writeback/scripts/validate_sample.py
```

## 生成 rollback 脚本

```bash
python v4_1b_real_neo4j_review_writeback/scripts/generate_rollback.py
```

## 查看验证报告

```bash
type v4_1b_real_neo4j_review_writeback\reports\sample_20_validation_report.md
type v4_1b_real_neo4j_review_writeback\reports\neo4j_connection_check.md
type v4_1b_real_neo4j_review_writeback\reports\relationship_property_check.md
type v4_1b_real_neo4j_review_writeback\reports\real_neo4j_match_report.md
```

## 查看 Neo4j 中已写入的审查属性

在 Neo4j Browser 中执行：

```cypher
// 查看已写入 review_decision 的关系
MATCH ()-[r:RELATES_TO]->()
WHERE r.review_decision IS NOT NULL
RETURN r.review_decision, r.final_status, r.reviewer_name, r.review_time, r.head, r.tail
LIMIT 10;

// 统计已写入数量
MATCH ()-[r:RELATES_TO]->()
WHERE r.review_decision IS NOT NULL
RETURN count(r) AS reviewed_count;

// 查看原始 relation_cn 是否未被破坏
MATCH ()-[r:RELATES_TO]->()
WHERE r.review_decision IS NOT NULL
RETURN r.head AS head, r.relation_cn AS relation_cn, r.tail AS tail,
       r.evidence_text AS evidence_text, r.source_file AS source_file,
       r.review_decision AS decision, r.final_status AS status
LIMIT 5;
```

## 执行回滚（谨慎使用）

在 Neo4j Browser 中打开并执行：
```
v4_1b_real_neo4j_review_writeback/reports/rollback_sample_script.cypher
```
