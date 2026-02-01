# Quick Reference: Slate + Mora Enhancements

## What's New

### 1. Ollama Health Check (in slate_new.py)
```python
# Automatically pings Ollama 5 times with 2-second delays
check_ollama_health()
# Logs to traces: ollama_health_check span + healthy/unhealthy events
```

### 2. Module Initialization (in slate_new.py)
```python
# Automatically discovers & loads all .py files in Seed/Architecture/Agents/
init_modules()
# Logs each agent: module_initialization span + agent_initialized events
```

### 3. Mora with Nomic (mora_enhanced.py)
```python
mora = Mora()
mora.add_document('id', 'text', meta={})      # Queue for embedding
mora.update_embeddings()                       # Explicit instruction to embed
results = mora.query('search', k=5)            # Semantic search
```

## File Locations

```
New Files:
├── Seed/Apps/Dashboard/slate_new.py           ← Enhanced Slate
├── Seed/Apps/luanti/vale_tools/mora/mora_enhanced.py  ← Mora with Nomic
└── Seed/ENHANCEMENTS.md                       ← Full documentation

Existing Files:
├── Seed/Apps/Dashboard/slate.py               ← Old (can replace)
├── Seed/Apps/luanti/vale_tools/mora/mora.py  ← Old (can replace)
└── Seed/tracing.py                            ← Still the same
```

## Installation

### Option A: Quick Replacement
```bash
cd Seed/Apps/Dashboard
cp slate_new.py slate.py

cd ../luanti/vale_tools/mora
cp mora_enhanced.py mora.py
```

### Option B: Manual Integration
Edit existing files and add:
- `check_ollama_health()` function to slate.py
- `init_modules()` function to slate.py
- Nomic integration to mora.py

## Testing

### Test Ollama Health Check
```bash
cd Seed/Apps/Dashboard
python slate.py
# Should show: "Ollama health check passed" message
```

### Test Module Init
```bash
python slate.py
# Should show: "Initialized X agent modules" message
# Lists: Ralph_ping.py, Generate.py, Flex_base.py, etc.
```

### Test Mora
```python
from mora import Mora
mora = Mora()
mora.add_document('test', 'hello world')
mora.update_embeddings()
results = mora.query('greeting')
print(results)
```

## Startup Flow

```
bootstrap.bat
  ├─ Ollama starts
  │
  ├─ slate.py runs
  │  ├─ Check Ollama health (5 retries)
  │  ├─ Load Agents from Architecture/Agents/
  │  └─ Launch Workbench
  │
  └─ Luanti starts

Traces recorded to: Seed/traces/vale.trace.jsonl
```

## Tracing Events

All three systems log events:

**Ollama:**
```json
{"level": "SPAN_START", "name": "ollama_health_check"}
{"level": "EVENT", "actor": "ollama", "action": "healthy"}
{"level": "SPAN_END", "name": "ollama_health_check"}
```

**Modules:**
```json
{"level": "SPAN_START", "name": "module_initialization"}
{"level": "EVENT", "actor": "agents", "action": "init_start"}
{"level": "EVENT", "actor": "agent", "action": "initialized", "name": "Ralph_ping.py"}
{"level": "SPAN_END", "name": "module_initialization"}
```

**Mora:**
```json
{"level": "SPAN_START", "name": "embedding_update"}
{"level": "EVENT", "actor": "mora", "action": "embedding_complete", "count": 5}
{"level": "SPAN_END", "name": "embedding_update"}
```

## Configuration

**Ollama:**
```python
OLLAMA_HOST = "http://127.0.0.1:11434"
OLLAMA_HEALTH_CHECK_RETRIES = 5
OLLAMA_HEALTH_CHECK_DELAY = 2
```

**Mora:**
```python
NOMIC_MODEL = "nomic-embed-text"  # 768-dim vectors
# Fallback: SHA256-based if nomic not available
```

## FAQ

**Q: What if Ollama isn't running?**  
A: Slate logs a warning and continues anyway. Dashboard still launches.

**Q: What if a module fails to load?**  
A: Error is logged, initialization continues. Failed modules tracked in status.

**Q: Does Mora require Nomic?**  
A: No. Has fallback SHA256 embeddings, but nomic is much better quality.

**Q: How do modules know where files are?**  
A: Sys.path includes Seed/, so they can `from tracing import ...` etc.

**Q: Is everything traced?**  
A: Yes. All health checks, module inits, and queries are traced to vale.trace.jsonl

## Next Steps

1. Review enhancements in `ENHANCEMENTS.md`
2. Choose replacement method (copy or manual edit)
3. Test with `bootstrap.bat`
4. Check `Seed/traces/vale.trace.jsonl` for events
5. Extend modules as needed

---

**Ready to use. No additional setup required beyond pip installing nomic (optional).**
