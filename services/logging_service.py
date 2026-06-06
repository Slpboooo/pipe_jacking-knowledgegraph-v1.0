# -*- coding: utf-8 -*-
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional


def _setup_logger(log_dir: Path) -> logging.Logger:
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / 'batch_run.log'
    logger = logging.getLogger('v4_batch')
    logger.setLevel(logging.DEBUG)
    if logger.handlers:
        logger.handlers.clear()
    fh = logging.FileHandler(log_file, encoding='utf-8')
    fh.setLevel(logging.DEBUG)
    formatter = logging.Formatter('[%(asctime)s] %(levelname)s - %(message)s')
    fh.setFormatter(formatter)
    logger.addHandler(fh)
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch.setFormatter(formatter)
    logger.addHandler(ch)
    return logger


class BatchLogger:
    def __init__(self, log_dir: Path):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.logger = _setup_logger(self.log_dir)
        self.jsonl_path = self.log_dir / 'batch_run.jsonl'
        self._events = []

    def _write_jsonl(self, event: Dict) -> None:
        self._events.append(event)
        self.jsonl_path.write_text(
            '\n'.join(json.dumps(e, ensure_ascii=False) for e in self._events),
            encoding='utf-8'
        )

    def log(self, batch_id: str, project_id: str, stage: str,
            status: str, message: str, duration_seconds: float = 0) -> None:
        event = {
            'timestamp': datetime.now().isoformat(),
            'batch_id': batch_id,
            'project_id': project_id,
            'stage': stage,
            'status': status,
            'message': message,
            'duration_seconds': duration_seconds,
        }
        level_map = {'SUCCESS': 'INFO', 'FAILED': 'ERROR',
                     'START': 'INFO', 'FINISHED': 'INFO'}
        level = level_map.get(status, 'INFO')
        getattr(self.logger, level.lower())(f"[{batch_id}] [{project_id}] [{stage}] {status}: {message}")
        self._write_jsonl(event)

    def batch_start(self, batch_id: str, total: int) -> None:
        self.log(batch_id, '', 'BATCH', 'START', f'批处理开始，共 {total} 个工程任务', 0)

    def project_start(self, batch_id: str, project_id: str) -> None:
        self.log(batch_id, project_id, 'PROJECT', 'START', '工程任务开始', 0)

    def stage_start(self, batch_id: str, project_id: str, stage: str) -> None:
        self.log(batch_id, project_id, stage, 'START', f'{stage} 开始', 0)

    def stage_success(self, batch_id: str, project_id: str, stage: str, duration: float) -> None:
        self.log(batch_id, project_id, stage, 'SUCCESS', f'{stage} 完成', duration)

    def stage_failed(self, batch_id: str, project_id: str, stage: str,
                    error: str, duration: float) -> None:
        self.log(batch_id, project_id, stage, 'FAILED', f'{stage} 失败: {error}', duration)

    def project_success(self, batch_id: str, project_id: str, duration: float) -> None:
        self.log(batch_id, project_id, 'PROJECT', 'SUCCESS', '工程任务完成', duration)

    def project_failed(self, batch_id: str, project_id: str,
                      error: str, duration: float) -> None:
        self.log(batch_id, project_id, 'PROJECT', 'FAILED', f'工程任务失败: {error}', duration)

    def batch_finished(self, batch_id: str, success: int, failed: int,
                       total: int, duration: float) -> None:
        self.log(batch_id, '', 'BATCH', 'FINISHED',
                  f'批处理完成: 成功 {success}/{total}, 失败 {failed}/{total}', duration)
