# Tracing Quick Reference Card

## One-Minute Setup

```bash
cd Vale-Seed\Seed
python init_tracing.py
```

## Basic Usage

```python
from tracing import span, log, event

# Log a message
log('INFO', 'Application started')

# Track operation with timing
with span('my_operation', {'key': 'value'}):
    log('INFO', 'Doing work')
    event('task', 'actor_name', 'action')
```

## View Traces

```bash
# Summary statistics
python trace_viewer.py --summary

# Last 50 events
python trace_viewer.py --timeline 50

# Span hierarchy with timing
python trace_viewer.py --spans

# Error spans only
python trace_viewer.py --errors
```

## Common Commands

| Goal | Command |
|------|---------|
| Verify setup | `python init_tracing.py` |
| View overview | `python trace_viewer.py --summary` |
| View events | `python trace_viewer.py --timeline 100` |
| View performance | `python trace_viewer.py --spans` |
| Find errors | `python trace_viewer.py --errors` |
| Filter by trace | `python trace_viewer.py --spans --filter-trace <id>` |
| Filter by actor | `python trace_viewer.py --filter-actor ralph` |

## Instrumentation Patterns

### Pattern 1: Wrap Function
```python
def my_func(arg):
    with span('my_func', {'arg': arg}):
        log('INFO', 'Starting')
        result = do_work()
        return result
```

### Pattern 2: Track State Change
```python
event('state', 'component', 'changed', {
    'from': old_state,
    'to': new_state
})
```

### Pattern 3: Nested Operations
```python
with span('outer_operation'):
    event('phase', 'service', 'stage1_starting')
    with span('inner_operation_1'):
        # work
        pass
    with span('inner_operation_2'):
        # work
        pass
    event('phase', 'service', 'stage2_complete')
```

### Pattern 4: Error Handling
```python
try:
    with span('operation'):
        risky_work()
except Exception as e:
    log('ERROR', str(e))
    raise
    # Error auto-recorded in span
```

## API Cheat Sheet

### Log Levels
```
DEBUG, INFO, WARNING, ERROR, CRITICAL
```

### Span Context Manager
```python
with span(name, meta):
    # Code here is traced
    # Span auto-ends with status
```

### Event Format
```python
event(event_type, actor, action, meta)
# Example:
event('spawn', 'ralph', 'initialized', {'model': 'raptor-mini'})
```

### Log Function
```python
log(level, message, meta)
# Example:
log('INFO', 'Processing started', {'items': 100})
```

## File Locations

| File | Purpose |
|------|---------|
| `tracing.py` | Core tracing module |
| `trace_viewer.py` | Analysis tool |
| `init_tracing.py` | Setup verification |
| `traces/vale.trace.jsonl` | Trace output |

## Documentation Files

| File | Content |
|------|---------|
| `README_TRACING.md` | Quick start overview |
| `TRACING_GUIDE.md` | Full API reference |
| `TRACING_INTEGRATION.md` | Integration checklist |
| `TRACING_SETUP.md` | Status and history |
| `TRACING_COMPLETE.md` | Full summary |

## Configuration

Edit `tracing.py`:
```python
class TracingConfig:
    level = logging.DEBUG         # Log level
    console_output = True         # Print to console
    enable_spans = True           # Enable/disable
```

Disable tracing:
```python
from tracing import TracingConfig
TracingConfig.enable_spans = False
```

## Performance

| Operation | Time |
|-----------|------|
| Span creation | ~0.1ms |
| Log event | ~0.5ms |
| Total overhead | <1% CPU |

## Filter Examples

```bash
# By trace ID
python trace_viewer.py --spans --filter-trace trace_1737884616271000_1

# By actor
python trace_viewer.py --filter-actor ralph

# By log level
python trace_viewer.py --filter-level EVENT

# By event type
python trace_viewer.py --filter-level SPAN_END
```

## Output Example

```
Trace: trace_1737884616271000_1
✓ spawn_ralph (45.32ms)
  ✓ state_update (12.15ms)
  ✓ initialization (33.17ms)
✓ consult_ralph (28.99ms)
```

## Span Status Indicators

- ✓ = Success
- ✗ = Error
- Duration in milliseconds

## Metadata Best Practices

✓ Include relevant IDs (user, request, batch)
✓ Add configuration details
✓ Track decisions made
✓ Log resource allocation
✓ Include performance hints

```python
with span('query', {
    'query_id': 'q123',
    'user_id': 'u456',
    'index': 'documents',
    'limit': 100,
    'timeout_ms': 5000
}):
    pass
```

## Integration Checklist

- [ ] Import tracing module
- [ ] Wrap main functions in spans
- [ ] Add log calls for important states
- [ ] Add events for state changes
- [ ] Test with trace_viewer
- [ ] Verify span hierarchy is clean
- [ ] Check performance is acceptable

## Where to Get Help

**Quick answers**: README_TRACING.md  
**Implementation help**: TRACING_INTEGRATION.md  
**API details**: TRACING_GUIDE.md  
**Troubleshooting**: init_tracing.py or trace_viewer.py  

## Troubleshooting

| Issue | Solution |
|-------|----------|
| No traces | Check `enable_spans = True` |
| Import error | Ensure `tracing.py` in correct path |
| File too large | Archive old traces or disable console |
| Slow performance | Reduce metadata or disable non-critical spans |

## Getting Started Now

1. Run: `python init_tracing.py`
2. Try: `python trace_viewer.py --summary`
3. Add tracing to 1 function
4. View: `python trace_viewer.py --spans`
5. Read: `TRACING_INTEGRATION.md` for patterns

## Key Takeaway

Tracing is **enabled by default**, **easy to use**, and has **minimal overhead**.

Start adding to your code today! 🚀
