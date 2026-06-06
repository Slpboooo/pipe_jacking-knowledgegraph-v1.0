# -*- coding: utf-8 -*-
import json
from pathlib import Path

from evaluation.run_evaluation import run_evaluation
from services.joint_design_test_service import run_all_joint_cases

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_JSON = ROOT / 'outputs' / 'joint_test_results.json'
OUTPUT_MD = ROOT / 'outputs' / 'joint_test_results.md'
REPORT_MD = ROOT / 'reports' / 'v3_2_joint_test_report.md'


def _build_markdown(results, metrics):
    lines = ['# V3.2 联合测试结果', '']
    for item in results:
        lines.extend([
            f"## {item['case_id']} - {item['case_name']}",
            '',
            f"- 输入摘要: {item['input_summary']}",
            f"- prompt_ready_text: {'已生成' if item.get('prompt_ready_text') else '未生成'}",
            f"- 风险确认数: {len(item.get('risk_analysis', {}).get('confirmed_risks', []))}",
            f"- 措施推荐数: {len(item.get('measure_recommendation', {}).get('recommended_measures', []))}",
            f"- 监测要求数: {len(item.get('monitoring_requirements', {}).get('monitoring_items', []))}",
            f"- 规范约束数: {len(item.get('standard_constraints', {}).get('constraints', []))}",
            f"- 人工复核项数: {len(item.get('human_review_required', []))}",
            ''
        ])
    lines.extend([
        '## 评价摘要',
        '',
        f"- case_success_rate: {metrics['case_success_rate']}",
        f"- evidence_coverage_rate: {metrics['evidence_coverage_rate']}",
        f"- source_file_coverage_rate: {metrics['source_file_coverage_rate']}",
        f"- priority_coverage_rate: {metrics['priority_coverage_rate']}",
        f"- no_fabrication_rate: {metrics['no_fabrication_rate']}",
    ])
    return '\n'.join(lines)


def main():
    results = run_all_joint_cases()
    OUTPUT_JSON.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    metrics = run_evaluation(OUTPUT_JSON)
    markdown = _build_markdown(results, metrics)
    OUTPUT_MD.write_text(markdown, encoding='utf-8')
    REPORT_MD.write_text(markdown, encoding='utf-8')
    print(json.dumps({
        'case_count': len(results),
        'success_count': metrics['success_count'],
        'prompt_count': metrics['prompt_count'],
        'no_fabrication_rate': metrics['no_fabrication_rate'],
    }, ensure_ascii=False))


if __name__ == '__main__':
    main()
