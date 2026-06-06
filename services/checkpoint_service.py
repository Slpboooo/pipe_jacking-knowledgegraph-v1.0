# -*- coding: utf-8 -*-
import json
import shutil
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional, List


class CheckpointService:
    def __init__(self, checkpoint_dir: Path):
        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)

    def _project_dir(self, batch_id: str, project_id: str) -> Path:
        d = self.checkpoint_dir / batch_id / project_id
        d.mkdir(parents=True, exist_ok=True)
        return d

    def save_checkpoint(self, batch_id: str, project_id: str, stage: str,
                        data: Dict) -> Path:
        cp_dir = self._project_dir(batch_id, project_id)
        cp_file = cp_dir / f'checkpoint_{stage}.json'
        cp_data = {
            'batch_id': batch_id,
            'project_id': project_id,
            'stage': stage,
            'timestamp': datetime.now().isoformat(),
            'data': data,
        }
        cp_file.write_text(json.dumps(cp_data, ensure_ascii=False, indent=2), encoding='utf-8')
        # Save latest
        latest = cp_dir / 'checkpoint_latest.json'
        latest.write_text(json.dumps(cp_data, ensure_ascii=False, indent=2), encoding='utf-8')
        return cp_file

    def load_latest(self, batch_id: str, project_id: str) -> Optional[Dict]:
        latest = self.checkpoint_dir / batch_id / project_id / 'checkpoint_latest.json'
        if latest.exists():
            try:
                return json.loads(latest.read_text(encoding='utf-8'))
            except Exception:
                pass
        return None

    def load_stage(self, batch_id: str, project_id: str, stage: str) -> Optional[Dict]:
        cp_file = self.checkpoint_dir / batch_id / project_id / f'checkpoint_{stage}.json'
        if cp_file.exists():
            try:
                return json.loads(cp_file.read_text(encoding='utf-8'))
            except Exception:
                pass
        return None

    def list_checkpoints(self, batch_id: str) -> List[str]:
        batch_dir = self.checkpoint_dir / batch_id
        if not batch_dir.exists():
            return []
        return [p.name for p in batch_dir.iterdir() if p.is_dir()]

    def clear_batch(self, batch_id: str) -> None:
        batch_dir = self.checkpoint_dir / batch_id
        if batch_dir.exists():
            shutil.rmtree(batch_dir)
