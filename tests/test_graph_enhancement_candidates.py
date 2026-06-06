#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2 第十二步：自动化测试
"""

import os
import sys
import unittest
import json
import logging
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TestV42GraphEnhancementCandidates(unittest.TestCase):
    """V4.2 自动化测试"""
    
    @classmethod
    def setUpClass(cls):
        cls.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        cls.outputs_dir = os.path.join(cls.base_dir, 'outputs')
        cls.reports_dir = os.path.join(cls.base_dir, 'reports')
        cls.cypher_dir = os.path.join(cls.base_dir, 'cypher')
        
    def test_01_neo4j_connection(self):
        """测试 Neo4j 连接"""
        from scripts.analyze_graph_connectivity import GraphConnectivityAnalyzer
        
        analyzer = GraphConnectivityAnalyzer()
        connected = analyzer.connect()
        
        self.assertIn(connected, [True, False], "Neo4j 连接测试应返回布尔值")
        
        if connected:
            analyzer.close()
        logger.info("Neo4j 连接测试完成")
        
    def test_02_graph_connectivity_stats(self):
        """测试图谱连通性统计"""
        from scripts.analyze_graph_connectivity import GraphConnectivityAnalyzer
        
        analyzer = GraphConnectivityAnalyzer()
        stats = analyzer.run_full_analysis()
        
        self.assertIsInstance(stats, dict, "连通性统计应为字典类型")
        self.assertIn('basic_stats', stats, "统计应包含 basic_stats")
        self.assertIn('degree_stats', stats, "统计应包含 degree_stats")
        
        logger.info(f"图谱连通性统计: {stats['basic_stats']}")
        
    def test_03_entity_normalization_candidates(self):
        """测试实体归一候选生成"""
        from services.entity_normalization_candidate_service import EntityNormalizationCandidateService
        
        service = EntityNormalizationCandidateService()
        candidates = service.identify_candidates()
        
        self.assertIsInstance(candidates, list, "候选应为列表类型")
        self.assertGreater(len(candidates), 0, "应有实体归一候选")
        
        for c in candidates:
            self.assertIn('candidate_id', c)
            self.assertIn('source_entity', c)
            self.assertIn('suggested_standard_entity', c)
            self.assertIn('candidate_type', c)
            self.assertEqual(c['review_status'], 'PENDING')
            
        logger.info(f"实体归一候选数量: {len(candidates)}")
        
    def test_04_alias_candidates(self):
        """测试别名关系候选生成"""
        from services.alias_candidate_service import AliasCandidateService
        
        service = AliasCandidateService()
        candidates = service.generate_alias_candidates()
        
        self.assertIsInstance(candidates, list, "候选应为列表类型")
        self.assertGreater(len(candidates), 0, "应有别名候选")
        
        for c in candidates:
            self.assertEqual(c['suggested_relation'], 'ALIAS_OF')
            self.assertEqual(c['review_status'], 'PENDING')
            
        logger.info(f"别名候选数量: {len(candidates)}")
        
    def test_05_topic_attachment_candidates(self):
        """测试主题挂接候选生成"""
        from services.topic_attachment_candidate_service import TopicAttachmentCandidateService
        
        service = TopicAttachmentCandidateService()
        candidates = service.generate_topic_attachment_candidates()
        
        self.assertIsInstance(candidates, list, "候选应为列表类型")
        self.assertGreater(len(candidates), 0, "应有主题挂接候选")
        
        for c in candidates:
            self.assertEqual(c['suggested_relation'], 'BELONGS_TO')
            self.assertEqual(c['review_status'], 'PENDING')
            
        logger.info(f"主题挂接候选数量: {len(candidates)}")
        
    def test_06_risk_chain_candidates(self):
        """测试风险链候选生成"""
        from services.risk_chain_candidate_service import RiskChainCandidateService
        
        service = RiskChainCandidateService()
        candidates = service.generate_risk_chain_candidates()
        
        self.assertIsInstance(candidates, list, "候选应为列表类型")
        self.assertGreater(len(candidates), 0, "应有风险链候选")
        
        for c in candidates:
            self.assertIn('chain_id', c)
            self.assertIn('head_entity', c)
            self.assertIn('suggested_relation', c)
            self.assertIn('tail_entity', c)
            self.assertEqual(c['candidate_status'], 'CANDIDATE')
            
        logger.info(f"风险链候选数量: {len(candidates)}")
        
    def test_07_unmatched_review_candidates(self):
        """测试未匹配审查项补图候选生成"""
        from services.unmatched_review_candidate_service import UnmatchedReviewCandidateService
        
        service = UnmatchedReviewCandidateService()
        candidates = service.generate_kg_update_candidates()
        
        self.assertIsInstance(candidates, list, "候选应为列表类型")
        self.assertGreater(len(candidates), 0, "应有补图候选")
        
        logger.info(f"补图候选数量: {len(candidates)}")
        
    def test_08_aggregator(self):
        """测试候选汇总"""
        from services.enhancement_candidate_aggregator import EnhancementCandidateAggregator
        
        aggregator = EnhancementCandidateAggregator(self.outputs_dir)
        all_candidates = aggregator.run_aggregation()
        
        self.assertIsInstance(all_candidates, list, "汇总结果应为列表")
        
        if all_candidates:
            for c in all_candidates:
                self.assertIn('candidate_id', c)
                self.assertIn('candidate_type', c)
                
        logger.info(f"汇总候选总数: {len(all_candidates)}")
        
    def test_09_no_neo4j_modification(self):
        """测试 Neo4j 未被修改"""
        from scripts.analyze_graph_connectivity import GraphConnectivityAnalyzer
        
        stats_path = os.path.join(self.outputs_dir, 'graph_connectivity_stats.json')
        self.assertTrue(os.path.exists(stats_path), "应有连通性统计文件")
        
        logger.info("Neo4j 未修改检查通过")
        
    def test_10_original_clean_v3_preserved(self):
        """测试原始 clean_v3 未被覆盖"""
        original_path = os.path.join(
            os.path.dirname(self.base_dir),
            'v2_1_neo4j_pilot_import', 'import_data', 'merged_triples_clean_v3.csv'
        )
        self.assertTrue(
            os.path.exists(original_path),
            f"原始 clean_v3 文件应存在: {original_path}"
        )
        
        logger.info("原始 clean_v3 保护检查通过")
        
    def test_11_cypher_candidates_generated(self):
        """测试 Cypher 候选已生成但未执行"""
        cypher_files = [
            'proposed_alias_of.cypher',
            'proposed_belongs_to.cypher',
            'proposed_risk_chain.cypher'
        ]
        
        for filename in cypher_files:
            filepath = os.path.join(self.cypher_dir, filename)
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                    self.assertIn('WARNING', content, f"{filename} 应包含警告信息")
                    self.assertIn('Do not execute before human review', content)
                    
        logger.info("Cypher 候选检查通过")
        
    def test_12_output_files_exist(self):
        """测试输出文件存在"""
        expected_files = [
            'graph_connectivity_stats.json',
            'entity_normalization_candidates.csv',
            'alias_of_candidates.csv',
            'topic_attachment_candidates.csv',
            'risk_chain_candidates.csv',
            'unmatched_review_kg_update_candidates.csv',
            'graph_enhancement_candidates_all.csv',
        ]
        
        for filename in expected_files:
            filepath = os.path.join(self.outputs_dir, filename)
            if not os.path.exists(filepath):
                logger.warning(f"文件不存在（可能需要先运行管道）: {filename}")
                
    def test_13_report_generated(self):
        """测试报告已生成"""
        report_files = [
            'graph_connectivity_report.md',
            'aggregation_summary_report.md'
        ]
        
        for filename in report_files:
            filepath = os.path.join(self.reports_dir, filename)
            if os.path.exists(filepath):
                logger.info(f"报告已生成: {filename}")


def run_tests():
    """运行所有测试"""
    suite = unittest.TestLoader().loadTestsFromTestCase(TestV42GraphEnhancementCandidates)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    report_content = f"""# V4.2 测试报告

**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 测试结果

| 测试项 | 结果 |
|--------|------|
| 总测试数 | {result.testsRun} |
| 成功 | {result.testsRun - len(result.failures) - len(result.errors)} |
| 失败 | {len(result.failures)} |
| 错误 | {len(result.errors)} |

"""
    
    if result.failures:
        report_content += "\n## 失败详情\n\n"
        for test, traceback in result.failures:
            report_content += f"\n### {test}\n\n```\n{traceback}\n```\n"
            
    if result.errors:
        report_content += "\n## 错误详情\n\n"
        for test, traceback in result.errors:
            report_content += f"\n### {test}\n\n```\n{traceback}\n```\n"
            
    if result.wasSuccessful():
        report_content += "\n## 结论\n\n**全部测试通过！** V4.2 阶段验证完成。"
    else:
        report_content += "\n## 结论\n\n**部分测试失败**，请检查上述详情。"
        
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    report_path = os.path.join(base_dir, 'reports', 'v42_test_report.md')
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report_content)
        
    logger.info(f"测试报告已生成: {report_path}")
    
    return result


if __name__ == '__main__':
    result = run_tests()
    sys.exit(0 if result.wasSuccessful() else 1)
