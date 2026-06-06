# -*- coding: utf-8 -*-
"""
V2.1 Neo4j 试点入库脚本

读取 import_data/merged_triples_clean_v3.jsonl
写入 Neo4j (:Entity)-[:RELATES_TO]->(:Entity)
"""
import json
import os
import sys
from pathlib import Path
from collections import Counter
from datetime import datetime

try:
    from neo4j import GraphDatabase
except ImportError:
    print("[ERROR] 缺少 neo4j 驱动，请执行: pip install neo4j")
    sys.exit(1)

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
IMPORT_FILE = PROJECT_ROOT / "import_data" / "merged_triples_clean_v3.jsonl"
REPORT_PATH = PROJECT_ROOT / "reports" / "neo4j_import_report.md"

NEO4J_URI = os.environ.get("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.environ.get("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.environ.get("NEO4J_PASSWORD", "password")


def load_triples(path: Path):
    triples = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    triples.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    return triples


def create_constraints(tx):
    tx.run(
        """
        CREATE CONSTRAINT entity_name_unique IF NOT EXISTS
        FOR (e:Entity)
        REQUIRE e.name IS UNIQUE
        """
    )
    tx.run("CREATE INDEX entity_name_index IF NOT EXISTS FOR (e:Entity) ON (e.name)")


def import_triple(tx, triple, triple_id):
    head = triple.get("em1Text", "").strip()
    tail = triple.get("em2Text", "").strip()
    relation = triple.get("label", "").strip()
    if not head or not tail or not relation:
        return False

    params = {
        "triple_id": triple_id,
        "head": head,
        "tail": tail,
        "relation_cn": relation,
        "source_unit_id": triple.get("source_unit_id", ""),
        "source_file": triple.get("source_file", ""),
        "source_type": triple.get("source_doc_type", ""),
        "chapter": "",
        "page": "",
        "evidence_text": triple.get("sentText", ""),
        "priority": triple.get("priority_level", ""),
        "category": triple.get("unit_type", ""),
        "extraction_method": triple.get("extraction_method", ""),
        "confidence": triple.get("confidence", 0.0),
    }

    tx.run(
        """
        MERGE (h:Entity {name: $head})
        MERGE (t:Entity {name: $tail})
        MERGE (h)-[r:RELATES_TO {
            triple_id: $triple_id,
            relation_cn: $relation_cn,
            source_unit_id: $source_unit_id,
            source_file: $source_file,
            source_type: $source_type,
            chapter: $chapter,
            page: $page,
            evidence_text: $evidence_text,
            priority: $priority,
            category: $category,
            extraction_method: $extraction_method,
            confidence: $confidence
        }]->(t)
        """,
        **params,
    )
    return True


def get_counts(driver):
    with driver.session() as session:
        nodes = session.run("MATCH (n:Entity) RETURN count(n) AS c").single()["c"]
        rels = session.run("MATCH ()-[r:RELATES_TO]->() RETURN count(r) AS c").single()["c"]
    return nodes, rels


def main():
    print("=" * 60)
    print("  V2.1 Neo4j 试点入库")
    print("=" * 60)

    triples = load_triples(IMPORT_FILE)
    total = len(triples)
    print(f"\n[1/4] 读取三元组: {total} 条")

    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    success = 0
    failed = 0
    failed_samples = []

    with driver.session() as session:
        print("\n[2/4] 创建约束 ...")
        session.execute_write(create_constraints)

        print("\n[3/4] 导入三元组 ...")
        for idx, triple in enumerate(triples, 1):
            triple_id = f"V2-TRIPLE-{idx:06d}"
            try:
                ok = session.execute_write(import_triple, triple, triple_id)
                if ok:
                    success += 1
                else:
                    failed += 1
                    failed_samples.append({"triple_id": triple_id, "triple": triple})
            except Exception as e:
                failed += 1
                failed_samples.append({"triple_id": triple_id, "error": str(e), "triple": triple})
            if idx % 200 == 0:
                print(f"  进度: {idx}/{total}")

    print(f"\n[4/4] 统计节点与关系 ...")
    nodes, rels = get_counts(driver)
    driver.close()

    print(f"\n  读取数量: {total}")
    print(f"  成功导入: {success}")
    print(f"  失败数量: {failed}")
    print(f"  节点数量: {nodes}")
    print(f"  关系数量: {rels}")

    rel_stats = Counter()
    for t in triples:
        rel_stats[t.get("label", "")] += 1
    top_rels = rel_stats.most_common(15)

    report = f"""# Neo4j 导入报告

**生成时间**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
**导入文件**: `import_data/merged_triples_clean_v3.jsonl`

---

## 1. 导入统计

| 指标 | 数值 |
|------|------|
| 读取三元组数量 | {total} |
| 成功导入数量 | {success} |
| 失败数量 | {failed} |
| 节点数量 | {nodes} |
| 关系数量 | {rels} |

## 2. 关系类型分布

| 关系类型 | 数量 |
|----------|------|
"""
    for rel, cnt in top_rels:
        report += f"| {rel} | {cnt} |\n"

    report += """
## 3. 失败样例

| triple_id | error | head | relation | tail |
|-----------|-------|------|----------|------|
"""
    for item in failed_samples[:20]:
        triple = item.get("triple", {})
        report += (
            f"| {item.get('triple_id', '')} | {item.get('error', '')[:50]} "
            f"| {(triple.get('em1Text') or '')[:20]} "
            f"| {(triple.get('label') or '')[:15]} "
            f"| {(triple.get('em2Text') or '')[:20]} |\n"
        )

    report += """
## 4. 结论

"""
    if failed == 0:
        report += "✅ 全部导入成功，无失败样例。\n"
    else:
        report += f"⚠️ 存在 {failed} 条失败样例，请检查上方失败列表。\n"

    report += """
---

*报告由 V2.1 导入脚本自动生成*
"""

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"\n  导入报告: {REPORT_PATH}")
    print("\n" + "=" * 60)
    print("  导入完成")
    print("=" * 60)


if __name__ == "__main__":
    main()
