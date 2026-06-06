#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.5 第三步：筛选小批量写入候选
"""

import os
import sys
import csv
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class V45CandidateSelector:
    def __init__(self, outputs_dir):
        self.outputs_dir = outputs_dir
        os.makedirs(outputs_dir, exist_ok=True)
        
        self.uri = os.environ.get('NEO4J_URI', 'bolt://localhost:7687')
        self.user = os.environ.get('NEO4J_USER', 'neo4j')
        self.password = os.environ.get('NEO4J_PASSWORD', '')
        self.driver = None
        
        self.preferred_alias = [
            ('工作坑', '工作井'),
            ('顶进井', '工作井'),
            ('接收坑', '接收井'),
            ('粉质粘土', '粉质黏土'),
            ('沉降观测', '沉降监测'),
            ('管线保护', '既有管线保护'),
        ]
        
        self.preferred_belongs_to = [
            ('工作井', '工作井'),
            ('接收井', '接收井'),
            ('注浆', '注浆控制'),
            ('补浆', '注浆控制'),
            ('沉降', '沉降监测'),
            ('管线', '管线保护'),
            ('燃气管线', '管线保护'),
            ('粉砂层', '地层与水文'),
            ('地下水', '地层与水文'),
            ('规范要求', '规范约束'),
            ('强制要求', '规范约束'),
        ]
        
    def connect(self):
        if not self.password:
            return False
        try:
            from neo4j import GraphDatabase
            self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
            self.driver.verify_connectivity()
            return True
        except Exception as e:
            logger.error(f"Neo4j 连接失败: {e}")
            return False
            
    def close(self):
        if self.driver:
            self.driver.close()
            
    def check_entity_exists(self, name):
        """检查实体是否存在"""
        if not self.driver:
            return False
            
        with self.driver.session() as session:
            result = session.run("MATCH (e:Entity {name: $name}) RETURN e LIMIT 1", name=name)
            return result.single() is not None
            
    def select_candidates(self):
        """筛选候选"""
        candidates = []
        
        for i, (source, target) in enumerate(self.preferred_alias):
            source_exists = self.check_entity_exists(source)
            target_exists = self.check_entity_exists(target)
            
            candidates.append({
                'candidate_id': f'V45-ALIAS-{i+1:02d}',
                'candidate_type': 'ALIAS_OF',
                'source_entity': source,
                'target_entity': target,
                'suggested_relation': 'ALIAS_OF',
                'confidence': 'HIGH',
                'source_exists': source_exists,
                'target_exists': target_exists,
                'write_allowed': source_exists and target_exists,
                'skip_reason': '' if (source_exists and target_exists) else f"实体不存在: source={source_exists}, target={target_exists}",
                'review_status': 'PENDING'
            })
            
        for i, (source, topic) in enumerate(self.preferred_belongs_to):
            source_exists = self.check_entity_exists(source)
            
            candidates.append({
                'candidate_id': f'V45-BELONGS-{i+1:02d}',
                'candidate_type': 'BELONGS_TO',
                'source_entity': source,
                'target_entity': topic,
                'suggested_relation': 'BELONGS_TO',
                'confidence': 'HIGH',
                'source_exists': source_exists,
                'target_exists': True,
                'write_allowed': source_exists,
                'skip_reason': '' if source_exists else f"实体不存在: source={source_exists}",
                'review_status': 'PENDING'
            })
            
        return candidates
        
    def save_candidates(self, candidates):
        """保存候选"""
        json_path = os.path.join(self.outputs_dir, 'v4_5_write_candidates.json')
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(candidates, f, ensure_ascii=False, indent=2)
            
        all_fields = set()
        for c in candidates:
            all_fields.update(c.keys())
        fieldnames = sorted(list(all_fields))
        
        csv_path = os.path.join(self.outputs_dir, 'v4_5_write_candidates.csv')
        with open(csv_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(candidates)
            
        logger.info(f"候选保存: {len(candidates)} 个")
        return csv_path, json_path


if __name__ == '__main__':
    base = "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_5_topic_attachment_writeback_adapter"
    outputs_dir = os.path.join(base, 'outputs')
    
    selector = V45CandidateSelector(outputs_dir)
    if selector.connect():
        candidates = selector.select_candidates()
        selector.save_candidates(candidates)
        
        alias_writeable = sum(1 for c in candidates if c['candidate_type'] == 'ALIAS_OF' and c['write_allowed'])
        belongs_writeable = sum(1 for c in candidates if c['candidate_type'] == 'BELONGS_TO' and c['write_allowed'])
        
        print(f"ALIAS_OF 可写入: {alias_writeable}")
        print(f"BELONGS_TO 可写入: {belongs_writeable}")
        
        selector.close()
