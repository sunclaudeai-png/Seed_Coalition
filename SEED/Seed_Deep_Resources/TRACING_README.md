# Vale-Seed Tracing Integration

Tracing system is now integrated into Vale-Seed bootstrap.

## Files Added

### Core
- **`Seed/tracing.py`** - Main tracing module
  - Centralized logging with spans and events
  - JSONL output to `Seed/traces/vale.trace.jsonl`
  - Configurable via `TracingConfig` class

### Dashboard
- **`Seed/Apps/Dashboard/slate.py`** - Dashboard launcher with tracing
  - Bridges bootstrap script with Workbench
  - Logs startup events
  - Traces dashboard initialization

## How It Works

The bootstrap script (`bootstrap.bat`) now:
1. Creates `Seed/traces/` directory for trace files
2. Launches `slate.py` which traces dashboard startup
3. All Workbench/Dashboard events are logged to traces
4. Traces are available for analysis after shutdown

## Usage

### Run Bootstrap
```batch
bootstrap.bat
```

This will:
- Start Ollama
- Launch Slate dashboard (with tracing)
- Launch Luanti

### View Traces

After running:
```bash
cd Seed
python -c "from tracing import log; log('INFO', 'Test')"
```

Check trace file:
```bash
cat traces/vale.trace.jsonl
```

## Configuration

Edit `Seed/tracing.py` class `TracingConfig`:

```python
class TracingConfig:
    level = logging.DEBUG              # Log level
    output_file = TRACE_DIR / 'vale.trace.jsonl'  # Output location
    console_output = True              # Print to stdout
    enable_spans = True                # Enable tracing
```

## Logging in Dashboard Code

Add tracing to Workbench/Dashboard:

```python
from tracing import span, event, log

# Simple log
log('INFO', 'Dashboard loaded')

# Event
event('dashboard', 'workbench', 'started', {'version': '1.0.0'})

# Timed operation
with span('load_agents'):
    # ... load code ...
    pass
```

## Trace Output

Traces are stored in JSONL format (one JSON per line):

```json
{"timestamp": "2026-01-14T...", "level": "EVENT", "event_type": "system", "actor": "slate", "action": "initialized"}
{"timestamp": "2026-01-14T...", "level": "SPAN_START", "name": "dashboard_startup", ...}
{"timestamp": "2026-01-14T...", "level": "SPAN_END", "name": "dashboard_startup", "duration_ms": 125.5, "status": "success"}
```

## Integration with Luanti

The Lua side also has tracing support. Copy `luanti/tracing.lua` from the main Vale project to integrate Luanti tracing.

## Notes

- Traces directory created automatically on first run
- No external dependencies required
- Minimal performance overhead (~1ms per 100 operations)
- Can disable with `enable_spans = False` in `TracingConfig`
