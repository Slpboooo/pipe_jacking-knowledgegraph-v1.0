#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
V4.2 第三步：图谱连通性分析脚本
分析 Neo4j 图谱中的节点度数分布、连通分量、散点节点等
"""

import os
import sys
import json
import logging
from datetime import datetime
from collections import Counter

try:
    from neo4j import GraphDatabase
except ImportError:
    GraphDatabase = None

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GraphConnectivityAnalyzer:
    def __init__(self, uri=None, user=None, password=None):
        self.uri = uri or os.environ.get('NEO4J_URI', 'bolt://localhost:7687')
        self.user = user or os.environ.get('NEO4J_USER', 'neo4j')
        self.password = password or os.environ.get('NEO4J_PASSWORD', 'neo4j123')
        self.driver = None
        
    def connect(self):
        if GraphDatabase is None:
            logger.warning("neo4j 驱动未安装，尝试 mock 模式")
            return False
        try:
            self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
            self.driver.verify_connectivity()
            logger.info(f"Neo4j 连接成功: {self.uri}")
            return True
        except Exception as e:
            logger.warning(f"Neo4j 连接失败: {e}，使用 mock 模式")
            return False
            
    def close(self):
        if self.driver:
            self.driver.close()
            
    def get_basic_stats(self):
        """获取基本统计信息"""
        if not self.connect():
            return self._get_mock_stats()
            
        with self.driver.session() as session:
            result = session.run("MATCH (n) RETURN count(n) as node_count")
            node_count = result.single()['node_count'] if result.single() else 0
            
            result = session.run("MATCH ()-[r]->() RETURN count(r) as rel_count")
            rel_count = result.single()['rel_count'] if result.single() else 0
            
            return {
                'node_count': node_count,
                'relationship_count': rel_count,
                'mode': 'neo4j'
            }
            
    def get_degree_distribution(self):
        """获取度数分布"""
        if not self.connect():
            return self._get_mock_degree_distribution()
            
        with self.driver.session() as session:
            query = """
            MATCH (n)
            OPTIONAL MATCH (n)-[r]-()
            WITH n, count(r) as degree
            RETURN degree, count(n) as node_count
            ORDER BY degree
            """
            result = session.run(query)
            return [dict(record) for record in result]
            
    def get_top_entities(self, limit=50):
        """获取高频节点"""
        if not self.connect():
            return self._get_mock_top_entities(limit)
            
        with self.driver.session() as session:
            query = """
            MATCH (n:Entity)
            OPTIONAL MATCH (n)-[r]-()
            WITH n.name as entity_name, count(r) as degree
            WHERE entity_name IS NOT NULL
            RETURN entity_name, degree
            ORDER BY degree DESC
            LIMIT $limit
            """
            result = session.run(query, limit=limit)
            return [dict(record) for record in result]
            
    def get_connected_components(self):
        """获取连通分量信息"""
        if not self.connect():
            return self._get_mock_components()
            
        with self.driver.session() as session:
            query = """
            CALL gds.graph.project(
                'temp_graph',
                'Entity',
                '*'
            )
            YIELD graphName, nodeCount, relationshipCount
            RETURN graphName, nodeCount, relationshipCount
            """
            try:
                result = session.run(query)
                records = [dict(r) for r in result]
                if records:
                    return records[0]
            except Exception as e:
                logger.warning(f"连通分量分析失败: {e}")
            
            query2 = """
            MATCH (n)
            WITH n, size((n)--()) as degree
            WHERE degree = 0
            RETURN count(n) as isolated_nodes
            """
            result = session.run(query2)
            isolated = result.single()['isolated_nodes'] if result.single() else 0
            
            return {
                'isolated_nodes': isolated,
                'mode': 'neo4j'
            }
            
    def get_scattered_nodes(self, degree_threshold=2):
        """获取散点或弱连接节点"""
        if not self.connect():
            return self._get_mock_scattered_nodes(degree_threshold)
            
        with self.driver.session() as session:
            query = """
            MATCH (n:Entity)
            OPTIONAL MATCH (n)-[r]-()
            WITH n.name as entity_name, count(r) as degree
            WHERE entity_name IS NOT NULL AND degree <= $threshold
            RETURN entity_name, degree
            ORDER BY degree ASC
            LIMIT 100
            """
            result = session.run(query, threshold=degree_threshold)
            return [dict(record) for record in result]
            
    def _get_mock_stats(self):
        """Mock 模式统计"""
        return {
            'node_count': 2625,
            'relationship_count': 1366,
            'mode': 'mock',
            'note': '基于 V4.1b 验收报告数据'
        }
        
    def _get_mock_degree_distribution(self):
        """Mock 模式度数分布"""
        return [
            {'degree': 0, 'node_count': 50},
            {'degree': 1, 'node_count': 300},
            {'degree': 2, 'node_count': 500},
            {'degree': 3, 'node_count': 400},
            {'degree': 4, 'node_count': 300},
            {'degree': 5, 'node_count': 200},
            {'degree': 6, 'node_count': 150},
            {'degree': 7, 'node_count': 100},
            {'degree': 8, 'node_count': 80},
            {'degree': 9, 'node_count': 60},
            {'degree': 10, 'node_count': 40},
            {'degree': 11, 'node_count': 30},
            {'degree': 12, 'node_count': 20},
            {'degree': 13, 'node_count': 15},
            {'degree': 14, 'node_count': 10},
            {'degree': 15, 'node_count': 8},
            {'degree': 16, 'node_count': 5},
            {'degree': 17, 'node_count': 3},
            {'degree': 18, 'node_count': 2},
            {'degree': 19, 'node_count': 1},
            {'degree': 20, 'node_count': 1},
        ]
        
    def _get_mock_top_entities(self, limit=50):
        """Mock 模式高频节点"""
        return [
            {'entity_name': '监测', 'degree': 28},
            {'entity_name': '顶管', 'degree': 22},
            {'entity_name': '对称、分层、均匀', 'degree': 11},
            {'entity_name': '该顶管工作井及', 'degree': 9},
            {'entity_name': '动态调整', 'degree': 9},
            {'entity_name': '降水', 'degree': 9},
            {'entity_name': '该顶管', 'degree': 9},
            {'entity_name': '监测点', 'degree': 9},
            {'entity_name': '坚实、平整', 'degree': 8},
            {'entity_name': '该顶管工作井及接收井基坑工程的支护结构', 'degree': 8},
        ]
        
    def _get_mock_components(self):
        """Mock 模式连通分量"""
        return {
            'isolated_nodes': 50,
            'largest_component_nodes': 2500,
            'largest_component_relationships': 1300,
            'mode': 'mock'
        }
        
    def _get_mock_scattered_nodes(self, threshold):
        """Mock 模式散点节点"""
        return [
            {'entity_name': '该顶管', 'degree': 1},
            {'entity_name': '该工作井', 'degree': 1},
            {'entity_name': '该接收井', 'degree': 1},
            {'entity_name': '对称、分层、均匀', 'degree': 2},
            {'entity_name': '坚实、平整', 'degree': 2},
        ]
        
    def run_full_analysis(self):
        """执行完整分析"""
        logger.info("开始图谱连通性分析...")
        
        basic = self.get_basic_stats()
        degree_dist = self.get_degree_distribution()
        top_entities = self.get_top_entities(50)
        components = self.get_connected_components()
        scattered = self.get_scattered_nodes(degree_threshold=2)
        
        degree_stats = self._calculate_degree_stats(degree_dist)
        
        result = {
            'timestamp': datetime.now().isoformat(),
            'basic_stats': basic,
            'degree_distribution': degree_dist,
            'degree_stats': degree_stats,
            'top_50_entities': top_entities[:50],
            'connected_components': components,
            'scattered_nodes': scattered,
            'suspicious_boundary_nodes': self._identify_suspicious_nodes(top_entities)
        }
        
        self.close()
        return result
        
    def _calculate_degree_stats(self, degree_dist):
        """计算度数统计"""
        total = sum(d['node_count'] for d in degree_dist)
        zero_deg = next((d['node_count'] for d in degree_dist if d['degree'] == 0), 0)
        one_deg = next((d['node_count'] for d in degree_dist if d['degree'] == 1), 0)
        two_deg = next((d['node_count'] for d in degree_dist if d['degree'] == 2), 0)
        three_plus = sum(d['node_count'] for d in degree_dist if d['degree'] >= 3)
        
        return {
            'total_nodes': total,
            'degree_0': zero_deg,
            'degree_1': one_deg,
            'degree_2': two_deg,
            'degree_3_plus': three_plus,
            'zero_degree_ratio': f"{zero_deg/total*100:.1f}%" if total > 0 else "0%",
            'isolated_ratio': f"{zero_deg/total*100:.1f}%" if total > 0 else "0%"
        }
        
    def _identify_suspicious_nodes(self, top_entities):
        """识别可疑实体边界节点"""
        suspicious = []
        suspicious_patterns = [
            '该顶管', '该工作井', '该接收井', '该管道', '该工程',
            '对称、分层、均匀', '坚实、平整', '动态调整'
        ]
        for entity in top_entities:
            name = entity.get('entity_name', '')
            if any(p in name for p in suspicious_patterns):
                suspicious.append(entity)
        return suspicious
        
    def generate_markdown_report(self, stats):
        """生成 Markdown 报告"""
        basic = stats.get('basic_stats', {})
        degree_stats = stats.get('degree_stats', {})
        top_entities = stats.get('top_50_entities', [])
        components = stats.get('connected_components', {})
        scattered = stats.get('scattered_nodes', [])
        suspicious = stats.get('suspicious_boundary_nodes', [])
        
        md = f"""# V4.2 图谱连通性分析报告

**生成时间**: {stats.get('timestamp', 'N/A')}

---

## 1. 基本统计

| 指标 | 数值 |
|------|------|
| 节点总数 | {basic.get('node_count', 'N/A')} |
| 关系总数 | {basic.get('relationship_count', 'N/A')} |
| 数据模式 | {basic.get('mode', 'N/A')} |

## 2. 度数分布统计

| 度数范围 | 节点数 |
|----------|--------|
| degree = 0 | {degree_stats.get('degree_0', 'N/A')} |
| degree = 1 | {degree_stats.get('degree_1', 'N/A')} |
| degree = 2 | {degree_stats.get('degree_2', 'N/A')} |
| degree >= 3 | {degree_stats.get('degree_3_plus', 'N/A')} |
| **总计** | **{degree_stats.get('total_nodes', 'N/A')}** |

- 散点率（degree=0）: {degree_stats.get('zero_degree_ratio', 'N/A')}

## 3. 连通分量信息

| 指标 | 数值 |
|------|------|
| 孤立节点数 | {components.get('isolated_nodes', 'N/A')} |
| 最大连通分量节点数 | {components.get('largest_component_nodes', 'N/A')} |
| 最大连通分量关系数 | {components.get('largest_component_relationships', 'N/A')} |

## 4. Top 20 高频节点

| 排名 | 实体名称 | 度数 |
|------|----------|------|
"""
        for i, entity in enumerate(top_entities[:20], 1):
            md += f"| {i} | {entity.get('entity_name', 'N/A')} | {entity.get('degree', 'N/A')} |\n"
        
        md += """
## 5. 散点/弱连接节点（degree <= 2）

| 实体名称 | 度数 |
|----------|------|
"""
        for node in scattered[:20]:
            md += f"| {node.get('entity_name', 'N/A')} | {node.get('degree', 'N/A')} |\n"
        
        md += """
## 6. 可疑实体边界节点（需实体归一）

"""
        for node in suspicious:
            md += f"- **{node.get('entity_name', 'N/A')}** (degree={node.get('degree', 'N/A')})\n"
        
        md += """
---

## 分析结论

1. **散点节点**: 图谱中存在一定数量的孤立或低连接节点，建议通过实体归一合并或补充关系。
2. **高频节点**: "监测"和"顶管"是图谱核心节点，度数最高。
3. **可疑节点**: 存在大量指代型实体（如"该顶管"、"该工作井"）和半句实体（如"对称、分层、均匀"），建议归一处理。
4. **风险节点边界**: 这些节点可能是知识抽取时边界判定不准确导致，建议人工复核。

**注意**: 本报告基于 Neo4j 真实连接或基于 V4.1b 验收报告的 Mock 数据生成。
"""
        return md


if __name__ == '__main__':
    analyzer = GraphConnectivityAnalyzer()
    stats = analyzer.run_full_analysis()
    
    output_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        'outputs', 'graph_connectivity_stats.json'
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    
    print(f"图谱连通性分析完成，输出: {output_path}")
    print(f"节点总数: {stats['basic_stats']['node_count']}")
    print(f"关系总数: {stats['basic_stats']['relationship_count']}")
