# V4.1b 真实 Neo4j Dry-Run 报告

## 统计概览
- 待回写总数: 18
- MATCHED: 18
- MULTIPLE_MATCHED: 0
- 高置信 (>=0.9): 0
- 中置信 (0.5-0.9): 0
- 低置信 (<0.5): 18
- **可安全写入 (>=0.5): 0**
- 建议跳过 (<0.5 或多重匹配): 18

## 将写入的属性示例（前 20 条可安全写入记录）

## 建议跳过项（低置信）
- [0.40] REC-V4-PROJ-001-V4-PROJ-001-HR-016: 顶进速度 需人工审查
- [0.40] REC-V4-PROJ-001-V4-PROJ-001-MP-jacking_speed: 顶进速度 (jacking_speed): 图谱未提供明确数值
- [0.40] REC-V4-PROJ-002-V4-PROJ-002-HR-015: 顶进速度 需人工审查
- [0.40] REC-V4-PROJ-002-V4-PROJ-002-MP-jacking_speed: 顶进速度 (jacking_speed): 图谱未提供明确数值
- [0.40] REC-V4-PROJ-003-V4-PROJ-003-HR-016: 顶进速度 需人工审查

## 风险提示
- Dry-Run 不写入任何数据
- MULTIPLE_MATCHED 建议人工确认后再写入
- 低置信建议人工复核