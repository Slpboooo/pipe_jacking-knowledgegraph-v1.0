# -*- coding: utf-8 -*-
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional

ERROR_TYPES = [
    'INPUT_SCHEMA_ERROR', 'NEO4J_CONNECTION_ERROR', 'KG_QUERY_ERROR',
    'EMPTY_KG_CONTEXT', 'REVIEW_EXTRACTION_ERROR', 'REVIEW_FEEDBACK_ERROR',
    'OUTPUT_WRITE_ERROR', 'UNKNOWN_ERROR',
]


class ErrorHandler:
    def __init__(self, log_dir: Path):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.jsonl_path = self.log_dir / 'error_log.jsonl'
        self._errors = []
        if self.jsonl_path.exists():
            try:
                self._errors = [
                    json.loads(line)
                    for line in self.jsonl_path.read_text(encoding='utf-8').splitlines()
                    if line.strip()
                ]
            except Exception:
                self._errors = []

    def _write(self) -> None:
        self.jsonl_path.write_text(
            '\n'.join(json.dumps(e, ensure_ascii=False) for e in self._errors),
            encoding='utf-8'
        )

    def record(self, batch_id: str, project_id: str, stage: str,
               error_type: str, message: str, exception: Optional[Exception] = None) -> Dict:
        if error_type not in ERROR_TYPES:
            error_type = 'UNKNOWN_ERROR'
        error_record = {
            'timestamp': datetime.now().isoformat(),
            'batch_id': batch_id,
            'project_id': project_id,
            'stage': stage,
            'error_type': error_type,
            'message': message,
            'exception': str(exception) if exception else '',
        }
        self._errors.append(error_record)
        self._write()
        return error_record

    def get_errors_for_project(self, project_id: str) -> list:
        return [e for e in self._errors if e.get('project_id') == project_id]

    def get_error_summary(self) -> Dict:
        counter = {}
        for e in self._errors:
            t = e.get('error_type', 'UNKNOWN')
            counter[t] = counter.get(t, 0) + 1
        return {
            'total_errors': len(self._errors),
            'by_type': counter,
            'errors': self._errors,
        }
