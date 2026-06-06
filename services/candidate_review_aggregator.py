#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2b 第九步：候选复核汇总服务
"""

import os
import sys
import csv
import json
import logging
from datetime import datetime
from collections import Counter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CandidateReviewAggregator:
    def __init__(self, inputs_dir, outputs_dir, reports_dir):
        self.inputs_dir = inputs_dir
        self.outputs_dir = outputs_dir
        self.reports_dir = reports_dir
        os.makedirs(outputs_dir, exist_ok=True)
        os.makedirs(reports_dir, exist_ok=True)
        
    def load_reviewed(self, filename):
        path = os.path.join(self.outputs_dir, filename)
        if not os.path.exists(path):
            logger.warning(f"文件不存在: {path}")
            return []
        candidates = []
        with open(path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                candidates.append(row)
        return candidates
        
    def aggregate(self):
        """汇总所有复核结果"""
        all_reviewed = []
        
        files = [
            ('entity_normalization_candidates_reviewed.csv', 'ENTITY_NORMALIZATION'),
            ('alias_of_candidates_reviewed.csv', 'ALIAS_OF'),
            ('topic_attachment_candidates_reviewed.csv', 'BELONGS_TO'),
            ('risk_chain_candidates_reviewed.csv', 'RISK_CHAIN'),
        ]
        
        for filename, ctype in files:
            candidates = self.load_reviewed(filename)
            for c in candidates:
                c['candidate_type'] = ctype
                c['reviewed_at'] = datetime.now().isoformat()
                all_reviewed.append(c)
                
        return all_reviewed
        
    def calculate_stats(self, all_reviewed):
        """计算统计"""
        total = len(all_reviewed)
        validity_counts = Counter(c.get('candidate_validity', 'UNKNOWN') for c in all_reviewed)
        type_counts = Counter(c.get('candidate_type', 'UNKNOWN') for c in all_reviewed)
        
        return {
            'total': total,
            'valid': validity_counts.get('VALID', 0),
            'weak': validity_counts.get('WEAK', 0),
            'invalid': validity_counts.get('INVALID', 0),
            'need_manual_review': validity_counts.get('NEED_MANUAL_REVIEW', 0),
            'by_type': dict(type_counts)
        }
        
    def save_all_reviewed(self, all_reviewed):
        """保存所有复核结果"""
        path = os.path.join(self.outputs_dir, 'graph_enhancement_candidates_reviewed_all.csv')
        
        if not all_reviewed:
            logger.warning("没有复核结果可保存")
            return path
            
        import json
        with open(path, 'w', encoding='utf-8', newline='') as f:
            f.write(','.join(all_reviewed[0].keys()) + '\n')
            for c in all_reviewed:
                line = ','.join([str(c.get(k, '')).replace(',', ';') for k in c.keys()])
                f.write(line + '\n')
            
        jsonl_path = os.path.join(self.outputs_dir, 'graph_enhancement_candidates_reviewed_all.jsonl')
        with open(jsonl_path, 'w', encoding='utf-8') as f:
            for c in all_reviewed:
                f.write(json.dumps(c, ensure_ascii=False) + '\n')
                
        return path
        
    def generate_report(self, all_reviewed, stats):
        """生成汇总报告"""
        md = f"""# V4.2b 候选复核汇总报告

**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 1. 复核统计

| 指标 | 数量 |
|------|------|
| 原始候选总数 | {stats['total']} |
| **VALID** | {stats['valid']} |
| **WEAK** | {stats['weak']} |
| **INVALID** | {stats['invalid']} |
| **NEED_MANUAL_REVIEW** | {stats['need_manual_review']} |

## 2. 各类型分布

| 候选类型 | 数量 |
|----------|------|
"""
        for ctype, count in stats['by_type'].items():
            md += f"| {ctype} | {count} |\n"
            
        md += """
## 3. 有效性分布

| 有效性 | 数量 | 占比 |
|--------|------|------|
"""
        for validity in ['VALID', 'NEED_MANUAL_REVIEW', 'WEAK', 'INVALID']:
            count = stats.get(validity.lower().replace('_', ''), 0)
            if validity == 'VALID':
                count = stats.get('valid', 0)
            elif validity == 'WEAK':
                count = stats.get('weak', 0)
            elif validity == 'INVALID':
                count = stats.get('invalid', 0)
            elif validity == 'NEED_MANUAL_REVIEW':
                count = stats.get('need_manual_review', 0)
            pct = count / stats['total'] * 100 if stats['total'] > 0 else 0
            md += f"| {validity} | {count} | {pct:.1f}% |\n"
            
        md += """
## 4. 进入 V4.3 的建议

| 类别 | 数量 | 建议 |
|------|------|------|
| VALID | {valid} | 可直接进入 V4.3 人工审核 |
| NEED_MANUAL_REVIEW | {need_review} | 需人工审核后决定 |
| WEAK | {weak} | 建议保留但不优先 |
| INVALID | {invalid} | 不建议采纳 |

**可进入 V4.3 人工审核的候选**: {ready} 个

---

## 汇总结论

"""
        
        ready = stats['valid'] + stats['need_manual_review']
        md = md.format(
            valid=stats['valid'],
            need_review=stats['need_manual_review'],
            weak=stats['weak'],
            invalid=stats['invalid'],
            ready=ready
        )
        
        if ready > 0:
            md += f"\n共 **{ready}** 个候选可进入 V4.3 人工审核。"
        else:
            md += "\n当前没有候选可直接进入 V4.3，需先修复 INVALID 候选。"
            
        report_path = os.path.join(self.reports_dir, 'graph_enhancement_candidate_review_report.md')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(md)
            
        logger.info(f"复核报告已生成: {report_path}")
        return report_path, ready


if __name__ == '__main__':
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    inputs_dir = os.path.join(base_dir, 'inputs')
    outputs_dir = os.path.join(base_dir, 'outputs')
    reports_dir = os.path.join(base_dir, 'reports')
    
    aggregator = CandidateReviewAggregator(inputs_dir, outputs_dir, reports_dir)
    all_reviewed = aggregator.aggregate()
    stats = aggregator.calculate_stats(all_reviewed)
    aggregator.save_all_reviewed(all_reviewed)
    report_path, ready = aggregator.generate_report(all_reviewed, stats)
    
    print(f"汇总完成，共 {stats['total']} 个候选，VALID: {stats['valid']}，可进入 V4.3: {ready}")
