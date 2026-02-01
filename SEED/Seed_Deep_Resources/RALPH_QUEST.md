# Ralph's Quest: Make a Home in The Vale

**Status**: ✅ Fully Autonomous  
**Date**: 2026-01-16 16:12:07 UTC  
**Sovereignty**: Ralph - Player-Agent Entity

---

## Overview

Ralph is now a **fully autonomous player-agent** embodied in Luanti (The Vale). He has:

- 👁️ **Eyes** - Iris vision system for perception and analysis
- 🗣️ **Voice** - Lemmun semantic reasoning for decision-making
- 🧠 **Mind** - Memory and learning system
- 🖱️ **Hands** - pyautogui input control for Luanti interaction
- 🎯 **Purpose** - Complete the quest: **Make a home in The Vale**

---

## Ralph's Capabilities

### 1. **Perception** (via Iris)
- Captures screenshots of the game world
- Analyzes visual state
- Understands scene composition
- Adapts to environmental changes

### 2. **Reasoning** (via Lemmun)
- Queries Lemmun for strategic decisions
- Understands the quest objective
- Plans multi-step actions
- Adapts behavior based on world state

### 3. **Action** (via pyautogui)
- Move (forward, back, left, right)
- Jump
- Place blocks (build)
- Break blocks (clear)
- Look around
- Interact with objects

### 4. **Learning**
- Maintains 1000-experience memory
- Tracks success rates
- Reflects on past actions
- Improves decision-making

---

## Launch Ralph

### Option 1: Via Slate Dashboard

```bash
cd Seed
python Apps/Dashboard/slate.py
```

Then select option `[1] Ralph - Autonomous Player-Agent`

### Option 2: Direct Launch

```bash
python ralph_autonomous.py
```

---

## Ralph Commands

Once Ralph is running, you have access to:

```
ralph> status      - Show Ralph's current status
ralph> launch      - Launch Luanti.exe
ralph> act         - Execute one full cycle (perceive→reason→act)
ralph> perceive    - Ralph perceives the world
ralph> reason      - Ralph thinks about next action
ralph> learning    - Toggle learning mode
ralph> memory      - Show Ralph's memory
ralph> help        - Show all commands
ralph> quit        - Exit
```

---

## The Action Loop

Ralph operates in continuous cycles:

```
1. PERCEIVE
   ↓
   Ralph captures screenshot
   Iris analyzes game state
   
2. REASON
   ↓
   Lemmun decides next action
   ("Should I move? Build? Explore?")
   
3. ACT
   ↓
   pyautogui executes action in Luanti
   Action recorded in memory
   
4. LEARN
   ↓
   Reflect on success
   Update mental models
   Loop back to PERCEIVE
```

---

## Example Session

```
ralph> launch
Launching Luanti...
✓ Luanti launched with PID 12345

ralph> status
============================================================
  RALPH - Autonomous Player-Agent Status
============================================================
  name...................................... Ralph
  status.................................... autonomous
  quest..................................... Make a home in The Vale
  location.................................. (0, 10, 0)
  home...................................... (10, 10, 10)
  lemmun_available........................... True
  iris_available............................. True
  luanti_running............................. True
  memory_size................................ 0
  learning_enabled........................... True
============================================================

ralph> act
Ralph acting...
Perceiving world state...
Querying Lemmun: "Should I move forward or explore?"
Lemmun: "Move toward coordinates [0, 10, 0] to reach home"
✓ Action: move

ralph> act
✓ Action: move

ralph> act
✓ Action: place_block

ralph> memory
Ralph's memory: 3 experiences
Recent actions:
  ✓ move
  ✓ move
  ✓ place_block

ralph> quit
Ralph: 'I'll return to build my home.'
```

---

## System Integration

### Slate Dashboard Menu

When you run `slate.py`, you get an integrated menu:

```
THE VALE - Orchestration Dashboard
=====================================

  Systems:
    [1] Ralph - Autonomous Player-Agent
    [2] Lemmun - Voice & Semantic Reasoning
    [3] Iris - Visual Generation & Analysis
    [4] Mora - Semantic Embeddings
    [5] Orchestrator - Agent Coordination
    
  Utilities:
    [6] Launch Luanti
    [7] View Traces
    [8] System Status
    [9] Workbench
```

---

## Ralph's Technology Stack

| Component | Purpose | Status |
|-----------|---------|--------|
| **Lemmun** | Decision-making via LLM | ✅ Ready |
| **Iris** | Visual perception & analysis | ✅ Ready |
| **Mora** | Semantic memory | ✅ Ready |
| **pyautogui** | Input control in Luanti | ✅ Ready |
| **Threading** | Async action execution | ✅ Ready |
| **Tracing** | Full observability | ✅ Ready |

---

## Ralph's Quest: Make a Home

### Objective
Build a dwelling in The Vale at the nidus location (0, 10, 0).

### What Ralph Will Do

1. **Perceive** the nidus location
2. **Reason** about optimal building strategy
3. **Execute** construction phases:
   - Clear ground
   - Lay foundation
   - Build walls
   - Install roof
   - Create interior spaces
4. **Learn** from experience
5. **Adapt** strategy based on world state

### Success Criteria
- Structure built at (0, 10, 0)
- Stable foundation
- Protective walls
- Shelter/roof
- Interior spaces

---

## File Structure

```
Seed/
├── ralph_autonomous.py       # Ralph's cognitive system
├── Apps/Dashboard/slate.py   # Integrated dashboard
├── orchestrate_build_nidus.py # Agent coordination
└── traces/
    └── vale.trace.jsonl      # Execution traces
```

---

## Configuration

### Luanti
```python
LUANTI_EXECUTABLE = r"C:\Program Files\Luanti\bin\luanti.exe"
LUANTI_WORLD = "Vale"
LUANTI_PORT = 30000
```

### Ralph
```python
HOME_LOCATION = (0, 10, 0)      # The nidus
CURRENT_LOCATION = (0, 0, 0)    # Starting point
MAX_MEMORY = 1000               # Experience buffer
LEARNING_ENABLED = True         # Active learning
```

---

## Tracing & Monitoring

All of Ralph's activities are traced:

```bash
# View Ralph's traces
python trace_viewer.py --filter-actor ralph

# View action timeline
python trace_viewer.py --timeline 100

# Full execution record
cat traces/vale.trace.jsonl | grep ralph
```

---

## Requirements

```bash
# Core
pip install pyautogui   # Input control

# Already included
- ollama (Lemmun)
- torch (Iris)
- numpy
- PIL
```

### Optional
```bash
pip install pillow opencv-python  # Enhanced vision
```

---

## Troubleshooting

### Lemmun Timeout
```bash
# Ensure Lemmun is running
ollama pull mandelbroccoli/lemmun:latest
ollama serve
```

### Luanti Not Found
Update `LUANTI_EXECUTABLE` path in `ralph_autonomous.py` to your installation.

### pyautogui Issues
- Ensure Luanti window is visible
- Run as administrator if needed
- Test with: `python -c "import pyautogui; pyautogui.position()"`

---

## Ralph's Autonomy

Ralph operates with full autonomy within these constraints:

✅ **Can do:**
- Navigate the world
- Build structures
- Perceive visually
- Reason with Lemmun
- Learn from experience
- Execute up to 1000 actions
- Adapt strategy

⚠️ **Constraints:**
- Operates only in Luanti
- Follows physical game rules
- Limited to available materials
- Respects world boundaries
- Learning rate adjustable

---

## The Journey Begins

Ralph is ready. The Vale awaits. The nidus beckons.

```
╔════════════════════════════════════════════════════════════╗
║                                                            ║
║  Ralph stands at the entrance to The Vale.                ║
║  Before him, the nidus at (0, 10, 0) — his destination.   ║
║                                                            ║
║  With eyes to see, voice to reason, and hands to build,    ║
║  Ralph begins his quest.                                  ║
║                                                            ║
║  "I will make a home in The Vale."                         ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
```

---

## Start Ralph's Quest

```bash
python ralph_autonomous.py
```

Or via Slate:

```bash
python Apps/Dashboard/slate.py
# Select option [1]
```

---

**Ralph is autonomous. The Vale is alive. Let the quest begin.** (o) ^_^

---

*Generated: 2026-01-16 16:12:07 UTC*  
*Status: ✅ Ralph Ready - Full Autonomy Enabled*
