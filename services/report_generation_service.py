# -*- coding: utf-8 -*-
from typing import Dict, List


def generate_report_paragraph(question_result: Dict) -> str:
    evidence = question_result.get('evidence', [])
    if not evidence:
        return '当前图谱未返回足够证据，无法生成可靠的工程报告段落。'
    keywords = '、'.join(question_result.get('risk_points', [])[:3] or question_result.get('control_measures', [])[:3] or question_result.get('monitoring_items', [])[:3])
    source_files = '；'.join(sorted({e['source_file'] for e in evidence[:3]}))
    evidence_sentences = ' '.join([e['evidence_text'] for e in evidence[:2]])
    return (
        f"根据顶管工程知识图谱查询结果，当前问题与{keywords or '相关工程知识'}存在明确关联。"
        f"图谱证据显示：{evidence_sentences}。"
        f"上述结论主要来源于{source_files}中的原文证据，"
        f"可为工程风险识别、措施制定和监测控制提供依据。"
    )
