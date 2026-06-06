# V4.1 审查结论回滚报告

生成时间: 2026-06-06T14:53:35.386324
执行状态: 仅生成脚本（未执行）

## 回滚说明
- 回滚将删除本轮写入的所有 review_* 属性
- 如有备份前值，将恢复原值
- CandidateKnowledge 节点将被删除

## 关系属性回滚查询（前 5 条）
```cypher
-- [MOCK] Would rollback MOCK-REL-001
```
```cypher
-- [MOCK] Would rollback MOCK-REL-002
```
```cypher
-- [MOCK] Would rollback MOCK-REL-003
```
```cypher
-- [MOCK] Would rollback MOCK-REL-004
```
```cypher
-- [MOCK] Would rollback MOCK-REL-005
```

## CandidateKnowledge 清理查询
```cypher
MATCH (n:CandidateKnowledge) WHERE n.candidate_id IN ['CAND-REC-V4-PROJ-001-V4-PROJ-001-HR-001', 'CAND-REC-V4-PROJ-001-V4-PROJ-001-CR-001', 'CAND-REC-
```

## 风险提示
- 回滚操作不可逆，请确认后再执行
- 建议在执行前再次创建备份
- 如需执行，请使用: python scripts/run_v4_1_review_feedback.py --mode rollback