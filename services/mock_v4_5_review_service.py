#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.5 第四步：模拟人工审核
"""

import os
import sys
import csv
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MockV45ReviewService:
    def __init__(self, outputs_dir, review_dir):
        self.outputs_dir = outputs_dir
        self.review_dir = review_dir
        os.makedirs(review_dir, exist_ok=True)
        
    def load_candidates(self):
        path = os.path.join(self.outputs_dir, 'v4_5_write_candidates.csv')
        candidates = []
        with open(path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                candidates.append(row)
        return candidates
        
    def review_all(self):
        """审核所有候选"""
        candidates = self.load_candidates()
        
        for c in candidates:
            c['review_decision'] = ''
            c['review_comment'] = ''
            c['write_action'] = ''
            c['reviewer_name'] = 'V4.5 Mock Reviewer'
            c['review_time'] = datetime.now().isoformat()
            
            if c['write_allowed'] == 'True':
                if c['candidate_type'] == 'ALIAS_OF':
                    c['review_decision'] = 'APPROVE'
                    c['review_comment'] = 'ALIAS_OF 候选，两实体均存在，建议写入'
                    c['write_action'] = 'WRITE_ALIAS_OF'
                else:
                    c['review_decision'] = 'APPROVE'
                    c['review_comment'] = 'BELONGS_TO 候选，实体存在，允许创建 Topic'
                    c['write_action'] = 'WRITE_BELONGS_TO'
            else:
                c['review_decision'] = 'REQUIRE_MORE_EVIDENCE'
                c['review_comment'] = c.get('skip_reason', '实体不存在')
                c['write_action'] = 'NO_WRITE'
                
        return candidates
        
    def save_completed(self, completed):
        """保存审核结果"""
        json_path = os.path.join(self.review_dir, 'v4_5_review_completed.json')
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(completed, f, ensure_ascii=False, indent=2)
            
        all_fields = set()
        for c in completed:
            all_fields.update(c.keys())
        fieldnames = sorted(list(all_fields))
        
        csv_path = os.path.join(self.review_dir, 'v4_5_review_completed.csv')
        with open(csv_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(completed)
            
        logger.info(f"审核完成: {len(completed)} 个")
        return csv_path, json_path
        
    def get_stats(self, completed):
        stats = {'total': len(completed)}
        for c in completed:
            k = c.get('review_decision', '')
            stats[k] = stats.get(k, 0) + 1
        return stats


if __name__ == '__main__':
    base = "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_5_topic_attachment_writeback_adapter"
    outputs_dir = os.path.join(base, 'outputs')
    review_dir = os.path.join(base, 'review')
    
    service = MockV45ReviewService(outputs_dir, review_dir)
    completed = service.review_all()
    service.save_completed(completed)
    
    stats = service.get_stats(completed)
    print(f"审核统计: {stats}")
