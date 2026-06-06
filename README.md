# V3.1 知识图谱服务与顶管大模型设计智能辅助系统接口联调

## V3.1 目标

V3.1 的目标是将 V3.0 形成的知识图谱智能服务原型，封装为可被顶管大模型设计智能辅助系统直接调用的知识增强接口。

核心能力包括：

- 接收设计系统工程条件输入；
- 进行字段标准化和同义词归一；
- 调用 Neo4j 图谱服务；
- 返回风险、措施、规范、监测和证据；
- 构造可直接用于大模型推理的 `prompt_ready_text`。

## 与 V3.0 的区别

V3.0 重点是“知识服务原型可用”；
V3.1 重点是“能够接入设计智能辅助系统并提供可调用的知识增强上下文”。

V3.1 不再以独立问答原型为核心，而是转向：

- Schema 约束；
- 适配器接口；
- 上下文打包；
- 联调样例与测试；
- 供设计系统后续模块直接调用。

## 为什么不做前端和 Word

当前阶段不做前端展示，也不做 Word 自动生成，原因是：

1. 本项目后续将接入已有的顶管大模型设计智能辅助系统；
2. 展示层和报告生成层将统一由该系统负责；
3. 当前阶段应优先打通知识增强接口，而不是重复建设独立展示端。

## 如何接入大模型设计智能辅助系统

主入口函数：

- `adapters/design_system_adapter.py`
- `build_kg_augmented_design_context(design_input: dict) -> dict`

调用流程：

1. 设计系统传入 `design_input`
2. 标准化字段
3. 构造图谱上下文
4. 打包为 LLM 可直接使用的上下文
5. 返回结构化结果与 `prompt_ready_text`

## 输入 Schema

文件：`schemas/design_system_input_schema.json`

覆盖字段：

- 项目信息
- 任务类型
- 工程对象
- 地质条件
- 周边环境
- 设计参数
- 监测关注点
- 用户问题

## 输出 Schema

文件：`schemas/kg_context_output_schema.json`

输出包括：

- `kg_context`
- `priority_summary`
- `candidate_items`
- `limitations`
- `prompt_ready_text`

## 适配器说明

### `adapters/design_input_normalizer.py`
- 同义词归一
- 删除空字段
- 输出标准化 `project_conditions`

### `adapters/design_system_adapter.py`
- 统一联调入口
- 串联 normalizer / builder / packager

## API 函数说明

文件：`api/kg_design_integration_api.py`

包括：

- `get_kg_context(design_input)`
- `get_risk_context(design_input)`
- `get_measure_context(design_input)`
- `get_standard_constraint_context(design_input)`
- `get_monitoring_context(design_input)`
- `get_llm_prompt_context(design_input)`

## 联调样例说明

文件：`examples/design_system_inputs.json`

包含 6 个样例：

1. 粉砂层 + 高地下水
2. 邻近既有燃气管线
3. 钢板桩工作井 + 城市道路
4. 穿越河道 + 水体影响
5. 沉降报警
6. 综合联调样例

## 当前限制

1. 当前仍依赖 Neo4j 本地服务可用；
2. 候选知识与需复核知识已区分，但未自动补图；
3. 设计参数上下文仍基于图谱现有命中，不做图谱外推断；
4. 当前为函数级 API，未强制封装 HTTP 服务。

## 下一步建议

建议进入 V3.2：

- 设计参数补全联合测试；
- 风险分析联合测试；
- 措施推荐联合测试；
- 面向设计系统多模块的统一知识增强链路联测。
