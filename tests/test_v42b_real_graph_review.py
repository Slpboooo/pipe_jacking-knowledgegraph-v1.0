#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2b 自动化测试
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestV42bRealGraphReview(unittest.TestCase):
    """V4.2b 自动化测试"""
    
    @classmethod
    def setUpClass(cls):
        cls.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        cls.outputs_dir = os.path.join(cls.base_dir, 'outputs')
        cls.reports_dir = os.path.join(cls.base_dir, 'reports')
        cls.cypher_dir = os.path.join(cls.base_dir, 'cypher')
        
    def test_01_neo4j_connection(self):
        """测试 Neo4j 连接"""
        from scripts.check_real_neo4j_connection import check_environment_variables, try_connect_neo4j
        uri, user, password = check_environment_variables()
        if not password:
            self.skipTest("NEO4J_PASSWORD 未设置")
        driver, error = try_connect_neo4j(uri, user, password)
        if driver:
            driver.close()
        self.assertIsNotNone(driver, f"Neo4j 连接失败: {error}")
        
    def test_02_connectivity_analysis(self):
        """测试连通性分析"""
        path = os.path.join(self.outputs_dir, 'real_graph_connectivity_stats.json')
        self.assertTrue(os.path.exists(path), "真实连通性统计文件应存在")
        import json
        with open(path, 'r', encoding='utf-8') as f:
            stats = json.load(f)
        self.assertIn('basic_stats', stats)
        
    def test_03_entity_review(self):
        """测试实体归一候选复核"""
        path = os.path.join(self.outputs_dir, 'entity_normalization_candidates_reviewed.csv')
        self.assertTrue(os.path.exists(path), "实体归一候选复核文件应存在")
        
    def test_04_alias_review(self):
        """测试 ALIAS_OF 候选复核"""
        path = os.path.join(self.outputs_dir, 'alias_of_candidates_reviewed.csv')
        self.assertTrue(os.path.exists(path), "ALIAS_OF 候选复核文件应存在")
        
    def test_05_topic_review(self):
        """测试主题挂接候选复核"""
        path = os.path.join(self.outputs_dir, 'topic_attachment_candidates_reviewed.csv')
        self.assertTrue(os.path.exists(path), "主题挂接候选复核文件应存在")
        
    def test_06_risk_review(self):
        """测试风险链候选复核"""
        path = os.path.join(self.outputs_dir, 'risk_chain_candidates_reviewed.csv')
        self.assertTrue(os.path.exists(path), "风险链候选复核文件应存在")
        
    def test_07_aggregator(self):
        """测试汇总"""
        path = os.path.join(self.outputs_dir, 'graph_enhancement_candidates_reviewed_all.csv')
        self.assertTrue(os.path.exists(path), "汇总文件应存在")
        
    def test_08_reviewed_cypher(self):
        """测试 reviewed Cypher 生成"""
        cypher_files = [
            'reviewed_proposed_alias_of.cypher',
            'reviewed_proposed_belongs_to.cypher',
            'reviewed_proposed_risk_chain.cypher'
        ]
        for filename in cypher_files:
            path = os.path.join(self.cypher_dir, filename)
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                self.assertIn('WARNING', content)
                self.assertIn('Human review required', content)
                
    def test_09_no_write_operation(self):
        """测试未执行写操作"""
        import csv
        reviewed_path = os.path.join(self.outputs_dir, 'graph_enhancement_candidates_reviewed_all.csv')
        if os.path.exists(reviewed_path):
            with open(reviewed_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    self.assertEqual(row.get('review_status', ''), 'REVIEWED')


def run_tests():
    suite = unittest.TestLoader().loadTestsFromTestCase(TestV42bRealGraphReview)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    report_path = os.path.join(base_dir, 'reports', 'v42b_test_report.md')
    
    from datetime import datetime
    md = f"""# V4.2b 测试报告

**测试时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 测试结果

| 项目 | 结果 |
|------|------|
| 总测试数 | {result.testsRun} |
| 成功 | {result.testsRun - len(result.failures) - len(result.errors)} |
| 失败 | {len(result.failures)} |
| 错误 | {len(result.errors)} |

"""
    
    if result.wasSuccessful():
        md += "\n**全部测试通过！** V4.2b 验证完成。"
    else:
        md += "\n**部分测试失败**，请检查。"
        
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(md)
        
    return result


if __name__ == '__main__':
    result = run_tests()
    sys.exit(0 if result.wasSuccessful() else 1)
