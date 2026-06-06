# V3.2 设计智能辅助联合测试

## V3.2 目标

V3.2 用于验证知识图谱增强接口接入大模型设计智能辅助系统后，是否能够支撑设计参数补全、风险分析、措施推荐、监测指标召回、规范约束检索和多模块综合设计辅助。

## 与 V3.1 的区别

- V3.1 主要验证单轮接口联调与 prompt_ready_text 生成；
- V3.2 重点验证多能力联合输出与自动评价；
- V3.2 不做前端展示、不做 Word 自动生成、不做 Neo4j 实体归一。

## 联合测试工况说明

当前包含 10 个联合测试工况，覆盖粉砂层、高水位、道路、河道、燃气管线、沉降报警、联合控制参数等典型场景。

## 服务模块说明

- `adapters/`：复用 V3.1 输入标准化与知识增强适配器；
- `services/joint_design_test_service.py`：联合测试主服务；
- `services/design_parameter_completion_service.py`：设计参数补全服务；
- `services/risk_joint_analysis_service.py`：风险分析服务；
- `services/measure_joint_recommendation_service.py`：措施推荐服务；
- `services/comprehensive_output_builder.py`：综合输出打包服务；
- `evaluation/`：评价指标与评价执行脚本；
- `tests/run_joint_tests.py`：联合测试运行入口。

## 评价指标说明

包括成功返回率、证据覆盖率、来源文件覆盖率、优先级覆盖率、参数补全覆盖率、风险召回覆盖率、措施推荐覆盖率、监测覆盖率、规范约束覆盖率、无证据编造控制率、人工复核项生成率与局限性说明生成率。

## 输出结果说明

- `outputs/joint_test_results.json`
- `outputs/joint_test_results.md`
- `outputs/v3_2_evaluation_metrics.json`
- `reports/v3_2_joint_test_report.md`
- `reports/v3_2_evaluation_report.md`

## 当前限制

- 图谱未提供明确数值时不输出具体控制值；
- 候选风险和候选措施不会直接作为正式结论；
- 仍需人工复核项作为 V3.3 接入基础。

## 下一步建议

如果 V3.2 通过，建议进入 V3.3：人工审查机制接入。
