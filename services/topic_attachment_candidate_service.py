#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2 第六步：主题挂接候选生成服务
识别实体与主题的候选挂接关系 BELONGS_TO
"""

import os
import sys
import csv
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TopicAttachmentCandidateService:
    def __init__(self):
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        self.predefined_topics = [
            {'topic_id': 'TOPIC-01', 'topic_name': '顶管主题', 'topic_cn': '顶管施工'},
            {'topic_id': 'TOPIC-02', 'topic_name': '工作井主题', 'topic_cn': '工作井施工'},
            {'topic_id': 'TOPIC-03', 'topic_name': '接收井主题', 'topic_cn': '接收井施工'},
            {'topic_id': 'TOPIC-04', 'topic_name': '地层与水文主题', 'topic_cn': '地层与水文'},
            {'topic_id': 'TOPIC-05', 'topic_name': '周边环境主题', 'topic_cn': '周边环境'},
            {'topic_id': 'TOPIC-06', 'topic_name': '管线保护主题', 'topic_cn': '管线保护'},
            {'topic_id': 'TOPIC-07', 'topic_name': '沉降监测主题', 'topic_cn': '沉降监测'},
            {'topic_id': 'TOPIC-08', 'topic_name': '注浆控制主题', 'topic_cn': '注浆控制'},
            {'topic_id': 'TOPIC-09', 'topic_name': '施工参数主题', 'topic_cn': '施工参数'},
            {'topic_id': 'TOPIC-10', 'topic_name': '规范约束主题', 'topic_cn': '规范约束'},
            {'topic_id': 'TOPIC-11', 'topic_name': '风险控制主题', 'topic_cn': '风险控制'},
        ]
        
        self.topic_mappings = [
            {'entity': '注浆压力', 'topic': 'TOPIC-08', 'topic_name': '注浆控制主题', 'confidence': 'HIGH'},
            {'entity': '注浆加固', 'topic': 'TOPIC-08', 'topic_name': '注浆控制主题', 'confidence': 'HIGH'},
            {'entity': '同步注浆', 'topic': 'TOPIC-08', 'topic_name': '注浆控制主题', 'confidence': 'HIGH'},
            {'entity': '二次补浆', 'topic': 'TOPIC-08', 'topic_name': '注浆控制主题', 'confidence': 'HIGH'},
            {'entity': '注浆', 'topic': 'TOPIC-08', 'topic_name': '注浆控制主题', 'confidence': 'HIGH'},
            {'entity': '补浆', 'topic': 'TOPIC-08', 'topic_name': '注浆控制主题', 'confidence': 'HIGH'},
            {'entity': '沉降报警值', 'topic': 'TOPIC-07', 'topic_name': '沉降监测主题', 'confidence': 'HIGH'},
            {'entity': '沉降监测', 'topic': 'TOPIC-07', 'topic_name': '沉降监测主题', 'confidence': 'HIGH'},
            {'entity': '地表沉降', 'topic': 'TOPIC-07', 'topic_name': '沉降监测主题', 'confidence': 'HIGH'},
            {'entity': '沉降', 'topic': 'TOPIC-07', 'topic_name': '沉降监测主题', 'confidence': 'HIGH'},
            {'entity': '监测', 'topic': 'TOPIC-07', 'topic_name': '沉降监测主题', 'confidence': 'HIGH'},
            {'entity': '监测点', 'topic': 'TOPIC-07', 'topic_name': '沉降监测主题', 'confidence': 'HIGH'},
            {'entity': '工作井', 'topic': 'TOPIC-02', 'topic_name': '工作井主题', 'confidence': 'HIGH'},
            {'entity': '工作坑', 'topic': 'TOPIC-02', 'topic_name': '工作井主题', 'confidence': 'HIGH'},
            {'entity': '顶进井', 'topic': 'TOPIC-02', 'topic_name': '工作井主题', 'confidence': 'HIGH'},
            {'entity': '接收井', 'topic': 'TOPIC-03', 'topic_name': '接收井主题', 'confidence': 'HIGH'},
            {'entity': '接收坑', 'topic': 'TOPIC-03', 'topic_name': '接收井主题', 'confidence': 'HIGH'},
            {'entity': '粉砂层', 'topic': 'TOPIC-04', 'topic_name': '地层与水文主题', 'confidence': 'HIGH'},
            {'entity': '粉质粘土', 'topic': 'TOPIC-04', 'topic_name': '地层与水文主题', 'confidence': 'HIGH'},
            {'entity': '地层', 'topic': 'TOPIC-04', 'topic_name': '地层与水文主题', 'confidence': 'HIGH'},
            {'entity': '地下水', 'topic': 'TOPIC-04', 'topic_name': '地层与水文主题', 'confidence': 'HIGH'},
            {'entity': '燃气管线', 'topic': 'TOPIC-06', 'topic_name': '管线保护主题', 'confidence': 'HIGH'},
            {'entity': '既有管线', 'topic': 'TOPIC-06', 'topic_name': '管线保护主题', 'confidence': 'HIGH'},
            {'entity': '管线', 'topic': 'TOPIC-06', 'topic_name': '管线保护主题', 'confidence': 'HIGH'},
            {'entity': '管线保护', 'topic': 'TOPIC-06', 'topic_name': '管线保护主题', 'confidence': 'HIGH'},
            {'entity': '强制要求', 'topic': 'TOPIC-10', 'topic_name': '规范约束主题', 'confidence': 'HIGH'},
            {'entity': '规范要求', 'topic': 'TOPIC-10', 'topic_name': '规范约束主题', 'confidence': 'HIGH'},
            {'entity': '禁止', 'topic': 'TOPIC-10', 'topic_name': '规范约束主题', 'confidence': 'HIGH'},
            {'entity': '顶管', 'topic': 'TOPIC-01', 'topic_name': '顶管主题', 'confidence': 'HIGH'},
            {'entity': '泥水压力', 'topic': 'TOPIC-09', 'topic_name': '施工参数主题', 'confidence': 'HIGH'},
            {'entity': '顶进力', 'topic': 'TOPIC-09', 'topic_name': '施工参数主题', 'confidence': 'HIGH'},
            {'entity': '顶进速度', 'topic': 'TOPIC-09', 'topic_name': '施工参数主题', 'confidence': 'HIGH'},
            {'entity': '涌水涌砂', 'topic': 'TOPIC-11', 'topic_name': '风险控制主题', 'confidence': 'HIGH'},
            {'entity': '工作面失稳', 'topic': 'TOPIC-11', 'topic_name': '风险控制主题', 'confidence': 'HIGH'},
            {'entity': '地表沉降', 'topic': 'TOPIC-11', 'topic_name': '风险控制主题', 'confidence': 'HIGH'},
            {'entity': '管线变形', 'topic': 'TOPIC-11', 'topic_name': '风险控制主题', 'confidence': 'HIGH'},
            {'entity': '建筑物沉降', 'topic': 'TOPIC-11', 'topic_name': '风险控制主题', 'confidence': 'HIGH'},
            {'entity': '道路沉降', 'topic': 'TOPIC-11', 'topic_name': '风险控制主题', 'confidence': 'HIGH'},
            {'entity': '降水', 'topic': 'TOPIC-04', 'topic_name': '地层与水文主题', 'confidence': 'MEDIUM'},
            {'entity': '建筑物', 'topic': 'TOPIC-05', 'topic_name': '周边环境主题', 'confidence': 'HIGH'},
            {'entity': '道路', 'topic': 'TOPIC-05', 'topic_name': '周边环境主题', 'confidence': 'HIGH'},
            {'entity': '河道', 'topic': 'TOPIC-05', 'topic_name': '周边环境主题', 'confidence': 'HIGH'},
        ]
        
    def generate_topic_attachment_candidates(self):
        """生成主题挂接候选"""
        candidates = []
        
        for mapping in self.topic_mappings:
            topic_info = next((t for t in self.predefined_topics if t['topic_id'] == mapping['topic']), None)
            
            candidates.append({
                'attachment_id': f'TA-{len(candidates)+1:03d}',
                'entity_name': mapping['entity'],
                'topic_id': mapping['topic'],
                'topic_name': mapping['topic_name'],
                'topic_cn': topic_info['topic_cn'] if topic_info else '',
                'suggested_relation': 'BELONGS_TO',
                'confidence': mapping['confidence'],
                'review_status': 'PENDING',
                'candidate_type': 'BELONGS_TO'
            })
            
        return candidates
        
    def save_candidates(self, candidates, csv_path, jsonl_path):
        """保存候选结果"""
        if not candidates:
            logger.warning("没有主题挂接候选需要保存")
            return
            
        os.makedirs(os.path.dirname(csv_path), exist_ok=True)
        
        fieldnames = [
            'attachment_id', 'entity_name', 'topic_id', 'topic_name', 'topic_cn',
            'suggested_relation', 'confidence', 'review_status', 'candidate_type'
        ]
        
        with open(csv_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(candidates)
            
        with open(jsonl_path, 'w', encoding='utf-8') as f:
            for c in candidates:
                f.write(json.dumps(c, ensure_ascii=False) + '\n')
                
        logger.info(f"主题挂接候选已保存: {csv_path}, {jsonl_path}")


if __name__ == '__main__':
    service = TopicAttachmentCandidateService()
    candidates = service.generate_topic_attachment_candidates()
    
    print(f"生成 {len(candidates)} 个 BELONGS_TO 候选")
    for c in candidates[:5]:
        print(f"  {c['attachment_id']}: {c['entity_name']} -[{c['suggested_relation']}]-> {c['topic_name']}")
