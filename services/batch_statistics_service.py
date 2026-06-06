# -*- coding: utf-8 -*-
import json
from pathlib import Path
from collections import Counter
from typing import Dict, List, Any


def calculate_batch_statistics(batch_results: List[Dict]) -> Dict:
    total = len(batch_results)
    success = sum(1 for p in batch_results if p.get('status') == 'SUCCESS')
    failed = sum(1 for p in batch_results if p.get('status') == 'FAILED')
    partial = sum(1 for p in batch_results if p.get('status') == 'PARTIAL_SUCCESS')
    pending = sum(1 for p in batch_results if p.get('status') == 'REVIEW_PENDING')
    review_done = sum(1 for p in batch_results if p.get('status') == 'REVIEW_COMPLETED')

    total_errors = sum(len(p.get('errors', [])) for p in batch_results)
    total_review_items = sum(len(p.get('review_results', [])) for p in batch_results)
    avg_review_items = total_review_items / total if total else 0

    decision_counter = Counter()
    final_status_counter = Counter()
    item_type_counter = Counter()
    error_type_counter = Counter()
    stage_time_counter = Counter()
    total_evidence = 0

    for p in batch_results:
        for r in p.get('review_results', []):
            decision_counter[r.get('review_decision', '')] += 1
            final_status_counter[r.get('final_status', '')] += 1
            item_type_counter[r.get('item_type', '')] += 1

        for e in p.get('errors', []):
            error_type_counter[e.get('error_type', 'UNKNOWN')] += 1

        evidence_list = p.get('evidence_summary', [])
        total_evidence += len(evidence_list)

        stages = p.get('stages', {})
        for stage_name, stage_data in stages.items():
            dur = stage_data.get('duration_seconds', 0)
            if dur:
                stage_time_counter[stage_name] += dur

    avg_stage_times = {
        k: round(v / max(success, 1), 2)
        for k, v in stage_time_counter.items()
    }

    return {
        'total_projects': total,
        'success_count': success,
        'failed_count': failed,
        'partial_success_count': partial,
        'review_pending_count': pending,
        'review_completed_count': review_done,
        'success_rate': round(success / total * 100, 1) if total else 0,
        'total_errors': total_errors,
        'total_review_items': total_review_items,
        'avg_review_items_per_project': round(avg_review_items, 1),
        'total_evidence_count': total_evidence,
        'review_decision_distribution': dict(decision_counter),
        'final_status_distribution': dict(final_status_counter),
        'item_type_distribution': dict(item_type_counter),
        'error_type_distribution': dict(error_type_counter),
        'avg_stage_duration_seconds': avg_stage_times,
    }


def save_statistics(stats: Dict, output_dir: Path, report_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)

    json_path = output_dir / 'batch_statistics.json'
    json_path.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding='utf-8')

    md_lines = ['# V4.0 离线批处理统计报告', '',
                f'## 总体概况',
                f'- 工程任务总数: {stats["total_projects"]}',
                f'- 成功: {stats["success_count"]}',
                f'- 失败: {stats["failed_count"]}',
                f'- 部分成功: {stats["partial_success_count"]}',
                f'- 成功率: {stats["success_rate"]}%',
                f'- 错误总数: {stats["total_errors"]}',
                f'- 审查项总数: {stats["total_review_items"]}',
                f'- 平均每任务审查项: {stats["avg_review_items_per_project"]}',
                f'- 证据条目总数: {stats["total_evidence_count"]}',
                '', '## 审查决策分布']
    for k, v in sorted(stats['review_decision_distribution'].items()):
        md_lines.append(f'- {k}: {v}')
    md_lines.extend(['', '## 最终状态分布'])
    for k, v in sorted(stats['final_status_distribution'].items()):
        md_lines.append(f'- {k}: {v}')
    md_lines.extend(['', '## 审查项类型分布'])
    for k, v in sorted(stats['item_type_distribution'].items()):
        md_lines.append(f'- {k}: {v}')
    md_lines.extend(['', '## 错误类型分布'])
    for k, v in sorted(stats['error_type_distribution'].items()):
        md_lines.append(f'- {k}: {v}')
    md_lines.extend(['', '## 各阶段平均耗时（秒）'])
    for k, v in sorted(stats['avg_stage_duration_seconds'].items()):
        md_lines.append(f'- {k}: {v}')
    md_lines.append('')

    (report_dir / 'batch_statistics_report.md').write_text('\n'.join(md_lines), encoding='utf-8')
