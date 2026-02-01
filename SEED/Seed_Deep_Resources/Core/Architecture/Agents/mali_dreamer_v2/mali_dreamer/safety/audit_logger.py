"""
Mali Dreamer v2.0 - Audit Logger
Immutable logging for safety and research
"""

import json
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, Any


class AuditLogger:
    """
    Audit logging system for Mali
    """
    
    def __init__(self, log_dir: Path):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        self.log_file = self.log_dir / f"audit_{int(time.time())}.jsonl"
    
    def log_event(self, event_type: str, data: Dict[str, Any]):
        """Log an event with timestamp"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "data": data
        }
        
        try:
            with open(self.log_file, 'a') as f:
                f.write(json.dumps(log_entry) + '\n')
        except Exception as e:
            print(f"Audit logging failed: {e}")