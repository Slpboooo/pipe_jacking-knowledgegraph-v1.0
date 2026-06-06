# V4.3 增强写入 Dry-run 报告

**生成时间**: 2026-06-06T16:07:36.745532

---

## 1. 概览

| 指标 | 数量 |
|------|------|
| 总候选数 | 12 |
| 允许写入 | 10 |
| 跳过（不写入） | 2 |

## 2. 写入操作分布

| 操作 | 数量 |
|------|------|
| ALIAS_OF | 2 |
| BELONGS_TO | 8 |
| CANDIDATE_RISK_CHAIN | 0 |
| NO_WRITE | 0 |
| NEED_MORE_REVIEW | 2 |

## 3. 将写入的候选

| candidate_id | 类型 | 源实体 | 目标实体 | 操作 |
|--------------|------|--------|----------|------|
| V43-UNK-该顶管 |  | 该顶管 | 顶管 | WRITE_ALIAS_OF |
| V43-UNK-补浆 |  | 补浆 | 注浆 | WRITE_ALIAS_OF |
| V43-UNK-注浆 |  |  |  | WRITE_BELONGS_TO |
| V43-UNK-补浆 |  |  |  | WRITE_BELONGS_TO |
| V43-UNK-监测 |  |  |  | WRITE_BELONGS_TO |
| V43-UNK-监测点 |  |  |  | WRITE_BELONGS_TO |
| V43-UNK-工作井 |  |  |  | WRITE_BELONGS_TO |
| V43-UNK-管线 |  |  |  | WRITE_BELONGS_TO |
| V43-UNK-顶管 |  |  |  | WRITE_BELONGS_TO |
| V43-UNK-顶进速度 |  |  |  | WRITE_BELONGS_TO |

## 4. 将跳过的候选

| candidate_id | 类型 | 决策 | 原因 |
|--------------|------|------|------|
| V43-PLA-该顶管 | PLACEHOLDER | REQUIRE_MORE_EVIDENCE | 需要人工审核确认... |
| V43-PLA-该顶管工作井及 | PLACEHOLDER | REQUIRE_MORE_EVIDENCE | 需要人工审核确认... |

---

**注意**: 这是 dry-run 报告，不会实际写入 Neo4j。
实际写入需要运行 enhancement_writer.py。
