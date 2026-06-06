# V4.1 运行命令

## Dry-Run 模式（推荐先运行）

```bash
python v4_1_review_feedback_to_neo4j/scripts/run_v4_1_review_feedback.py --mode dry-run
```

## 正式回写模式

```bash
# 先设置密码
$env:NEO4J_PASSWORD = 'your_password'

# 然后运行
python v4_1_review_feedback_to_neo4j/scripts/run_v4_1_review_feedback.py --mode write
```

## 验证模式

```bash
python v4_1_review_feedback_to_neo4j/scripts/run_v4_1_review_feedback.py --mode validate
```

## 回滚模式

```bash
python v4_1_review_feedback_to_neo4j/scripts/run_v4_1_review_feedback.py --mode rollback
```

## 运行测试

```bash
python v4_1_review_feedback_to_neo4j/tests/test_review_feedback_to_neo4j.py
```

## 查看 Neo4j 验证查询（在 Neo4j Browser 中执行）

```cypher
-- 查看已回写的关系数量
MATCH ()-[r:RELATES_TO]->() WHERE r.review_decision IS NOT NULL RETURN count(r);

-- 查看 final_status 分布
MATCH ()-[r:RELATES_TO]->() WHERE r.final_status IS NOT NULL
RETURN r.final_status, count(r) ORDER BY count DESC;

-- 查看候选知识节点
MATCH (n:CandidateKnowledge) RETURN n LIMIT 20;

-- 综合审查覆盖率
MATCH ()-[r:RELATES_TO]->()
WITH count(r) AS total,
     count(CASE WHEN r.review_decision IS NOT NULL THEN 1 END) AS reviewed
RETURN total, reviewed, round(reviewed * 100.0 / total, 2) AS coverage_pct;

-- 回滚所有审查属性（谨慎使用）
MATCH ()-[r:RELATES_TO]->()
WHERE r.review_source = 'V4.0_offline_batch_review'
REMOVE r.review_decision, r.final_status, r.review_comment,
       r.reviewer_name, r.reviewer_id, r.review_time,
       r.review_source, r.review_batch_id, r.review_item_id,
       r.reviewed, r.need_kg_update, r.need_llm_context_update,
       r.need_design_parameter_update, r.match_confidence, r.match_strategy_used;

-- 删除所有 CandidateKnowledge 节点
MATCH (n:CandidateKnowledge) DELETE n;
```

## 查看报告

```bash
type v4_1_review_feedback_to_neo4j\reports\review_feedback_dry_run_report.md
type v4_1_review_feedback_to_neo4j\reports\candidate_knowledge_report.md
type v4_1_review_feedback_to_neo4j\reports\review_feedback_write_report.md
type v4_1_review_feedback_to_neo4j\reports\review_feedback_rollback_report.md
```
