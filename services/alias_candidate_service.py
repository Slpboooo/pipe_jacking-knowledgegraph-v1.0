#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2 第五步：别名关系候选生成服务
根据实体归一候选生成 ALIAS_OF 候选关系
"""

import os
import sys
import csv
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AliasCandidateService:
    def __init__(self):
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.alias_rules = [
            {'source': '工作坑', 'target': '工作井', 'confidence': 'HIGH', 'reason': '坑井同义'},
            {'source': '顶进井', 'target': '工作井', 'confidence': 'HIGH', 'reason': '井类同义'},
            {'source': '接收坑', 'target': '接收井', 'confidence': 'HIGH', 'reason': '坑井同义'},
            {'source': '粉质粘土', 'target': '粉质黏土', 'confidence': 'HIGH', 'reason': '土质术语统一'},
            {'source': '沉降观测', 'target': '沉降监测', 'confidence': 'HIGH', 'reason': '观测监测统一'},
            {'source': '管线保护', 'target': '既有管线保护', 'confidence': 'MEDIUM', 'reason': '管线保护语义扩展'},
            {'source': '该顶管', 'target': '顶管', 'confidence': 'MEDIUM', 'reason': '指代消解'},
            {'source': '该工作井', 'target': '工作井', 'confidence': 'MEDIUM', 'reason': '指代消解'},
            {'source': '该接收井', 'target': '接收井', 'confidence': 'MEDIUM', 'reason': '指代消解'},
            {'source': '该管道', 'target': '管道', 'confidence': 'MEDIUM', 'reason': '指代消解'},
            {'source': '补浆', 'target': '注浆', 'confidence': 'HIGH', 'reason': '注浆操作变体'},
            {'source': '同步注浆', 'target': '注浆', 'confidence': 'HIGH', 'reason': '注浆时机变体'},
            {'source': '二次补浆', 'target': '注浆', 'confidence': 'HIGH', 'reason': '注浆操作变体'},
            {'source': '地表沉降', 'target': '沉降', 'confidence': 'HIGH', 'reason': '沉降主题统一'},
            {'source': '沉降监测', 'target': '沉降', 'confidence': 'MEDIUM', 'reason': '监测是沉降的子概念'},
            {'source': '沉降报警值', 'target': '沉降', 'confidence': 'MEDIUM', 'reason': '沉降相关参数'},
            {'source': '燃气管线', 'target': '管线', 'confidence': 'HIGH', 'reason': '管线类型统一'},
            {'source': '既有管线', 'target': '管线', 'confidence': 'MEDIUM', 'reason': '管线限定统一'},
            {'source': '工作坑', 'target': '顶进井', 'confidence': 'MEDIUM', 'reason': '工作坑即顶进井'},
        ]
        
    def generate_alias_candidates(self):
        """生成 ALIAS_OF 候选"""
        candidates = []
        
        for rule in self.alias_rules:
            candidates.append({
                'alias_id': f'ALIAS-{len(candidates)+1:03d}',
                'source_entity': rule['source'],
                'target_entity': rule['target'],
                'suggested_relation': 'ALIAS_OF',
                'reason': rule['reason'],
                'confidence': rule['confidence'],
                'direction': 'SOURCE_TO_TARGET',
                'review_status': 'PENDING',
                'candidate_type': 'ALIAS_OF'
            })
            
        return candidates
        
    def save_candidates(self, candidates, csv_path, jsonl_path):
        """保存候选结果"""
        if not candidates:
            logger.warning("没有别名候选需要保存")
            return
            
        os.makedirs(os.path.dirname(csv_path), exist_ok=True)
        
        fieldnames = [
            'alias_id', 'source_entity', 'target_entity', 'suggested_relation',
            'reason', 'confidence', 'direction', 'review_status', 'candidate_type'
        ]
        
        with open(csv_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(candidates)
            
        with open(jsonl_path, 'w', encoding='utf-8') as f:
            for c in candidates:
                f.write(json.dumps(c, ensure_ascii=False) + '\n')
                
        logger.info(f"别名候选已保存: {csv_path}, {jsonl_path}")


if __name__ == '__main__':
    service = AliasCandidateService()
    candidates = service.generate_alias_candidates()
    
    print(f"生成 {len(candidates)} 个 ALIAS_OF 候选")
    for c in candidates[:5]:
        print(f"  {c['alias_id']}: {c['source_entity']} -[{c['suggested_relation']}]-> {c['target_entity']}")
