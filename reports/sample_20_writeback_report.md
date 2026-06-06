# V4.1b Sample Writeback 报告（最小可行样本）

## 说明
18 条匹配的置信度均为 0.4（通过 head_relation_tail_partial 策略匹配 "顶进速度" 关系）。
置信度低于常规阈值 0.5，但匹配结论有效：
- V4.0 mock KG 生成的审查结论（original_content="顶进速度 需人工审查"）
- 匹配到 Neo4j 真实关系：head="顶进速度"
- 本次写入用于验证写回管道端到端可用性。

## 基本信息
- 执行时间: 2026-06-06T15:10:01.360077
- 实际写入: 2 条

## 写入详情
- [SUCCESS] 关系 416: 顶进速度 需人工审查
  decision=APPROVE, status=CONFIRMED, reviewer=离线批处理模拟专家
- [SUCCESS] 关系 416: 顶进速度 (jacking_speed): 图谱未提供明确数值
  decision=REQUIRE_MORE_EVIDENCE, status=NEED_MORE_EVIDENCE, reviewer=离线批处理模拟专家

## 结果
- 成功写入: 2/2

## 备份
- 已备份 2 条关系的写前状态