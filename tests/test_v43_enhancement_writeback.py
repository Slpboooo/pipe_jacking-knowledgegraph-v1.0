#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.3 自动化测试
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestV43EnhancementWriteback(unittest.TestCase):
    """V4.3 自动化测试"""
    
    @classmethod
    def setUpClass(cls):
        cls.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        cls.review_dir = os.path.join(cls.base_dir, 'review')
        cls.outputs_dir = os.path.join(cls.base_dir, 'outputs')
        cls.reports_dir = os.path.join(cls.base_dir, 'reports')
        cls.backups_dir = os.path.join(cls.base_dir, 'backups')
        
    def test_01_review_sample_exists(self):
        """测试审核样本是否存在"""
        path = os.path.join(self.review_dir, 'enhancement_review_sample_20.csv')
        self.assertTrue(os.path.exists(path), "审核样本应存在")
        
    def test_02_review_completed_exists(self):
        """测试审核完成文件是否存在"""
        path = os.path.join(self.review_dir, 'enhancement_review_completed_20.csv')
        self.assertTrue(os.path.exists(path), "审核完成文件应存在")
        
    def test_03_write_results_exists(self):
        """测试写入结果是否存在"""
        path = os.path.join(self.outputs_dir, 'enhancement_write_results.json')
        self.assertTrue(os.path.exists(path), "写入结果应存在")
        
    def test_04_validation_results_exists(self):
        """测试验证结果是否存在"""
        path = os.path.join(self.outputs_dir, 'enhancement_validation_results.json')
        self.assertTrue(os.path.exists(path), "验证结果应存在")
        
    def test_05_rollback_script_exists(self):
        """测试回滚脚本是否存在"""
        path = os.path.join(self.backups_dir, 'rollback_v4_3_enhancement.cypher')
        self.assertTrue(os.path.exists(path), "回滚脚本应存在")


def run_tests():
    suite = unittest.TestLoader().loadTestsFromTestCase(TestV43EnhancementWriteback)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result


if __name__ == '__main__':
    result = run_tests()
    sys.exit(0 if result.wasSuccessful() else 1)
