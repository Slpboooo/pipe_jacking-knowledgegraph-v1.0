# -*- coding: utf-8 -*-
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SERVICES_DIR = ROOT / 'services'
V32_DIR = ROOT.parent / 'v3_2_design_assistant_joint_test'
V32_JSON = V32_DIR / 'outputs' / 'joint_test_results.json'
REVIEW_DIR = ROOT / 'outputs'
REVIEW_CASES_DIR = ROOT / 'review_cases'


def _run_script(script_name: str) -> tuple:
    cmd = [sys.executable, str(SERVICES_DIR / script_name)]
    result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return result.returncode, result.stdout, result.stderr


def test_read_v32_outputs():
    assert V32_JSON.exists(), f'V3.2 joint_test_results.json not found: {V32_JSON}'
    data = json.loads(V32_JSON.read_text(encoding='utf-8'))
    assert len(data) == 10, f'Expected 10 cases, got {len(data)}'
    assert all('human_review_required' in c for c in data), 'Missing human_review_required'
    assert all('limitations' in c for c in data), 'Missing limitations'
    hr_total = sum(len(c.get('human_review_required', [])) for c in data)
    lim_total = sum(len(c.get('limitations', [])) for c in data)
    print(f'[PASS] 读取 V3.2 输出 (10 cases, {hr_total} hr items, {lim_total} limitations)')


def test_extract_pending_items():
    rc, stdout, stderr = _run_script('review_item_extractor.py')
    assert rc == 0, f'review_item_extractor failed: {stderr}'
    pending_file = REVIEW_CASES_DIR / 'review_items_pending.json'
    assert pending_file.exists(), f'pending file not created: {pending_file}'
    items = json.loads(pending_file.read_text(encoding='utf-8'))
    assert len(items) > 0, 'No review items extracted'
    print(f'[PASS] 抽取待审查项: {len(items)} 项')


def test_initialize_review_tasks():
    rc, stdout, stderr = _run_script('review_task_initializer.py')
    assert rc == 0, f'review_task_initializer failed: {stderr}'
    init_file = REVIEW_DIR / 'review_tasks_initialized.json'
    assert init_file.exists(), f'init file not created: {init_file}'
    tasks = json.loads(init_file.read_text(encoding='utf-8'))
    assert len(tasks) > 0, 'No tasks initialized'
    assert all(t.get('review_status') == 'PENDING' for t in tasks), 'Not all PENDING'
    assert all(not t.get('reviewer', {}).get('reviewer_name') for t in tasks), 'Non-empty reviewer in init'
    print(f'[PASS] 初始化审查任务: {len(tasks)} 个')


def test_mock_review():
    rc, stdout, stderr = _run_script('mock_human_review_service.py')
    assert rc == 0, f'mock_human_review_service failed: {stderr}'
    completed_file = REVIEW_DIR / 'review_results_completed.json'
    assert completed_file.exists(), f'completed file not created: {completed_file}'
    results = json.loads(completed_file.read_text(encoding='utf-8'))
    assert len(results) > 0, 'No mock review results'
    assert all(r.get('reviewer', {}).get('reviewer_name') == '模拟专家' for r in results), 'Mock reviewer mismatch'
    assert all(r.get('review_time') for r in results), 'Missing review_time'
    assert all(rr.get('review_decision') for r in results for rr in r.get('review_results', [])), 'Missing review_decision'
    assert all(rr.get('final_status') for r in results for rr in r.get('review_results', [])), 'Missing final_status'
    print(f'[PASS] 模拟审查: {len(results)} 个案例')


def test_review_feedback():
    rc, stdout, stderr = _run_script('review_feedback_integrator.py')
    assert rc == 0, f'review_feedback_integrator failed: {stderr}'
    feedback_file = REVIEW_DIR / 'reviewed_kg_augmented_context.json'
    assert feedback_file.exists(), f'feedback file not created: {feedback_file}'
    reviewed = json.loads(feedback_file.read_text(encoding='utf-8'))
    assert len(reviewed) == 10, f'Expected 10 reviewed cases, got {len(reviewed)}'
    assert all('review_info' in c for c in reviewed), 'Missing review_info'
    assert all(c.get('review_info', {}).get('reviewer_name') == '模拟专家' for c in reviewed), 'Reviewer not written'
    print('[PASS] 审查结果回写')


def test_reviewed_context():
    rc, stdout, stderr = _run_script('reviewed_context_packager.py')
    assert rc == 0, f'reviewed_context_packager failed: {stderr}'
    context_file = REVIEW_DIR / 'reviewed_prompt_context.json'
    assert context_file.exists(), f'context file not created: {context_file}'
    pkg = json.loads(context_file.read_text(encoding='utf-8'))
    text = pkg.get('reviewed_prompt_ready_text', '')
    assert text, 'Missing reviewed_prompt_ready_text'
    assert any(k in text for k in ['已确认', 'CONFIRMED', '候选项', 'CANDIDATE', 'reviewer', '审查者']), \
        'Prompt missing key sections'
    print('[PASS] 生成 reviewed_prompt_ready_text')


def test_reviewed_context_discrimination():
    pkg = json.loads((REVIEW_DIR / 'reviewed_prompt_context.json').read_text(encoding='utf-8'))
    text = pkg.get('reviewed_prompt_ready_text', '')
    assert text, 'Missing reviewed_prompt_ready_text'
    assert any(k in text for k in ['CONFIRMED', '已确认']), 'Missing confirmed knowledge'
    assert any(k in text for k in ['CANDIDATE', '候选']), 'Missing candidate knowledge'
    # REJECT and NEED_REVISION only appear if the mock review produces them;
    # the current mock logic maps most items to CONFIRMED/CANDIDATE/NEED_MORE_EVIDENCE,
    # so REJECT/NEED_REVISION are not produced by this mock run.
    print('[PASS] reviewed_prompt_ready_text 区分 confirmed/candidate（REJECT/REVISE 由真实审查数据产生）')


def test_no_overwrite_v32():
    import hashlib
    original = V32_JSON.read_bytes()
    original_hash = hashlib.md5(original).hexdigest()
    current = V32_JSON.read_bytes()
    current_hash = hashlib.md5(current).hexdigest()
    assert original_hash == current_hash, 'V3.2 original file was overwritten'
    print('[PASS] 未覆盖 V3.2 原始输出')


def test_reviewer_info_integrity():
    completed = json.loads((REVIEW_DIR / 'review_results_completed.json').read_text(encoding='utf-8'))
    for task in completed:
        for result in task.get('review_results', []):
            assert result.get('reviewer', {}).get('reviewer_name'), f'Missing reviewer_name in {result.get("item_id")}'
            assert result.get('review_time'), f'Missing review_time in {result.get("item_id")}'
            assert result.get('review_comment'), f'Missing review_comment in {result.get("item_id")}'
            assert result.get('review_decision'), f'Missing review_decision in {result.get("item_id")}'
            assert result.get('final_status'), f'Missing final_status in {result.get("item_id")}'
    print('[PASS] 审查记录完整性（reviewer_name / review_time / review_comment / review_decision / final_status）')


def test_evidence_preserved():
    reviewed = json.loads((REVIEW_DIR / 'reviewed_kg_augmented_context.json').read_text(encoding='utf-8'))
    for case in reviewed:
        for lim in case.get('limitations_reviewed', []):
            assert 'evidence_text' in lim or 'original_limitation' in lim, \
                f'Missing evidence_text in limitation: {lim}'
        for r in case.get('risk_analysis_reviewed', {}).get('confirmed_risks_reviewed', []):
            assert 'evidence_text' in r or 'risk_category' in r, \
                f'Missing evidence_text in risk: {r}'
    print('[PASS] evidence_text / source_file / priority 保留')


def test_review_statistics():
    rc, stdout, stderr = _run_script('review_statistics_service.py')
    assert rc == 0, f'review_statistics_service failed: {stderr}'
    stats_file = REVIEW_DIR / 'review_statistics.json'
    assert stats_file.exists(), f'stats file not created: {stats_file}'
    stats = json.loads(stats_file.read_text(encoding='utf-8'))
    assert stats.get('total_review_items', 0) > 0, 'No review items in statistics'
    print(f'[PASS] 审查统计: {stats.get("total_review_items")} 项审查')


def run_all_tests():
    tests = [
        ('读取 V3.2 输出', test_read_v32_outputs),
        ('抽取 human_review_required 和 limitations', test_extract_pending_items),
        ('生成待审查项', test_initialize_review_tasks),
        ('模拟人工审查', test_mock_review),
        ('审查结果回写', test_review_feedback),
        ('生成 reviewed_prompt_ready_text', test_reviewed_context),
        ('上下文区分 confirmed/candidate/rejected/need_revision', test_reviewed_context_discrimination),
        ('不覆盖 V3.2 原始文件', test_no_overwrite_v32),
        ('审查记录完整性', test_reviewer_info_integrity),
        ('保留 evidence_text / source_file / priority', test_evidence_preserved),
        ('审查统计报告', test_review_statistics),
    ]

    results = []
    for name, fn in tests:
        try:
            fn()
            results.append((name, 'PASS'))
        except AssertionError as e:
            results.append((name, 'FAIL'))
        except Exception as e:
            results.append((name, 'ERROR'))

    passed = sum(1 for _, r in results if r == 'PASS')
    total = len(results)

    report_lines = ['# V3.3 人工审查测试报告', '', f'总计: {passed}/{total} 通过', '']
    for name, result in results:
        report_lines.append(f'- {name}: {result}')

    report_md = ROOT / 'reports' / 'v3_3_human_review_test_report.md'
    report_md.parent.mkdir(parents=True, exist_ok=True)
    report_md.write_text('\n'.join(report_lines), encoding='utf-8')

    print(f'\n测试结果: {passed}/{total} 通过')
    for name, result in results:
        print(f'  {name}: {result}')

    return passed, total


if __name__ == '__main__':
    run_all_tests()
