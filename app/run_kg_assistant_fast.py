# -*- coding: utf-8 -*-
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from services.intelligent_answer_service import answer_question

QUESTIONS_PATH = ROOT / 'examples' / 'engineering_questions.json'
OUT_JSON = ROOT / 'outputs' / 'engineering_question_answers.json'
OUT_MD = ROOT / 'outputs' / 'engineering_question_answers.md'

questions = json.loads(QUESTIONS_PATH.read_text(encoding='utf-8'))
results = []
for item in questions:
    item = dict(item)
    item['top_k'] = 6
    results.append(answer_question(item))
OUT_JSON.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
md = ['# 工程问题问答结果', '']
for res in results:
    md += [f"## {res['question']}", '', f"- answer_summary: {res['answer_summary']}", f"- limitations: {'; '.join(res['limitations']) if res['limitations'] else '无'}", f"- report_paragraph: {res['report_paragraph']}", '']
    for ev in res['evidence'][:2]:
        md.append(f"  - 证据: {ev['source_file']} | {ev['priority']} | {ev['evidence_text']}")
    md.append('')
OUT_MD.write_text('\n'.join(md), encoding='utf-8')
print(json.dumps({'answer_count': len(results)}, ensure_ascii=False))
