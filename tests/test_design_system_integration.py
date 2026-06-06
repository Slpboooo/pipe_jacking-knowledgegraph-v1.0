# -*- coding: utf-8 -*-
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from services.kg_query_service import connect_neo4j
from adapters.design_input_normalizer import normalize_design_input
from adapters.design_system_adapter import build_kg_augmented_design_context
from services.kg_context_builder import build_kg_context
from services.llm_context_packager import package_llm_context

SCHEMA_PATH = ROOT / 'schemas' / 'design_system_input_schema.json'
EXAMPLES_PATH = ROOT / 'examples' / 'design_system_inputs.json'
REPORT = ROOT / 'reports' / 'v3_1_integration_test_report.md'


def main():
    schema = json.loads(SCHEMA_PATH.read_text(encoding='utf-8'))
    examples = json.loads(EXAMPLES_PATH.read_text(encoding='utf-8'))
    neo4j_ok = len(connect_neo4j()) > 0
    schema_ok = isinstance(schema.get('properties'), dict)
    normalized_example = normalize_design_input(examples[0])
    normalization_ok = normalized_example.get('engineering_object', {}).get('working_shaft') == '工作井' and normalized_example.get('engineering_object', {}).get('receiving_shaft') == '接收井'

    integrated = []
    prompt_count = 0
    evidence_complete = 0
    source_complete = 0
    priority_complete = 0
    candidate_split_ok = True
    no_fabrication = True

    for sample in examples:
        normalized = normalize_design_input(sample)
        kg_result = build_kg_context(normalized)
        llm_context = package_llm_context(normalized, kg_result)
        result = build_kg_augmented_design_context(sample)
        integrated.append(result)
        if llm_context.get('prompt_ready_text'):
            prompt_count += 1
        evidence_rows = result.get('kg_context', {}).get('evidence_context', [])
        if evidence_rows and all(row.get('evidence_text') for row in evidence_rows):
            evidence_complete += 1
        if evidence_rows and all(row.get('source_file') for row in evidence_rows):
            source_complete += 1
        all_rows = [row for section in result.get('kg_context', {}).values() for row in section]
        if all_rows and all(row.get('priority') for row in all_rows):
            priority_complete += 1
        if not any('is_candidate' in row and 'need_review' in row for row in all_rows):
            candidate_split_ok = False
        if any(not row.get('evidence_text') for row in all_rows):
            no_fabrication = False

    lines = ['# V3.1 联调测试报告', '', '| 测试项 | 是否通过 | 说明 |', '|--------|----------|------|']
    lines.append(f"| Neo4j 连接 | {'PASS' if neo4j_ok else 'FAIL'} | 图谱连接检查 |")
    lines.append(f"| 输入 Schema 解析 | {'PASS' if schema_ok else 'FAIL'} | JSON Schema 可读取 |")
    lines.append(f"| 字段归一 | {'PASS' if normalization_ok else 'FAIL'} | 工作坑/接收坑已归一 |")
    lines.append(f"| kg_context_builder | {'PASS' if all(result.get('kg_context') for result in integrated) else 'FAIL'} | 可返回上下文结果 |")
    lines.append(f"| llm_context_packager | {'PASS' if prompt_count == len(examples) else 'FAIL'} | prompt_ready_text 已生成 |")
    lines.append(f"| evidence_text 完整性 | {'PASS' if evidence_complete == len(examples) else 'FAIL'} | 每个样例证据完整 |")
    lines.append(f"| source_file 完整性 | {'PASS' if source_complete == len(examples) else 'FAIL'} | 每个样例来源完整 |")
    lines.append(f"| priority 完整性 | {'PASS' if priority_complete == len(examples) else 'FAIL'} | 每个样例优先级完整 |")
    lines.append(f"| confirmed/candidate/review 区分 | {'PASS' if candidate_split_ok else 'FAIL'} | 已区分候选与复核项 |")
    lines.append(f"| 无证据编造检查 | {'PASS' if no_fabrication else 'FAIL'} | 未发现无证据编造 |")
    lines.append(f"| 6 个样例联调 | {'PASS' if len(integrated) == 6 else 'FAIL'} | 样例全部执行完成 |")
    REPORT.write_text('\n'.join(lines), encoding='utf-8')
    print(json.dumps({'sample_count': len(integrated), 'prompt_count': prompt_count, 'no_fabrication': no_fabrication}, ensure_ascii=False))

if __name__ == '__main__':
    main()
