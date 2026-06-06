# -*- coding: utf-8 -*-
"""
Step 6: Dry-run for real Neo4j writeback
"""
import json
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS_DIR = ROOT / 'outputs'
REPORTS_DIR = ROOT / 'reports'
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def run_dry_run():
    matched_file = OUTPUTS_DIR / 'real_neo4j_matched_records.jsonl'
    matched = []
    with matched_file.open(encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                matched.append(json.loads(line))

    total = len(matched)
    high_conf = [r for r in matched if r.get('match_confidence', 0) >= 0.9]
    med_conf = [r for r in matched if 0.5 <= r.get('match_confidence', 0) < 0.9]
    low_conf = [r for r in matched if 0 < r.get('match_confidence', 0) < 0.5]
    multi = [r for r in matched if r.get('match_status') == 'MULTIPLE_MATCHED']

    safe_write = high_conf + med_conf
    skip = low_conf + multi

    lines = [
        '# V4.1b 真实 Neo4j Dry-Run 报告',
        '',
        f'## 统计概览',
        f'- 待回写总数: {total}',
        f'- MATCHED: {len([r for r in matched if r.get("match_status") == "MATCHED"])}',
        f'- MULTIPLE_MATCHED: {len(multi)}',
        f'- 高置信 (>=0.9): {len(high_conf)}',
        f'- 中置信 (0.5-0.9): {len(med_conf)}',
        f'- 低置信 (<0.5): {len(low_conf)}',
        f'- **可安全写入 (>=0.5): {len(safe_write)}**',
        f'- 建议跳过 (<0.5 或多重匹配): {len(skip)}',
        '',
        '## 将写入的属性示例（前 20 条可安全写入记录）',
    ]

    for r in safe_write[:20]:
        lines.append(f"- [{r.get('match_confidence', 0):.2f}] {r.get('feedback_record_id', '')}")
        lines.append(f"  → Neo4j 关系 {r.get('matched_relationship_id', '')} ({r.get('match_strategy_used', '')})")
        lines.append(f"  → decision={r.get('review_decision')}, status={r.get('final_status')}, reviewer={r.get('reviewer_name')}")
        lines.append(f"  → content: {r.get('original_content', '')[:60]}")

    lines.extend(['', '## 建议跳过项（低置信）'])
    for r in low_conf[:5]:
        lines.append(f"- [{r.get('match_confidence', 0):.2f}] {r.get('feedback_record_id', '')}: {r.get('original_content', '')[:50]}")

    lines.extend(['', '## 风险提示'])
    lines.append('- Dry-Run 不写入任何数据')
    lines.append('- MULTIPLE_MATCHED 建议人工确认后再写入')
    lines.append('- 低置信建议人工复核')

    (REPORTS_DIR / 'real_neo4j_dry_run_report.md').write_text('\n'.join(lines), encoding='utf-8')
    print(f"Dry-Run 完成: {len(safe_write)} 条可安全写入, {len(skip)} 条建议跳过")
    return {
        'total': total, 'safe_write': len(safe_write),
        'skip': len(skip), 'high_conf': len(high_conf),
        'med_conf': len(med_conf), 'low_conf': len(low_conf), 'multi': len(multi),
    }


if __name__ == '__main__':
    run_dry_run()
