#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2 第八步：未匹配审查项补图候选服务
分析未匹配原因，生成补图候选
"""

import os
import sys
import csv
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class UnmatchedReviewCandidateService:
    def __init__(self, unmatched_records_path=None):
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.unmatched_records_path = unmatched_records_path
        
    def load_unmatched_records(self):
        """加载未匹配记录"""
        if not self.unmatched_records_path or not os.path.exists(self.unmatched_records_path):
            logger.warning(f"未匹配记录文件不存在: {self.unmatched_records_path}")
            return []
            
        records = []
        try:
            with open(self.unmatched_records_path, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        records.append(json.loads(line))
        except Exception as e:
            logger.error(f"读取未匹配记录失败: {e}")
            
        return records
        
    def analyze_unmatched_reason(self, record):
        """分析未匹配原因"""
        evidence = record.get('evidence_text', '')
        source = record.get('source_file', '')
        item_type = record.get('item_type', '')
        original_content = record.get('original_content', '')
        
        reasons = []
        
        if not evidence or evidence == '(离线批处理模拟数据)':
            reasons.append('MOCK_DATA_NO_EVIDENCE')
            
        if not source or source == '(离线批处理模拟数据)':
            reasons.append('MOCK_DATA_NO_SOURCE')
            
        if item_type == 'PARAMETER_COMPLETION':
            reasons.append('PARAMETER_MISSING')
            
        if item_type == 'CANDIDATE_RISK':
            reasons.append('CANDIDATE_RISK_NEEDS_VERIFICATION')
            
        if '需人工审查' in original_content or '需人工复核' in original_content:
            reasons.append('NEEDS_HUMAN_REVIEW')
            
        return reasons
        
    def extract_entity_from_content(self, content):
        """从内容中提取实体"""
        keywords = [
            '工作井', '接收井', '顶管', '注浆', '沉降', '管线', '泥水压力',
            '监测', '降水', '支护', '覆土', '净距', '接口', '管节', '允许沉降',
            '注浆压力', '注浆范围', '泥水', '监测频率'
        ]
        
        for kw in keywords:
            if kw in content:
                return kw
                
        return content.split()[0] if content.split() else ''
        
    def determine_action(self, record, reasons):
        """判断建议操作"""
        if 'MOCK_DATA' in reasons[0]:
            return 'NEEDS_REAL_EVIDENCE'
        elif 'PARAMETER_MISSING' in reasons:
            return 'NEEDS_PARAMETER_COMPLETION'
        elif 'CANDIDATE_RISK' in reasons:
            return 'KEEP_AS_CANDIDATE'
        else:
            return 'NEEDS_KG_LINKING'
            
    def generate_kg_update_candidates(self):
        """生成补图候选"""
        records = self.load_unmatched_records()
        
        if not records:
            records = self._get_mock_records()
            
        candidates = []
        
        for record in records:
            reasons = self.analyze_unmatched_reason(record)
            action = self.determine_action(record, reasons)
            entity = self.extract_entity_from_content(record.get('original_content', ''))
            
            review_decision = record.get('review_decision', '')
            
            if 'APPROVE' in review_decision:
                status = 'CONFIRMED'
            elif 'REQUIRE_MORE_EVIDENCE' in review_decision:
                status = 'NEED_EVIDENCE'
            else:
                status = 'CANDIDATE'
                
            candidates.append({
                'kg_update_id': f'KG-{len(candidates)+1:03d}',
                'original_review_item': record.get('original_content', ''),
                'possible_head': entity,
                'possible_relation': self._infer_relation(entity),
                'possible_tail': self._infer_tail(entity, record),
                'evidence_text': record.get('evidence_text', ''),
                'source_file': record.get('source_file', ''),
                'final_status': status,
                'unmatched_reason': ', '.join(reasons),
                'reason_unmatched': self._format_reason(reasons),
                'suggested_action': action,
                'priority': record.get('priority', 'P3'),
                'review_status': 'PENDING',
                'candidate_type': 'KG_UPDATE'
            })
            
        return candidates
        
    def _get_mock_records(self):
        """获取模拟未匹配记录"""
        return [
            {
                'original_content': '允许沉降值 需人工审查',
                'evidence_text': '',
                'source_file': '',
                'priority': '',
                'review_decision': 'APPROVE',
                'item_type': 'NEED_HUMAN_JUDGEMENT'
            },
            {
                'original_content': '工作井深度 需人工审查',
                'evidence_text': '',
                'source_file': '',
                'priority': '',
                'review_decision': 'APPROVE',
                'item_type': 'NEED_HUMAN_JUDGEMENT'
            },
            {
                'original_content': '接口形式 需人工审查',
                'evidence_text': '',
                'source_file': '',
                'priority': '',
                'review_decision': 'APPROVE',
                'item_type': 'NEED_HUMAN_JUDGEMENT'
            },
        ]
        
    def _infer_relation(self, entity):
        """推断关系类型"""
        relation_map = {
            '工作井': '工作井属性',
            '接收井': '接收井属性',
            '顶管': '穿越',
            '注浆': '采用措施',
            '沉降': '诱发风险',
            '管线': '影响',
            '泥水压力': '施工参数',
            '监测': '监测指标',
            '降水': '诱发风险',
            '支护': '采用措施',
        }
        return relation_map.get(entity, '规范要求')
        
    def _infer_tail(self, entity, record):
        """推断尾实体"""
        content = record.get('original_content', '')
        if '参数' in content:
            return '待确定'
        if '值' in content:
            return '允许范围'
        return entity
        
    def _format_reason(self, reasons):
        """格式化原因"""
        reason_map = {
            'MOCK_DATA_NO_EVIDENCE': '模拟数据无真实证据',
            'MOCK_DATA_NO_SOURCE': '模拟数据无来源文件',
            'PARAMETER_MISSING': '参数缺失',
            'CANDIDATE_RISK_NEEDS_VERIFICATION': '候选风险需工程验证',
            'NEEDS_HUMAN_REVIEW': '需人工复核'
        }
        return '；'.join([reason_map.get(r, r) for r in reasons])
        
    def save_candidates(self, candidates, csv_path, jsonl_path):
        """保存候选结果"""
        if not candidates:
            logger.warning("没有补图候选需要保存")
            return
            
        os.makedirs(os.path.dirname(csv_path), exist_ok=True)
        
        fieldnames = [
            'kg_update_id', 'original_review_item', 'possible_head', 'possible_relation',
            'possible_tail', 'evidence_text', 'source_file', 'final_status',
            'unmatched_reason', 'reason_unmatched', 'suggested_action', 'priority',
            'review_status', 'candidate_type'
        ]
        
        with open(csv_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(candidates)
            
        with open(jsonl_path, 'w', encoding='utf-8') as f:
            for c in candidates:
                f.write(json.dumps(c, ensure_ascii=False) + '\n')
                
        logger.info(f"补图候选已保存: {csv_path}, {jsonl_path}")


if __name__ == '__main__':
    service = UnmatchedReviewCandidateService()
    candidates = service.generate_kg_update_candidates()
    
    print(f"生成 {len(candidates)} 个补图候选")
    for c in candidates[:5]:
        print(f"  {c['kg_update_id']}: {c['possible_head']} -[{c['possible_relation']}]-> {c['possible_tail']}")
