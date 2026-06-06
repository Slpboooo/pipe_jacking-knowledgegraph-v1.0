# V4.1 审查结论回写 Neo4j 与图谱增强候选机制

## V4.1 目标

将 V4.0 批处理的 318 条审查结论回写到 Neo4j RELATES_TO 关系属性，并为无法匹配到现有关系的候选项建立 CandidateKnowledge 节点机制。

## 与 V4.0 的区别

V4.0 完成批量输入-分析-审查流程；V4.1 将审查结论（review_decision / final_status / reviewer_name / review_time / review_comment）回写到 Neo4j，并建立候选知识节点。

## 为什么不直接在 V4.0 做实体归一

当前阶段以验证审查结论回写为目标。实体归一和主题节点需要更严格的图谱 schema 确认，可在 V4.2 阶段处理。

## 审查结论回写流程

```
V4.0 batch_results.json
    │
    ▼
Step 1: Neo4j 备份（回写前快照）
    │
    ▼
Step 2: 审查结论解析（318 条）
    │
    ▼
Step 3: Neo4j 关系匹配（MATCHED / UNMATCHED）
    │
    ▼
Step 4: Dry-Run 报告
    │
    ▼
Step 5: 正式回写（RELATES_TO 关系属性）
    │
    ▼
Step 6: CandidateKnowledge 节点创建
    │
    ▼
Step 7: 验证查询
```

## 回写属性（写入 Neo4j RELATES_TO）

| 属性名 | 说明 |
|--------|------|
| review_decision | APPROVE / REJECT / KEEP_AS_CANDIDATE / REQUIRE_MORE_EVIDENCE |
| final_status | CONFIRMED / REJECTED / CANDIDATE / NEED_MORE_EVIDENCE |
| reviewer_name | 审查者名称 |
| review_time | 审查时间 |
| review_comment | 审查意见 |
| reviewed | 是否已审查（true/false）|
| match_confidence | 匹配置信度 |

## CandidateKnowledge 机制

无法匹配到现有 RELATES_TO 关系的候选项：
- 创建 `:CandidateKnowledge` 节点
- 状态为 `PENDING_KG_UPDATE`
- **不是**正式图谱知识
- 需经人工确认后才能转为正式三元组
- 查询：`MATCH (n:CandidateKnowledge) RETURN n LIMIT 20`

## 运行模式

```bash
python scripts/run_v4_1_review_feedback.py --mode dry-run  # 仅 dry-run
python scripts/run_v4_1_review_feedback.py --mode write     # 正式回写
python scripts/run_v4_1_review_feedback.py --mode validate  # 验证
python scripts/run_v4_1_review_feedback.py --mode rollback   # 回滚
python scripts/run_v4_1_review_feedback.py --mode all       # 全部流程
```

## 回滚机制

- 回滚前必须先有备份
- 回滚删除所有 review_* 属性
- 回滚删除本轮 CandidateKnowledge 节点
- 默认仅生成脚本，不自动执行

## 当前限制

- 匹配基于 mock snapshot，真实场景需连接真实 Neo4j
- 需要设置环境变量 `NEO4J_PASSWORD`

## 下一步建议

V4.2：图谱增强与实体归一候选分析——将 CONFIRMED 项的实体做同义词归一，并建立实体质量评分机制。
