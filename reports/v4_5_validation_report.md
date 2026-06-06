# V4.5 验证报告

**时间**: 2026-06-06T16:22:43.804849

---

## 验证结果

| 检查项 | 期望值 | 实际值 | 状态 |
|--------|--------|--------|------|
| ALIAS_OF 总数 | >= 2 | 2 | ✅ PASS |
| BELONGS_TO 总数 | >= 0 | 4 | ✅ PASS |
| Topic 节点数量 | >= 0 | 4 | ✅ PASS |
| V4.5 新增 ALIAS_OF | >= 0 | 0 | ✅ PASS |
| V4.5 新增 BELONGS_TO | >= 0 | 4 | ✅ PASS |
| RELATES_TO 稳定性 | >= 1366 | 1366 | ✅ PASS |
| relation_cn 未破坏 | 0 | 0 | ✅ PASS |
| evidence_text 未破坏 | 0 | 0 | ✅ PASS |
| reviewer_name 保留 | Not null | N/A | ❌ FAIL |

**结论**: 部分检查失败
