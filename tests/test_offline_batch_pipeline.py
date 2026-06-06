# -*- coding: utf-8 -*-
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V3_1_ROOT = ROOT.parent / 'v3_1_design_system_integration'
V3_2_ROOT = ROOT.parent / 'v3_2_design_assistant_joint_test'
V3_3_ROOT = ROOT.parent / 'v3_3_human_review_workflow'
BATCH_INPUT = ROOT / 'batch_inputs' / 'batch_design_inputs_sample.json'
OUTPUT_DIR = ROOT / 'outputs'


def test_read_batch_input():
    assert BATCH_INPUT.exists(), f'Batch input not found: {BATCH_INPUT}'
    data = json.loads(BATCH_INPUT.read_text(encoding='utf-8'))
    assert data.get('batch_id'), 'Missing batch_id'
    assert len(data.get('project_list', [])) >= 10, f'Expected >=10 projects, got {len(data.get("project_list", []))}'
    print(f'[PASS] 批量输入读取: {data["batch_id"]}, {len(data["project_list"])} 个工程任务')


def test_input_validation():
    data = json.loads(BATCH_INPUT.read_text(encoding='utf-8'))
    for p in data['project_list']:
        assert p.get('project_id'), f'Missing project_id in {p}'
        assert p.get('project_name'), f'Missing project_name in {p}'
        assert p.get('task_type'), f'Missing task_type in {p}'
    print('[PASS] 输入格式校验')


def test_run_batch_pipeline():
    sys.path.insert(0, str(ROOT))
    from pipeline.offline_batch_runner import run_offline_batch
    result = run_offline_batch()
    assert result.get('batch_id'), 'Missing batch_id in result'
    summary = result.get('batch_summary', {})
    assert summary.get('total_projects', 0) >= 10, 'Not enough projects'
    assert result.get('stats'), 'Missing stats'
    print(f'[PASS] 批处理运行: {summary.get("success_count")}/{summary.get("total_projects")} 成功')


def test_batch_results_json():
    results_file = OUTPUT_DIR / 'batch_results.json'
    assert results_file.exists(), f'Missing {results_file}'
    results = json.loads(results_file.read_text(encoding='utf-8'))
    assert len(results) >= 10, f'Expected >=10 results, got {len(results)}'
    assert all(r.get('project_id') for r in results), 'Missing project_id in results'
    print(f'[PASS] 生成 batch_results.json: {len(results)} 项')


def test_batch_summary_json():
    summary_file = OUTPUT_DIR / 'batch_summary.json'
    assert summary_file.exists(), f'Missing {summary_file}'
    summary = json.loads(summary_file.read_text(encoding='utf-8'))
    assert summary.get('total_projects') >= 10, 'Missing total_projects'
    assert 'success_count' in summary, 'Missing success_count'
    assert 'failed_count' in summary, 'Missing failed_count'
    print(f'[PASS] 生成 batch_summary.json: 成功 {summary["success_count"]}, 失败 {summary["failed_count"]}')


def test_reviewed_prompt_generated():
    results = json.loads((OUTPUT_DIR / 'batch_results.json').read_text(encoding='utf-8'))
    success_results = [r for r in results if r.get('status') == 'SUCCESS']
    assert all(r.get('reviewed_prompt_ready_text') for r in success_results), \
        'Some SUCCESS projects missing reviewed_prompt_ready_text'
    print(f'[PASS] 所有成功任务均生成 reviewed_prompt_ready_text ({len(success_results)} 项)')


def test_hr_and_limitations():
    results = json.loads((OUTPUT_DIR / 'batch_results.json').read_text(encoding='utf-8'))
    success_results = [r for r in results if r.get('status') == 'SUCCESS']
    assert all(r.get('human_review_required') is not None for r in success_results), \
        'Some SUCCESS projects missing human_review_required'
    assert all(r.get('limitations') is not None for r in success_results), \
        'Some SUCCESS projects missing limitations'
    print('[PASS] human_review_required 和 limitations 均已生成')


def test_review_results_generated():
    results = json.loads((OUTPUT_DIR / 'batch_results.json').read_text(encoding='utf-8'))
    success_results = [r for r in results if r.get('status') == 'SUCCESS']
    assert all(r.get('review_results') for r in success_results), \
        'Some SUCCESS projects missing review_results'
    total_review = sum(len(r.get('review_results', [])) for r in success_results)
    print(f'[PASS] 审查结果已生成: 共 {total_review} 项')


def test_checkpoint_generated():
    cp_dir = ROOT / 'checkpoints'
    assert cp_dir.exists(), 'Missing checkpoints directory'
    # checkpoints stored as: checkpoints/batch_id/project_id/checkpoint_*.json
    batch_dirs = [d for d in cp_dir.iterdir() if d.is_dir()]
    assert len(batch_dirs) >= 1, f'Expected >=1 batch checkpoint dir, got {len(batch_dirs)}'
    project_dirs = [d for d in batch_dirs[0].iterdir() if d.is_dir()]
    assert len(project_dirs) >= 10, f'Expected >=10 project checkpoint dirs, got {len(project_dirs)}'
    print(f'[PASS] Checkpoint 已生成: {len(project_dirs)} 个项目')


def test_logs_generated():
    log_dir = ROOT / 'logs'
    assert (log_dir / 'batch_run.log').exists(), 'Missing batch_run.log'
    assert (log_dir / 'batch_run.jsonl').exists(), 'Missing batch_run.jsonl'
    print('[PASS] 日志文件已生成')


def test_no_overwrite_v3():
    """Verify V3.x original files are not modified."""
    import hashlib
    files = [
        ROOT.parent / 'v3_1_design_system_integration' / 'adapters' / 'design_system_adapter.py',
        ROOT.parent / 'v3_2_design_assistant_joint_test' / 'services' / 'comprehensive_output_builder.py',
        ROOT.parent / 'v3_3_human_review_workflow' / 'services' / 'mock_human_review_service.py',
    ]
    for f in files:
        if f.exists():
            content = f.read_bytes()
            assert b'# V4.0' not in content[:50], f'V4.0 comment found in {f}, possible overwrite'
    print('[PASS] 未覆盖 V3.x 原始文件')


def run_all_tests():
    tests = [
        ('读取批量输入', test_read_batch_input),
        ('输入格式校验', test_input_validation),
        ('运行批处理流水线', test_run_batch_pipeline),
        ('生成 batch_results.json', test_batch_results_json),
        ('生成 batch_summary.json', test_batch_summary_json),
        ('生成 reviewed_prompt_ready_text', test_reviewed_prompt_generated),
        ('生成 human_review_required 和 limitations', test_hr_and_limitations),
        ('生成审查结果', test_review_results_generated),
        ('生成 checkpoint', test_checkpoint_generated),
        ('生成日志文件', test_logs_generated),
        ('不覆盖 V3.x 原始文件', test_no_overwrite_v3),
    ]

    results = []
    for name, fn in tests:
        try:
            fn()
            results.append((name, 'PASS'))
        except AssertionError as e:
            results.append((name, f'FAIL: {e}'))
        except Exception as e:
            results.append((name, f'ERROR: {e}'))

    passed = sum(1 for _, r in results if r == 'PASS')
    total = len(results)

    report_lines = ['# V4.0 批处理流水线测试报告', '',
                   f'总计: {passed}/{total} 通过', '']
    for name, result in results:
        report_lines.append(f'- {name}: {result}')

    report_md = ROOT / 'reports' / 'v4_0_pipeline_test_report.md'
    report_md.parent.mkdir(parents=True, exist_ok=True)
    report_md.write_text('\n'.join(report_lines), encoding='utf-8')

    print(f'\n测试结果: {passed}/{total} 通过')
    for name, result in results:
        print(f'  {name}: {result}')

    return passed, total


if __name__ == '__main__':
    run_all_tests()
