# V4.4 图谱增强状态检查报告

**检查时间**: 2026-06-06T16:15:37.271881

---

## 1. 基本统计

| 指标 | 数值 |
|------|------|
| Entity 节点数 | 2148 |
| RELATES_TO 关系数 | 1366 |
| ALIAS_OF 关系数 | 2 |
| BELONGS_TO 关系数 | 0 |
| Topic 节点数 | 1 |
| CandidateRiskChain 节点数 | 0 |
| V4.3 创建的 ALIAS_OF | 2 |

## 2. RELATES_TO 稳定性检查

| 检查项 | 期望值 | 实际值 | 状态 |
|--------|--------|--------|------|
| RELATES_TO 数量 | >= 1366 | 1366 | ✅ PASS |

## 3. ALIAS_OF 属性完整性

| 检查项 | 状态 |
|--------|------|
| 包含 reviewer_name | ✅ |
| 包含 review_time | ✅ |
| 包含 review_comment | ✅ |
| 包含 created_from | ✅ |

## 4. ALIAS_OF 关系详情

| 源实体 | 目标实体 |
|--------|----------|
| None | None |
| None | None |
