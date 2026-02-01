#!/usr/bin/env python3
"""init_tracing.py — Initialize tracing in Vale-Seed workspace
Run once to set up tracing infrastructure and verify configuration.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TRACE_DIR = ROOT / 'traces'

def init_tracing():
    """Initialize tracing infrastructure"""
    print("Initializing tracing for Vale-Seed workspace...")
    
    # Ensure traces directory exists
    TRACE_DIR.mkdir(exist_ok=True)
    print(f"✓ Created traces directory: {TRACE_DIR}")
    
    # Verify tracing.py exists
    tracing_file = ROOT / 'tracing.py'
    if not tracing_file.exists():
        print(f"✗ Missing tracing.py at {tracing_file}")
        return False
    print(f"✓ Found tracing.py: {tracing_file}")
    
    # Verify trace_viewer.py exists
    viewer_file = ROOT / 'trace_viewer.py'
    if not viewer_file.exists():
        print(f"✗ Missing trace_viewer.py at {viewer_file}")
        return False
    print(f"✓ Found trace_viewer.py: {viewer_file}")
    
    # Try importing tracing module
    try:
        sys.path.insert(0, str(ROOT))
        from tracing import get_tracer, span, log, event
        print("✓ Successfully imported tracing module")
    except ImportError as e:
        print(f"✗ Failed to import tracing: {e}")
        return False
    
    # Test basic tracing
    try:
        tracer = get_tracer()
        with span('initialization_test', {'version': '1.0'}):
            log('INFO', 'Tracing initialization test')
            event('system', 'tracer', 'initialized')
        print("✓ Tracing functionality verified")
    except Exception as e:
        print(f"✗ Tracing test failed: {e}")
        return False
    
    # Verify trace file was created
    trace_file = TRACE_DIR / 'vale.trace.jsonl'
    if trace_file.exists():
        print(f"✓ Trace file created: {trace_file}")
    else:
        print(f"⚠ Warning: Trace file not created at {trace_file}")
    
    print("\n✓ Tracing initialization successful!")
    print("\nNext steps:")
    print("1. Add tracing to your code using: from tracing import span, log, event")
    print("2. Run your code to collect traces")
    print("3. View traces with: python trace_viewer.py --summary")
    print("\nFor more information, see TRACING_GUIDE.md")
    
    return True

if __name__ == '__main__':
    success = init_tracing()
    sys.exit(0 if success else 1)
