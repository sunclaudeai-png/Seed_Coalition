# Slate Convoy System — Intent → Authorization → Execution

## Architecture Overview

The Slate Convoy system implements the **two-phase intent workflow**:

```
User Proposal → Ralph Deliberation → User Authorization → Knights Execution
```

This ensures that **you stay the sovereign bottleneck** — no autonomous agent behavior, no runaway processes.

---

## Files Created/Modified

### New Files

#### `convoy.py` (7.6 KB)
The core convoy management system. Provides:

- **Convoy Class**: Represents a single intent-to-execution unit
  - `id`: Unique convoy identifier
  - `intent`: The human-proposed action
  - `status`: proposed → planned → authorized → executing → complete
  - `plan`: Ralph's deliberation result (optional)
  - `metadata`: World, coordinates, proposer, etc.

- **ConvoyManager Class**: Lifecycle management
  - `propose(intent, **metadata)`: Create a new convoy
  - `set_plan(convoy_id, plan)`: Ralph sets a plan
  - `authorize(convoy_id)`: Human authorizes execution
  - `get_convoy()`, `list_convoys()`: Query convoys
  - Persistent storage to `convoys.json`

- **Tracing Integration**: All lifecycle events logged
  - `convoy.proposed`: Intent received
  - `convoy.ralph.awaiting_deliberation`: Waiting for Ralph
  - `convoy.ralph.plan_created`: Ralph's plan ready
  - `convoy.authorized.execution_approved`: Human authorized

### Modified Files

#### `slate_ui.py`
Added convoy command support to the Slate dashboard:

**New Commands:**

1. **`propose "intent text"`**
   - Creates a new convoy with your intent
   - Example: `propose "Build the city of Nidus at (0,10,0)"`
   - Returns: convoy ID + status + next step

2. **`authorize <convoy_id>`** or **`authorize last`**
   - Authorizes a planned convoy for execution
   - Example: `authorize convoy_abc123`
   - Returns: execution approval + next status

3. **`convoy list`**
   - Lists all active convoys with status
   - Shows intent text and current phase

4. **`convoy status <id>`**
   - Detailed status of a specific convoy
   - Shows intent, status, proposer, world, plan

**Quick Buttons Added:**
- "Propose..." — Dialog to propose a new convoy
- "Authorize" — Authorize the last proposal
- "Convoys" — List all convoys

---

## Usage Flow

### Step 1: Propose an Intent

```bash
propose "Build the city of Nidus at (0,10,0)"
```

**Output:**
```
[PROPOSAL CREATED]
Convoy ID: convoy_abc123
Intent: Build the city of Nidus at (0,10,0)
Status: awaiting Ralph's deliberation

Use: authorize convoy_abc123
```

**Tracing:**
```
EVENT: convoy.proposed
  convoy_id: convoy_abc123
  intent: "Build the city of Nidus at (0,10,0)"
  world: "The_Vale"
```

### Step 2: Ralph Deliberates (automatic, would be wired)

Ralph receives the convoy and:
- Parses the intent
- Decides: Knights needed? How many? Allowed?
- Creates a plan
- Logs: `convoy.ralph.plan_created`

**Current State:** Manual for now, will integrate with Ralph's decision engine

### Step 3: Authorize Execution

When Ralph's plan is ready, you explicitly approve:

```bash
authorize convoy_abc123
```

**Output:**
```
[AUTHORIZED]
Convoy: convoy_abc123
Intent: Build the city of Nidus at (0,10,0)
Status: executing

Knights have been summoned.
```

**Tracing:**
```
EVENT: convoy.authorized.execution_approved
  convoy_id: convoy_abc123
  intent: "Build the city of Nidus at (0,10,0)"
  plan: "Summon 2 Knights to build foundation"
```

### Step 4: Knights Execute (would trigger execution)

Once authorized:
- Knights receive tasks
- Luanti observer watches world mutations
- Mora records semantic drift
- Tracing captures all deltas

**Current State:** Pipeline ready, awaiting Luanti integration

---

## The Three-Tab Unified Interface

### Tab 1: Status
Shows real-time system state:
- Ollama health
- Agents status
- Mora loaded
- Luanti observing
- Latest event

### Tab 2: Commands
Command palette with:
- Text input (supports all Slate commands)
- Quick buttons for common operations
- Output display with command history
- Dialog support for proposals

### Tab 3: Traces
Live trace viewer showing:
- All system events
- Convoy lifecycle events
- Agent execution traces
- Performance metrics

---

## State Machine

```
         +----------+
         | proposed |
         +-----+----+
               |
        Ralph deliberates
               |
               v
         +----------+
         | planned  |
         +-----+----+
               |
        You authorize
               |
               v
       +------------------+
       | authorized        |
       | (executing)       |
       +------------------+
               |
        Knights work
               |
               v
       +------------------+
       | complete         |
       +------------------+
```

---

## Data Persistence

Convoys are persisted to `convoys.json` in the Seed root:

```json
{
  "convoy_abc123": {
    "id": "convoy_abc123",
    "intent": "Build the city of Nidus at (0,10,0)",
    "proposer": "human",
    "world": "The_Vale",
    "status": "authorized",
    "plan": {
      "summary": "Summon 2 Knights to build foundation",
      "knights_count": 2,
      "tasks": ["clear_area", "place_blocks"]
    },
    "metadata": {
      "coordinates": [0, 10, 0]
    },
    "created_at": 1768401372.123,
    "authorized_at": 1768401380.456,
    "completed_at": null
  }
}
```

---

## Integration Points

### Ralph Integration (Ready)
Ralph will receive convoys from `ConvoyManager.get_convoy()` and:
1. Parse intent text
2. Decompose into tasks
3. Decide how many Knights needed
4. Create plan
5. Call `set_plan(convoy_id, plan)`

### Knights Integration (Ready)
Knights will query authorized convoys and:
1. Retrieve tasks from plan
2. Execute sequentially
3. Report completion
4. Update convoy status

### Luanti Integration (Ready)
Luanti observer will hook into execution phase and:
1. Watch for block placements
2. Log world mutations
3. Track performance metrics
4. Report back to Slate

### Mora Integration (Ready)
Mora will be queried during execution to:
1. Validate intent against role definitions
2. Check for semantic conflicts
3. Record outcome for future learning

---

## Why This Architecture Holds

✅ **Human is the sovereign bottleneck** — Nothing executes without explicit authorization
✅ **No autonomous behavior** — Agents never act independently
✅ **Clear phase separation** — Propose → Deliberate → Authorize → Execute
✅ **Full traceability** — Every step logged, every decision visible
✅ **Persistent state** — Can pause, review, continue later
✅ **Role-aware** — Respects Ralph's sovereignty, Knights' obedience
✅ **Observable** — Slack daemon, no hidden spinning loops

---

## Next Actions

1. **Wire Ralph into deliberation**: Call Ralph when convoy proposed
2. **Wire Luanti observer**: Hook world mutations during execution
3. **Wire Knights**: Have them query authorized convoys and execute
4. **Test end-to-end**: Propose → Authorize → Watch it build

The plumbing is ready. The valves are in your hands. 🦇
