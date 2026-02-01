#!/usr/bin/env python3
"""tracing.py — Unified tracing module for The Vale orchestration
Provides structured logging with span tracking across Python and Lua components.
"""
import sys
import json
import time
import logging
from pathlib import Path
from contextlib import contextmanager
from datetime import datetime
from typing import Optional, Dict, Any

ROOT = Path(__file__).resolve().parent
TRACE_DIR = ROOT / 'traces'
TRACE_DIR.mkdir(exist_ok=True)

class TracingConfig:
    """Global tracing configuration"""
    level = logging.DEBUG
    output_file = TRACE_DIR / 'vale.trace.jsonl'
    console_output = True
    enable_spans = True

class Span:
    """Represents a trace span with start/end timing"""
    def __init__(self, name: str, trace_id: str, parent_id: Optional[str] = None, meta: Optional[Dict[str, Any]] = None):
        self.name = name
        self.trace_id = trace_id
        self.parent_id = parent_id
        self.span_id = f"{trace_id}:{name}:{int(time.time() * 1e6)}"
        self.meta = meta or {}
        self.start_time = time.time()
        self.end_time = None
        self.status = 'active'
        self.error = None

    def end(self, status: str = 'success', error: Optional[str] = None):
        """End the span"""
        self.end_time = time.time()
        self.status = status
        self.error = error

    def duration_ms(self) -> float:
        """Get duration in milliseconds"""
        if self.end_time is None:
            return (time.time() - self.start_time) * 1000
        return (self.end_time - self.start_time) * 1000

    def to_dict(self) -> Dict[str, Any]:
        """Serialize span to dictionary"""
        return {
            'trace_id': self.trace_id,
            'span_id': self.span_id,
            'parent_id': self.parent_id,
            'name': self.name,
            'start_time': self.start_time,
            'end_time': self.end_time,
            'duration_ms': self.duration_ms(),
            'status': self.status,
            'error': self.error,
            'meta': self.meta,
        }

class ValeTracer:
    """Main tracer for The Vale"""
    def __init__(self):
        self._spans: Dict[str, Span] = {}
        self._active_span: Optional[Span] = None
        self._trace_counter = 0
        self._init_logging()

    def _init_logging(self):
        """Initialize logging handlers"""
        self.logger = logging.getLogger('vale')
        self.logger.setLevel(TracingConfig.level)
        
        # JSON file handler
        formatter = logging.Formatter('%(message)s')
        fh = logging.FileHandler(TracingConfig.output_file, encoding='utf-8')
        fh.setFormatter(formatter)
        self.logger.addHandler(fh)
        
        if TracingConfig.console_output:
            ch = logging.StreamHandler(sys.stdout)
            ch.setFormatter(logging.Formatter('[%(levelname)s] %(message)s'))
            self.logger.addHandler(ch)

    def _generate_trace_id(self) -> str:
        """Generate unique trace ID"""
        self._trace_counter += 1
        return f"trace_{int(time.time()*1e6)}_{self._trace_counter}"

    @contextmanager
    def span(self, name: str, meta: Optional[Dict[str, Any]] = None):
        """Context manager for creating and managing spans"""
        if not TracingConfig.enable_spans:
            yield None
            return

        parent_id = self._active_span.span_id if self._active_span else None
        trace_id = self._active_span.trace_id if self._active_span else self._generate_trace_id()
        
        span = Span(name, trace_id, parent_id, meta)
        self._spans[span.span_id] = span
        
        prev_span = self._active_span
        self._active_span = span
        
        try:
            self._log_span_start(span)
            yield span
            span.end(status='success')
            self._log_span_end(span)
        except Exception as e:
            span.end(status='error', error=str(e))
            self._log_span_end(span)
            raise
        finally:
            self._active_span = prev_span

    def _log_span_start(self, span: Span):
        """Log span start as JSONL"""
        record = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': 'SPAN_START',
            'trace_id': span.trace_id,
            'span_id': span.span_id,
            'name': span.name,
            'parent_id': span.parent_id,
            'meta': span.meta,
        }
        self.logger.info(json.dumps(record))

    def _log_span_end(self, span: Span):
        """Log span end as JSONL"""
        record = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': 'SPAN_END',
            'trace_id': span.trace_id,
            'span_id': span.span_id,
            'name': span.name,
            'duration_ms': span.duration_ms(),
            'status': span.status,
            'error': span.error,
        }
        self.logger.info(json.dumps(record))

    def log(self, level: str, message: str, meta: Optional[Dict[str, Any]] = None):
        """Log a message with optional metadata"""
        record = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': level,
            'message': message,
            'trace_id': self._active_span.trace_id if self._active_span else 'no_trace',
            'span_id': self._active_span.span_id if self._active_span else None,
            'meta': meta or {},
        }
        getattr(self.logger, level.lower())(json.dumps(record))

    def event(self, event_type: str, actor: str, action: str, meta: Optional[Dict[str, Any]] = None):
        """Log a structured event (for orchestration tracking)"""
        record = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': 'EVENT',
            'event_type': event_type,
            'actor': actor,
            'action': action,
            'trace_id': self._active_span.trace_id if self._active_span else self._generate_trace_id(),
            'span_id': self._active_span.span_id if self._active_span else None,
            'meta': meta or {},
        }
        self.logger.info(json.dumps(record))

# Global tracer instance
_tracer = ValeTracer()

def get_tracer() -> ValeTracer:
    """Get the global tracer instance"""
    return _tracer

def span(name: str, meta: Optional[Dict[str, Any]] = None):
    """Context manager shortcut"""
    return _tracer.span(name, meta)

def log(level: str, message: str, meta: Optional[Dict[str, Any]] = None):
    """Log shortcut"""
    return _tracer.log(level, message, meta)

def event(event_type: str, actor: str, action: str, meta: Optional[Dict[str, Any]] = None):
    """Event logging shortcut"""
    return _tracer.event(event_type, actor, action, meta)

if __name__ == '__main__':
    # Demo
    with span('main', {'purpose': 'demo'}):
        log('INFO', 'Starting Vale tracing demo')
        event('spawn', 'ralph', 'initialized', {'model': 'raptor-mini'})
        with span('query_mora', {'k': 5}):
            log('INFO', 'Querying Mora')
            event('query', 'oracle', 'semantic_search', {'query_len': 42})
        log('INFO', 'Demo complete')
    print(f"Trace written to: {TracingConfig.output_file}")
