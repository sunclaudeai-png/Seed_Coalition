#!/usr/bin/env python3
"""trace_viewer.py — Trace analysis and visualization utility
Reads JSONL trace files and provides filtering, aggregation, and formatted output.
"""
import json
import sys
from pathlib import Path
from collections import defaultdict
from typing import List, Dict, Any, Optional
import argparse

ROOT = Path(__file__).resolve().parent
TRACE_FILE = ROOT / 'traces' / 'vale.trace.jsonl'

class TraceAnalyzer:
    """Analyzes trace files"""
    
    def __init__(self, trace_file: Path = TRACE_FILE):
        self.trace_file = trace_file
        self.records: List[Dict[str, Any]] = []
        self._load()

    def _load(self):
        """Load trace records from JSONL file"""
        if not self.trace_file.exists():
            print(f"No trace file found at {self.trace_file}")
            return
        
        with open(self.trace_file, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    try:
                        self.records.append(json.loads(line))
                    except json.JSONDecodeError as e:
                        print(f"Warning: failed to parse line: {e}", file=sys.stderr)

    def filter_by_level(self, level: str) -> List[Dict[str, Any]]:
        """Filter records by log level"""
        return [r for r in self.records if r.get('level') == level]

    def filter_by_trace_id(self, trace_id: str) -> List[Dict[str, Any]]:
        """Filter records by trace ID"""
        return [r for r in self.records if r.get('trace_id') == trace_id]

    def filter_by_actor(self, actor: str) -> List[Dict[str, Any]]:
        """Filter records by actor (for events)"""
        return [r for r in self.records if r.get('actor') == actor]

    def filter_by_event_type(self, event_type: str) -> List[Dict[str, Any]]:
        """Filter records by event type"""
        return [r for r in self.records if r.get('event_type') == event_type]

    def get_span_tree(self, trace_id: Optional[str] = None) -> Dict[str, Any]:
        """Build span tree for a trace"""
        if trace_id is None and self.records:
            trace_id = self.records[0].get('trace_id')
        
        records = self.filter_by_trace_id(trace_id) if trace_id else self.records
        spans_by_id = defaultdict(list)
        
        for r in records:
            if r.get('level') in ['SPAN_START', 'SPAN_END']:
                spans_by_id[r.get('span_id')].append(r)
        
        return {
            'trace_id': trace_id,
            'spans': dict(spans_by_id),
            'count': len(spans_by_id),
        }

    def get_timeline(self) -> List[Dict[str, Any]]:
        """Get records sorted by timestamp"""
        return sorted(self.records, key=lambda r: r.get('timestamp', ''))

    def get_span_durations(self, trace_id: Optional[str] = None) -> Dict[str, float]:
        """Get durations for all spans in a trace"""
        records = self.filter_by_trace_id(trace_id) if trace_id else self.records
        durations = {}
        for r in records:
            if r.get('level') == 'SPAN_END':
                durations[r.get('name')] = r.get('duration_ms', 0)
        return durations

    def get_events_by_actor(self) -> Dict[str, List[Dict[str, Any]]]:
        """Group events by actor"""
        events = self.filter_by_level('EVENT')
        by_actor = defaultdict(list)
        for e in events:
            by_actor[e.get('actor')].append(e)
        return dict(by_actor)

    def get_error_spans(self, trace_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get all spans with errors"""
        records = self.filter_by_trace_id(trace_id) if trace_id else self.records
        return [r for r in records if r.get('status') == 'error' and r.get('level') == 'SPAN_END']

    def print_summary(self):
        """Print trace summary"""
        print(f"Trace file: {self.trace_file}")
        print(f"Total records: {len(self.records)}")
        
        level_counts = defaultdict(int)
        for r in self.records:
            level_counts[r.get('level')] += 1
        
        print("\nRecords by level:")
        for level, count in sorted(level_counts.items()):
            print(f"  {level}: {count}")
        
        traces = set(r.get('trace_id') for r in self.records if r.get('trace_id'))
        print(f"\nUnique traces: {len(traces)}")
        
        if self.records:
            print(f"Time range: {self.records[0].get('timestamp')} to {self.records[-1].get('timestamp')}")

    def print_timeline(self, limit: int = 50):
        """Print timeline of events"""
        timeline = self.get_timeline()
        print("\nTimeline:")
        for i, r in enumerate(timeline[-limit:]):
            level = r.get('level')
            msg = r.get('message') or r.get('name') or r.get('event_type') or ''
            print(f"  {r.get('timestamp')} [{level}] {msg}")

    def print_span_tree(self, trace_id: Optional[str] = None, indent: int = 0):
        """Print span tree with indentation"""
        tree = self.get_span_tree(trace_id)
        print(f"Trace: {tree['trace_id']}")
        
        spans_data = []
        for span_id, records in tree['spans'].items():
            if len(records) >= 2:
                start_r = records[0]
                end_r = records[1] if records[1].get('level') == 'SPAN_END' else records[0]
                spans_data.append({
                    'name': start_r.get('name'),
                    'span_id': span_id,
                    'duration_ms': end_r.get('duration_ms', 0),
                    'status': end_r.get('status', 'unknown'),
                    'parent_id': start_r.get('parent_id'),
                })
        
        # Print root spans first
        for span in spans_data:
            if span['parent_id'] is None:
                self._print_span_and_children(span, spans_data, 0)

    def _print_span_and_children(self, span: Dict[str, Any], all_spans: List[Dict[str, Any]], indent: int):
        """Recursively print span and its children"""
        prefix = "  " * indent
        status_indicator = "✓" if span['status'] == 'success' else "✗"
        print(f"{prefix}{status_indicator} {span['name']} ({span['duration_ms']:.2f}ms)")
        
        children = [s for s in all_spans if s['parent_id'] == span['span_id']]
        for child in children:
            self._print_span_and_children(child, all_spans, indent + 1)

def main():
    parser = argparse.ArgumentParser(prog='trace_viewer', description='View and analyze Vale traces')
    parser.add_argument('--file', type=Path, default=TRACE_FILE, help='Trace file to analyze')
    parser.add_argument('--summary', action='store_true', help='Print summary')
    parser.add_argument('--timeline', type=int, const=50, nargs='?', help='Print timeline (with optional limit)')
    parser.add_argument('--spans', action='store_true', help='Print span tree')
    parser.add_argument('--errors', action='store_true', help='Show only error spans')
    parser.add_argument('--filter-level', help='Filter by log level')
    parser.add_argument('--filter-actor', help='Filter by actor')
    parser.add_argument('--filter-trace', help='Filter by trace ID')
    
    args = parser.parse_args()
    
    analyzer = TraceAnalyzer(args.file)
    
    if args.summary:
        analyzer.print_summary()
    
    if args.timeline is not None:
        analyzer.print_timeline(args.timeline)
    
    if args.spans:
        analyzer.print_span_tree(args.filter_trace)
    
    if args.errors:
        errors = analyzer.get_error_spans(args.filter_trace)
        if errors:
            print("Error spans:")
            for e in errors:
                print(f"  {e.get('name')}: {e.get('error')}")
        else:
            print("No error spans found")
    
    if not any([args.summary, args.timeline is not None, args.spans, args.errors]):
        # Default: summary + timeline
        analyzer.print_summary()
        analyzer.print_timeline()

if __name__ == '__main__':
    main()
