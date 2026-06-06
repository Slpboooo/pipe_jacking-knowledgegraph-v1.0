# -*- coding: utf-8 -*-
import json
from pathlib import Path

from evaluation.evaluation_metrics import calculate_metrics

ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = ROOT / 'outputs' / 'joint_test_results.json'
OUTPUT_JSON = ROOT / 'outputs' / 'v3_2_evaluation_metrics.json'
OUTPUT_MD = ROOT / 'reports' / 'v3_2_evaluation_report.md'


def run_evaluation(input_file: Path = INPUT_FILE):
    results = json.loads(input_file.read_text(encoding='utf-8'))
    metrics = calculate_metrics(results)
    OUTPUT_JSON.write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding='utf-8')
    report = '\n'.join([
        '# V3.2 评价报告',
        '',
        f"- case_success_rate: {metrics['case_success_rate']}",
        f"- evidence_coverage_rate: {metrics['evidence_coverage_rate']}",
        f"- source_file_coverage_rate: {metrics['source_file_coverage_rate']}",
        f"- priority_coverage_rate: {metrics['priority_coverage_rate']}",
        f"- parameter_completion_coverage: {metrics['parameter_completion_coverage']}",
        f"- risk_recall_coverage: {metrics['risk_recall_coverage']}",
        f"- measure_recommendation_coverage: {metrics['measure_recommendation_coverage']}",
        f"- monitoring_coverage: {metrics['monitoring_coverage']}",
        f"- standard_constraint_coverage: {metrics['standard_constraint_coverage']}",
        f"- no_fabrication_rate: {metrics['no_fabrication_rate']}",
        f"- human_review_flag_rate: {metrics['human_review_flag_rate']}",
        f"- limitation_generation_rate: {metrics['limitation_generation_rate']}",
    ])
    OUTPUT_MD.write_text(report, encoding='utf-8')
    return metrics


if __name__ == '__main__':
    run_evaluation()
