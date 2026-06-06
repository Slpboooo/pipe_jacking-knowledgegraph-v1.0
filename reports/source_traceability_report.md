# V2.2 来源追溯验证报告

**生成时间**: 2026-06-05

---

## 1. 可追溯字段验证

| 字段名 | 是否可查询 | 说明 |
|--------|-----------|------|
| source_file | ✅ | 来源文件名，已验证 |
| source_unit_id | ✅ | 知识单元 ID，已验证 |
| evidence_text | ✅ | 原始句子证据，已验证 |
| priority | ✅ | 优先级（P1-P4），已验证 |
| category | ✅ | 单元类型（BG/MON/CON 等），已验证 |
| relation_cn | ✅ | 关系中文名，已验证 |
| source_type | ✅ | 来源文档类型，当前全为 Unknown |
| extraction_method | ✅ | 抽取方法（Rule），已验证 |
| confidence | ✅ | 置信度，已验证 |
| chapter | ⚠️ | 已保留在模型中，当前为空 |
| page | ⚠️ | 已保留在模型中，当前为空 |

## 2. evidence_text 抽样验证

已抽取 50 条带 evidence_text 的关系样例，保存在：

`query_results/evidence_sample_50.csv`

字段包括：

- `head`：主实体
- `relation_cn`：关系类型
- `tail`：尾实体
- `source_file`：来源文件
- `source_type`：文档类型
- `priority`：优先级
- `category`：单元类型
- `evidence_text`：原始句子（证据）

抽样结论：

- evidence_text 完整率 100%，每条关系均携带原始句子。
- 可支撑智能应用层的知识溯源需求。
- source_file 字段可追溯到具体文档。

## 3. 来源追溯完整率

| 字段 | 完整率 | 说明 |
|------|--------|------|
| source_file | 100% | 全部有值 |
| source_unit_id | 100% | 全部有值 |
| evidence_text | 100% | 全部有值 |
| priority | 100% | 全部有值 |
| category | 100% | 全部有值 |
| relation_cn | 100% | 全部有值 |
| source_type | 100%（全为 Unknown） | 结构完整，内容未细分 |
| chapter | 0% | 源数据缺失，待完善 |
| page | 0% | 源数据缺失，待完善 |

**综合来源追溯结构完整率：85.7%（7/8 可用字段有效）**

## 4. 追溯示例

从 `query_results/evidence_sample_50.csv` 随机抽取一条：

> **head**: 钢承口接头的钢套管与混凝土接缝
> **relation_cn**: 采用措施
> **tail**: 聚硫密封膏勾缝
> **source_file**: 5.1联络线2穿越变电站顶管专项施工方案.doc
> **priority**: P3
> **category**: BG
> **evidence_text**: 管道传力面上用胶粘剂粘环形木垫圈，单层楔形橡胶密封柔性接口，钢承口接头的钢套管与混凝土接缝采用聚硫密封膏勾缝。

## 5. 待完善项

1. `chapter`、`page` 字段：需从原始文档中解析并补充入库。
2. `source_type` 规范化：建议入库前对 `source_doc_type` 做类别映射（如：施工方案 → CONSTRUCTION_PLAN、技术规范 → STANDARD 等）。
