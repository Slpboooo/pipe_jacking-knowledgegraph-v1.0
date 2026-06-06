#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.3 第五步：模拟人工审核服务
基于规则模拟人工审核决策
"""

import os
import sys
import csv
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MockEnhancementReviewService:
    def __init__(self, review_dir):
        self.review_dir = review_dir
        os.makedirs(review_dir, exist_ok=True)
        
    def load_sample(self):
        """加载待审核样本"""
        path = os.path.join(self.review_dir, 'enhancement_review_sample_20.csv')
        if not os.path.exists(path):
            logger.error(f"样本文件不存在: {path}")
            return []
            
        sampled = []
        with open(path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                sampled.append(row)
                
        return sampled
        
    def make_decision(self, candidate):
        """基于规则做出审核决策"""
        validity = candidate.get('candidate_validity', '')
        ctype = candidate.get('candidate_type', '')
        suggested_rel = candidate.get('suggested_relation', '')
        confidence = candidate.get('confidence', 'MEDIUM')
        review_reason = candidate.get('review_reason', '')
        
        reviewer_name = 'V4.3 Mock Reviewer'
        review_time = datetime.now().isoformat()
        
        if validity == 'VALID' and suggested_rel == 'ALIAS_OF':
            return {
                'review_decision': 'APPROVE',
                'review_comment': 'VALID ALIAS_OF，建议写入',
                'write_action': 'WRITE_ALIAS_OF',
                'write_allowed': 'true',
                'reviewer_name': reviewer_name,
                'review_time': review_time
            }
            
        elif validity == 'VALID' and suggested_rel == 'BELONGS_TO':
            return {
                'review_decision': 'APPROVE',
                'review_comment': 'VALID BELONGS_TO，建议写入主题挂接',
                'write_action': 'WRITE_BELONGS_TO',
                'write_allowed': 'true',
                'reviewer_name': reviewer_name,
                'review_time': review_time
            }
            
        elif ctype == 'RISK_CHAIN' or 'RISK_CHAIN' in str(candidate.get('_source_file', '')):
            if 'VALID' in validity and candidate.get('has_evidence') == 'Yes':
                return {
                    'review_decision': 'KEEP_PENDING',
                    'review_comment': '风险链候选保留为候选节点',
                    'write_action': 'CREATE_CANDIDATE_RISK_CHAIN',
                    'write_allowed': 'true',
                    'reviewer_name': reviewer_name,
                    'review_time': review_time
                }
            else:
                return {
                    'review_decision': 'KEEP_PENDING',
                    'review_comment': '风险链候选证据不足，保留待审核',
                    'write_action': 'NO_WRITE',
                    'write_allowed': 'false',
                    'reviewer_name': reviewer_name,
                    'review_time': review_time
                }
                
        elif validity == 'NEED_MANUAL_REVIEW':
            return {
                'review_decision': 'REQUIRE_MORE_EVIDENCE',
                'review_comment': '需要人工审核确认',
                'write_action': 'NEED_MORE_REVIEW',
                'write_allowed': 'false',
                'reviewer_name': reviewer_name,
                'review_time': review_time
            }
            
        elif validity == 'WEAK':
            return {
                'review_decision': 'REJECT',
                'review_comment': '候选置信度低，建议拒绝',
                'write_action': 'NO_WRITE',
                'write_allowed': 'false',
                'reviewer_name': reviewer_name,
                'review_time': review_time
            }
            
        else:
            return {
                'review_decision': 'KEEP_PENDING',
                'review_comment': '默认保留待审核',
                'write_action': 'NO_WRITE',
                'write_allowed': 'false',
                'reviewer_name': reviewer_name,
                'review_time': review_time
            }
            
    def review_all(self):
        """审核所有样本"""
        sampled = self.load_sample()
        
        if not sampled:
            logger.error("没有样本可审核")
            return []
            
        completed = []
        
        for c in sampled:
            decision = self.make_decision(c)
            c['reviewer_name'] = decision['reviewer_name']
            c['review_time'] = decision['review_time']
            c['review_decision'] = decision['review_decision']
            c['review_comment'] = decision['review_comment']
            c['write_action'] = decision['write_action']
            c['write_allowed'] = decision['write_allowed']
            completed.append(c)
            
        return completed
        
    def save_completed(self, completed):
        """保存审核完成结果"""
        if not completed:
            logger.warning("没有审核结果可保存")
            return
            
        csv_path = os.path.join(self.review_dir, 'enhancement_review_completed_20.csv')
        json_path = os.path.join(self.review_dir, 'enhancement_review_completed_20.json')
        
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(completed, f, ensure_ascii=False, indent=2)
            
        all_fields = set()
        for c in completed:
            all_fields.update(c.keys())
        fieldnames = sorted(list(all_fields))
        
        with open(csv_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(completed)
            
        logger.info(f"审核完成，保存到: {csv_path}")
        return csv_path, json_path
        
    def get_stats(self, completed):
        """统计审核结果"""
        decisions = {}
        write_actions = {}
        
        for c in completed:
            d = c.get('review_decision', '')
            w = c.get('write_action', '')
            decisions[d] = decisions.get(d, 0) + 1
            write_actions[w] = write_actions.get(w, 0) + 1
            
        return {
            'total': len(completed),
            'decisions': decisions,
            'write_actions': write_actions,
            'write_allowed_count': sum(1 for c in completed if c.get('write_allowed') == 'true')
        }


if __name__ == '__main__':
    base = "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_3_human_review_graph_enhancement_writeback"
    review_dir = os.path.join(base, 'review')
    
    service = MockEnhancementReviewService(review_dir)
    completed = service.review_all()
    service.save_completed(completed)
    
    stats = service.get_stats(completed)
    print(f"审核完成: {stats['total']} 个")
    print(f"审核决策: {stats['decisions']}")
    print(f"写入操作: {stats['write_actions']}")
    print(f"允许写入: {stats['write_allowed_count']} 个")
    print("\n注意: 当前为模拟人工审核，仅用于流程验证。")
