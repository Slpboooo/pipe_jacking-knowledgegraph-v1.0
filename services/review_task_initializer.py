# -*- coding: utf-8 -*-
import csv
import json
import uuid
from pathlib import Path
from datetime import datetime
from typing import List, Dict

ROOT = Path(__file__).resolve().parents[1]
PENDING_JSON = ROOT / 'review_cases' / 'review_items_pending.json'
OUTPUT_JSON = ROOT / 'outputs' / 'review_tasks_initialized.json'
OUTPUT_CSV = ROOT / 'outputs' / 'review_tasks_initialized.csv'


def _group_by_case(items: List[Dict]) -> Dict[str, List[Dict]]:
    groups = {}
    for item in items:
        review_case_id = item.get('review_case_id', 'REVIEW-UNKNOWN')
        groups.setdefault(review_case_id, []).append(item)
    return groups


def initialize_review_tasks(pending_file: Path = PENDING_JSON,
                            output_json: Path = OUTPUT_JSON,
                            output_csv: Path = OUTPUT_CSV) -> List[Dict]:
    items = json.loads(pending_file.read_text(encoding='utf-8'))
    groups = _group_by_case(items)

    tasks = []
    for review_case_id, case_items in groups.items():
        source_case_id = case_items[0].get('source_case_id', '')
        task = {
            'review_case_id': review_case_id,
            'source_case_id': source_case_id,
            'case_name': case_items[0].get('case_name', ''),
            'task_type': case_items[0].get('task_type', ''),
            'review_status': 'PENDING',
            'item_count': len(case_items),
            'items': case_items,
            'reviewer': {'reviewer_id': '', 'reviewer_name': '', 'role': ''},
            'review_time': '',
            'created_at': datetime.now().isoformat(),
        }
        tasks.append(task)

    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_JSON.write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding='utf-8')

    # CSV version
    flat_rows = []
    for task in tasks:
        for item in task.get('items', []):
            flat_rows.append({
                'review_case_id': task['review_case_id'],
                'source_case_id': task['source_case_id'],
                'case_name': task['case_name'],
                'task_type': task['task_type'],
                'review_status': task['review_status'],
                'item_id': item.get('item_id', ''),
                'item_type': item.get('item_type', ''),
                'content': item.get('content', ''),
                'evidence_text': item.get('evidence_text', ''),
                'source_file': item.get('source_file', ''),
                'priority': item.get('priority', ''),
                'reason_for_review': item.get('reason_for_review', ''),
                'original_status': item.get('original_status', ''),
                'suggested_action': item.get('suggested_action', ''),
                'review_decision': '',
                'review_comment': '',
                'final_status': '',
                'evidence_status': '',
            })
    if flat_rows:
        with OUTPUT_CSV.open('w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=list(flat_rows[0].keys()))
            writer.writeheader()
            writer.writerows(flat_rows)

    return tasks


if __name__ == '__main__':
    tasks = initialize_review_tasks()
    print(f"初始化审查任务: {len(tasks)} 个案例")
