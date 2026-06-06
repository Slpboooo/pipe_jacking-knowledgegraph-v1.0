# -*- coding: utf-8 -*-
from typing import List, Dict


def build_evidence(rows: List[Dict], top_k: int = 10) -> List[Dict]:
    evidence = []
    seen = set()
    for row in rows:
        if row.get('evidence_text') and row.get('source_file'):
            key = (row['head'], row['relation'], row['tail'], row['source_file'], row['evidence_text'])
            if key not in seen:
                seen.add(key)
                evidence.append({
                    'head': row['head'],
                    'relation': row['relation'],
                    'tail': row['tail'],
                    'source_file': row['source_file'],
                    'evidence_text': row['evidence_text'],
                    'priority': row.get('priority', ''),
                    'category': row.get('category', ''),
                    'confidence': row.get('confidence', None),
                })
    return evidence[:top_k]
