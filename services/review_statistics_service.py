# -*- coding: utf-8 -*-
import json
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
COMPLETED_FILE = ROOT / 'outputs' / 'review_results_completed.json'
STATS_JSON = ROOT / 'outputs' / 'review_statistics.json'
STATS_MD = ROOT / 'reports' / 'review_statistics_report.md'


def calculate_statistics(completed_file: Path = COMPLETED_FILE,
                        output_json: Path = STATS_JSON,
                        output_md: Path = STATS_MD) -> dict:
    tasks = json.loads(completed_file.read_text(encoding='utf-8'))

    decision_counter = Counter()
    final_status_counter = Counter()
    item_type_counter = Counter()
    priority_counter = Counter()
    reviewer_counter = Counter()
    p1_count = 0
    p2_count = 0
    total_items = 0

    for task in tasks:
        reviewer_name = task.get('reviewer', {}).get('reviewer_name', '未知')
        reviewer_counter[reviewer_name] += 1
        for result in task.get('review_results', []):
            total_items += 1
            decision = result.get('review_decision', '')
            final_status = result.get('final_status', '')
            item_type = result.get('item_type', '')
            priority = result.get('priority', '')
            decision_counter[decision] += 1
            final_status_counter[final_status] += 1
            item_type_counter[item_type] += 1
            if priority:
                priority_counter[priority] += 1
            if priority == 'P1':
                p1_count += 1
            elif priority == 'P2':
                p2_count += 1

    stats = {
        'total_review_tasks': len(tasks),
        'total_review_items': total_items,
        'pending_items': decision_counter.get('', 0),
        'decisions': dict(decision_counter),
        'final_status_distribution': dict(final_status_counter),
        'item_type_distribution': dict(item_type_counter),
        'priority_distribution': dict(priority_counter),
        'p1_items_reviewed': p1_count,
        'p2_items_reviewed': p2_count,
        'reviewer_distribution': dict(reviewer_counter),
    }

    STATS_JSON.parent.mkdir(parents=True, exist_ok=True)
    STATS_JSON.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding='utf-8')

    md_lines = [
        '# 人工审查统计报告',
        '',
        f'## 总体概况',
        f'- 审查任务总数: {stats["total_review_tasks"]}',
        f'- 待审查项总数: {stats["total_review_items"]}',
        f'- P1 项审查数: {stats["p1_items_reviewed"]}',
        f'- P2 项审查数: {stats["p2_items_reviewed"]}',
        '',
        '## 审查决策分布',
    ]
    for k, v in sorted(stats['decisions'].items()):
        md_lines.append(f'- {k}: {v}')
    md_lines.extend(['', '## 最终状态分布'])
    for k, v in sorted(stats['final_status_distribution'].items()):
        md_lines.append(f'- {k}: {v}')
    md_lines.extend(['', '## 审查项类型分布'])
    for k, v in sorted(stats['item_type_distribution'].items()):
        md_lines.append(f'- {k}: {v}')
    md_lines.extend(['', '## 优先级分布'])
    for k, v in sorted(stats['priority_distribution'].items()):
        md_lines.append(f'- {k}: {v}')
    md_lines.extend(['', '## 审查者分布'])
    for k, v in sorted(stats['reviewer_distribution'].items()):
        md_lines.append(f'- {k}: {v}')
    md_lines.append('')

    STATS_MD.parent.mkdir(parents=True, exist_ok=True)
    STATS_MD.write_text('\n'.join(md_lines), encoding='utf-8')

    return stats


if __name__ == '__main__':
    stats = calculate_statistics()
    print(f"统计完成: {stats['total_review_items']} 项审查，{stats['decisions'].get('APPROVE', 0)} 项通过")
