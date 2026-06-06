#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2 运行命令脚本
"""

import os
import sys
import subprocess

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_pipeline():
    """运行完整管道"""
    print("=" * 60)
    print("V4.2 图谱增强与实体归一候选分析 - 管道运行")
    print("=" * 60)
    
    script = os.path.join(BASE_DIR, 'run_v42_pipeline.py')
    
    result = subprocess.run(
        [sys.executable, script],
        capture_output=True,
        text=True
    )
    
    print(result.stdout)
    if result.stderr:
        print(result.stderr)
        
    return result.returncode == 0


def run_tests():
    """运行测试"""
    print("=" * 60)
    print("V4.2 自动化测试")
    print("=" * 60)
    
    test_script = os.path.join(BASE_DIR, 'tests', 'test_graph_enhancement_candidates.py')
    
    result = subprocess.run(
        [sys.executable, '-m', 'pytest', test_script, '-v'],
        capture_output=True,
        text=True
    )
    
    print(result.stdout)
    if result.stderr:
        print(result.stderr)
        
    return result.returncode == 0


def generate_visualizations():
    """生成可视化"""
    print("=" * 60)
    print("V4.2 可视化生成")
    print("=" * 60)
    
    script = os.path.join(BASE_DIR, 'scripts', 'generate_visualizations.py')
    
    result = subprocess.run(
        [sys.executable, script],
        capture_output=True,
        text=True
    )
    
    print(result.stdout)
    return result.returncode == 0


def generate_cypher():
    """生成 Cypher 脚本"""
    print("=" * 60)
    print("V4.2 Cypher 候选脚本生成")
    print("=" * 60)
    
    sys.path.insert(0, os.path.join(BASE_DIR, 'services'))
    from cypher_generator import CypherCandidateGenerator
    
    outputs_dir = os.path.join(BASE_DIR, 'outputs')
    generator = CypherCandidateGenerator(outputs_dir)
    generator.generate_all()
    
    print("Cypher 候选脚本生成完成")
    return True


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='V4.2 运行命令')
    parser.add_argument('command', choices=['pipeline', 'test', 'viz', 'cypher', 'all'],
                        help='要运行的命令')
    
    args = parser.parse_args()
    
    if args.command == 'pipeline' or args.command == 'all':
        run_pipeline()
        
    if args.command == 'test' or args.command == 'all':
        run_tests()
        
    if args.command == 'viz' or args.command == 'all':
        generate_visualizations()
        
    if args.command == 'cypher' or args.command == 'all':
        generate_cypher()
