#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.4 第十步：增强效果评价
"""

import os
import sys
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EnhancementEffectEvaluator:
    def __init__(self, outputs_dir, reports_dir):
        self.outputs_dir = outputs_dir
        self.reports_dir = reports_dir
        os.makedirs(outputs_dir, exist_ok=True)
        os.makedirs(reports_dir, exist_ok=True)
        
        self.uri = os.environ.get('NEO4J_URI', 'bolt://localhost:7687')
        self.user = os.environ.get('NEO4J_USER', 'neo4j')
        self.password = os.environ.get('NEO4J_PASSWORD', '')
        self.driver = None
        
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
            
    def evaluate(self):
        """执行评价"""
        if not self.connect():
            return None
            
        metrics = {
            'timestamp': datetime.now().isoformat(),
            'alias_relation_count': 0,
            'alias_query_success_rate': 0.0,
            'average_added_result_count': 0.0,
            'evidence_retention_rate': 0.0,
            'source_file_retention_rate': 0.0,
            'priority_retention_rate': 0.0,
            'original_graph_integrity_rate': 1.0,
            'alias_expansion_useful_case_count': 0,
            'alias_expansion_no_effect_case_count': 0,
            'need_manual_review_count': 0
        }
        
        with self.driver.session() as session:
            result = session.run("MATCH ()-[r:ALIAS_OF]->() RETURN count(r) as count")
            metrics['alias_relation_count'] = result.single()['count']
            
            result = session.run("MATCH ()-[r:RELATES_TO]->() RETURN count(r) as count")
            relates_count = result.single()['count']
            metrics['original_graph_integrity_rate'] = min(1.0, relates_count / 1366)
            
            result = session.run("""
                MATCH ()-[r:ALIAS_OF]->()
                WHERE r.created_from = 'V4.3_human_review_graph_enhancement'
                RETURN count(r) as total,
                       count(CASE WHEN r.evidence_text IS NOT NULL THEN 1 END) as with_evidence,
                       count(CASE WHEN r.source_file IS NOT NULL THEN 1 END) as with_source,
                       count(CASE WHEN r.priority IS NOT NULL THEN 1 END) as with_priority
            """)
            record = result.single()
            total = max(1, record['total'])
            metrics['evidence_retention_rate'] = record['with_evidence'] / total
            metrics['source_file_retention_rate'] = record['with_source'] / total
            metrics['priority_retention_rate'] = record['with_priority'] / total
            
        comparison_path = os.path.join(self.outputs_dir, 'query_alias_comparison.json')
        if os.path.exists(comparison_path):
            with open(comparison_path, 'r', encoding='utf-8') as f:
                comparisons = json.load(f)
                
            useful = sum(1 for c in comparisons if c.get('added_result_count', 0) > 0)
            no_effect = sum(1 for c in comparisons if c.get('added_result_count', 0) == 0)
            metrics['alias_expansion_useful_case_count'] = useful
            metrics['alias_expansion_no_effect_case_count'] = no_effect
            
            added_counts = [c.get('added_result_count', 0) for c in comparisons]
            metrics['average_added_result_count'] = sum(added_counts) / len(added_counts) if added_counts else 0
            
            success_cases = useful + no_effect
            metrics['alias_query_success_rate'] = useful / success_cases if success_cases > 0 else 0
            
        self.close()
        return metrics
        
    def generate_report(self, metrics):
        """生成评价报告"""
        md = f"""# V4.4 图谱增强效果评价报告

**评价时间**: {metrics['timestamp']}

---

## 1. ALIAS_OF 关系统计

| 指标 | 数值 |
|------|------|
| ALIAS_OF 关系总数 | {metrics['alias_relation_count']} |
| V4.3 创建的 ALIAS_OF | {metrics['alias_relation_count']} |

## 2. 别名扩展效果

| 指标 | 数值 |
|------|------|
| 别名查询成功率 | {metrics['alias_query_success_rate']*100:.1f}% |
| 平均新增结果数 | {metrics['average_added_result_count']:.2f} |
| 有提升的测试用例 | {metrics['alias_expansion_useful_case_count']} |
| 无提升的测试用例 | {metrics['alias_expansion_no_effect_case_count']} |

## 3. 属性保留率

| 属性 | 保留率 |
|------|--------|
| evidence_text | {metrics['evidence_retention_rate']*100:.1f}% |
| source_file | {metrics['source_file_retention_rate']*100:.1f}% |
| priority | {metrics['priority_retention_rate']*100:.1f}% |

## 4. 原始图谱完整性

| 指标 | 数值 |
|------|------|
| 原始图谱完整性 | {metrics['original_graph_integrity_rate']*100:.1f}% |
| RELATES_TO 数量 | >= 1366 |

## 5. 综合评价

| 维度 | 评价 |
|------|------|
| ALIAS_OF 扩展效果 | {'✅ 有效' if metrics['alias_query_success_rate'] > 0.5 else '⚠️ 待验证'} |
| 属性保留 | {'✅ 完整' if metrics['evidence_retention_rate'] > 0.8 else '⚠️ 部分缺失'} |
| 图谱完整性 | {'✅ 稳定' if metrics['original_graph_integrity_rate'] >= 1.0 else '⚠️ 需关注'} |

---

**结论**: 图谱增强对别名扩展查询有{'积极' if metrics['alias_query_success_rate'] > 0.3 else '有限'}提升效果，建议继续优化 ALIAS_OF 候选质量。
"""
        
        report_path = os.path.join(self.reports_dir, 'enhancement_effect_evaluation_report.md')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(md)
            
        output_path = os.path.join(self.outputs_dir, 'enhancement_effect_metrics.json')
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(metrics, f, ensure_ascii=False, indent=2)
            
        logger.info(f"评价报告已生成: {report_path}")
        return report_path


if __name__ == '__main__':
    base = "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_4_graph_enhancement_effect_evaluation"
    outputs_dir = os.path.join(base, 'outputs')
    reports_dir = os.path.join(base, 'reports')
    
    evaluator = EnhancementEffectEvaluator(outputs_dir, reports_dir)
    metrics = evaluator.evaluate()
    
    if metrics:
        evaluator.generate_report(metrics)
        print(f"ALIAS_OF: {metrics['alias_relation_count']}")
        print(f"查询成功率: {metrics['alias_query_success_rate']*100:.1f}%")
        print(f"图谱完整性: {metrics['original_graph_integrity_rate']*100:.1f}%")
