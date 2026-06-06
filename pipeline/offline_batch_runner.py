# -*- coding: utf-8 -*-
"""
V4.0 离线批处理主流程
"""
import json
import time
import uuid
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional

# V4.0 internal imports
from adapters.v3_1_design_system_adapter import build_kg_augmented_design_context
from adapters.v3_1_llm_context_packager import package_llm_context
from services.v3_2_design_parameter_completion_service import complete_design_parameters
from services.v3_2_risk_joint_analysis_service import analyze_joint_risks
from services.v3_2_measure_joint_recommendation_service import recommend_joint_measures
from services.v3_2_monitoring_requirements_service import (
    get_monitoring_requirements, get_standard_constraints
)
from services.v3_2_comprehensive_output_builder import build_comprehensive_output
from services.logging_service import BatchLogger
from services.error_handler import ErrorHandler
from services.checkpoint_service import CheckpointService
from services.output_packager import package_project_result, package_batch_summary
from services.batch_statistics_service import calculate_batch_statistics, save_statistics
from review.review_item_extractor import extract_review_items_from_analysis, save_pending_review_items
from review.review_mock_service import run_mock_review_for_items, save_mock_review_results
from review.review_context_packager import package_reviewed_context_for_project


ROOT = Path(__file__).resolve().parents[1]
BATCH_INPUT = ROOT / 'batch_inputs' / 'batch_design_inputs_sample.json'
OUTPUT_DIR = ROOT / 'outputs'
LOG_DIR = ROOT / 'logs'
CHECKPOINT_DIR = ROOT / 'checkpoints'


def _stage_duration(start: float) -> float:
    return round(time.time() - start, 2)


def _now_iso() -> str:
    return datetime.now().isoformat()


def run_single_project(
    project: Dict,
    batch_id: str,
    logger: BatchLogger,
    error_handler: ErrorHandler,
    checkpoint_svc: CheckpointService,
    project_output_dir: Path,
) -> Dict:
    project_id = project.get('project_id', 'UNKNOWN')
    t0 = time.time()
    stages = {}

    def save_cp(stage: str, data: Dict) -> None:
        checkpoint_svc.save_checkpoint(batch_id, project_id, stage, data)

    logger.project_start(batch_id, project_id)

    # Stage 1: KG Context Building
    stage = 'KG_CONTEXT_BUILDING'
    t1 = time.time()
    try:
        logger.stage_start(batch_id, project_id, stage)
        kg_result = build_kg_augmented_design_context(project)
        llm_ctx = kg_result.get('llm_context_package', {})
        prompt_ready = kg_result.get('prompt_ready_text', '')
        limitations = kg_result.get('limitations', [])
        stages[stage] = {'status': 'SUCCESS', 'duration_seconds': _stage_duration(t1),
                          'started_at': datetime.fromtimestamp(t1).isoformat(),
                          'finished_at': _now_iso()}
        logger.stage_success(batch_id, project_id, stage, _stage_duration(t1))
        save_cp(stage, {'kg_result': kg_result})
    except Exception as e:
        stages[stage] = {'status': 'FAILED', 'error': str(e),
                          'duration_seconds': _stage_duration(t1),
                          'started_at': datetime.fromtimestamp(t1).isoformat(),
                          'finished_at': _now_iso()}
        logger.stage_failed(batch_id, project_id, stage, str(e), _stage_duration(t1))
        error_handler.record(batch_id, project_id, stage, 'KG_QUERY_ERROR', str(e), e)
        raise

    # Stage 2: Design Joint Analysis
    stage = 'DESIGN_JOINT_ANALYSIS'
    t2 = time.time()
    try:
        logger.stage_start(batch_id, project_id, stage)
        kg_context = kg_result.get('kg_context', {})
        param_result = complete_design_parameters(project, kg_context)
        risk_result = analyze_joint_risks(project, kg_context, kg_result.get('candidate_items', []))
        measure_result = recommend_joint_measures(risk_result, kg_context)
        monitoring_result = get_monitoring_requirements(kg_context)
        standard_result = get_standard_constraints(kg_context)
        joint_result = build_comprehensive_output(
            case_id=project_id,
            parameter_completion=param_result,
            risk_analysis=risk_result,
            measure_recommendation=measure_result,
            monitoring_requirements=monitoring_result,
            standard_constraints=standard_result,
            evidence_pack=kg_context.get('evidence_context', []),
            prompt_ready_text=prompt_ready,
            limitations=limitations,
        )
        stages[stage] = {'status': 'SUCCESS', 'duration_seconds': _stage_duration(t2),
                          'started_at': datetime.fromtimestamp(t2).isoformat(),
                          'finished_at': _now_iso()}
        logger.stage_success(batch_id, project_id, stage, _stage_duration(t2))
        save_cp(stage, {'joint_result': joint_result})
    except Exception as e:
        stages[stage] = {'status': 'FAILED', 'error': str(e),
                          'duration_seconds': _stage_duration(t2),
                          'started_at': datetime.fromtimestamp(t2).isoformat(),
                          'finished_at': _now_iso()}
        logger.stage_failed(batch_id, project_id, stage, str(e), _stage_duration(t2))
        error_handler.record(batch_id, project_id, stage, 'UNKNOWN_ERROR', str(e), e)
        raise

    # Stage 3: Review Item Extraction
    stage = 'REVIEW_ITEM_EXTRACTION'
    t3 = time.time()
    try:
        logger.stage_start(batch_id, project_id, stage)
        review_items = extract_review_items_from_analysis(joint_result)
        rev_output_dir = project_output_dir / 'review'
        rev_output_dir.mkdir(parents=True, exist_ok=True)
        save_pending_review_items(review_items, rev_output_dir)
        stages[stage] = {'status': 'SUCCESS', 'duration_seconds': _stage_duration(t3),
                          'started_at': datetime.fromtimestamp(t3).isoformat(),
                          'finished_at': _now_iso()}
        logger.stage_success(batch_id, project_id, stage, _stage_duration(t3))
        save_cp(stage, {'review_items': review_items})
    except Exception as e:
        stages[stage] = {'status': 'FAILED', 'error': str(e),
                          'duration_seconds': _stage_duration(t3),
                          'started_at': datetime.fromtimestamp(t3).isoformat(),
                          'finished_at': _now_iso()}
        logger.stage_failed(batch_id, project_id, stage, str(e), _stage_duration(t3))
        error_handler.record(batch_id, project_id, stage, 'REVIEW_EXTRACTION_ERROR', str(e), e)
        raise

    # Stage 4: Human Review (Mock)
    stage = 'HUMAN_REVIEW'
    t4 = time.time()
    try:
        logger.stage_start(batch_id, project_id, stage)
        review_results = run_mock_review_for_items(review_items)
        save_mock_review_results(
            review_results, rev_output_dir,
            review_case_id=f'REVIEW-{project_id}',
            source_case_id=project_id,
            case_name=project.get('project_name', ''),
        )
        stages[stage] = {'status': 'SUCCESS', 'duration_seconds': _stage_duration(t4),
                          'started_at': datetime.fromtimestamp(t4).isoformat(),
                          'finished_at': _now_iso()}
        logger.stage_success(batch_id, project_id, stage, _stage_duration(t4))
        save_cp(stage, {'review_results': review_results})
    except Exception as e:
        stages[stage] = {'status': 'FAILED', 'error': str(e),
                          'duration_seconds': _stage_duration(t4),
                          'started_at': datetime.fromtimestamp(t4).isoformat(),
                          'finished_at': _now_iso()}
        logger.stage_failed(batch_id, project_id, stage, str(e), _stage_duration(t4))
        error_handler.record(batch_id, project_id, stage, 'REVIEW_FEEDBACK_ERROR', str(e), e)
        raise

    # Stage 5: Review Feedback Integration & Context Packaging
    stage = 'REVIEW_FEEDBACK_INTEGRATION'
    t5 = time.time()
    try:
        logger.stage_start(batch_id, project_id, stage)
        reviewed_ctx = package_reviewed_context_for_project(
            joint_result, review_results, rev_output_dir
        )
        stages[stage] = {'status': 'SUCCESS', 'duration_seconds': _stage_duration(t5),
                          'started_at': datetime.fromtimestamp(t5).isoformat(),
                          'finished_at': _now_iso()}
        logger.stage_success(batch_id, project_id, stage, _stage_duration(t5))
        save_cp(stage, {'reviewed_context': reviewed_ctx})
    except Exception as e:
        stages[stage] = {'status': 'FAILED', 'error': str(e),
                          'duration_seconds': _stage_duration(t5),
                          'started_at': datetime.fromtimestamp(t5).isoformat(),
                          'finished_at': _now_iso()}
        logger.stage_failed(batch_id, project_id, stage, str(e), _stage_duration(t5))
        error_handler.record(batch_id, project_id, stage, 'REVIEW_FEEDBACK_ERROR', str(e), e)
        raise

    # Stage 6: Output Packaging
    stage = 'OUTPUT_PACKAGING'
    t6 = time.time()
    try:
        logger.stage_start(batch_id, project_id, stage)
        errors = error_handler.get_errors_for_project(project_id)
        project_result = package_project_result(
            project=project,
            kg_result=kg_result,
            joint_result=joint_result,
            review_items=review_items,
            review_results=review_results,
            reviewed_context=reviewed_ctx,
            errors=errors,
            status='SUCCESS',
            stages=stages,
        )
        output_file = project_output_dir / 'project_result.json'
        output_file.write_text(
            json.dumps(project_result, ensure_ascii=False, indent=2), encoding='utf-8'
        )
        stages[stage] = {'status': 'SUCCESS', 'duration_seconds': _stage_duration(t6),
                          'started_at': datetime.fromtimestamp(t6).isoformat(),
                          'finished_at': _now_iso()}
        logger.stage_success(batch_id, project_id, stage, _stage_duration(t6))
    except Exception as e:
        stages[stage] = {'status': 'FAILED', 'error': str(e),
                          'duration_seconds': _stage_duration(t6),
                          'started_at': datetime.fromtimestamp(t6).isoformat(),
                          'finished_at': _now_iso()}
        logger.stage_failed(batch_id, project_id, stage, str(e), _stage_duration(t6))
        error_handler.record(batch_id, project_id, stage, 'OUTPUT_WRITE_ERROR', str(e), e)
        raise

    logger.project_success(batch_id, project_id, _stage_duration(t0))
    return project_result


def run_offline_batch(batch_input_file: Path = BATCH_INPUT,
                      output_dir: Path = OUTPUT_DIR,
                      log_dir: Path = LOG_DIR,
                      checkpoint_dir: Path = CHECKPOINT_DIR) -> Dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)

    batch_data = json.loads(batch_input_file.read_text(encoding='utf-8'))
    batch_id = batch_data.get('batch_id', f'BATCH-{uuid.uuid4().hex[:8]}')
    projects = batch_data.get('project_list', [])

    logger = BatchLogger(log_dir)
    error_handler = ErrorHandler(log_dir)
    checkpoint_svc = CheckpointService(checkpoint_dir)
    batch_start = time.time()

    logger.batch_start(batch_id, len(projects))

    results = []
    stage_times = {}

    for project in projects:
        project_id = project.get('project_id', 'UNKNOWN')
        project_output_dir = output_dir / project_id
        project_output_dir.mkdir(parents=True, exist_ok=True)

        try:
            result = run_single_project(
                project, batch_id, logger, error_handler,
                checkpoint_svc, project_output_dir
            )
            results.append(result)
            # Accumulate stage times
            for s_name, s_data in result.get('stages', {}).items():
                dur = s_data.get('duration_seconds', 0)
                stage_times[s_name] = stage_times.get(s_name, 0) + dur
        except Exception as e:
            error_handler.record(batch_id, project_id, 'PIPELINE', 'UNKNOWN_ERROR',
                                f'Project pipeline error: {e}', e)
            results.append({
                'project_id': project_id,
                'project_name': project.get('project_name', ''),
                'task_type': project.get('task_type', ''),
                'status': 'FAILED',
                'error': str(e),
                'finished_at': _now_iso(),
            })

    # Package batch results
    batch_results_file = output_dir / 'batch_results.json'
    batch_results_file.write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8'
    )

    # Generate batch summary
    batch_summary = package_batch_summary(batch_id, results, stage_times)

    # Generate markdown batch results
    md_lines = ['# V4.0 离线批处理结果', '',
                f'批次ID: {batch_id}', f'总任务: {batch_summary["total_projects"]}',
                f'成功: {batch_summary["success_count"]}',
                f'失败: {batch_summary["failed_count"]}',
                f'成功率: {batch_summary["success_rate"]}%', '']
    for r in results:
        status_icon = 'PASS' if r.get('status') == 'SUCCESS' else 'FAIL'
        md_lines.append(f'- [{status_icon}] {r.get("project_id", "")} - {r.get("project_name", "")}')
    (output_dir / 'batch_results.md').write_text('\n'.join(md_lines), encoding='utf-8')

    (output_dir / 'batch_summary.json').write_text(
        json.dumps(batch_summary, ensure_ascii=False, indent=2), encoding='utf-8'
    )

    # Statistics
    stats = calculate_batch_statistics(results)
    save_statistics(stats, output_dir, ROOT / 'reports')

    logger.batch_finished(batch_id, batch_summary['success_count'],
                          batch_summary['failed_count'],
                          batch_summary['total_projects'],
                          _stage_duration(batch_start))

    return {
        'batch_id': batch_id,
        'batch_summary': batch_summary,
        'stats': stats,
        'total_duration': _stage_duration(batch_start),
    }


if __name__ == '__main__':
    result = run_offline_batch()
    print(f"批处理完成: {result['batch_id']}")
    print(f"成功: {result['batch_summary']['success_count']}/{result['batch_summary']['total_projects']}")
    print(f"成功率: {result['batch_summary']['success_rate']}%")
    print(f"总耗时: {result['total_duration']}s")
