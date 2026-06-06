#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.5 第十步：设计系统主题适配器
"""

import os
import sys
import json
import logging
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.kg_query_service_topic_aware import TopicAwareQueryService
from services.kg_query_service_alias_aware import AliasAwareQueryService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DesignSystemTopicAdapter:
    def __init__(self):
        self.topic_service = TopicAwareQueryService()
        self.alias_service = AliasAwareQueryService()
        
    def adapt(self, user_query: str, project_conditions: Dict, 
              use_alias_expansion: bool = True, use_topic_expansion: bool = True) -> Dict:
        """适配设计系统查询"""
        
        self.topic_service.connect()
        self.alias_service.connect()
        
        context_original = []
        context_alias = []
        context_topic = []
        
        if use_alias_expansion:
            alias_result = self.alias_service.build_alias_expanded_context(project_conditions)
            context_alias = alias_result.get('context', [])
            
        if use_topic_expansion:
            topic_result = self.topic_service.build_topic_context(project_conditions)
            context_topic = topic_result.get('context', [])
            used_topics = topic_result.get('used_topics', [])
            
        unique_relations = {}
        
        for r in context_original:
            key = f"{r.get('head')}|{r.get('relation')}|{r.get('tail')}"
            unique_relations[key] = r
            
        for r in context_alias:
            key = f"{r.get('head')}|{r.get('relation')}|{r.get('tail')}"
            unique_relations[key] = r
            
        for r in context_topic:
            key = f"{r.get('head')}|{r.get('relation')}|{r.get('tail')}"
            unique_relations[key] = r
            
        prompt_text = self._build_prompt(user_query, context_original, context_alias, 
                                        context_topic, used_topics)
        
        self.topic_service.close()
        self.alias_service.close()
        
        return {
            'kg_context_original': context_original,
            'kg_context_alias_expanded': context_alias,
            'kg_context_topic_expanded': context_topic,
            'topic_summary': {
                'used_topics': used_topics,
                'added_entities_count': len(context_topic),
                'added_relations_count': len(context_topic)
            },
            'prompt_ready_text': prompt_text,
            'limitations': [
                'BELONGS_TO 仅用于主题组织，不等同于工程因果关系',
                '别名扩展和主题扩展结果建议人工复核'
            ],
            'human_review_required': ['BELONGS_TO 主题挂接关系', 'ALIAS_OF 别名扩展关系']
        }
        
    def _build_prompt(self, user_query: str, orig: List, alias: List, topic: List, topics: List) -> str:
        lines = []
        lines.append(f"# 用户查询: {user_query}")
        lines.append("")
        
        lines.append("## 知识图谱查询结果")
        lines.append("")
        
        if orig:
            lines.append(f"### 原始查询结果 ({len(orig)} 条)")
            for r in orig[:10]:
                lines.append(f"- {r.get('head')} → {r.get('relation')} → {r.get('tail')}")
                
        if alias:
            lines.append("")
            lines.append(f"### 别名扩展结果 ({len(alias)} 条) - 请人工复核")
            for r in alias[:10]:
                lines.append(f"- {r.get('head')} → {r.get('relation')} → {r.get('tail')} (别名: {r.get('alias_source')} → {r.get('alias_target')})")
                
        if topic:
            lines.append("")
            lines.append(f"### 主题扩展结果 ({len(topic)} 条) - 主题: {topics}")
            lines.append("**注意**: BELONGS_TO 仅用于主题组织，不代表工程因果关系")
            for r in topic[:10]:
                lines.append(f"- {r.get('entity')} → {r.get('relation')} → {r.get('tail')} (topic: {r.get('topic_used')})")
                
        return '\n'.join(lines)


if __name__ == '__main__':
    adapter = DesignSystemTopicAdapter()
    result = adapter.adapt(
        user_query="顶管监测要求",
        project_conditions={'monitoring_focus': ['沉降', '监测']},
        use_alias_expansion=True,
        use_topic_expansion=True
    )
    print(f"Used topics: {result['topic_summary']['used_topics']}")
    print(f"Topic relations: {result['topic_summary']['added_relations_count']}")
