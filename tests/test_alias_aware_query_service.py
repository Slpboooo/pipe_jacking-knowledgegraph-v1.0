#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.4 第八步：别名扩展测试
"""

import os
import sys
import json
import logging

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.kg_query_service_alias_aware import AliasAwareQueryService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AliasExpansionTester:
    def __init__(self, inputs_dir, reports_dir):
        self.inputs_dir = inputs_dir
        self.reports_dir = reports_dir
        os.makedirs(reports_dir, exist_ok=True)
        
        self.query_service = AliasAwareQueryService()
        
    def load_test_cases(self):
        path = os.path.join(self.inputs_dir, 'alias_expansion_test_cases.json')
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
            
    def run_tests(self):
        """运行所有测试"""
        if not self.query_service.connect():
            logger.error("无法连接 Neo4j")
            return []
            
        test_cases = self.load_test_cases()
        results = []
        
        for tc in test_cases:
            result = self._run_single_test(tc)
            results.append(result)
            
        self.query_service.close()
        return results
        
    def _run_single_test(self, test_case):
        """运行单个测试"""
        keyword = test_case['query_keyword']
        expected = test_case['expected_standard_entity']
        
        result = {
            'case_id': test_case['case_id'],
            'query_keyword': keyword,
            'expected_standard': expected,
            'passed': False,
            'original_count': 0,
            'expanded_count': 0,
            'alias_targets': [],
            'alias_used': False,
            'evidence_retained': False,
            'source_file_retained': False,
            'priority_retained': False
        }
        
        query_result = self.query_service.query_entity_with_alias(keyword)
        
        result['original_count'] = len(query_result.get('original_relations', []))
        result['expanded_count'] = len(query_result.get('expanded_relations', []))
        result['alias_targets'] = query_result.get('alias_targets', [])
        result['alias_used'] = query_result.get('alias_expanded', False)
        
        if expected in result['alias_targets']:
            result['passed'] = True
            
        if query_result.get('expanded_relations'):
            first = query_result['expanded_relations'][0]
            result['evidence_retained'] = first.get('evidence') is not None
            result['source_file_retained'] = first.get('source') is not None
            result['priority_retained'] = first.get('priority') is not None
            
        return result
        
    def generate_report(self, results):
        """生成测试报告"""
        total = len(results)
        passed = sum(1 for r in results if r['passed'])
        
        md = f"""# V4.4 别名扩展测试报告

**测试时间**: 2026-06-06

---

## 测试摘要

| 指标 | 数值 |
|------|------|
| 总测试数 | {total} |
| 通过 | {passed} |
| 失败 | {total - passed} |
| 通过率 | {passed/total*100:.1f}% |

## 测试结果详情

| case_id | 关键词 | 期望标准 | 通过 | 原始结果 | 扩展结果 | 别名目标 |
|---------|--------|----------|------|----------|----------|----------|
"""
        
        for r in results:
            status = "✅" if r['passed'] else "❌"
            md += f"| {r['case_id']} | {r['query_keyword']} | {r['expected_standard']} | {status} | {r['original_count']} | {r['expanded_count']} | {r['alias_targets']} |\n"
            
        md += """
## 属性保留检查

| case_id | evidence | source_file | priority |
|---------|----------|-------------|----------|
"""
        
        for r in results:
            e = "✅" if r['evidence_retained'] else "❌"
            s = "✅" if r['source_file_retained'] else "❌"
            p = "✅" if r['priority_retained'] else "❌"
            md += f"| {r['case_id']} | {e} | {s} | {p} |\n"
            
        report_path = os.path.join(self.reports_dir, 'alias_aware_query_test_report.md')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(md)
            
        logger.info(f"测试报告已生成: {report_path}")
        return report_path


if __name__ == '__main__':
    base = "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_4_graph_enhancement_effect_evaluation"
    inputs_dir = os.path.join(base, 'inputs')
    reports_dir = os.path.join(base, 'reports')
    
    tester = AliasExpansionTester(inputs_dir, reports_dir)
    results = tester.run_tests()
    tester.generate_report(results)
    
    passed = sum(1 for r in results if r['passed'])
    print(f"测试完成: {passed}/{len(results)} 通过")
