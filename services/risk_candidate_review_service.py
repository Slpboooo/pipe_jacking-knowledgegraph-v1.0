# -*- coding: utf-8 -*-
import json
from pathlib import Path

SRC = Path(r'D:\杂\知识库与知识图谱\KnowledgeGraph-based-on-Raw-text-A27-main\v2_3_graph_query_interface_review\query_results\risk_relation_candidates.csv')
OUT = Path(r'D:\杂\知识库与知识图谱\KnowledgeGraph-based-on-Raw-text-A27-main\v3_0_intelligent_kg_service\outputs\risk_candidates_for_review.csv')


def export_review_table():
    import csv
    fieldnames = ['source_unit_id', 'evidence_text', 'possible_head', 'suggested_relation', 'possible_tail', 'source_file', 'priority', 'category', 'confidence', 'review_status', 'reviewer_comment']
    with open(SRC, 'r', encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    cleaned_rows = []
    for row in rows:
        row['review_status'] = 'PENDING'
        row['reviewer_comment'] = ''
        cleaned_rows.append({key: row.get(key, '') for key in fieldnames})
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(cleaned_rows)
    return str(OUT), len(cleaned_rows)


if __name__ == '__main__':
    output, count = export_review_table()
    print(json.dumps({'output': output, 'count': count}, ensure_ascii=False))
