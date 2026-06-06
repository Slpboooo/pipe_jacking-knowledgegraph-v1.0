#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.3 第四步：增强候选采样器
从 V4.2b reviewed 候选中抽取待审核候选
"""

import os
import sys
import csv
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EnhancementCandidateSampler:
    def __init__(self, inputs_dir, review_dir):
        self.inputs_dir = inputs_dir
        self.review_dir = review_dir
        os.makedirs(review_dir, exist_ok=True)
        
    def load_candidates(self):
        """加载 reviewed 候选"""
        candidates = []
        
        files = [
            'entity_normalization_candidates_reviewed.csv',
            'alias_of_candidates_reviewed.csv',
            'topic_attachment_candidates_reviewed.csv',
            'risk_chain_candidates_reviewed.csv'
        ]
        
        for filename in files:
            path = os.path.join(self.inputs_dir, filename)
            if not os.path.exists(path):
                logger.warning(f"文件不存在: {path}")
                continue
                
            with open(path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    row['_source_file'] = filename
                    candidates.append(row)
                    
        return candidates
        
    def sample_candidates(self, total=20):
        """采样候选"""
        candidates = self.load_candidates()
        
        if not candidates:
            logger.error("没有候选可采样")
            return []
            
        priority1 = [c for c in candidates if c.get('candidate_validity') == 'VALID' and c.get('suggested_relation') == 'ALIAS_OF']
        priority2 = [c for c in candidates if c.get('candidate_validity') == 'VALID' and c.get('suggested_relation') == 'BELONGS_TO']
        priority3 = [c for c in candidates if c.get('candidate_validity') == 'VALID' and c.get('_source_file') == 'risk_chain_candidates_reviewed.csv']
        priority4 = [c for c in candidates if c.get('candidate_validity') == 'NEED_MANUAL_REVIEW']
        
        sampled = []
        sampled.extend(priority1[:8])
        sampled.extend(priority2[:8])
        sampled.extend(priority3[:2])
        sampled.extend(priority4[:2])
        
        sampled = sampled[:total]
        
        for c in sampled:
            c['candidate_id'] = self._generate_id(c)
            c['review_status'] = 'PENDING'
            c['reviewer_name'] = ''
            c['review_time'] = ''
            c['review_decision'] = ''
            c['review_comment'] = ''
            c['write_action'] = ''
            c['write_allowed'] = 'false'
            
        return sampled
        
    def _generate_id(self, candidate):
        """生成候选 ID"""
        ctype = candidate.get('candidate_type', 'UNKNOWN')
        source = candidate.get('source_entity', candidate.get('entity_name', ''))[:10]
        return f"V43-{ctype[:3].upper()}-{source}"
        
    def save_sample(self, sampled):
        """保存采样结果"""
        csv_path = os.path.join(self.review_dir, 'enhancement_review_sample_20.csv')
        json_path = os.path.join(self.review_dir, 'enhancement_review_sample_20.json')
        
        if not sampled:
            logger.warning("没有采样结果可保存")
            return
            
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(sampled, f, ensure_ascii=False, indent=2)
            
        all_fields = set()
        for c in sampled:
            all_fields.update(c.keys())
            
        fieldnames = sorted(list(all_fields))
        
        with open(csv_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(sampled)
            
        logger.info(f"采样完成，保存到: {csv_path}")
        return csv_path, json_path


if __name__ == '__main__':
    base = "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_3_human_review_graph_enhancement_writeback"
    inputs_dir = os.path.join(base, 'inputs')
    review_dir = os.path.join(base, 'review')
    
    sampler = EnhancementCandidateSampler(inputs_dir, review_dir)
    sampled = sampler.sample_candidates(20)
    sampler.save_sample(sampled)
    
    print(f"采样完成: {len(sampled)} 个候选")
