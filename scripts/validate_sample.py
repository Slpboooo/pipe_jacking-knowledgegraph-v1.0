# -*- coding: utf-8 -*-
"""
Step 8: Validate sample writeback
"""
import json
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS_DIR = ROOT / 'outputs'
REPORTS_DIR = ROOT / 'reports'
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def _get_driver():
    from neo4j import GraphDatabase
    password = os.environ.get('NEO4J_PASSWORD', '')
    return GraphDatabase.driver('bolt://localhost:7687', auth=('neo4j', password))


def validate_sample():
    driver = _get_driver()

    results_path = OUTPUTS_DIR / 'sample_writeback_results.jsonl'
    write_results = []
    with results_path.open(encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                write_results.append(json.loads(line))

    success_writes = [r for r in write_results if r.get('status') == 'SUCCESS']
    lines = [
        '# V4.1b Sample Writeback 验证报告',
        '',
        f'## 验证概况',
        f'- 尝试写入: {len(write_results)} 条',
        f'- 成功写入: {len(success_writes)} 条',
        '',
        '## 逐条验证',
    ]

    all_passed = True
    validation_results = []

    for r in success_writes:
        rel_id_str = r.get('rel_id', '')
        rel_id_int = int(rel_id_str) if rel_id_str.isdigit() else None
        checks = {}

        if rel_id_int is not None:
            with driver.session() as session:
                def check_prop(prop_name):
                    res = session.run(
                        f"MATCH ()-[r:RELATES_TO]->() WHERE id(r) = $rid RETURN r.{prop_name} AS v",
                        rid=rel_id_int
                    ).single()
                    return res and res['v'] is not None

                checks['review_decision'] = check_prop('review_decision')
                checks['final_status'] = check_prop('final_status')
                checks['reviewer_name'] = check_prop('reviewer_name')
                checks['review_time'] = check_prop('review_time')
                checks['review_comment'] = check_prop('review_comment')

                # Check reviewed == True
                rv = session.run(
                    "MATCH ()-[r:RELATES_TO]->() WHERE id(r) = $rid RETURN r.reviewed AS v",
                    rid=rel_id_int
                ).single()
                checks['reviewed_true'] = rv and rv['v'] == True

                # Check original properties NOT destroyed
                for orig_prop in ['relation_cn', 'evidence_text', 'source_file']:
                    res = session.run(
                        f"MATCH ()-[r:RELATES_TO]->() WHERE id(r) = $rid RETURN r.{orig_prop} AS v",
                        rid=rel_id_int
                    ).single()
                    checks[f'original_{orig_prop}'] = res and res['v'] is not None

        passed = all(checks.values())
        if not passed:
            all_passed = False

        validation_results.append({'rel_id': rel_id_str, 'passed': passed, 'checks': checks})

        icon = 'PASS' if passed else 'FAIL'
        lines.append(f"- [{icon}] 关系 {rel_id_str}")
        for k, v in sorted(checks.items()):
            lines.append(f"  - {k}: {'OK' if v else 'MISSING'}")

    driver.close()

    lines.extend(['', '## 验证结论'])
    if all_passed:
        lines.append('**所有验证通过！审查结论已成功写入 Neo4j，且原始关系属性未被破坏。**')
    else:
        failed = [v for v in validation_results if not v['passed']]
        lines.append(f'**{len(failed)} 条验证失败，详情见上方。**')

    (REPORTS_DIR / 'sample_20_validation_report.md').write_text('\n'.join(lines), encoding='utf-8')
    print(f"验证: {'全部通过' if all_passed else '有失败'}")
    return all_passed, validation_results


if __name__ == '__main__':
    validate_sample()
