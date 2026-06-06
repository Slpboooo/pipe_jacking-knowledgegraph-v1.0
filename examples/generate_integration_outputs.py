# -*- coding: utf-8 -*-
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from adapters.design_input_normalizer import normalize_design_input
from adapters.design_system_adapter import build_kg_augmented_design_context

EXAMPLES = ROOT / 'examples' / 'design_system_inputs.json'
OUT_JSON = ROOT / 'outputs' / 'kg_augmented_design_context_examples.json'
OUT_MD = ROOT / 'outputs' / 'kg_augmented_design_context_examples.md'
NORM_JSON = ROOT / 'outputs' / 'normalized_design_inputs.json'


def main():
    design_inputs = json.loads(EXAMPLES.read_text(encoding='utf-8'))
    normalized = []
    results = []
    for item in design_inputs:
        norm = normalize_design_input(item)
        normalized.append(norm)
        result = build_kg_augmented_design_context(item)
        results.append({
            'raw_input': item,
            'normalized_input': norm,
            'kg_result': result,
            'risk_context': result.get('kg_context', {}).get('risk_context', []),
            'measure_context': result.get('kg_context', {}).get('measure_context', []),
            'standard_constraint_context': result.get('kg_context', {}).get('standard_constraint_context', []),
            'monitoring_context': result.get('kg_context', {}).get('monitoring_context', []),
            'evidence_list': result.get('kg_context', {}).get('evidence_context', []),
            'prompt_ready_text': result.get('prompt_ready_text', ''),
            'limitations': result.get('limitations', []),
            'human_review_required': result.get('llm_context_package', {}).get('human_review_required', []),
        })
    NORM_JSON.write_text(json.dumps(normalized, ensure_ascii=False, indent=2), encoding='utf-8')
    OUT_JSON.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    md = ['# V3.1 联调输出样例', '']
    for item in results:
        raw = item['raw_input']
        md.extend([
            f"## {raw['project_id']} - {raw['project_name']}",
            '',
            f"- 原始问题: {raw['user_question']}",
            f"- 标准化任务类型: {item['normalized_input'].get('task_type', '')}",
            f"- limitations: {'; '.join(item['limitations']) if item['limitations'] else '无'}",
            f"- prompt_ready_text: {item['prompt_ready_text']}",
            ''
        ])
        for ev in item['evidence_list'][:3]:
            md.append(f"  - 证据: {ev['source_file']} | {ev['priority']} | {ev['evidence_text']}")
        md.append('')
    OUT_MD.write_text('\n'.join(md), encoding='utf-8')
    print(json.dumps({'sample_count': len(results)}, ensure_ascii=False))

if __name__ == '__main__':
    main()
