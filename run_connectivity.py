#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成 V4.2b 验收报告"""
import os
import sys
import json
from datetime import datetime

base = "d:/杂/知识库与知识图谱/KnowledgeGraph-based-on-Raw-text-A27-main/v4_2b_real_neo4j_graph_enhancement_review"
sys.path.insert(0, base)
os.chdir(base)

os.environ['NEO4J_PASSWORD'] = 'SObzR7WzHqoMFrj8e8O69ELs0jrH7arWSNpvKfE9XTQ'
os.environ['NEO4J_URI'] = 'bolt://localhost:7687'
os.environ['NEO4J_USER'] = 'neo4j'

from scripts.analyze_real_graph_connectivity import RealGraphConnectivityAnalyzer

# Run connectivity analysis
analyzer = RealGraphConnectivityAnalyzer()
stats = analyzer.run_full_analysis()

if stats:
    output_dir = os.path.join(base, 'outputs')
    reports_dir = os.path.join(base, 'reports')
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(reports_dir, exist_ok=True)
    
    output_path = os.path.join(output_dir, 'real_graph_connectivity_stats.json')
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    
    report_path = os.path.join(reports_dir, 'real_graph_connectivity_report.md')
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(analyzer.generate_markdown_report(stats))
    
    print('Connectivity analysis done:', stats['basic_stats'])
else:
    print('Connectivity analysis failed')
