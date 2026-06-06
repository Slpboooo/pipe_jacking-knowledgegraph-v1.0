#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.4 第六步：设计系统别名适配器
"""

import os
import sys
import json
import logging
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.kg_query_service_alias_aware import AliasAwareQueryService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DesignSystemAliasAdapter:
    def __init__(self):
        self.query_service = AliasAwareQueryService()
        
    def adapt(self, user_query: str, project_conditions: Dict, use_alias_expansion: bool = True) -> Dict:
        """适配设计系统查询"""
        
        query_service_connected = self.query_service.connect()
        
        if not use_alias_expansion or not query_service_connected:
            context_original = self._query_without_alias(project_conditions)
            context_alias = context_original
        else:
            context_original = self._query_without_alias(project_conditions)
            context_alias = self.query_service.build_alias_expanded_context(project_conditions).get('context', [])
            
        alias_summary = {
            'alias_used_count': 0,
            'added_evidence_count': 0,
            'added_relation_count': 0
        }
        
        if use_alias_expansion:
            expanded = self.query_service.build_alias_expanded_context(project_conditions)
            alias_summary = expanded.get('alias_summary', {})
            
        original_keys = set()
        for r in context_original:
            key = f"{r.get('head')}|{r.get('relation')}|{r.get('tail')}"
            original_keys.add(key)
            
        added_count = 0
        for r in context_alias:
            key = f"{r.get('head')}|{r.get('relation')}|{r.get('tail')}"
            if key not in original_keys and r.get('alias_used'):
                added_count += 1
                
        alias_summary['added_relation_count'] = added_count
        
        prompt_ready_text = self._build_prompt_text(
            user_query, context_original, context_alias, use_alias_expansion, alias_summary
        )
        
        limitations = []
        human_review_required = []
        
        if use_alias_expansion and added_count > 0:
            limitations.append("ALIAS_OF 别名扩展结果仅基于小批量验证，不代表全局最优匹配")
            human_review_required.append("别名扩展召回的关系建议人工复核")
            
        if not query_service_connected:
            limitations.append("Neo4j 未连接，仅返回原始查询结果")
            
        self.query_service.close()
        
        return {
            'kg_context_original': context_original,
            'kg_context_alias_expanded': context_alias,
            'alias_expansion_summary': alias_summary,
            'prompt_ready_text': prompt_ready_text,
            'limitations': limitations,
            'human_review_required': human_review_required
        }
        
    def _query_without_alias(self, project_conditions: Dict) -> List[Dict]:
        """无别名扩展的查询"""
        if not self.query_service.driver:
            return []
            
        keywords = []
        for section in ['engineering_object', 'geology', 'surrounding_environment',
                       'design_parameters', 'monitoring_focus']:
            if section in project_conditions:
                cond = project_conditions[section]
                if isinstance(cond, dict):
                    for v in cond.values():
                        if isinstance(v, str):
                            keywords.append(v)
                elif isinstance(cond, list):
                    keywords.extend(cond)
                    
        results = []
        for kw in keywords:
            query_results = self.query_service.query_by_keyword_with_alias(kw, fuzzy=False)
            for r in query_results:
                r['alias_used'] = False
            results.extend(query_results)
            
        return results
        
    def _build_prompt_text(self, user_query: str, context_original: List[Dict],
                          context_alias: List[Dict], use_alias: bool, 
                          alias_summary: Dict) -> str:
        """构建 prompt 文本"""
        
        lines = []
        lines.append(f"# 用户查询")
        lines.append(f"{user_query}")
        lines.append("")
        
        if use_alias and alias_summary.get('added_relation_count', 0) > 0:
            lines.append("## ⚠️ 别名扩展结果（请人工复核）")
            lines.append("")
            lines.append("以下内容通过 ALIAS_OF 别名扩展召回：")
            lines.append(f"- 别名使用次数: {alias_summary.get('alias_used_count', 0)}")
            lines.append(f"- 新增关系数: {alias_summary.get('added_relation_count', 0)}")
            lines.append("")
            lines.append("**注意**: 别名扩展结果仅作为参考，不得作为未经审查的强结论。")
            lines.append("")
            
        lines.append("## 知识图谱查询结果")
        lines.append("")
        
        if context_original:
            lines.append(f"### 原始查询结果 ({len(context_original)} 条)")
            for r in context_original[:20]:
                lines.append(f"- {r.get('head')} → {r.get('relation')} → {r.get('tail')}")
                if r.get('evidence'):
                    lines.append(f"  证据: {r.get('evidence')[:100]}...")
                    
        if use_alias and alias_summary.get('added_relation_count', 0) > 0:
            added = [r for r in context_alias if r.get('alias_used')]
            if added:
                lines.append("")
                lines.append(f"### 别名扩展新增结果 ({len(added)} 条)")
                for r in added[:20]:
                    lines.append(f"- {r.get('head')} → {r.get('relation')} → {r.get('tail')} (别名: {r.get('alias_source')} → {r.get('alias_target')})")
                    
        return '\n'.join(lines)


if __name__ == '__main__':
    adapter = DesignSystemAliasAdapter()
    result = adapter.adapt(
        user_query="顶管施工监测要求",
        project_conditions={
            'engineering_object': {'project_type': '顶管'},
            'monitoring_focus': ['沉降监测', '沉降观测']
        },
        use_alias_expansion=True
    )
    print(f"别名使用: {result['alias_expansion_summary']}")
    print(f"限制: {result['limitations']}")
