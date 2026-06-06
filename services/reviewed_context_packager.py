# -*- coding: utf-8 -*-
import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
V32_FILE = ROOT.parent / 'v3_2_design_assistant_joint_test' / 'outputs' / 'joint_test_results.json'
REVIEWED_JSON = ROOT / 'outputs' / 'reviewed_kg_augmented_context.json'
OUTPUT_JSON = ROOT / 'outputs' / 'reviewed_prompt_context.json'
OUTPUT_MD = ROOT / 'outputs' / 'reviewed_prompt_context.md'


def _join_lines(items: List[Dict], limit: int = 8) -> str:
    return '\n'.join([
        f"- [{item.get('final_status', '')}] {item.get('content', '')} | 来源: {item.get('source_file', '')} | 证据: {item.get('evidence_text', '')} | 审查意见: {item.get('reviewer_comment', '')}"
        for item in items[:limit]
    ])


def package_reviewed_context(
    reviewed_file: Path = REVIEWED_JSON,
    v32_file: Path = V32_FILE,
    output_json: Path = OUTPUT_JSON,
    output_md: Path = OUTPUT_MD,
) -> Dict:
    reviewed_cases = json.loads(reviewed_file.read_text(encoding='utf-8'))
    v32_results = json.loads(v32_file.read_text(encoding='utf-8'))

    all_confirmed = []
    all_candidate = []
    all_rejected = []
    all_need_revision = []
    all_need_more_evidence = []
    all_escalated = []
    all_prompt_parts = []

    for rcase in reviewed_cases:
        ri = rcase.get('review_info', {})
        reviewer_name = ri.get('reviewer_name', '未审查')
        review_time = ri.get('review_time', '')

        # Confirmed risks
        for cr in rcase.get('risk_analysis_reviewed', {}).get('confirmed_risks_reviewed', []):
            if cr.get('final_status') == 'CONFIRMED':
                all_confirmed.append(cr)
        # Confirmed measures
        for mr in rcase.get('measure_recommendation_reviewed', {}).get('recommended_measures_reviewed', []):
            if mr.get('final_status') == 'CONFIRMED':
                all_confirmed.append(mr)

        # Candidate
        for cr in rcase.get('risk_analysis_reviewed', {}).get('candidate_risks_reviewed', []):
            if cr.get('final_status') == 'CANDIDATE':
                all_candidate.append(cr)
        # Need more evidence
        for lim in rcase.get('limitations_reviewed', []):
            if lim.get('final_status') == 'NEED_MORE_EVIDENCE':
                all_need_more_evidence.append(lim)
        for p in rcase.get('design_parameter_completion_reviewed', {}).get('missing_parameters_reviewed', []):
            if p.get('final_status') == 'NEED_MORE_EVIDENCE':
                all_need_more_evidence.append(p)

        # Prompt part for this case
        case_prompt = '\n'.join([
            f'【{rcase.get("case_id", "")} - {rcase.get("case_name", "")}】',
            f'审查者: {reviewer_name} | 审查时间: {review_time}',
            f'【已确认知识】',
            _join_lines([c for c in (rcase.get('risk_analysis_reviewed', {}).get('confirmed_risks_reviewed', []) + rcase.get('measure_recommendation_reviewed', {}).get('recommended_measures_reviewed', [])) if c.get('final_status') == 'CONFIRMED'], limit=6),
            f'【候选知识】',
            _join_lines(rcase.get('risk_analysis_reviewed', {}).get('candidate_risks_reviewed', []), limit=4),
            f'【需补充证据项】',
            _join_lines(rcase.get('limitations_reviewed', []) + rcase.get('design_parameter_completion_reviewed', {}).get('missing_parameters_reviewed', []), limit=6),
        ])
        all_prompt_parts.append(case_prompt)

    reviewed_prompt = '\n\n'.join([
        '=== 审查后知识增强上下文 ===',
        '\n'.join(all_prompt_parts),
        '=== 大模型使用限制 ===',
        '本上下文已由人工审查，但仍存在需补充证据的候选项，不得在设计报告中直接使用标注为 NEED_MORE_EVIDENCE 的内容。',
        '=== 审查统计 ===',
        f'已确认项: {len(all_confirmed)} | 候选项: {len(all_candidate)} | 需补充证据项: {len(all_need_more_evidence)}',
    ])

    output = {
        'confirmed_knowledge': all_confirmed,
        'candidate_knowledge': all_candidate,
        'rejected_knowledge': all_rejected,
        'need_revision_items': all_need_revision,
        'need_more_evidence_items': all_need_more_evidence,
        'escalated_items': all_escalated,
        'reviewed_prompt_ready_text': reviewed_prompt,
    }

    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_JSON.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding='utf-8')

    md_lines = ['# 审查后大模型上下文', '', reviewed_prompt]
    OUTPUT_MD.write_text('\n'.join(md_lines), encoding='utf-8')

    return output


if __name__ == '__main__':
    result = package_reviewed_context()
    print(f"已确认: {len(result['confirmed_knowledge'])}, 候选: {len(result['candidate_knowledge'])}, 需补充证据: {len(result['need_more_evidence_items'])}")
