# V3.3 人工审查机制接入

## V3.3 目标

V3.3 用于验证知识图谱增强输出（来自 V3.2）能够与人工审查机制对接，形成审查后上下文，为后续 V4.0 离线批处理系统集成提供审查闭环。

## 与 V3.2 的区别

- V3.2 验证多能力联合输出与自动评价；
- V3.3 验证 human_review_required 和 limitations 的抽取、审查记录、回写与大模型上下文整合。

## 为什么当前不做前端

当前阶段聚焦流程验证与数据契约确认，不引入前端依赖。前端可在 V4.0 或后续迭代中按需接入，届时只需将 CSV/JSON 审查接口替换为 Web 表单即可。

## 人工审查流程

1. 从 V3.2 输出抽取待审查项（human_review_required / limitations / candidate_risks / 参数缺失项）
2. 初始化审查任务（分配 review_case_id / item_id，默认 PENDING）
3. 人工审查（CSV/JSON 填写，或前端表单）
4. 审查结果回写到原始案例
5. 生成审查后大模型上下文
6. 审查统计与报告

## 审查状态说明

PENDING → IN_REVIEW → COMPLETED / RETURNED → ARCHIVED

## 审查决策说明

- APPROVE：内容通过，作为 confirmed 知识
- REJECT：内容驳回，不得使用
- REVISE：需修订后重新提交
- KEEP_AS_CANDIDATE：保留为候选知识
- REQUIRE_MORE_EVIDENCE：需补充证据
- ESCALATE：上报专家会审

## 关键服务说明

- `services/review_item_extractor.py`：从 V3.2 输出抽取待审查项
- `services/review_task_initializer.py`：初始化审查任务
- `services/mock_human_review_service.py`：模拟人工审查（流程验证用）
- `services/review_feedback_integrator.py`：审查结果回写到案例
- `services/reviewed_context_packager.py`：生成审查后大模型上下文
- `services/review_statistics_service.py`：审查统计

## 当前限制

- 人工审查使用 CSV/JSON 模拟，不代表真实专家意见
- 前端界面尚未实现
- 审查结论尚未回写到 Neo4j 图谱

## 下一步建议

V3.4 可考虑：审查结论回写 Neo4j 图谱、审查历史记录管理、多专家并行审查支持。
