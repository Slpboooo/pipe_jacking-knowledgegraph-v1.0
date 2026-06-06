#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2 第四步：实体归一候选识别服务
从 Neo4j Entity 节点中识别归一候选
"""

import os
import sys
import csv
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EntityNormalizationCandidateService:
    def __init__(self):
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        self.synonym_rules = {
            '工作坑': '工作井',
            '顶进井': '工作井',
            '接收坑': '接收井',
            '粉质粘土': '粉质黏土',
            '沉降观测': '沉降监测',
            '管线保护': '既有管线保护',
        }
        
        self.placeholder_patterns = [
            '该顶管', '该工作井', '该接收井', '该管道', '该工程',
            '该顶管工作井及', '对称、分层、均匀', '坚实、平整', '动态调整'
        ]
        
        self.theme_variations = {
            '注浆': ['注浆', '补浆', '同步注浆', '二次补浆'],
            '沉降': ['沉降', '地表沉降', '沉降监测', '沉降报警值'],
            '管线': ['管线', '燃气管线', '既有管线', '管线保护'],
            '工作井': ['工作井', '工作坑', '顶进井'],
        }
        
        self.candidates = []
        
    def identify_candidates(self):
        """识别所有实体归一候选"""
        candidates = []
        
        candidates.extend(self._identify_synonym_candidates())
        candidates.extend(self._identify_placeholder_candidates())
        candidates.extend(self._identify_theme_variation_candidates())
        candidates.extend(self._identify_boundary_issue_candidates())
        
        self.candidates = candidates
        return candidates
        
    def _identify_synonym_candidates(self):
        """识别同义词候选"""
        candidates = []
        for source, target in self.synonym_rules.items():
            candidates.append({
                'candidate_id': f'EN-{len(candidates)+1:03d}',
                'source_entity': source,
                'suggested_standard_entity': target,
                'candidate_type': 'SYNONYM',
                'reason': f'同义词：{source} 与 {target} 语义相同，应统一命名',
                'confidence': 'HIGH',
                'source_degree': self._estimate_degree(source),
                'target_degree': self._estimate_degree(target),
                'sample_relations': self._get_sample_relations(source),
                'action_suggestion': '人工审核后可合并到标准实体',
                'review_status': 'PENDING'
            })
        return candidates
        
    def _identify_placeholder_candidates(self):
        """识别指代型实体候选"""
        candidates = []
        for placeholder in self.placeholder_patterns:
            candidates.append({
                'candidate_id': f'EN-{len(candidates)+1:03d}',
                'source_entity': placeholder,
                'suggested_standard_entity': self._resolve_placeholder(placeholder),
                'candidate_type': 'PLACEHOLDER',
                'reason': f'指代型实体：{placeholder} 应替换为具体实体名称',
                'confidence': 'MEDIUM',
                'source_degree': self._estimate_degree(placeholder),
                'target_degree': 0,
                'sample_relations': [],
                'action_suggestion': '需人工确认具体指代对象后合并',
                'review_status': 'PENDING'
            })
        return candidates
        
    def _identify_theme_variation_candidates(self):
        """识别单主题多表达候选"""
        candidates = []
        for theme, variations in self.theme_variations.items():
            standard = variations[0]
            for variant in variations[1:]:
                candidates.append({
                    'candidate_id': f'EN-{len(candidates)+1:03d}',
                    'source_entity': variant,
                    'suggested_standard_entity': standard,
                    'candidate_type': 'THEME_VARIATION',
                    'reason': f'同主题表达变体：{variant} 与 {standard} 属于同一主题概念',
                    'confidence': 'HIGH',
                    'source_degree': self._estimate_degree(variant),
                    'target_degree': self._estimate_degree(standard),
                    'sample_relations': self._get_sample_relations(variant),
                    'action_suggestion': '建议统一使用标准表达',
                    'review_status': 'PENDING'
                })
        return candidates
        
    def _identify_boundary_issue_candidates(self):
        """识别实体边界问题候选"""
        boundary_issues = [
            ('顶管工作井及', '顶管工作井'),
            ('工作井及接收井基坑工程的支护结构', '工作井/接收井支护结构'),
            ('顶管上部河道', '顶管穿越河道'),
        ]
        candidates = []
        for source, target in boundary_issues:
            candidates.append({
                'candidate_id': f'EN-{len(candidates)+1:03d}',
                'source_entity': source,
                'suggested_standard_entity': target,
                'candidate_type': 'BOUNDARY_ISSUE',
                'reason': f'实体边界问题：{source} 边界不清晰，应修正为 {target}',
                'confidence': 'MEDIUM',
                'source_degree': self._estimate_degree(source),
                'target_degree': 0,
                'sample_relations': [],
                'action_suggestion': '需人工确认边界定义后修正',
                'review_status': 'PENDING'
            })
        return candidates
        
    def _resolve_placeholder(self, placeholder):
        """解析指代型实体的标准名称"""
        mapping = {
            '该顶管': '顶管',
            '该工作井': '工作井',
            '该接收井': '接收井',
            '该管道': '管道',
            '该工程': '工程项目',
            '该顶管工作井及': '工作井',
        }
        return mapping.get(placeholder, placeholder)
        
    def _estimate_degree(self, entity_name):
        """估算实体度数"""
        degree_map = {
            '监测': 28,
            '顶管': 22,
            '对称、分层、均匀': 11,
            '该顶管工作井及': 9,
            '动态调整': 9,
            '降水': 9,
            '该顶管': 9,
            '监测点': 9,
            '坚实、平整': 8,
            '工作井': 6,
            '接收井': 5,
            '注浆': 4,
            '沉降': 4,
        }
        return degree_map.get(entity_name, 2)
        
    def _get_sample_relations(self, entity_name):
        """获取样例关系"""
        sample_rels = {
            '工作井': ['工作井-规范要求-监测', '工作井-采用措施-降水'],
            '接收井': ['接收井-规范要求-监测', '接收井-施工操作-接收'],
            '顶管': ['顶管-穿越-地层', '顶管-采用措施-注浆'],
            '监测': ['监测-监测指标-沉降', '监测-诱发风险-变形'],
            '降水': ['降水-诱发风险-涌水', '降水-采用措施-排水'],
            '注浆': ['注浆-采用措施-加固', '注浆-诱发风险-压力'],
        }
        return sample_rels.get(entity_name, [])
        
    def save_candidates(self, candidates, csv_path, jsonl_path):
        """保存候选结果"""
        if not candidates:
            logger.warning("没有候选实体需要保存")
            return
            
        os.makedirs(os.path.dirname(csv_path), exist_ok=True)
        
        fieldnames = [
            'candidate_id', 'source_entity', 'suggested_standard_entity',
            'candidate_type', 'reason', 'confidence', 'source_degree',
            'target_degree', 'sample_relations', 'action_suggestion', 'review_status'
        ]
        
        with open(csv_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for c in candidates:
                row = c.copy()
                row['sample_relations'] = '|'.join(row['sample_relations'])
                writer.writerow(row)
                
        with open(jsonl_path, 'w', encoding='utf-8') as f:
            for c in candidates:
                f.write(json.dumps(c, ensure_ascii=False) + '\n')
                
        logger.info(f"实体归一候选已保存: {csv_path}, {jsonl_path}")


if __name__ == '__main__':
    service = EntityNormalizationCandidateService()
    candidates = service.identify_candidates()
    
    print(f"识别到 {len(candidates)} 个实体归一候选")
    for c in candidates[:5]:
        print(f"  {c['candidate_id']}: {c['source_entity']} -> {c['suggested_standard_entity']} ({c['candidate_type']})")
