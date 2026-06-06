#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2 第七步：风险链条补强候选服务
生成地层/水文/周边环境 -> 风险 -> 控制措施的候选链条
"""

import os
import sys
import csv
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RiskChainCandidateService:
    def __init__(self, risk_csv_path=None):
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.risk_csv_path = risk_csv_path
        
        self.risk_chains = [
            {
                'chain_id': 'RC-001',
                'head_entity': '粉砂层',
                'suggested_relation': '诱发风险',
                'tail_entity': '涌水涌砂',
                'next_relation': '采用措施',
                'next_tail': '注浆加固+降水',
                'evidence_text': '粉砂层地下水位较高，存在涌水涌砂风险，需注浆加固和降水处理',
                'source_file': 'V4.0模拟数据',
                'priority': 'P1',
                'confidence': 'HIGH',
                'candidate_status': 'CANDIDATE',
                'risk_category': '地层风险'
            },
            {
                'chain_id': 'RC-002',
                'head_entity': '高水位',
                'suggested_relation': '诱发风险',
                'tail_entity': '涌水涌砂',
                'next_relation': '采用措施',
                'next_tail': '降水+应急排水',
                'evidence_text': '地下水位较高区域施工存在涌水涌砂风险',
                'source_file': 'V4.0模拟数据',
                'priority': 'P1',
                'confidence': 'HIGH',
                'candidate_status': 'CANDIDATE',
                'risk_category': '水文风险'
            },
            {
                'chain_id': 'RC-003',
                'head_entity': '顶管施工',
                'suggested_relation': '诱发风险',
                'tail_entity': '地表沉降',
                'next_relation': '监测指标',
                'next_tail': '沉降报警值',
                'evidence_text': '顶管施工会引起地表沉降，需进行沉降监测',
                'source_file': 'V4.0模拟数据',
                'priority': 'P1',
                'confidence': 'HIGH',
                'candidate_status': 'CANDIDATE',
                'risk_category': '施工风险'
            },
            {
                'chain_id': 'RC-004',
                'head_entity': '顶管穿越',
                'suggested_relation': '诱发风险',
                'tail_entity': '管线变形',
                'next_relation': '监测指标',
                'next_tail': '位移监测',
                'evidence_text': '顶管穿越管线附近存在管线变形风险',
                'source_file': 'V4.0模拟数据',
                'priority': 'P1',
                'confidence': 'HIGH',
                'candidate_status': 'CANDIDATE',
                'risk_category': '管线风险'
            },
            {
                'chain_id': 'RC-005',
                'head_entity': '顶管穿越',
                'suggested_relation': '诱发风险',
                'tail_entity': '建筑物沉降',
                'next_relation': '监测指标',
                'next_tail': '沉降观测点',
                'evidence_text': '顶管穿越建筑物附近存在建筑物沉降风险',
                'source_file': 'V4.0模拟数据',
                'priority': 'P1',
                'confidence': 'HIGH',
                'candidate_status': 'CANDIDATE',
                'risk_category': '环境风险'
            },
            {
                'chain_id': 'RC-006',
                'head_entity': '顶管穿越河道',
                'suggested_relation': '存在风险',
                'tail_entity': '坍塌冒顶',
                'next_relation': '采用措施',
                'next_tail': '超前支护+注浆加固',
                'evidence_text': '顶管上部河道存在坍塌冒顶风险',
                'source_file': '东风一级干渠专项施工方案',
                'priority': 'P1',
                'confidence': 'HIGH',
                'candidate_status': 'CANDIDATE',
                'risk_category': '河道风险'
            },
            {
                'chain_id': 'RC-007',
                'head_entity': '工作井深基坑',
                'suggested_relation': '诱发风险',
                'tail_entity': '支护结构破坏',
                'next_relation': '采用措施',
                'next_tail': '加强监测+动态调整',
                'evidence_text': '过大的变形将造成支护结构的破坏',
                'source_file': '基坑专项施工方案',
                'priority': 'P1',
                'confidence': 'HIGH',
                'candidate_status': 'CANDIDATE',
                'risk_category': '工作井风险'
            },
            {
                'chain_id': 'RC-008',
                'head_entity': '注浆不足',
                'suggested_relation': '诱发风险',
                'tail_entity': '地面沉降',
                'next_relation': '采用措施',
                'next_tail': '补充注浆',
                'evidence_text': '注浆不足可能导致地面沉降',
                'source_file': 'V4.0模拟数据',
                'priority': 'P2',
                'confidence': 'MEDIUM',
                'candidate_status': 'CANDIDATE',
                'risk_category': '施工风险'
            },
            {
                'chain_id': 'RC-009',
                'head_entity': '泥水压力异常',
                'suggested_relation': '诱发风险',
                'tail_entity': '工作面失稳',
                'next_relation': '采用措施',
                'next_tail': '调整泥水压力',
                'evidence_text': '泥水压力异常可能导致工作面失稳',
                'source_file': 'V4.0模拟数据',
                'priority': 'P1',
                'confidence': 'HIGH',
                'candidate_status': 'CANDIDATE',
                'risk_category': '施工风险'
            },
            {
                'chain_id': 'RC-010',
                'head_entity': '顶进偏差',
                'suggested_relation': '诱发风险',
                'tail_entity': '管道变形',
                'next_relation': '采用措施',
                'next_tail': '导向纠偏',
                'evidence_text': '顶进偏差可能导致管道变形',
                'source_file': 'V4.0模拟数据',
                'priority': 'P2',
                'confidence': 'MEDIUM',
                'candidate_status': 'CANDIDATE',
                'risk_category': '施工风险'
            },
            {
                'chain_id': 'RC-011',
                'head_entity': '监测超限',
                'suggested_relation': '诱发风险',
                'tail_entity': '沉降报警',
                'next_relation': '采用措施',
                'next_tail': '停工+方案调整',
                'evidence_text': '监测数据达到监测报警值的累计值',
                'source_file': '基坑专项施工方案',
                'priority': 'P1',
                'confidence': 'HIGH',
                'candidate_status': 'CANDIDATE',
                'risk_category': '监测风险'
            },
            {
                'chain_id': 'RC-012',
                'head_entity': '邻近建筑',
                'suggested_relation': '诱发风险',
                'tail_entity': '不均匀沉降',
                'next_relation': '监测指标',
                'next_tail': '沉降观测+裂缝监测',
                'evidence_text': '邻近建筑突发较大沉降、不均匀沉降或出现严重开裂',
                'source_file': '顶管专项施工方案',
                'priority': 'P1',
                'confidence': 'HIGH',
                'candidate_status': 'CANDIDATE',
                'risk_category': '环境风险'
            },
        ]
        
    def load_risk_csv(self):
        """加载风险关系候选 CSV"""
        if not self.risk_csv_path or not os.path.exists(self.risk_csv_path):
            logger.warning(f"风险 CSV 文件不存在: {self.risk_csv_path}")
            return []
            
        candidates = []
        try:
            with open(self.risk_csv_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    category_map = {
                        'MEA': '测量风险',
                        'NOR': '常规风险',
                        'MON': '监测风险',
                        'ENV': '环境风险'
                    }
                    candidates.append({
                        'chain_id': f'RC-{len(self.risk_chains)+len(candidates)+1:03d}',
                        'head_entity': row.get('possible_head', ''),
                        'suggested_relation': row.get('suggested_relation', ''),
                        'tail_entity': row.get('possible_tail', ''),
                        'next_relation': '',
                        'next_tail': '',
                        'evidence_text': row.get('evidence_text', ''),
                        'source_file': row.get('source_file', ''),
                        'priority': row.get('priority', 'P3'),
                        'confidence': row.get('confidence', 'MEDIUM'),
                        'candidate_status': 'CANDIDATE',
                        'risk_category': category_map.get(row.get('category', ''), '其他风险')
                    })
        except Exception as e:
            logger.error(f"读取风险 CSV 失败: {e}")
            
        return candidates
        
    def generate_risk_chain_candidates(self):
        """生成风险链条候选"""
        candidates = self.risk_chains.copy()
        
        csv_candidates = self.load_risk_csv()
        for c in csv_candidates:
            if c['suggested_relation'] in ['诱发风险', '存在风险', '影响']:
                candidates.append(c)
                
        for c in candidates:
            c['review_status'] = 'PENDING'
            
        return candidates
        
    def save_candidates(self, candidates, csv_path, jsonl_path):
        """保存候选结果"""
        if not candidates:
            logger.warning("没有风险链候选需要保存")
            return
            
        os.makedirs(os.path.dirname(csv_path), exist_ok=True)
        
        fieldnames = [
            'chain_id', 'head_entity', 'suggested_relation', 'tail_entity',
            'next_relation', 'next_tail', 'evidence_text', 'source_file',
            'priority', 'confidence', 'candidate_status', 'risk_category', 'review_status'
        ]
        
        with open(csv_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(candidates)
            
        with open(jsonl_path, 'w', encoding='utf-8') as f:
            for c in candidates:
                f.write(json.dumps(c, ensure_ascii=False) + '\n')
                
        logger.info(f"风险链候选已保存: {csv_path}, {jsonl_path}")


if __name__ == '__main__':
    service = RiskChainCandidateService()
    candidates = service.generate_risk_chain_candidates()
    
    print(f"生成 {len(candidates)} 个风险链候选")
    for c in candidates[:5]:
        print(f"  {c['chain_id']}: {c['head_entity']} -[{c['suggested_relation']}]-> {c['tail_entity']}")
