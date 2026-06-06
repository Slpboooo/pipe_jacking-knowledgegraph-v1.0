#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.3 第七步：增强写入 dry-run 服务
"""

import os
import sys
import csv
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EnhancementWriteDryRun:
    def __init__(self, review_dir, reports_dir, outputs_dir):
        self.review_dir = review_dir
        self.reports_dir = reports_dir
        self.outputs_dir = outputs_dir
        os.makedirs(reports_dir, exist_ok=True)
        os.makedirs(outputs_dir, exist_ok=True)
        
    def load_completed(self):
        """加载审核完成的候选"""
        path = os.path.join(self.review_dir, 'enhancement_review_completed_20.csv')
        if not os.path.exists(path):
            logger.error(f"审核完成文件不存在: {path}")
            return []
            
        completed = []
        with open(path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                completed.append(row)
                
        return completed
        
    def generate_plan(self):
        """生成写入计划"""
        completed = self.load_completed()
        
        if not completed:
            return None
            
        plan = {
            'timestamp': datetime.now().isoformat(),
            'total_candidates': len(completed),
            'write_allowed': [],
            'skip': [],
            'stats': {
                'ALIAS_OF': 0,
                'BELONGS_TO': 0,
                'CANDIDATE_RISK_CHAIN': 0,
                'NO_WRITE': 0,
                'NEED_MORE_REVIEW': 0
            }
        }
        
        for c in completed:
            if c.get('write_allowed') == 'true':
                action = c.get('write_action', '')
                plan['write_allowed'].append(c)
                if action == 'WRITE_ALIAS_OF':
                    plan['stats']['ALIAS_OF'] += 1
                elif action == 'WRITE_BELONGS_TO':
                    plan['stats']['BELONGS_TO'] += 1
                elif action == 'CREATE_CANDIDATE_RISK_CHAIN':
                    plan['stats']['CANDIDATE_RISK_CHAIN'] += 1
            else:
                plan['skip'].append(c)
                action = c.get('write_action', '')
                if action == 'NO_WRITE':
                    plan['stats']['NO_WRITE'] += 1
                elif action == 'NEED_MORE_REVIEW':
                    plan['stats']['NEED_MORE_REVIEW'] += 1
                    
        return plan
        
    def generate_report(self, plan):
        """生成 dry-run 报告"""
        if not plan:
            return None
            
        md = f"""# V4.3 增强写入 Dry-run 报告

**生成时间**: {plan['timestamp']}

---

## 1. 概览

| 指标 | 数量 |
|------|------|
| 总候选数 | {plan['total_candidates']} |
| 允许写入 | {len(plan['write_allowed'])} |
| 跳过（不写入） | {len(plan['skip'])} |

## 2. 写入操作分布

| 操作 | 数量 |
|------|------|
"""
        
        for action, count in plan['stats'].items():
            md += f"| {action} | {count} |\n"
            
        md += """
## 3. 将写入的候选

| candidate_id | 类型 | 源实体 | 目标实体 | 操作 |
|--------------|------|--------|----------|------|
"""
        
        for c in plan['write_allowed']:
            cid = c.get('candidate_id', '')
            ctype = c.get('candidate_type', '')
            source = c.get('source_entity', c.get('entity_name', ''))
            target = c.get('target_entity', c.get('topic_name', ''))
            action = c.get('write_action', '')
            md += f"| {cid} | {ctype} | {source} | {target} | {action} |\n"
            
        md += """
## 4. 将跳过的候选

| candidate_id | 类型 | 决策 | 原因 |
|--------------|------|------|------|
"""
        
        for c in plan['skip']:
            cid = c.get('candidate_id', '')
            ctype = c.get('candidate_type', '')
            decision = c.get('review_decision', '')
            comment = c.get('review_comment', '')[:50]
            md += f"| {cid} | {ctype} | {decision} | {comment}... |\n"
            
        md += """
---

**注意**: 这是 dry-run 报告，不会实际写入 Neo4j。
实际写入需要运行 enhancement_writer.py。
"""
        
        report_path = os.path.join(self.reports_dir, 'enhancement_write_dry_run_report.md')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(md)
            
        plan_path = os.path.join(self.outputs_dir, 'enhancement_write_plan.json')
        with open(plan_path, 'w', encoding='utf-8') as f:
            json.dump(plan, f, ensure_ascii=False, indent=2)
            
        logger.info(f"Dry-run 报告已生成: {report_path}")
        return report_path, plan_path


if __name__ == '__main__':
    base = "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_3_human_review_graph_enhancement_writeback"
    review_dir = os.path.join(base, 'review')
    reports_dir = os.path.join(base, 'reports')
    outputs_dir = os.path.join(base, 'outputs')
    
    dry_run = EnhancementWriteDryRun(review_dir, reports_dir, outputs_dir)
    plan = dry_run.generate_plan()
    dry_run.generate_report(plan)
    
    if plan:
        print(f"Dry-run 完成: {plan['total_candidates']} 个候选")
        print(f"将写入: {len(plan['write_allowed'])} 个")
        print(f"跳过: {len(plan['skip'])} 个")
