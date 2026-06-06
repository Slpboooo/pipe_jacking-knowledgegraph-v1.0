#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2b 第十步：生成可视化图表
"""

import os
import sys
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False
    logger.warning("matplotlib 未安装")


class V42bVisualizationGenerator:
    def __init__(self, outputs_dir, figures_dir):
        self.outputs_dir = outputs_dir
        self.figures_dir = figures_dir
        os.makedirs(figures_dir, exist_ok=True)
        
        if HAS_MATPLOTLIB:
            plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
            plt.rcParams['axes.unicode_minus'] = False
            
    def load_connectivity_stats(self):
        path = os.path.join(self.outputs_dir, 'real_graph_connectivity_stats.json')
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None
        
    def load_reviewed_all(self):
        path = os.path.join(self.outputs_dir, 'graph_enhancement_candidates_reviewed_all.csv')
        if not os.path.exists(path):
            return []
        import csv
        with open(path, 'r', encoding='utf-8') as f:
            return list(csv.DictReader(f))
            
    def plot_degree_distribution(self, stats):
        if not HAS_MATPLOTLIB or not stats:
            return
        degree_dist = stats.get('degree_distribution', [])
        if not degree_dist:
            return
        degrees = [d['degree'] for d in degree_dist]
        counts = [d['node_count'] for d in degree_dist]
        
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.bar(degrees, counts, color='steelblue', alpha=0.7)
        ax.set_xlabel('Degree')
        ax.set_ylabel('Number of Nodes')
        ax.set_title('Real Neo4j - Node Degree Distribution')
        ax.grid(axis='y', alpha=0.3)
        
        path = os.path.join(self.figures_dir, 'real_degree_distribution.png')
        plt.tight_layout()
        plt.savefig(path, dpi=150)
        plt.close()
        logger.info(f"度数分布图已生成: {path}")
        
    def plot_top_entities(self, stats):
        if not HAS_MATPLOTLIB or not stats:
            return
        top_entities = stats.get('top_50_entities', [])[:20]
        if not top_entities:
            return
        names = [e['entity_name'][:15] for e in top_entities]
        degrees = [e['degree'] for e in top_entities]
        
        fig, ax = plt.subplots(figsize=(12, 8))
        y_pos = range(len(names))
        ax.barh(y_pos, degrees, color='coral', alpha=0.7)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(names, fontsize=9)
        ax.set_xlabel('Degree')
        ax.set_title('Real Neo4j - Top 20 High-Degree Entities')
        ax.invert_yaxis()
        ax.grid(axis='x', alpha=0.3)
        
        path = os.path.join(self.figures_dir, 'real_top_entities.png')
        plt.tight_layout()
        plt.savefig(path, dpi=150)
        plt.close()
        logger.info(f"高频节点图已生成: {path}")
        
    def plot_validity_distribution(self, reviewed):
        if not HAS_MATPLOTLIB or not reviewed:
            return
        validity_counts = {}
        for c in reviewed:
            v = c.get('candidate_validity', 'UNKNOWN')
            validity_counts[v] = validity_counts.get(v, 0) + 1
            
        fig, ax = plt.subplots(figsize=(8, 6))
        labels = list(validity_counts.keys())
        sizes = list(validity_counts.values())
        colors = {'VALID': '#4CAF50', 'NEED_MANUAL_REVIEW': '#FFC107', 
                  'WEAK': '#9E9E9E', 'INVALID': '#F44336'}
        color_list = [colors.get(l, '#607D8B') for l in labels]
        
        ax.pie(sizes, labels=labels, colors=color_list, autopct='%1.1f%%', startangle=90)
        ax.set_title('V4.2b Candidate Review - Validity Distribution')
        
        path = os.path.join(self.figures_dir, 'validity_distribution.png')
        plt.tight_layout()
        plt.savefig(path, dpi=150)
        plt.close()
        logger.info(f"有效性分布图已生成: {path}")
        
    def plot_type_validity(self, reviewed):
        if not HAS_MATPLOTLIB or not reviewed:
            return
        import csv
        
        type_validity = {}
        for c in reviewed:
            ctype = c.get('candidate_type', 'UNKNOWN')
            v = c.get('candidate_validity', 'UNKNOWN')
            key = f"{ctype}\n({v})"
            type_validity[key] = type_validity.get(key, 0) + 1
            
        fig, ax = plt.subplots(figsize=(10, 6))
        keys = list(type_validity.keys())
        values = list(type_validity.values())
        ax.bar(range(len(keys)), values, color='mediumseagreen', alpha=0.8)
        ax.set_xticks(range(len(keys)))
        ax.set_xticklabels(keys, fontsize=8, rotation=45, ha='right')
        ax.set_ylabel('Count')
        ax.set_title('V4.2b - Candidates by Type and Validity')
        ax.grid(axis='y', alpha=0.3)
        
        path = os.path.join(self.figures_dir, 'type_validity_distribution.png')
        plt.tight_layout()
        plt.savefig(path, dpi=150)
        plt.close()
        logger.info(f"类型有效性分布图已生成: {path}")
        
    def generate_all(self):
        stats = self.load_connectivity_stats()
        reviewed = self.load_reviewed_all()
        
        self.plot_degree_distribution(stats)
        self.plot_top_entities(stats)
        self.plot_validity_distribution(reviewed)
        self.plot_type_validity(reviewed)
        logger.info("所有图表生成完成")


if __name__ == '__main__':
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    outputs_dir = os.path.join(base_dir, 'outputs')
    figures_dir = os.path.join(base_dir, 'figures')
    
    generator = V42bVisualizationGenerator(outputs_dir, figures_dir)
    generator.generate_all()
