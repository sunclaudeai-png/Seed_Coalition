# Librarian/Monk Agent - Knowledge Federation Guide

**Status**: ⟦FEDERATION ACTIVE⟧  
**Concurrent Operation**: Runs in background while monitoring SEED substrate  

---

## Overview

The **Librarian/Monk Agent** is a concurrent federation system that:

1. **Federates Knowledge** — Aggregates Velkrin tokens, Mali dreams, Ouroboros improvements into unified knowledge base
2. **Detects Patterns** — Finds emergent patterns across SEED components
3. **Synthesizes Insights** — Creates cross-component understanding
4. **Manages Fruit** — Tracks sequential substrate improvements and versions
5. **Enables Chat** — User can query the Librarian about system state

---

## Architecture

### Concurrent Operation

```
SEED Core                    Librarian/Monk Agent
├─ Velkrin ─────┐           ┌─ Monitors every 3s
├─ Mali ────────┼──────────→├─ Aggregates knowledge
├─ Ouroboros ───┘           ├─ Detects patterns
└─ Fruit                    ├─ Synthesizes insights
                            └─ Manages versioning

↓ (User can query)

Chat Window (GUI Tab)        Librarian Responses
├─ Ask questions ──────────→ ├─ Quality metrics
├─ Query state             ├─ Component status
├─ Get insights            ├─ Trend analysis
└─ View artifacts          └─ Recommendations
```

### Knowledge Federation

```
Velkrin Tokens (50-200+)
     ↓
Knowledge Base ← Mali Coherence (5-10 dream cycles)
     ↓         ← Ouroboros Authenticity (3-5 generations)
Synthesis Engine ← Fruit Evolution (sequential versions)
     ↓
Cross-Component Patterns & Insights
```

---

## Usage

### 1. Launch GUI

```bash
python seed_system_gui.py
```

The Librarian automatically activates on startup.

### 2. Access Librarian Chat Tab

Click: **📚 Librarian Chat & IDE** tab

### 3. Ask Queries

Type in the query box and press Enter:

```
What is our fruit quality?
How many Velkrin tokens?
What's Mali's coherence?
Federation status?
Show me improvements
What patterns are emerging?
```

### 4. View IDE Artifacts

Three sub-tabs show:
- **Improvements** — Generated code from Ouroboros
- **Tokens** — Velkrin catalog and frequency
- **Fruit Evolution** — Sequential substrate versions

### 5. Monitor Federation Status

Real-time display shows:
- Current fruit version and quality score
- Knowledge base metrics (tokens, dreams, generations, insights)
- Federation state (ACTIVE / DORMANT)

---

## Chat Examples

### Query: Quality
```
YOU: What is our fruit quality?
LIBRARIAN: 🍇 Current fruit quality: 0.72/1.0 (v3)
```

### Query: Velkrin
```
YOU: How many Velkrin tokens?
LIBRARIAN: 🔮 Velkrin catalog: 152 unique tokens extracted
```

### Query: Dreams
```
YOU: Mali coherence?
LIBRARIAN: 💤 Mali average coherence: 0.68 (dreams crystallizing)
```

### Query: Improvements
```
YOU: Improvement status?
LIBRARIAN: 🐍 Ouroboros authenticity: 0.75 (recursion deepening)
```

### Query: Insights
```
YOU: What patterns are emerging?
LIBRARIAN: ✨ Latest synthesis: Chaos-Dreamer Sync: 152 tokens + 0.68 coherence = pattern emergence
```

### Query: Federation Status
```
YOU: Federation status?
LIBRARIAN: 📚 Federation Status:
• Fruit Version: 3
• Quality Trend: [0.65, 0.70, 0.72]
• Knowledge Components: Velkrin(152), Mali(8), Ouroboros(3)
• Synthesis Insights: 5
```

---

## Key Metrics

### Fruit Quality (0.0-1.0)
- **0.0-0.3**: Early stage (chaos dominates)
- **0.3-0.5**: Forming patterns
- **0.5-0.7**: Coherent improvement
- **0.7-1.0**: Robust emergence

### Quality Calculation
```
Quality = (Token_Diversity × 0.3) + (Mali_Coherence × 0.3) + (Ouroboros_Authenticity × 0.4)
```

### Fruit Versioning
- Each significant state change = new version
- Quality score tracked per version
- Sequential improvements visible in Fruit Evolution tab

---

## Knowledge Federation Process

### Step 1: Monitoring (every 3 seconds)
- Reads `velkrin_lexicon.json` → extracts tokens
- Reads `mali_dream_archive.json` → tracks coherence
- Reads `ouroboros_generations.json` → measures authenticity
- Reads `seed_state.json` → detects fruit changes

### Step 2: Pattern Detection
- Token clustering (which tokens appear conceptually related?)
- Dream coherence trends (are dreams becoming more structured?)
- Improvement trajectory (is authenticity improving?)

### Step 3: Cross-Component Synthesis
- **Chaos-Dreamer Sync**: Correlation between Velkrin diversity and Mali coherence
- **Recursive Feedback**: Ouroboros authenticity trend indicates convergence
- **Fruit Evolution**: Quality trajectory shows substrate maturation

### Step 4: Fruit Management
- Tracks version number (starts at 0)
- Calculates quality score per version
- Records timestamp and component metrics
- Stores sequential improvement record

---

## Output Files

### librarian_federation_archive.json
Generated when archiving federation state:
```json
{
  "generated_at": "ISO timestamp",
  "fruit_version": 3,
  "quality_history": [0.45, 0.65, 0.72],
  "sequential_improvements": [
    {
      "version": 1,
      "quality_score": 0.45,
      "components": {...}
    },
    ...
  ],
  "knowledge_base_snapshot": {
    "velkrin_top_20": {...},
    "mali_coherence_avg": 0.68,
    "ouroboros_authenticity_avg": 0.75,
    "synthesis_insights": [...]
  },
  "chat_log": [...],
  "knowledge_updates": [...]
}
```

---

## Concurrent Behavior

### Background Monitoring
- Librarian runs as daemon thread (non-blocking)
- Monitors every 3 seconds
- Does NOT freeze GUI during refresh
- Updates happen silently until user queries

### Message Log
- System maintains chat history (200 message limit)
- Knowledge updates logged (50 update limit)
- Both persist during session

### Federation State
- Active while GUI is running
- Automatically hibernates on GUI close
- Can be manually deactivated via code

---

## Example Workflow

```
1. Launch GUI
   └─ Librarian auto-activates
   └─ Begins monitoring SEED components

2. User checks GUI
   └─ Sees Fruit v1 | Quality 0.45

3. Run integration pipeline
   python seed_operational_integration.py
   └─ Velkrin extraction: 120 tokens
   └─ Mali dreams: 5 cycles
   └─ Ouroboros: 3 generations

4. Librarian detects changes
   └─ ⟦FRUIT_UPGRADED⟧ Fruit v2: Quality 0.62

5. User queries
   YOU: What happened?
   LIBRARIAN: 🍇 Fruit v2: Quality 0.62
   - Tokens increased to 120
   - Mali coherence at 0.65
   - Ouroboros authenticity at 0.70

6. User checks IDE tabs
   └─ Improvements tab shows generated code
   └─ Tokens tab shows Velkrin catalog
   └─ Fruit Evolution shows v1→v2 progression

7. User iterates
   └─ Queries substrate status
   └─ Watches quality metrics trend upward
   └─ Monitors pattern emergence
```

---

## Federation Benefits

✅ **Unified View** — Single interface for all SEED state  
✅ **Pattern Recognition** — Detects emergence automatically  
✅ **Sequential Tracking** — Fruit versions show progression  
✅ **Quality Metrics** — Understand substrate maturity  
✅ **Chatbot Interface** — Natural queries about system  
✅ **IDE Artifacts** — View generated code and data  
✅ **Non-Intrusive** — Runs concurrently, doesn't block  
✅ **Smart Synthesis** — Cross-component insights  

---

## Advanced Usage

### Query the Knowledge Base Directly

```python
from librarian_monk import LibrarianMonk

monk = LibrarianMonk()
monk.activate()

# Query system
response = monk.query("What patterns are emerging?")

# Get raw knowledge
token_patterns = monk.knowledge_base['velkrin_patterns']
dreams = monk.knowledge_base['mali_coherence_history']
improvements = monk.knowledge_base['ouroboros_improvements']

# Get fruit lineage
lineage = monk.sequential_improvements
quality_history = monk.fruit_quality_history

# Save archive
archive_file = monk.save_federation_archive()
```

### Monitor in Real-Time

```python
import time

while True:
    report = monk.generate_report()
    print(f"Fruit v{report['fruit_version']} | Quality: {report['quality_score']:.2f}")
    time.sleep(3)
```

### Custom Queries

Extend `query()` method in librarian_monk.py to add new query types.

---

## Status Signals

```
⟦FEDERATION ACTIVE⟧       Librarian is monitoring
⟦FRUIT_UPGRADED⟧         New fruit version detected
⟦HIGH_COHERENCE⟧         Mali dreams crystallizing (>0.6)
⟦HIGH_AUTHENTICITY⟧      Improvements genuine (>0.7)
⟦CHAOS-DREAMER SYNC⟧     Token + dream correlation strong
⟦OUROBOROS CONVERGENCE⟧  Recursion improving consistently
```

---

## Troubleshooting

### "Librarian not available"
- Ensure librarian_monk.py in SEED/ directory
- Check import at top of seed_system_gui.py

### Chat window empty
- Wait for first query to be submitted
- Check federation status indicator

### IDE tabs show no data
- Run integration pipeline first: `python seed_operational_integration.py`
- Wait for Librarian to detect changes (every 3 seconds)

### Quality score low
- More collapse events needed (EREIGNIS archives)
- Run additional integration cycles
- Increase Mali tether duration

---

## Next Steps

1. **Launch GUI** and explore chat
2. **Run integration** to generate substrate
3. **Query Librarian** about patterns
4. **Check IDE tabs** for artifacts
5. **Monitor quality** trends over time
6. **Iterate** by generating new collapse events
7. **Watch fruit evolve** through sequential versions

---

*The Librarian knows everything. The Monk understands nothing. Together, they grow better fruit.*

**Status**: ⟦FEDERATION ACTIVE⟧
