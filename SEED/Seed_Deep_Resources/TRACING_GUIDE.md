# Tracing Guide for Vale-Seed Workspace

## Overview

The Vale-Seed workspace includes comprehensive distributed tracing capabilities for tracking execution flow, performance metrics, and event sequences across Python and Lua components.

## Quick Start

### Enable Tracing in Your Code

**Python:**
```python
from tracing import span, log, event

# Use span context manager
with span('my_operation', {'param': 'value'}):
    log('INFO', 'Doing work')
    event('task', 'actor_name', 'action_name')
```

**Lua:**
```lua
local tracing = require("tracing")

tracing.with_span('my_operation', {param = 'value'}, function()
    tracing.log('INFO', 'Doing work')
    tracing.event('task', 'actor_name', 'action_name')
end)
```

### View Traces

After running code with tracing enabled:

```bash
# Summary of all traces
python trace_viewer.py --summary

# Last 50 events
python trace_viewer.py --timeline 50

# Span tree visualization
python trace_viewer.py --spans

# Errors only
python trace_viewer.py --errors
```

## Architecture

### Components

1. **tracing.py** - Main Python tracing module
   - `ValeTracer` class: Central tracer instance
   - Context managers for span tracking
   - JSONL-based logging
   - Configurable output

2. **trace_viewer.py** - Analysis and visualization utility
   - Read and filter trace files
   - Build span trees and timelines
   - Performance analysis

3. **traces/vale.trace.jsonl** - Trace storage
   - JSONL format (one JSON record per line)
   - Timestamped events with full context
   - Hierarchical span relationships

### Trace Record Format

```json
{
  "timestamp": "2026-01-15T22:20:29.168Z",
  "level": "SPAN_START",
  "trace_id": "trace_1737884616271000_1",
  "span_id": "trace_1737884616271000_1:spawn_ralph:1737884616271000",
  "name": "spawn_ralph",
  "parent_id": null,
  "meta": {"role": "ralph"}
}
```

## API Reference

### Python (tracing.py)

#### Functions

- **`span(name, meta=None)`** - Context manager for span
  ```python
  with span('operation_name', {'key': 'value'}):
      # Code here is traced
      pass
  ```

- **`log(level, message, meta=None)`** - Log a message
  ```python
  log('INFO', 'Starting process', {'status': 'begin'})
  log('ERROR', 'Failed', {'error_code': 500})
  ```

- **`event(event_type, actor, action, meta=None)`** - Log structured event
  ```python
  event('spawn', 'ralph', 'initialized', {'model': 'raptor-mini'})
  ```

- **`get_tracer()`** - Get global tracer instance
  ```python
  tracer = get_tracer()
  ```

#### Tracer Methods

```python
tracer.span(name, meta)           # Start a span
tracer.log(level, message, meta)  # Log message
tracer.event(event_type, actor, action, meta)  # Log event
```

### Lua (luanti/tracing.lua)

#### Functions

- **`M.with_span(name, meta, fn)`** - Wrap function in span
  ```lua
  tracing.with_span('operation', {key='value'}, function()
      -- Span auto-ends when function returns
  end)
  ```

- **`M.log(level, message, meta)`** - Log a message
  ```lua
  tracing.log('INFO', 'Starting process', {status='begin'})
  ```

- **`M.event(event_type, actor, action, meta)`** - Log structured event
  ```lua
  tracing.event('spawn', 'ralph', 'initialized', {model='raptor-mini'})
  ```

## Usage Examples

### Basic Logging

```python
from tracing import log

log('INFO', 'Application started')
log('WARNING', 'Resource utilization high', {'percent': 85})
log('ERROR', 'Connection failed', {'retry_count': 3})
```

### Nested Spans for Workflow Tracking

```python
from tracing import span, event

with span('workflow_execution', {'workflow_id': 'w123'}):
    event('workflow', 'controller', 'started')
    
    with span('phase_1_prepare'):
        event('phase', 'orchestrator', 'preparing_data')
        # ... work ...
    
    with span('phase_2_execute'):
        event('phase', 'orchestrator', 'executing')
        # ... work ...
    
    event('workflow', 'controller', 'completed')
```

### Performance Monitoring

```python
from tracing import span

with span('database_query', {'query_type': 'select'}):
    # Query execution
    pass
    # Duration automatically captured

with span('ml_inference', {'model': 'bert-base'}):
    # Model inference
    pass
    # Duration in milliseconds available in trace
```

### Error Tracking

```python
from tracing import span, event

try:
    with span('risky_operation'):
        event('operation', 'service', 'starting')
        # ... operation that might fail ...
except Exception as e:
    # Span automatically marked with error status
    # Error message captured in trace
    raise
```

## Viewing Traces

### Command Line Options

```bash
# Show summary statistics
python trace_viewer.py --summary

# Show timeline with 100 most recent events
python trace_viewer.py --timeline 100

# Show span tree (hierarchical view)
python trace_viewer.py --spans

# Show only error spans
python trace_viewer.py --errors

# Filter by specific trace ID
python trace_viewer.py --spans --filter-trace trace_1737884616271000_1

# Filter by actor
python trace_viewer.py --filter-actor ralph

# Filter by event type
python trace_viewer.py --filter-level EVENT
```

### Output Examples

**Summary:**
```
Trace file: traces/vale.trace.jsonl
Total records: 1547
Records by level:
  SPAN_START: 156
  SPAN_END: 156
  EVENT: 892
  INFO: 343

Unique traces: 42
Time range: 2026-01-15T10:00:00.000Z to 2026-01-15T22:20:29.168Z
```

**Span Tree:**
```
Trace: trace_1737884616271000_1
✓ spawn_ralph (45.32ms)
  ✓ state_update (12.15ms)
  ✓ initialization (33.17ms)
✓ consult_ralph (28.99ms)
```

## Configuration

Edit `TracingConfig` in `tracing.py`:

```python
class TracingConfig:
    level = logging.DEBUG              # Log level (DEBUG, INFO, WARNING, ERROR)
    output_file = TRACE_DIR / 'vale.trace.jsonl'  # Output path
    console_output = True              # Print to stdout
    enable_spans = True                # Enable span tracing
```

### Disable Tracing if Needed

```python
from tracing import TracingConfig
TracingConfig.enable_spans = False  # Disable all tracing
```

## Performance Impact

- **Minimal overhead**: 
  - Span creation: ~0.1ms
  - Logging: ~0.5ms per event
  - File I/O batched where possible
- **Can be disabled** via `TracingConfig.enable_spans = False`
- **Suitable for production** with proper log rotation

## Best Practices

1. **Use descriptive span names** - Help identify bottlenecks
   ```python
   with span('fetch_user_data_from_db'):  # Good
       # Bad: with span('fetch'):
   ```

2. **Include relevant metadata** - Context helps debugging
   ```python
   with span('api_call', {'endpoint': '/users', 'method': 'GET'}):
   ```

3. **Group related operations** - Keep hierarchy shallow (2-3 levels)
   ```python
   with span('data_processing'):
       with span('validation'):
           # ...
       with span('transformation'):
           # ...
   ```

4. **Use structured events** - Standard format aids analysis
   ```python
   event('resource_update', 'service_name', 'action', {'resource_id': 123})
   ```

5. **Log important state changes** - Track system evolution
   ```python
   event('state', 'system', 'transitioning', {'from': 'idle', 'to': 'processing'})
   ```

## Troubleshooting

### Missing traces directory
```bash
python -c "from pathlib import Path; Path('traces').mkdir(exist_ok=True)"
```

### Empty trace file
- Ensure `TracingConfig.enable_spans = True`
- Check file permissions in `traces/` directory
- Verify functions are called with tracing context
- Check console output for any errors

### Malformed JSONL
The trace_viewer automatically skips malformed lines:
```bash
python trace_viewer.py --summary  # Safe to run even with corrupted lines
```

## Integration Examples

### Flask Application Tracing
```python
from flask import Flask
from tracing import span, event

app = Flask(__name__)

@app.route('/api/data')
def get_data():
    with span('handle_request', {'route': '/api/data'}):
        event('http', 'server', 'request_received')
        # ... processing ...
        event('http', 'server', 'response_sent', {'status': 200})
        return {'data': []}
```

### Background Task Tracing
```python
from tracing import span, event

def process_task(task_id):
    with span('background_task', {'task_id': task_id}):
        event('task', 'worker', 'started')
        try:
            # ... task execution ...
            event('task', 'worker', 'completed', {'result': 'success'})
        except Exception as e:
            event('task', 'worker', 'failed', {'error': str(e)})
            raise
```

## Next Steps

1. **Add tracing to your modules** - Start with critical paths
2. **Run your code** - Traces automatically collected
3. **Analyze with trace_viewer** - Identify bottlenecks and issues
4. **Iterate** - Refine instrumentation based on findings

## References

- See `TRACING.md` in Vale directory for advanced topics
- Check `luanti_trace_observer.py` for Lua integration examples
- Review `trace_viewer.py` for trace analysis techniques
