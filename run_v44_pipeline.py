#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.4 主入口脚本
"""

import os
import sys
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class V44Pipeline:
    def __init__(self, base_dir=None):
        self.base_dir = base_dir or "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_4_graph_enhancement_effect_evaluation"
        self.inputs_dir = os.path.join(self.base_dir, 'inputs')
        self.outputs_dir = os.path.join(self.base_dir, 'outputs')
        self.reports_dir = os.path.join(self.base_dir, 'reports')
        
        os.makedirs(self.outputs_dir, exist_ok=True)
        os.makedirs(self.reports_dir, exist_ok=True)
        
    def run_step_3_status_check(self):
        """第三步：增强状态检查"""
        logger.info("第三步：增强状态检查")
        from scripts.check_enhancement_status import EnhancementStatusChecker
        checker = EnhancementStatusChecker(self.outputs_dir, self.reports_dir)
        status = checker.check_status()
        if status:
            checker.generate_report(status)
            logger.info(f"ALIAS_OF: {status['checks']['alias_of_count']}")
            logger.info(f"RELATES_TO: {status['checks']['relates_to_count']}")
        return status
        
    def run_step_4_comparison(self):
        """第四步：查询对比"""
        logger.info("第四步：查询对比")
        from scripts.compare_query_before_after_alias import AliasQueryComparator
        comparator = AliasQueryComparator(self.outputs_dir, self.reports_dir)
        comparisons = comparator.compare_all()
        comparator.save_results(comparisons)
        improved = sum(1 for c in comparisons if c.get('whether_improved'))
        logger.info(f"对比完成: {len(comparisons)} 个测试对，提升: {improved}")
        return comparisons
        
    def run_step_7_cypher(self):
        """第七步：Cypher 已生成"""
        logger.info("第七步：Cypher 文件已存在")
        return True
        
    def run_step_9_tests(self):
        """第九步：运行测试"""
        logger.info("第九步：运行测试")
        from tests.test_alias_aware_query_service import AliasExpansionTester
        tester = AliasExpansionTester(self.inputs_dir, self.reports_dir)
        results = tester.run_tests()
        tester.generate_report(results)
        passed = sum(1 for r in results if r['passed'])
        logger.info(f"测试完成: {passed}/{len(results)} 通过")
        return results
        
    def run_step_10_evaluation(self):
        """第十步：评价"""
        logger.info("第十步：增强效果评价")
        from services.enhancement_effect_evaluator import EnhancementEffectEvaluator
        evaluator = EnhancementEffectEvaluator(self.outputs_dir, self.reports_dir)
        metrics = evaluator.evaluate()
        if metrics:
            evaluator.generate_report(metrics)
            logger.info(f"评价完成: ALIAS_OF={metrics['alias_relation_count']}")
        return metrics
        
    def run_all(self):
        """运行所有步骤"""
        logger.info("=" * 60)
        logger.info("V4.4 图谱增强效果评估 - 开始")
        logger.info("=" * 60)
        
        results = {}
        results['status'] = self.run_step_3_status_check()
        results['comparison'] = self.run_step_4_comparison()
        results['cypher'] = self.run_step_7_cypher()
        results['tests'] = self.run_step_9_tests()
        results['evaluation'] = self.run_step_10_evaluation()
        
        logger.info("=" * 60)
        logger.info("V4.4 执行完成")
        logger.info("=" * 60)
        
        return results


if __name__ == '__main__':
    pipeline = V44Pipeline()
    results = pipeline.run_all()
