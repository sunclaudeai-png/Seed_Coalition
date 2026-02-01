# Tracing Integration Checklist

This document helps you add tracing to modules in the Vale-Seed workspace.

## Pre-Integration Checklist

- [ ] Ensure `tracing.py` is in your module directory
- [ ] Ensure `traces/` directory exists (auto-created by init_tracing.py)
- [ ] Verify `TracingConfig` settings match your needs
- [ ] Identify critical paths to instrument first

## Integration Steps

### 1. Import Tracing Module

```python
from tracing import span, log, event, get_tracer
```

### 2. Instrument Main Entry Points

For each main function or operation:

```python
def my_operation(param1, param2):
    with span('my_operation', {'param1': param1}):
        log('INFO', 'Starting operation')
        # ... operation code ...
        log('INFO', 'Operation completed')
```

### 3. Add Events for State Changes

```python
def update_state(new_state):
    event('state', 'component_name', 'changing', {'new': new_state})
    # ... state update code ...
    event('state', 'component_name', 'changed', {'new': new_state})
```

### 4. Wrap External Calls

```python
with span('external_api_call', {'endpoint': '/data'}):
    result = requests.get('https://api.example.com/data')
    log('INFO', 'API call completed', {'status': result.status_code})
```

### 5. Add Error Handling

```python
try:
    with span('risky_operation'):
        # ... risky code ...
        pass
except Exception as e:
    log('ERROR', 'Operation failed', {'error': str(e)})
    raise
```

## Modules to Instrument (Priority Order)

### High Priority (Critical Paths)

- [ ] Main orchestration/workflow engine
- [ ] Agent spawn and initialization routines
- [ ] Query and response handling
- [ ] State management components

### Medium Priority (Important Operations)

- [ ] Data processing pipelines
- [ ] External service calls
- [ ] Cache operations
- [ ] Authentication/authorization

### Low Priority (Nice-to-Have)

- [ ] Utility functions
- [ ] Helper methods
- [ ] Configuration loading
- [ ] Format conversion functions

## Testing Instrumentation

After adding tracing to a module:

```bash
# 1. Run the module
python your_module.py

# 2. Check trace file was created
ls -l Seed/traces/vale.trace.jsonl

# 3. View summary
python Seed/trace_viewer.py --summary

# 4. View timeline
python Seed/trace_viewer.py --timeline 20

# 5. Verify your spans appear
python Seed/trace_viewer.py --spans
```

## Common Patterns

### Pattern 1: Function Wrapper

```python
def traced_function(name, *args, **kwargs):
    with span(name, {'args_count': len(args)}):
        log('INFO', f'Executing {name}')
        return original_function(*args, **kwargs)
```

### Pattern 2: Class Method Instrumentation

```python
class MyClass:
    def important_method(self, data):
        with span('important_method', {'data_size': len(data)}):
            event('method', self.__class__.__name__, 'executing')
            result = self._process(data)
            event('method', self.__class__.__name__, 'completed')
            return result
```

### Pattern 3: Loop with Progress Tracing

```python
items_processed = 0
with span('batch_processing', {'total': len(items)}):
    for i, item in enumerate(items):
        with span('process_item', {'index': i, 'item_id': item.id}):
            process(item)
            items_processed += 1
            if i % 10 == 0:
                log('INFO', f'Progress', {'items': items_processed})
```

### Pattern 4: Pipeline Stages

```python
with span('data_pipeline', {'source': source_file}):
    with span('load_stage'):
        data = load_data(source_file)
        log('INFO', f'Loaded {len(data)} records')
    
    with span('validate_stage'):
        valid_data = validate(data)
        log('INFO', f'Validated {len(valid_data)} records')
    
    with span('transform_stage'):
        transformed = transform(valid_data)
        log('INFO', f'Transformed {len(transformed)} records')
    
    with span('save_stage'):
        save_data(transformed, output_file)
        log('INFO', 'Data saved')
```

## Metadata Best Practices

### Include Context
```python
event('operation', 'service_name', 'started', {
    'user_id': user.id,
    'request_id': request.id,
    'timestamp': datetime.now().isoformat()
})
```

### Track Performance
```python
span('slow_operation', {
    'estimated_duration_ms': 5000,
    'retry_count': 0,
    'timeout_ms': 10000
})
```

### Log Decisions
```python
event('decision', 'processor', 'selected_path', {
    'option_a_score': 0.92,
    'option_b_score': 0.45,
    'selected': 'option_a'
})
```

### Track Resources
```python
log('INFO', 'Resource allocation', {
    'memory_mb': 256,
    'cpu_cores': 2,
    'timeout_sec': 300
})
```

## Verification Checklist

After instrumenting a module:

- [ ] Code compiles/runs without errors
- [ ] Traces directory is created
- [ ] trace_viewer.py runs without errors
- [ ] Summary shows expected number of spans
- [ ] Timeline includes your new events
- [ ] Span tree shows expected hierarchy
- [ ] No sensitive data in traces
- [ ] Performance overhead acceptable (<5% in tests)

## Troubleshooting

### Spans not appearing in trace

1. Check `TracingConfig.enable_spans = True`
2. Verify `tracing.py` imported correctly
3. Check file permissions on `traces/` directory
4. Ensure code path is actually executed

### Trace file growing too large

1. Reduce `console_output = False` to suppress stdout
2. Archive old trace files periodically
3. Use filtering options in trace_viewer
4. Consider sampling for high-frequency operations

### Memory usage high

1. Disable tracing for less critical paths
2. Set `console_output = False`
3. Reduce metadata in spans
4. Archive and clear traces periodically

## Next Actions

1. **Choose 1-2 modules** to instrument first
2. **Follow the patterns above** for consistency
3. **Test with trace_viewer** after each module
4. **Document any custom event types** you add
5. **Share findings** with team for optimization

## References

- See `TRACING_GUIDE.md` for API details
- Check `Vale/TRACING.md` for advanced topics
- Review `trace_viewer.py` for analysis examples
- Examine existing code in `luanti_trace_observer.py` for Lua integration
