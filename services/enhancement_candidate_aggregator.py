#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2 第九步：增强候选汇总服务
汇总所有候选类型到一个总表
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


class EnhancementCandidateAggregator:
    def __init__(self, outputs_dir):
        self.outputs_dir = outputs_dir
        
    def load_candidates(self, filename):
        """加载候选文件"""
        filepath = os.path.join(self.outputs_dir, filename)
        if not os.path.exists(filepath):
            logger.warning(f"文件不存在: {filepath}")
            return []
            
        candidates = []
        try:
            if filename.endswith('.jsonl'):
                with open(filepath, 'r', encoding='utf-8') as f:
                    for line in f:
                        if line.strip():
                            candidates.append(json.loads(line))
            elif filename.endswith('.csv'):
                with open(filepath, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        candidates.append(row)
        except Exception as e:
            logger.error(f"读取文件失败 {filepath}: {e}")
            
        return candidates
        
    def run_aggregation(self):
        """执行汇总"""
        all_candidates = []
        
        files_to_load = [
            ('entity_normalization_candidates.jsonl', 'ENTITY_NORMALIZATION', 'entity_normalization'),
            ('alias_of_candidates.jsonl', 'ALIAS_OF', 'alias_candidates'),
            ('topic_attachment_candidates.jsonl', 'BELONGS_TO', 'topic_attachment'),
            ('risk_chain_candidates.jsonl', 'RISK_CHAIN', 'risk_chain'),
            ('unmatched_review_kg_update_candidates.jsonl', 'KG_UPDATE', 'kg_update'),
        ]
        
        for filename, candidate_type, source in files_to_load:
            candidates = self.load_candidates(filename)
            
            for c in candidates:
                c['candidate_type'] = candidate_type
                c['source'] = source
                c['candidate_id'] = f"V42-{candidate_type}-{len(all_candidates)+1:04d}"
                c['created_at'] = datetime.now().isoformat()
                c['need_human_review'] = 'YES' if c.get('review_status') == 'PENDING' else 'NO'
                
                c['confidence_score'] = self._parse_confidence(c.get('confidence', 'MEDIUM'))
                c['priority_score'] = self._parse_priority(c.get('priority', 'P3'))
                
                all_candidates.append(c)
                
        all_candidates.sort(key=lambda x: (x.get('priority_score', 99), x.get('confidence_score', 0)), reverse=True)
        
        for i, c in enumerate(all_candidates, 1):
            c['candidate_id'] = f"V42-{c['candidate_type']}-{i:04d}"
            
        return all_candidates
        
    def _parse_confidence(self, confidence):
        """解析置信度分数"""
        score_map = {
            'HIGH': 3,
            'MEDIUM': 2,
            'LOW': 1,
            'P1': 1,
            'P2': 2,
            'P3': 3,
            'P4': 4,
        }
        return score_map.get(str(confidence), 2)
        
    def _parse_priority(self, priority):
        """解析优先级分数"""
        priority_map = {
            'P1': 4,
            'P2': 3,
            'P3': 2,
            'P4': 1,
        }
        return priority_map.get(str(priority), 2)
        
    def save_all_candidates(self, candidates, csv_path, jsonl_path):
        """保存所有候选"""
        if not candidates:
            logger.warning("没有候选需要保存")
            return
            
        os.makedirs(os.path.dirname(csv_path), exist_ok=True)
        
        if candidates:
            fieldnames = list(candidates[0].keys())
            
            with open(csv_path, 'w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
                writer.writeheader()
                writer.writerows(candidates)
                
        with open(jsonl_path, 'w', encoding='utf-8') as f:
            for c in candidates:
                f.write(json.dumps(c, ensure_ascii=False) + '\n')
                
        logger.info(f"汇总候选已保存: {csv_path}, {jsonl_path}")
        
        self._generate_summary_report(candidates)
        
    def _generate_summary_report(self, candidates):
        """生成汇总报告"""
        type_counts = Counter(c.get('candidate_type', 'UNKNOWN') for c in candidates)
        source_counts = Counter(c.get('source', 'UNKNOWN') for c in candidates)
        priority_counts = Counter(c.get('priority', 'UNKNOWN') for c in candidates)
        confidence_counts = Counter(c.get('confidence', 'UNKNOWN') for c in candidates)
        
        pending_count = sum(1 for c in candidates if c.get('review_status') == 'PENDING')
        
        report = f"""# V4.2 增强候选汇总报告

**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**候选总数**: {len(candidates)}

---

## 1. 候选类型分布

| 候选类型 | 数量 | 占比 |
|----------|------|------|
"""
        for ctype, count in type_counts.most_common():
            pct = count / len(candidates) * 100
            report += f"| {ctype} | {count} | {pct:.1f}% |\n"
            
        report += """
## 2. 来源分布

| 来源 | 数量 |
|------|------|
"""
        for source, count in source_counts.most_common():
            report += f"| {source} | {count} |\n"
            
        report += """
## 3. 优先级分布

| 优先级 | 数量 |
|--------|------|
"""
        for priority in ['P1', 'P2', 'P3', 'P4']:
            count = priority_counts.get(priority, 0)
            report += f"| {priority} | {count} |\n"
            
        report += """
## 4. 置信度分布

| 置信度 | 数量 |
|--------|------|
"""
        for conf in ['HIGH', 'MEDIUM', 'LOW']:
            count = confidence_counts.get(conf, 0)
            report += f"| {conf} | {count} |\n"
            
        report += f"""
## 5. 待审核数量

| 状态 | 数量 |
|------|------|
| 待审核 (PENDING) | {pending_count} |
| 已审核 | {len(candidates) - pending_count} |

---

## 汇总结论

- 共生成 **{len(candidates)}** 个增强候选
- 实体归一候选: **{type_counts.get('ENTITY_NORMALIZATION', 0)}** 个
- 别名候选: **{type_counts.get('ALIAS_OF', 0)}** 个
- 主题挂接候选: **{type_counts.get('BELONGS_TO', 0)}** 个
- 风险链候选: **{type_counts.get('RISK_CHAIN', 0)}** 个
- 补图候选: **{type_counts.get('KG_UPDATE', 0)}** 个

**建议**: 所有候选需经人工审核后再写入正式图谱。
"""
        
        report_path = os.path.join(self.outputs_dir, 'aggregation_summary_report.md')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report)
            
        logger.info(f"汇总报告已生成: {report_path}")


if __name__ == '__main__':
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    outputs_dir = os.path.join(base_dir, 'outputs')
    
    aggregator = EnhancementCandidateAggregator(outputs_dir)
    all_candidates = aggregator.run_aggregation()
    
    print(f"汇总完成，共 {len(all_candidates)} 个候选")
