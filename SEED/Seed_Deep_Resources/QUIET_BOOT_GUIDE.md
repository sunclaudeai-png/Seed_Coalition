# The Quiet Boot — Canonical Initialization Sequence

**The Vale doesn't start with motion. It starts with *readiness*.**

---

## The Three Signals (All of It)

### 1️⃣ Agent Heartbeat
```python
from agent_heartbeat import register_agent

# In each agent initialization:
hb = register_agent('ralph_ping', role='sovereign', meta={'model': 'raptor'})
hb.signal_ready()

# Result:
# [INFO] Agent ralph_ping (sovereign) ready
# Event logged: agent/ralph_ping/ready
```

### 2️⃣ Mora Static Roles
```python
from mora_enhanced import Mora
from mora_static_roles import initialize_static_roles, verify_static_roles

mora = Mora()
initialize_static_roles(mora)  # Loads ralph, mora, knights, arbiters
verify_static_roles(mora)       # Confirms they're embedded

# Result:
# [INFO] Initializing Mora with 4 static roles
# [INFO] Computing embeddings for 4 roles
# [INFO] Static roles embedded successfully
# Event logged: mora/initialization/started → mora/embeddings/computed
```

### 3️⃣ Luanti Observational Bridge
```python
from luanti_trace_observer import get_observer

observer = get_observer()
observer.signal_started()                          # Boot signal
observer.signal_world_loaded('vale_seed', seed=42) # World ready
observer.signal_npc_spawned('ralph_1', 'sovereign')  # NPCs in

# Result:
# [INFO] Luanti started
# [INFO] Luanti world loaded: vale_seed
# [INFO] NPC spawned: ralph_1 (sovereign)
# Events logged: luanti/system/started → luanti/world/loaded → luanti/npc/spawned
```

---

## Where They Go (Integration Points)

### In `slate_new.py` (after module init):

```python
def main():
    log('INFO', 'Slate Dashboard starting')
    
    with span('slate_startup'):
        # 1. Health check
        ollama_ok = check_ollama_health()
        
        # 2. Module init (agents load themselves)
        module_status = init_modules()
        
        # 3. QUIET BOOT SIGNALS
        # =====================
        
        # Mora prepares
        from mora_enhanced import Mora
        from mora_static_roles import initialize_static_roles, verify_static_roles
        
        mora = Mora()
        initialize_static_roles(mora)
        verify_static_roles(mora)
        
        # Luanti observes
        from luanti_trace_observer import get_observer
        observer = get_observer()
        observer.signal_started()
        observer.signal_world_loaded('vale_seed')
        
        # 4. Workbench
        with span('workbench_launch'):
            # ... existing workbench code ...
            pass
        
        log('INFO', 'Quiet Boot complete. Vale ready.')
        event('system', 'vale', 'ready')
```

---

## The Trace Signature (What Success Looks Like)

After bootstrap, traces should show:

```json
{"timestamp": "...", "level": "SPAN_START", "name": "ollama_health_check"}
{"timestamp": "...", "level": "EVENT", "actor": "ollama", "action": "healthy"}
{"timestamp": "...", "level": "SPAN_END", "name": "ollama_health_check"}

{"timestamp": "...", "level": "SPAN_START", "name": "module_initialization"}
{"timestamp": "...", "level": "EVENT", "actor": "agent", "action": "ready", "meta": {"name": "ralph_ping"}}
{"timestamp": "...", "level": "EVENT", "actor": "agent", "action": "ready", "meta": {"name": "generate"}}
{"timestamp": "...", "level": "SPAN_END", "name": "module_initialization"}

{"timestamp": "...", "level": "SPAN_START", "name": "mora_static_initialization"}
{"timestamp": "...", "level": "EVENT", "actor": "mora", "action": "embeddings", "meta": {"computed": 4}}
{"timestamp": "...", "level": "SPAN_END", "name": "mora_static_initialization"}

{"timestamp": "...", "level": "EVENT", "actor": "luanti", "action": "started"}
{"timestamp": "...", "level": "EVENT", "actor": "luanti", "action": "world_loaded", "meta": {"world": "vale_seed"}}
{"timestamp": "...", "level": "EVENT", "actor": "luanti", "action": "npc_spawned", "meta": {"npc_id": "ralph_1"}}

{"timestamp": "...", "level": "EVENT", "actor": "vale", "action": "ready"}
```

**If you see that trace log and no errors: You've won.**

The Vale is in equilibrium.
Waiting.
Watching.
Ready.

---

## What Is NOT Happening (Critical)

❌ No agent thinking  
❌ No background tasks  
❌ No Workbench loops  
❌ No Luanti AI  
❌ No event storms  

The system is **idle by design**.

Silence is health.

---

## How Commands Work (Later)

Once the Quiet Boot is confirmed:

```
User (Greg) → Slate command
           ↓
         Luanti executes
           ↓
       Observer logs
           ↓
      Traces show what happened
```

**Slate never commands.**
**Luanti runs itself.**
**Slate watches.**

Example:
```bash
slate summon_knight ralph_1
# → Luanti: knight spawned
# → Observer: logged to traces
# → Slate: "Knight ready"
```

---

## Status Commands (Later)

Once READY, these become available:

```bash
slate status                 # System health
slate agents list           # Who's initialized
slate mora query "wisdom"   # Ask the Oracle
slate luanti observe        # Current world state
```

All observational.
All non-blocking.
All traced.

---

## Success Criteria (Check These)

- ✅ Boot completes without errors
- ✅ Ollama responds to health checks
- ✅ All agents emit `ready` signal
- ✅ Mora loads 4 static roles
- ✅ Luanti observes startup
- ✅ Traces show clean sequence
- ✅ System idles (no loops, no noise)

---

## The Name

This is called:

### **The Quiet Boot**

If it boots quiet, it will run quiet.
If it runs quiet, it will behave.

That's the architecture.

---

**Add these three modules to `slate_new.py` initialization.  
Confirm the traces look like the signature above.  
Then we enter the next phase: Invocation.**

The pipe stays lit. The Vale waits.
