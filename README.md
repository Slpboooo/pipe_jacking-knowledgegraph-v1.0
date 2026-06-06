# V3.0 智能设计 / 施工知识服务应用层

## V3.0 目标

V3.0 基于 V2.3 已完成的图谱查询接口与路径质量复核成果，构建面向智能设计 / 施工知识服务的应用层原型，实现：

- 工程问题结构化问答；
- 风险识别；
- 措施推荐；
- 规范约束检索；
- 监测指标查询；
- 带原文证据的报告段落生成；
- 风险候选关系人工审核入口。

## 与 V2.3 的区别

相比 V2.3，V3.0 不再停留在“查询接口可用”的层面，而是进一步形成：

1. 应用层服务模块；
2. 工程问题输入 / 输出规范；
3. 10 类工程问题样例；
4. 结构化问答结果；
5. 工程 / 论文式报告段落；
6. 风险候选关系人工审核表。

## 系统模块说明

### `services/`

- `kg_query_service.py`：V2.3 查询接口复制版
- `risk_identification_service.py`：风险识别
- `measure_recommendation_service.py`：措施推荐
- `standard_constraint_service.py`：规范约束查询
- `monitoring_service.py`：监测指标查询
- `evidence_service.py`：证据拼装
- `report_generation_service.py`：报告段落生成
- `intelligent_answer_service.py`：统一问答服务
- `risk_candidate_review_service.py`：风险候选审核表输出

### `app/`

- `run_kg_assistant.py`：应用层问答入口
- `run_kg_assistant_fast.py`：快速导出版问答入口

### `tests/`

- `test_v3_services.py`：V3.0 服务测试脚本

## 输入输出格式

输入示例：

```json
{
  "question": "顶管穿越粉砂层时需要关注哪些风险和控制措施？",
  "keywords": ["顶管", "粉砂层", "风险", "控制措施"],
  "scenario": "施工风险识别",
  "top_k": 20
}
```

输出示例字段：

- `question`
- `answer_summary`
- `risk_points`
- `control_measures`
- `monitoring_items`
- `standard_constraints`
- `evidence`
- `limitations`
- `report_paragraph`

## 如何运行工程问题问答

```powershell
$env:NEO4J_PASSWORD="你的密码"
python app/run_kg_assistant.py
```

如需更快导出版本：

```powershell
$env:NEO4J_PASSWORD="你的密码"
python app/run_kg_assistant_fast.py
```

## 如何查看证据

输出文件位于：

- `outputs/engineering_question_answers.json`
- `outputs/engineering_question_answers.md`

每个答案都带有：

- `evidence_text`
- `source_file`
- `priority`
- `category`
- `confidence`

## 如何生成报告段落

`report_generation_service.py` 中提供：

- `generate_report_paragraph(question_result)`

当前段落生成严格依赖图谱证据，不额外编造图谱外结论。

## 当前限制

1. 风险链条仍有待进一步补强，部分答案会输出 limitations；
2. `chapter` / `page` 字段仍为空，暂未进入应用层显示；
3. 当前是 CLI / 文件输出原型，尚未封装 Web 前端；
4. 风险候选关系仍停留在人工审核表阶段，未进入补图流程。

## 下一步建议

建议进入 V3.1：

- 前端展示页面；
- Word / Markdown 报告自动生成；
- 风险候选人工审核后的小批量补图；
- 面向具体工程场景的交互式问答入口。
