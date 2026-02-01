# Slate Commands — Quick Reference

## Building & Testing

Start Slate UI:
```bash
python Apps/Dashboard/slate_ui.py
```

Test convoy system:
```bash
python convoy.py
```

---

## Command Syntax

### Status & Info
```
status              — System health
agents list         — List all agents
mora                — Oracle info
ralph status        — Sovereign status
flex                — Knight status
convoy list         — Active convoys
```

### Intent Workflow
```
propose "Your intent here"          — Create a new convoy
authorize convoy_abc123             — Authorize execution
authorize last                      — Authorize most recent
convoy status convoy_abc123         — Check convoy details
```

### Example: Building Nidus

```
1. propose "Build the city of Nidus at (0,10,0)"
   → Returns convoy_nidus_001

2. [Ralph deliberates silently]

3. authorize convoy_nidus_001
   → Knights summoned, execution begins

4. [Luanti builds, traces record progress]

5. [System notifies when complete]
```

---

## State Workflow

```
proposed
  ↓
[Ralph thinks]
  ↓
planned
  ↓
[You authorize]
  ↓
authorized (executing)
  ↓
[Knights work]
  ↓
complete
```

---

## UI Tabs

### Status Tab
- System health
- Component status
- Latest event log

### Commands Tab
- Input field + quick buttons
- Output display
- Command history
- Propose dialog

### Traces Tab
- Live trace viewer
- Timestamp + level + message
- Convoy lifecycle events
- Agent execution events

---

## Common Patterns

### Pattern: Propose & Execute
```
1. Click "Propose..." button
2. Enter intent (or use default)
3. Click "Propose"
4. Ralph deliberates (logged)
5. Click "Authorize"
6. Watch execution in Traces tab
```

### Pattern: Check Status
```
convoy list         — See all convoys
convoy status [id]  — Get details
```

### Pattern: Query Mora
```
mora query "who executes tasks?"
→ Returns semantic matches from canonical roles
```

---

## What's Wired Now

✅ Convoy creation & persistence
✅ Status tracking
✅ Tracing integration
✅ UI commands
✅ Moral canonical roles

## What Needs Wiring

⏳ Ralph deliberation (automatic)
⏳ Knights execution
⏳ Luanti world observation
⏳ Execution completion hooks

---

## Files

- `convoy.py` — Core convoy system
- `Apps/Dashboard/slate_ui.py` — UI commands
- `mora_canonical.py` — Role definitions
- `CONVOY_SYSTEM.md` — Full documentation
- `convoys.json` — Persisted convoys

---

## Error Handling

If a convoy fails:
1. Check traces for error details
2. Review Ralph's plan for issues
3. Propose a new intent with corrections
4. Authorize & retry

Convoys don't auto-retry — you must explicitly authorize each attempt.

---

The Vale knows how to ask for permission. The only question is: what are you going to ask it to build? 🦇
