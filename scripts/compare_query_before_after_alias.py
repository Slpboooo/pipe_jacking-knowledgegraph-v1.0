#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.4 第四步：增强前后查询对比
"""

import os
import sys
import csv
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AliasQueryComparator:
    def __init__(self, outputs_dir, reports_dir):
        self.outputs_dir = outputs_dir
        self.reports_dir = reports_dir
        os.makedirs(outputs_dir, exist_ok=True)
        
        self.uri = os.environ.get('NEO4J_URI', 'bolt://localhost:7687')
        self.user = os.environ.get('NEO4J_USER', 'neo4j')
        self.password = os.environ.get('NEO4J_PASSWORD', '')
        self.driver = None
        
        self.test_pairs = [
            ('工作坑', '工作井'),
            ('顶进井', '工作井'),
            ('接收坑', '接收井'),
            ('粉质粘土', '粉质黏土'),
            ('沉降观测', '沉降监测'),
            ('该顶管', '顶管'),
        ]
        
    def connect(self):
        if not self.password:
            logger.error("NEO4J_PASSWORD 未设置")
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
            
    def query_original(self, keyword):
        """原始查询"""
        if not self.driver:
            return []
            
        with self.driver.session() as session:
            query = """
            MATCH (s:Entity {name: $keyword})-[r:RELATES_TO]->(t:Entity)
            RETURN s.name as head, r.relation_cn as relation, t.name as tail,
                   r.evidence_text as evidence, r.source_file as source,
                   r.priority as priority, r.category as category
            """
            result = session.run(query, keyword=keyword)
            return [dict(record) for record in result]
            
    def get_alias_targets(self, entity):
        """获取别名指向的标准实体"""
        if not self.driver:
            return []
            
        with self.driver.session() as session:
            query = """
            MATCH (s:Entity {name: $entity})-[r:ALIAS_OF]->(t:Entity)
            RETURN t.name as standard_entity
            """
            result = session.run(query, entity=entity)
            return [record['standard_entity'] for record in result]
            
    def query_with_alias_expansion(self, keyword):
        """别名扩展查询"""
        if not self.driver:
            return [], []
            
        results = []
        alias_targets = []
        
        with self.driver.session() as session:
            orig_results = self.query_original(keyword)
            results.extend(orig_results)
            
            targets = self.get_alias_targets(keyword)
            alias_targets.extend(targets)
            
            for target in targets:
                query = """
                MATCH (s:Entity {name: $target})-[r:RELATES_TO]->(t:Entity)
                RETURN s.name as head, r.relation_cn as relation, t.name as tail,
                       r.evidence_text as evidence, r.source_file as source,
                       r.priority as priority, r.category as category,
                       $alias_used as alias_used, $alias_source as alias_source,
                       $alias_target as alias_target
                """
                result = session.run(query, target=target, alias_used=True, 
                                   alias_source=keyword, alias_target=target)
                for record in result:
                    r = dict(record)
                    r['alias_used'] = True
                    r['alias_source'] = keyword
                    r['alias_target'] = target
                    results.append(r)
                    
        return results, alias_targets
        
    def compare_all(self):
        """对比所有测试对"""
        if not self.connect():
            return []
            
        comparisons = []
        
        for alias, standard in self.test_pairs:
            orig_results = self.query_original(alias)
            expanded_results, alias_targets = self.query_with_alias_expansion(alias)
            
            orig_set = set()
            for r in orig_results:
                orig_set.add(f"{r.get('head')}|{r.get('relation')}|{r.get('tail')}")
                
            expanded_set = set()
            added_relations = []
            for r in expanded_results:
                key = f"{r.get('head')}|{r.get('relation')}|{r.get('tail')}"
                if key not in orig_set and key not in expanded_set:
                    expanded_set.add(key)
                    added_relations.append(r)
                    
            comparison = {
                'keyword': alias,
                'expected_standard': standard,
                'original_result_count': len(orig_results),
                'alias_expanded_result_count': len(expanded_results),
                'added_result_count': len(added_relations),
                'alias_targets_found': alias_targets,
                'added_entities': list(set(r.get('tail') for r in added_relations if r.get('tail'))),
                'sample_added_relations': added_relations[:5] if added_relations else [],
                'whether_improved': len(added_relations) > 0
            }
            comparisons.append(comparison)
            
        self.close()
        return comparisons
        
    def save_results(self, comparisons):
        """保存结果"""
        json_path = os.path.join(self.outputs_dir, 'query_alias_comparison.json')
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(comparisons, f, ensure_ascii=False, indent=2)
            
        csv_lines = "keyword,expected_standard,original_count,expanded_count,added_count,improved\n"
        for c in comparisons:
            csv_lines += f"{c['keyword']},{c['expected_standard']},{c['original_result_count']},{c['alias_expanded_result_count']},{c['added_result_count']},{c['whether_improved']}\n"
            
        csv_path = os.path.join(self.outputs_dir, 'query_alias_comparison.csv')
        with open(csv_path, 'w', encoding='utf-8') as f:
            f.write(csv_lines)
            
        md = f"""# 别名扩展查询对比报告

**生成时间**: {datetime.now().isoformat()}

---

## 对比结果

| 关键词 | 期望标准实体 | 原始结果数 | 扩展结果数 | 新增结果数 | 是否提升 |
|--------|--------------|------------|------------|------------|----------|
"""
        
        for c in comparisons:
            improved = "✅ 是" if c['whether_improved'] else "❌ 否"
            md += f"| {c['keyword']} | {c['expected_standard']} | {c['original_result_count']} | {c['alias_expanded_result_count']} | {c['added_result_count']} | {improved} |\n"
            
        md += """
## 详细结果

"""
        
        for c in comparisons:
            md += f"""### {c['keyword']}

- 期望标准实体: {c['expected_standard']}
- 原始结果数: {c['original_result_count']}
- 扩展结果数: {c['alias_expanded_result_count']}
- 新增结果数: {c['added_result_count']}
- 别名目标: {c['alias_targets_found']}
- 新增实体: {c['added_entities']}
- 是否提升: {'是' if c['whether_improved'] else '否'}

"""
            
        report_path = os.path.join(self.reports_dir, 'query_alias_comparison_report.md')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(md)
            
        logger.info(f"对比报告已生成: {report_path}")
        return json_path, csv_path, report_path


if __name__ == '__main__':
    base = "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_4_graph_enhancement_effect_evaluation"
    outputs_dir = os.path.join(base, 'outputs')
    reports_dir = os.path.join(base, 'reports')
    
    comparator = AliasQueryComparator(outputs_dir, reports_dir)
    comparisons = comparator.compare_all()
    comparator.save_results(comparisons)
    
    print(f"对比完成: {len(comparisons)} 个测试对")
    improved_count = sum(1 for c in comparisons if c['whether_improved'])
    print(f"提升: {improved_count}/{len(comparisons)}")
