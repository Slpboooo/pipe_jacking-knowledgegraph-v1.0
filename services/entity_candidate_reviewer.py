#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2b 第五步：实体归一候选复核服务
"""

import os
import sys
import csv
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EntityCandidateReviewer:
    def __init__(self, inputs_dir, outputs_dir):
        self.inputs_dir = inputs_dir
        self.outputs_dir = outputs_dir
        os.makedirs(outputs_dir, exist_ok=True)
        
        self.uri = os.environ.get('NEO4J_URI', 'bolt://localhost:7687')
        self.user = os.environ.get('NEO4J_USER', 'neo4j')
        self.password = os.environ.get('NEO4J_PASSWORD', '')
        self.driver = None
        
    def connect(self):
        if not self.password:
            logger.warning("NEO4J_PASSWORD 未设置，跳过实时验证")
            return False
            
        try:
            from neo4j import GraphDatabase
            self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
            self.driver.verify_connectivity()
            return True
        except Exception as e:
            logger.warning(f"Neo4j 连接失败: {e}")
            return False
            
    def close(self):
        if self.driver:
            self.driver.close()
            
    def load_candidates(self):
        """加载候选"""
        path = os.path.join(self.inputs_dir, 'entity_normalization_candidates.csv')
        if not os.path.exists(path):
            logger.error(f"文件不存在: {path}")
            return []
            
        candidates = []
        with open(path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                candidates.append(row)
                
        return candidates
        
    def check_entity_exists(self, name):
        """检查实体是否存在"""
        if not self.driver:
            return None, 0
            
        with self.driver.session() as session:
            query = """
            MATCH (n:Entity {name: $name})
            OPTIONAL MATCH (n)-[r]-()
            WITH n, count(r) as degree
            RETURN n IS NOT NULL as exists, degree
            """
            result = session.run(query, name=name)
            record = result.single()
            if record:
                return record['exists'], record['degree']
            return False, 0
            
    def review_candidates(self):
        """复核所有候选"""
        candidates = self.load_candidates()
        reviewed = []
        
        for c in candidates:
            source = c.get('source_entity', '')
            target = c.get('suggested_standard_entity', '')
            
            source_exists, source_degree = self.check_entity_exists(source)
            target_exists, target_degree = self.check_entity_exists(target)
            
            if source_exists is None:
                source_exists = "N/A"
                source_degree = c.get('source_degree', 0)
                
            if target_exists is None:
                target_exists = "N/A"
                target_degree = c.get('target_degree', 0)
                
            validity, reason, action = self.determine_validity(
                source_exists, target_exists, source_degree, target_degree, c
            )
            
            reviewed.append({
                'source_entity': source,
                'suggested_standard_entity': target,
                'candidate_type': c.get('candidate_type', ''),
                'source_exists': str(source_exists),
                'target_exists': str(target_exists),
                'source_degree': source_degree,
                'target_degree': target_degree,
                'candidate_validity': validity,
                'review_reason': reason,
                'suggested_action': action,
                'original_confidence': c.get('confidence', '')
            })
            
        return reviewed
        
    def determine_validity(self, source_exists, target_exists, source_deg, target_deg, candidate):
        """判断候选有效性"""
        if source_exists == "N/A":
            return "WEAK", "无法验证实体存在性（Neo4j 未连接）", "需人工确认"
            
        if not source_exists:
            return "INVALID", "源实体在 Neo4j 中不存在", "不建议采纳"
            
        if not target_exists:
            return "WEAK", "目标实体在 Neo4j 中不存在", "需先创建目标实体"
            
        ctype = candidate.get('candidate_type', '')
        
        if ctype == 'PLACEHOLDER':
            return "NEED_MANUAL_REVIEW", "指代型实体需人工确认具体指代对象", "需人工审核"
            
        if ctype == 'BOUNDARY_ISSUE':
            return "NEED_MANUAL_REVIEW", "实体边界问题需人工确认边界定义", "需人工审核"
            
        if source_deg > 0 and target_deg > 0:
            return "VALID", "源实体和目标实体都存在", "建议采纳"
            
        if source_deg > 0:
            return "WEAK", "目标实体度数低，可能需要先建立", "谨慎采纳"
            
        return "WEAK", "源实体度数低", "需人工确认"
        
    def save_reviewed(self, reviewed):
        """保存复核结果"""
        path = os.path.join(self.outputs_dir, 'entity_normalization_candidates_reviewed.csv')
        
        fieldnames = [
            'source_entity', 'suggested_standard_entity', 'candidate_type',
            'source_exists', 'target_exists', 'source_degree', 'target_degree',
            'candidate_validity', 'review_reason', 'suggested_action', 'original_confidence'
        ]
        
        with open(path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(reviewed)
            
        logger.info(f"实体归一候选复核完成，保存到: {path}")
        return path


if __name__ == '__main__':
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    inputs_dir = os.path.join(base_dir, 'inputs')
    outputs_dir = os.path.join(base_dir, 'outputs')
    
    reviewer = EntityCandidateReviewer(inputs_dir, outputs_dir)
    connected = reviewer.connect()
    
    reviewed = reviewer.review_candidates()
    reviewer.save_reviewed(reviewed)
    
    valid_count = sum(1 for r in reviewed if r['candidate_validity'] == 'VALID')
    print(f"复核完成，共 {len(reviewed)} 个候选，VALID: {valid_count}")
