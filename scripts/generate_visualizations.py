# -*- coding: utf-8 -*-
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
import networkx as nx

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / 'query_results'
FIGS = ROOT / 'figures'
FIGS.mkdir(parents=True, exist_ok=True)

FONT_CANDIDATES = ['Microsoft YaHei', 'SimHei', 'Noto Sans CJK SC', 'Arial Unicode MS']
for name in FONT_CANDIDATES:
    try:
        font_manager.findfont(name, fallback_to_default=False)
        plt.rcParams['font.sans-serif'] = [name]
        break
    except Exception:
        pass
plt.rcParams['axes.unicode_minus'] = False


def read_csv(path):
    if not path.exists():
        return []
    with open(path, 'r', encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    return rows


def save_placeholder(out_name, title, message):
    plt.figure(figsize=(12, 6))
    plt.text(0.5, 0.6, title, ha='center', va='center', fontsize=18)
    plt.text(0.5, 0.4, message, ha='center', va='center', fontsize=12)
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(FIGS / out_name, dpi=220, bbox_inches='tight')
    plt.close()
    return True


def plot_bar(csv_name, x_key, y_key, title, out_name, limit=None):
    rows = read_csv(RESULTS / csv_name)
    if not rows:
        return save_placeholder(out_name, title, '当前数据为空，未生成有效统计图')
    if limit:
        rows = rows[:limit]
    xs = [r[x_key] for r in rows]
    ys = [int(float(r[y_key])) for r in rows]
    plt.figure(figsize=(14, 7))
    plt.bar(range(len(xs)), ys, color='#5B8FF9')
    plt.xticks(range(len(xs)), xs, rotation=45, ha='right')
    plt.title(title)
    plt.tight_layout()
    plt.savefig(FIGS / out_name, dpi=220, bbox_inches='tight')
    plt.close()
    return True


def draw_subgraph(csv_name, out_name, title, max_edges=80):
    rows = read_csv(RESULTS / csv_name)
    if not rows or rows[0].keys() == {'no_data'}:
        return save_placeholder(out_name, title, '当前数据未形成完整子图')
    rows = rows[:max_edges]
    G = nx.DiGraph()
    for r in rows:
        h = r.get('head', '').strip()
        t = r.get('tail', '').strip()
        rel = r.get('relation_cn', '').strip() or r.get('relation', '').strip()
        if h and t:
            G.add_edge(h, t, label=rel)
    if G.number_of_edges() == 0:
        return save_placeholder(out_name, title, '当前数据未形成完整子图')
    plt.figure(figsize=(20, 16))
    pos = nx.spring_layout(G, seed=42, k=1.1)
    nx.draw_networkx_nodes(G, pos, node_size=1300, node_color='#E8F3FF', edgecolors='#4A90E2')
    nx.draw_networkx_edges(G, pos, arrows=True, arrowstyle='-|>', arrowsize=12, edge_color='#7B7B7B', width=1.2)
    nx.draw_networkx_labels(G, pos, font_size=9)
    edge_labels = {(u, v): d.get('label', '') for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=8, rotate=False)
    plt.title(title)
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(FIGS / out_name, dpi=220, bbox_inches='tight')
    plt.close()
    return True


def main():
    plot_bar('query_02_relation_distribution.csv', 'relation_cn', 'count', '关系类型分布', 'relation_distribution.png', limit=20)
    plot_bar('query_03_priority_distribution.csv', 'priority', 'count', '优先级分布', 'priority_distribution.png')
    plot_bar('query_04_source_type_distribution.csv', 'source_type', 'count', '来源资料类型分布', 'source_type_distribution.png')
    plot_bar('query_05_top_entities.csv', 'entity', 'degree', 'Top 20 实体频次', 'top_entities_frequency.png', limit=20)

    draw_subgraph('query_06_pipejacking_entities.csv', 'kg_overview_preview.png', '总体局部图谱预览')
    draw_subgraph('path_01_pipejacking_geology.csv', 'subgraph_pipejacking_geology_parameter.png', '顶管—地层—施工参数子图')
    draw_subgraph('path_07_shaft_support_measure.csv', 'subgraph_shaft_support_measure.png', '工作井—支护—控制措施子图')
    draw_subgraph('path_08_pipeline_protection_monitoring.csv', 'subgraph_pipeline_protection_monitoring.png', '管线—保护—监测子图')
    draw_subgraph('path_10_settlement_alarm_control.csv', 'subgraph_settlement_alarm_control.png', '沉降—报警值—控制措施子图')
    draw_subgraph('path_06_standard_design.csv', 'subgraph_standard_design_parameter.png', '规范要求—设计参数子图')
    print(f'Figures saved to {FIGS}')

if __name__ == '__main__':
    main()
