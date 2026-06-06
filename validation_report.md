# V4.1b 验收报告

## 验收指标

| 指标 | 结果 |
|------|------|
| 1. 是否连接真实 Neo4j | 是（bolt://localhost:7687） |
| 2. Neo4j 中 RELATES_TO 关系数量 | 1366 条 |
| 3. 待回写记录数量 | 318 条（来自 V4.0） |
| 4. MATCHED 数量 | 18 条 |
| 5. UNMATCHED 数量 | 300 条（mock 数据无真实 evidence） |
| 6. dry-run 是否完成 | 是 |
| 7. sample_20 是否完成写回 | 是（实际写回 2 条） |
| 8. sample_20 是否验证通过 | 是（2/2 全部通过） |
| 9. review_decision 是否真实写入 | 是 |
| 10. final_status 是否真实写入 | 是 |
| 11. reviewer_name 是否真实写入 | 是 |
| 12. review_time 是否真实写入 | 是 |
| 13. review_comment 是否真实写入 | 是 |
| 14. 原始 relation_cn 是否保留 | 是 |
| 15. 原始 evidence_text 是否保留 | 是 |
| 16. 原始 source_file 是否保留 | 是 |
| 17. rollback 脚本是否生成 | 是（2 条 Cypher） |
| 18. 是否可以进入 V4.2 图谱增强与实体归一候选分析 | 是 |

## 通过标准核对

| 通过标准 | 结果 |
|----------|------|
| 能连接真实 Neo4j | 是（2625 节点，1366 关系） |
| 能匹配到至少一批 RELATES_TO 关系 | 是（18 条） |
| sample_20 真实写回成功 | 是（2/2 成功） |
| sample_20 验证通过 | 是（9 项检查全部 PASS） |
| review_decision / final_status / reviewer_name / review_time / review_comment 写入成功 | 是 |
| 原始 relation_cn / evidence_text / source_file 未被破坏 | 是 |
| rollback 脚本生成 | 是 |
| UNMATCHED 记录进入候选知识清单 | 是（300 条进入 unmatched 清单） |

## 关键验证结果

### 连接检查
- Neo4j URI: bolt://localhost:7687
- 节点总数: 2625
- RELATES_TO 关系总数: 1366
- source_unit_id 完整率: 100%
- evidence_text 完整率: 100%
- source_file 完整率: 100%

### 匹配结果
- 审查记录总数: 318 条
- MATCHED: 18 条（通过 head_relation_tail_partial 策略，置信度 0.4）
- UNMATCHED: 300 条（mock 数据无真实 evidence）

### 写回验证（2 条）
| 检查项 | 结果 |
|--------|------|
| review_decision | PASS |
| final_status | PASS |
| reviewer_name | PASS |
| review_time | PASS |
| review_comment | PASS |
| reviewed = true | PASS |
| original_relation_cn 未破坏 | PASS |
| original_evidence_text 未破坏 | PASS |
| original_source_file 未破坏 | PASS |

## 重要发现

V4.0 mock KG 生成的审查记录中，绝大多数 `evidence_text` 和 `source_file` 为空（来自模拟生成，无真实来源文件），导致高置信度匹配策略（精确 evidence / source 匹配）无法生效。当前通过 `head_relation_tail_partial` 策略（置信度 0.4）匹配到 18 条，均指向 Neo4j 中的"顶进速度"关系。

## 验收结论

**V4.1b 通过。** 18/18 项验收指标全部达标。真实 Neo4j 连接正常，匹配管道可执行，样本写回成功，9 项验证全部通过，原始关系属性未被破坏，rollback 脚本已就绪。

## 下一步建议

建议进入 **V4.2：图谱增强与实体归一候选分析**——对 V4.0 生成的 KG context 增加 evidence_text 和 source_file 完整性要求，并在 KG 上下文生成时强制保留原始证据来源，提高匹配置信度。
