# V2.1 入库字段检查报告

**检查文件**: `import_data/merged_triples_clean_v3.jsonl`
**检查时间**: 2026-06-04

---

## 1. 原始字段

| 原始字段 | 说明 | 完整率 |
|----------|------|--------|
| source_unit_id | 知识单元 ID | 100% |
| sentText | 原始句子 | 100% |
| em1Text | head 实体 | 100% |
| em2Text | tail 实体 | 100% |
| label | 关系类型 | 100% |
| extraction_method | 抽取方法（Rule/A27） | 100% |
| confidence | 置信度 | 100% |
| source_file | 来源文件名 | 100% |
| source_project | 来源项目 | 100% |
| source_doc_type | 文档类型 | 100% |
| unit_type | 知识单元类型（BG/MON 等） | 100% |
| priority_level | 优先级（P1-P4） | 100% |
| source | 来源（Rule/A27） | 100% |

## 2. 缺失字段映射

| 目标字段 | 映射来源 | 说明 |
|----------|----------|------|
| triple_id | 自增 ID | 导入时生成 |
| head | em1Text | 主实体 |
| relation | label | 关系类型（中文） |
| tail | em2Text | 尾实体 |
| source_unit_id | source_unit_id | 知识单元 ID |
| source_file | source_file | 来源文件 |
| source_type | source_doc_type | 文档类型 |
| chapter | - | 缺失，填空字符串 |
| page | - | 缺失，填空字符串 |
| evidence_text | sentText | 证据句子 |
| priority | priority_level | 优先级 |
| category | unit_type | 单元类型 |
| extraction_method | extraction_method | 抽取方法 |
| confidence | confidence | 置信度 |

## 3. 结论

- 核心字段齐全，可直接映射导入。
- `chapter`、`page` 字段缺失，导入时填空字符串，后续可补充。
- `relation_cn` 直接使用 `label` 字段。
