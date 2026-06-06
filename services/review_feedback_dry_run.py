# -*- coding: utf-8 -*-
"""
Dry-run Service - Simulates the review feedback write without modifying Neo4j.
"""
import json
from pathlib import Path
from typing import Dict, List
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS_DIR = ROOT / 'outputs'
REPORTS_DIR = ROOT / 'reports'


def generate_dry_run_report(
    matched_file: Path = None,
    unmatched_file: Path = None,
) -> Dict:
    """Generate a dry-run report showing what would be written to Neo4j."""
    if matched_file is None:
        matched_file = OUTPUTS_DIR / 'review_feedback_matched.jsonl'
    if unmatched_file is None:
        unmatched_file = OUTPUTS_DIR / 'review_feedback_unmatched.jsonl'

    matched = []
    if matched_file.exists():
        with matched_file.open(encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    matched.append(json.loads(line))

    unmatched = []
    if unmatched_file.exists():
        with unmatched_file.open(encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    unmatched.append(json.loads(line))

    # Statistics
    decision_dist = {}
    status_dist = {}
    reviewer_dist = {}
    property_write_list = set()
    low_conf_count = 0

    for r in matched:
        decision_dist[r.get('review_decision', '')] = decision_dist.get(r.get('review_decision', ''), 0) + 1
        status_dist[r.get('final_status', '')] = status_dist.get(r.get('final_status', ''), 0) + 1
        reviewer = r.get('reviewer_name', '')
        reviewer_dist[reviewer] = reviewer_dist.get(reviewer, 0) + 1
        if r.get('match_confidence', 1.0) < 0.4:
            low_conf_count += 1
        for prop in ['review_decision', 'final_status', 'review_comment',
                     'reviewer_name', 'review_time']:
            if r.get(prop):
                property_write_list.add(prop)

    # Build report
    lines = [
        '# V4.1 审查结论回写 Dry-Run 报告',
        '',
        f'生成时间: {datetime.now().isoformat()}',
        '',
        '## 统计概览',
        f'- 待回写记录总数: {len(matched) + len(unmatched)}',
        f'- 成功匹配（将写入）: {len(matched)}',
        f'- 未匹配（不写入）: {len(unmatched)}',
        f'- 低置信匹配: {low_conf_count}',
        '',
        '## 审查决策分布（将写入 Neo4j）',
    ]
    for k, v in sorted(decision_dist.items()):
        lines.append(f'- {k}: {v}')

    lines.extend(['', '## 最终状态分布'])
    for k, v in sorted(status_dist.items()):
        lines.append(f'- {k}: {v}')

    lines.extend(['', '## 将写入 Neo4j 的属性'])
    for prop in sorted(property_write_list):
        lines.append(f'- {prop}')

    lines.extend(['', '## 低置信匹配项（建议人工复核后再写入）'])
    for r in matched:
        if r.get('match_confidence', 1.0) < 0.4:
            lines.append(f"- [{r.get('match_confidence', 0):.2f}] {r.get('feedback_record_id', '')}: {r.get('original_content', '')[:60]}")

    lines.extend(['', '## 未匹配项（将进入候选知识机制）'])
    for r in unmatched[:20]:
        lines.append(f"- {r.get('feedback_record_id', '')}: {r.get('original_content', '')[:60]}")

    if len(unmatched) > 20:
        lines.append(f'- ... 还有 {len(unmatched) - 20} 项未列出')

    lines.extend(['', '## 风险提示'])
    lines.append('- Dry-Run 仅模拟，不写入任何数据')
    lines.append('- 正式写入前请确保已创建备份')
    lines.append('- 低置信匹配项建议人工复核后再执行正式回写')

    report_path = REPORTS_DIR / 'review_feedback_dry_run_report.md'
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_path.write_text('\n'.join(lines), encoding='utf-8')

    return {
        'total': len(matched) + len(unmatched),
        'matched': len(matched),
        'unmatched': len(unmatched),
        'low_confidence': low_conf_count,
        'decision_distribution': decision_dist,
        'status_distribution': status_dist,
        'reviewer_distribution': reviewer_dist,
        'property_write_list': sorted(property_write_list),
    }


if __name__ == '__main__':
    result = generate_dry_run_report()
    print(f"Dry-Run 报告生成: {result['matched']} 条将写入, {result['unmatched']} 条未匹配")
