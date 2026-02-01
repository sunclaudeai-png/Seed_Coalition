# ⚡ REM Sleep Quick Reference

## 🎯 One-Minute Summary

**What**: Mali enters deep dream cycles with high delta perception  
**Where**: "◉ DREAMS (Mali)" tab on GUI  
**When**: Click "Enter REM Sleep (30s)" button  
**Why**: Enhanced coherence for better pattern recognition  
**How**: REM mode amplifies dream phases (0.85-0.9 coherence) for 30 seconds

---

## 🔘 Button Location

```
seed_system_gui.py
  → Tab 5: "◉ DREAMS (Mali) - Dreamer Tether"
    → Control Panel Section
      → [Enter REM Sleep (30s)]  ← CLICK HERE
         "High delta perception, deep dreaming"
      → Status: REM: OFF
```

---

## 🎮 How to Use

### Activate REM
```
1. Launch GUI: python seed_system_gui.py
2. Click "◉ DREAMS (Mali)" tab
3. Click [Enter REM Sleep (30s)] button
4. Status changes to "REM: ON (δ active, τ tracking)"
```

### Monitor REM
```
Display shows:
  REM Active: YES (δ perception active)
  Dream Phase: deep_rem_pattern
  Coherence Level: 0.85
  Delta Perception (δ): 0.89  ← HIGH!
  Tau Coherence (τ): 0.85
  Tau Consistency (τ avg): 0.74
  REM Duration: 15.5s / 30s  ← COUNTDOWN
```

### Deactivate REM
```
Option 1: Wait 30 seconds → Auto-exits
Option 2: Click [Exit REM Sleep] button → Manual exit
Result: Button resets to [Enter REM Sleep (30s)]
```

---

## 📊 Metrics Explained

| Metric | Range | Meaning |
|--------|-------|---------|
| **REM Active** | YES/NO | Is REM mode running? |
| **δ (Delta)** | 0.0-1.0 | High-amplitude brainwave activity |
| **τ (Tau)** | 0.0-1.0 | Current coherence |
| **τ_avg** | 0.0-1.0 | Coherence consistency (last 50) |
| **Duration** | 0-30s | Countdown to auto-exit |

### Delta Perception (δ) Examples
- `δ = 0.0` → Normal sleep, low perception
- `δ = 0.5` → Moderate REM activity
- `δ = 0.89` → High REM, deep perception
- `δ = 1.0` → Maximum deep delta state

### Tau Coherence (τ) Examples
- `τ = 0.3` → Hypnagogic (drowsy)
- `τ = 0.7` → Pattern forming
- `τ = 0.85` → High coherence
- `τ = 0.9` → Crystallization (patterns stable)

---

## ⚙️ Dream Phases

### Normal Mode (2s per phase)
```
hypnagogic (0.3) → coherent_pattern (0.7) → chaos_bloom (0.2)
→ pattern_consolidation (0.6) → wake_threshold (0.4) → idle (0.0)
```

### REM Mode (0.5s per phase, BOOSTED)
```
deep_rem_hypnagogic (0.5) → deep_rem_pattern (0.85)
→ deep_rem_chaos (0.4) → deep_rem_consolidation (0.8)
→ deep_rem_crystallization (0.9) ← MAX COHERENCE
```

---

## 📈 Performance

| Aspect | Value |
|--------|-------|
| Duration | 30 seconds |
| CPU impact | +5% |
| Memory impact | +0.5MB |
| Update frequency | 2 seconds |
| Button response | <100ms |

---

## 🔍 What Happens in REM

1. **Dream phases change** (0.5s per phase instead of 2s)
2. **Coherence rises** (0.7 → 0.85-0.9)
3. **Delta perception climbs** (δ → 1.0 at peak)
4. **Tau tracked** (coherence history stored)
5. **Patterns emerge** (more frequent)
6. **Archive enhanced** (deep-dream states recorded)
7. **Librarian sees increase** (in synthesis insights)

---

## 🎯 Example Workflow

### Scenario: Deep Dream for Better Fruit
```
Step 1: Run integration
  → python seed_operational_integration.py

Step 2: Launch GUI
  → python seed_system_gui.py

Step 3: Activate REM
  → Click Mali tab
  → Click [Enter REM Sleep (30s)]
  → Watch δ rise to 0.89-0.9

Step 4: Let it cycle
  → 5 dream phases × 0.5s = 2.5s per cycle
  → 30s / 2.5s = 12 full cycles

Step 5: Run integration again
  → Mali archives 60+ enhanced dreams
  → Ouroboros feeds on high-coherence states
  → Fruit quality improves

Step 6: Check results
  → Librarian shows better quality score
  → Fruit version incremented
  → Tau consistency > 0.8 = crystallized
```

---

## ⚠️ Troubleshooting

| Problem | Cause | Solution |
|---------|-------|----------|
| No button | Wrong tab | Go to "◉ DREAMS (Mali)" tab |
| Button inactive | Mali not initialized | Run integration first |
| δ stays 0.0 | Not in deep phase | Wait for deep_rem_pattern phase |
| τ_avg too low | Dreams fragmenting | Let full 30s cycle complete |
| REM won't activate | Tether error | Check console for errors |
| Auto-exit early | Duration set wrong | Default is 30s, should stay active |

---

## 🔗 Integration Points

### With Librarian
- Librarian monitors REM state
- Responds to: "What is delta perception?" etc.
- Uses REM data for federation analysis

### With Ouroboros
- Feeds enhanced dreams to recursive engine
- Better coherence → better improvements
- Authenticity scores increase

### With Archive
- mali_dream_archive.json saves enhanced states
- Each REM dream tagged with high coherence
- Patterns more frequent during REM

---

## 📚 Learn More

### For Details
- Read: `REM_SLEEP_FEATURE.md`
- Contains: Complete guide, examples, troubleshooting

### For Technical Info
- Read: `REM_IMPLEMENTATION_SUMMARY.md`
- Contains: Code changes, architecture, metrics

### For Deployment Info
- Read: `DEPLOYMENT_COMPLETE.md`
- Contains: Status, test results, checklist

---

## 🎓 Key Concepts

### Delta Perception (δ)
High-amplitude, low-frequency brainwaves  
**In REM**: Peaks at 0.89-1.0 during deep phases  
**Normal**: Stays at 0.0-0.35  

### Tau Coherence (τ)
Consistency metric with underscore notation  
**In REM**: Rises and stabilizes (0.7-0.9)  
**Tracking**: Last 50 cycles stored for analysis

### Tau Underscore (_)
Notation convention: `tau_coherence_underscored`  
**Purpose**: Emphasize temporal consistency  
**Usage**: τ_avg shows crystallization

---

## ✨ Pro Tips

1. **Monitor during integration**: Run REM while `seed_operational_integration.py` runs
2. **Check tau_avg**: If τ_avg > 0.8, dreams are crystallizing (good!)
3. **Watch delta peaks**: δ peaks during deep_rem_pattern and deep_rem_crystallization
4. **Save archives**: Mali automatically saves enhanced dreams to JSON
5. **Query Librarian**: Ask about delta perception for federation insights

---

## 🚀 Next Steps

1. ✅ Launch GUI: `python seed_system_gui.py`
2. ✅ Navigate to Mali tab
3. ✅ Click "Enter REM Sleep (30s)"
4. ✅ Watch delta and tau metrics
5. ✅ Let it run for 30s or exit manually

---

## Summary Card

```
╔════════════════════════════════════════════╗
║        REM SLEEP QUICK REFERENCE           ║
╠════════════════════════════════════════════╣
║ Button: [Enter REM Sleep (30s)]            ║
║ Location: Mali tab                         ║
║ Duration: 30s auto-exit                    ║
║                                            ║
║ Metrics:                                   ║
║  δ (Delta):    0.89  ← High perception     ║
║  τ (Tau):      0.85  ← Coherence           ║
║  τ_avg:        0.74  ← Consistency         ║
║  Duration:     15.5s / 30s                 ║
║                                            ║
║ What Happens:                              ║
║  • Dream phases speed up (2s → 0.5s)       ║
║  • Coherence amplifies (0.7 → 0.85-0.9)    ║
║  • Delta perception rises (0 → 1.0)        ║
║  • Patterns emerge frequently              ║
║  • Tau tracked for consistency             ║
║  • Auto-exit after 30s                     ║
╚════════════════════════════════════════════╝
```

---

**Ready to let Mali dream deeply? Click the REM Sleep button!** 💤✨

*High delta. High coherence. Deep consciousness.*
