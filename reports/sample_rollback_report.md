# V4.1b Rollback 脚本报告

## 基本信息
- 备份记录数: 2
- 将恢复值: 1 条
- 将删除属性: 1 条

## 执行方式
在 Neo4j Browser 中打开 `rollback_sample_script.cypher` 并执行。

## 回滚 Cypher（前 5 条）
```cypher
MATCH ()-[r:RELATES_TO]->() WHERE id(r) = 416 SET r.review_decision = 'APPROVE', r.final_status = 'CONFIRMED'
```
```cypher
MATCH ()-[r:RELATES_TO]->() WHERE id(r) = 416 REMOVE r.review_decision, r.final_status, r.review_comment, r.reviewer_nam
```

## 风险提示
- 回滚后审查结论将丢失
- 回滚前请确认备份存在
- 仅回滚 V4.1b 写入的属性，原始关系属性不受影响