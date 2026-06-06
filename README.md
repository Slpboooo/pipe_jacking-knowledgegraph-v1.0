# V4.0 离线批处理系统集成

## V4.0 目标

将 V3.1（知识图谱上下文构造）、V3.2（设计参数/风险/措施联合分析）、V3.3（人工审查机制）整合为一个离线批处理流水线，支持批量输入-批量分析-批量审查-批量输出。

## 与 V3.3 的区别

V3.3 验证单批次（10 个 V3.2 联合测试案例）的人工审查流程；V4.0 将该流程产品化，支持任意数量的工程任务批量处理，具备日志、checkpoint、错误隔离和结果归档能力。

## 批处理流程

```
批量输入（JSON）
    │
    ▼
KG_CONTEXT_BUILDING（V3.1 适配器）
    │
    ▼
DESIGN_JOINT_ANALYSIS（V3.2 适配器）
  ├─ 设计参数补全
  ├─ 风险联合分析
  ├─ 措施联合推荐
  ├─ 监测要求
  └─ 规范约束
    │
    ▼
REVIEW_ITEM_EXTRACTION（V3.3 适配器）
    │
    ▼
HUMAN_REVIEW（V3.3 模拟审查）
    │
    ▼
REVIEW_FEEDBACK_INTEGRATION（V3.3 上下文打包）
    │
    ▼
OUTPUT_PACKAGING
    │
    ▼
统计报告 + 日志 + Checkpoint
```

## 输入格式

见 `config/batch_input_schema.json`。每批至少包含工程对象、地质条件、周边环境、设计参数等字段。

## 输出结构

- `outputs/batch_results.json` - 每任务完整结果
- `outputs/batch_results.md` - 批处理结果摘要
- `outputs/batch_summary.json` - 批次汇总统计
- `outputs/batch_statistics.json` - 详细统计
- `logs/batch_run.log` - 结构化日志
- `logs/batch_run.jsonl` - JSONL 日志
- `logs/error_log.jsonl` - 错误记录
- `checkpoints/{batch_id}/{project_id}/` - 各阶段 checkpoint

## 关键服务

| 服务 | 文件 | 职责 |
|------|------|------|
| 批处理主流程 | `pipeline/offline_batch_runner.py` | 6 阶段流水线编排 |
| 日志服务 | `services/logging_service.py` | 结构化日志 + JSONL |
| 错误处理 | `services/error_handler.py` | 错误隔离，不中断批次 |
| Checkpoint | `services/checkpoint_service.py` | 中间状态保存与恢复 |
| 结果打包 | `services/output_packager.py` | 统一输出结构 |
| 统计服务 | `services/batch_statistics_service.py` | 审查决策统计 |

## 审查决策说明

| 决策 | 含义 |
|------|------|
| APPROVE | 已确认，可直接使用 |
| KEEP_AS_CANDIDATE | 候选，需工程验证 |
| REQUIRE_MORE_EVIDENCE | 需补充证据 |

## 当前限制

- 使用模拟审查数据，不代表真实专家意见
- KG Context 在 V3 Neo4j 不可用时使用离线模拟数据
- 前端界面尚未实现

## 下一步建议

V4.1：审查结论回写 Neo4j 图谱，为候选知识节点增加 `review_status` 属性；
V4.2：图谱增强候选机制，自动将 NEED_MORE_EVIDENCE 项标记为待补充。
