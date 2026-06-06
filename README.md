# V4.1b 真实 Neo4j 审查结论回写验证

## 与 V4.1 的区别

V4.1 使用 mock Neo4j snapshot 完成架构验证；V4.1b 连接真实 Neo4j，执行真实关系匹配、dry-run、样本写回和验证。

## 运行流程

```bash
# Step 1: 检查连接
python scripts/check_neo4j_connection.py

# Step 2: 检查关系属性完整性
python scripts/check_relationship_properties.py

# Step 3: 执行真实匹配
python scripts/run_real_matching.py

# Step 4: Dry-run
python scripts/run_real_dry_run.py

# Step 5: 写回样本（2条）
python scripts/write_back_sample.py

# Step 6: 验证写回
python scripts/validate_sample.py

# Step 7: 生成 rollback 脚本
python scripts/generate_rollback.py
```

## 重要说明

V4.0 mock KG 生成的审查记录中，大多数 evidence_text / source_file 为空（来自模拟生成，无真实来源文件）。这导致高置信度匹配策略（精确 evidence_text / source_file 匹配）无法生效。

当前通过 `head_relation_tail_partial` 策略（置信度 0.4）匹配到 18 条记录。真实场景下，建议在 KG 增强时保留完整的 evidence_text 和 source_file 字段，以支持更高置信度的匹配。

## 回滚

在 Neo4j Browser 中执行 `reports/rollback_sample_script.cypher` 即可回滚。

## 当前限制

- 匹配基于 head_relation_tail_partial 策略（置信度 0.4）
- V4.0 mock 数据无法与真实 Neo4j 建立高置信度匹配
- 建议 V4.2 加入证据完整性要求

## 下一步建议

V4.2：图谱增强与实体归一候选分析——对 V4.0 生成的 KG context 增加 evidence_text 和 source_file 完整性要求，提高匹配置信度。
