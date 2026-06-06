# V4.3 回滚计划报告

**生成时间**: 2026-06-06 16:07:42

---

## 回滚操作

### 1. ALIAS_OF 关系
删除所有 `created_from = 'V4.3_human_review_graph_enhancement'` 的 ALIAS_OF 关系。

### 2. BELONGS_TO 关系
删除所有 `created_from = 'V4.3_human_review_graph_enhancement'` 的 BELONGS_TO 关系。

### 3. Topic 节点
删除没有其他关系的孤立 Topic 节点。

### 4. CandidateRiskChain 节点
删除所有 `created_from = 'V4.3_human_review_graph_enhancement'` 的 CandidateRiskChain 节点。

---

## 安全保证

- ✅ 不删除任何原始 Entity 节点
- ✅ 不删除任何原始 RELATES_TO 关系
- ✅ 不修改原始关系属性
- ✅ 不影响其他阶段创建的增强关系（如果 created_from 不同）

## 回滚脚本位置

`backups/rollback_v4_3_enhancement.cypher`

## 回滚方法

1. 备份当前图谱状态
2. 打开 `rollback_v4_3_enhancement.cypher`
3. 在 Neo4j Browser 或 Cypher Shell 中执行
4. 验证回滚结果

---

**警告**: 执行回滚前请确保已备份当前状态！
