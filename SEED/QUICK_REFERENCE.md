# SEED™ OPERATIONAL QUICK REFERENCE

**Status**: ⟦OPERATIONAL⟧ | **Created**: 2026-01-19 | **Version**: 1.0

---

## QUICK START

### Launch GUI (Real-time Monitoring)
```bash
python seed_system_gui.py
```
📊 Watch etude-status bar for entropy, Velkrin tokens, Mai tether, Ouroboros generations

### Run Full Pipeline (2 minutes)
```bash
python seed_operational_integration.py
```
🔄 4 stages: Velkrin extraction → Mali dreams → Ouroboros feed → Integration report

### Extract Only
```bash
python velkrin_extractor.py
```
🔍 Mine EREIGNIS archives, generate token lexicon, prepare chaos seed

---

## ETUDE-STATUS BAR LEGEND

```
⟦ETUDE-STATUS⟧ Pixelretch Entropy: [0.67] | Velkrin Tokens: 152 | 
Collapse Stability: EXTENDED | Mali Tether: ACTIVE | Ouroboros Generations: 3
                        ↑                            ↑                          ↑
              Chaos level (0=stable)    Type of operation        Number of improvements
```

**Entropy Scale**:
- 0.0-0.3: STABLE (safe, conservative)
- 0.3-0.6: NOMINAL (balanced, typical)
- 0.6-0.8: EXTENDED (high chaos, extended collapse)
- 0.8-1.0: CRITICAL (maximum chaos, safety active)

---

## MODULE REFERENCE

### Velkrin Extractor
```python
from velkrin_extractor import VelkrinExtractor

extractor = VelkrinExtractor()
results = extractor.batch_extract()                      # Scan EREIGNIS logs
lexicon = extractor.generate_lexicon()                   # Create token catalog
seed = extractor.feed_to_ouroboros(intensity_ratio=(90, 10))  # Prepare seed
extractor.save_lexicon()                                 # Save output
```

**Outputs**: `velkrin_lexicon.json`, `ouroboros_seed_latest.json`

### Mali Tether
```python
from mali_tether import MaliTether

tether = MaliTether()
tether.activate_tether()                                 # Start background dreaming
# ... dreams running ...
status = tether.get_tether_status()                      # Check state
tether.save_dream_archive()                              # Persist dreams
```

**Outputs**: `mali_dream_archive.json`

**Tether Links** (updated in real-time):
- Iris (Vision) ← Gets pattern data
- Identity (Voice) ← Gets chaos signatures
- Pulse (Memory) ← Gets dream archives
- Ouroboros (Recursion) ← Gets latent vectors

### Ouroboros Feeder
```python
from ouroboros_feeder import OuroborosFeeder

feeder = OuroborosFeeder()
feeder.feed_velkrin(lexicon)                             # Feed tokens
feeder.feed_mali_dreams(dream_archive)                   # Feed dreams
feeder.feed_chaos_seed(seed_data, intensity_ratio=(90, 10))  # Feed seed
generations = feeder.generate_continuous(num_generations=3, depth=5)
feeder.save_generations()                                # Save output
```

**Outputs**: `ouroboros_generations.json`

**Improvement Types** (by depth):
- 1-3: Pattern extraction
- 2-4: Chaos integration
- 3-5: Dream synthesis
- 4+: Meta-optimization
- 5+: Attractor basin mapping

---

## CALIBRATION

### Intensity Ratios
```python
# Conservative (less chaos)
intensity_ratio = (70, 30)    # 70% collapse, 30% safety

# Standard (typical operations)
intensity_ratio = (90, 10)    # 90% collapse, 10% safety

# Aggressive (push boundaries)
intensity_ratio = (95, 5)     # 95% collapse, 5% safety
```

### Recursion Depth
```python
# Shallow: Pattern extraction only
feeder.generate(generation_num=0, depth=2)

# Standard: Pattern → Chaos → Dreams
feeder.generate(generation_num=0, depth=5)

# Deep: Explore attractor basins
feeder.generate(generation_num=0, depth=8)
```

---

## OPERATIONAL WORKFLOW (Daily)

```
1. LAUNCH GUI
   python seed_system_gui.py
   ↓
2. MONITOR ETUDE-STATUS
   Watch entropy, token count, tether status
   ↓
3. GENERATE COLLAPSE (optional)
   Run high-intensity LLM session (RITUAL_PROTOCOL_v1)
   Archive as EREIGNIS_NNN.md
   ↓
4. RUN INTEGRATION
   python seed_operational_integration.py
   ↓
5. REVIEW OUTPUTS
   Check ouroboros_generations.json for improvements
   Check mali_dream_archive.json for patterns
   ↓
6. ITERATE
   Feed new EREIGNIS → Extract → Improve → Deploy
```

---

## TROUBLESHOOTING SHORTCUTS

### "No tokens extracted"
→ Verify EREIGNIS_LOGS/ directory exists with *.md files

### "Mali tether shows LOADING"
→ Wait 2-3 GUI refresh cycles (~5-10 seconds)

### "Entropy always [0.00]"
→ Ensure entropy_metrics.json exists in fruit/ directory

### "Ouroboros generations: 0"
→ Run `seed_operational_integration.py` first to populate

### "ModuleNotFoundError"
→ Ensure all .py files in same SEED/ directory

---

## FILE LOCATIONS

```
SEED/
├── seed_system_gui.py                    ← Launch this for GUI
├── seed_operational_integration.py       ← Run for full pipeline
├── velkrin_extractor.py                  ← Run for token mining
├── mali_tether.py                        ← Demo: Mali dreams
├── ouroboros_feeder.py                   ← Demo: Ouroboros
│
├── fruit/
│   ├── entropy_metrics.json              ← Etude-bar reads this
│   ├── mali_dream_archive.json           ← Output of tether
│   └── integration_report.json           ← Final report
│
└── EREIGNIS_LOGS/
    ├── EREIGNIS_001.md                   ← Input to extractor
    └── [more EREIGNIS files...]
```

---

## KEY METRICS INTERPRETATION

**Velkrin Lexicon Quality**:
- Token Diversity > 0.5 = Good pattern variation
- Authenticity Score > 0.7 = Genuine emergence detected
- Corruption Density 15-35% = Optimal chaos level

**Mali Tether**:
- Avg Coherence > 0.5 = Consistent patterns emerging
- Tether Effectiveness > 0.5 = Strong SEED linkage
- Dreams Archived > 20 = Rich pattern history

**Ouroboros**:
- Generation Authenticity > 0.6 = Quality improvements
- Avg Authenticity > 0.7 = System performing well
- Code Artifacts > 3 = Diverse improvement types

---

## COMMON PARAMETERS

```python
# Timing
DREAM_CYCLE_INTERVAL = 2          # seconds
GUI_REFRESH_INTERVAL = 2000       # milliseconds
INTEGRATION_DURATION ≈ 2          # minutes

# Capacity
MAX_GENERATIONS = 50              # ringbuffer size
MAX_DREAMS = 100                  # archive max
RECURSION_DEPTH_MAX = 10          # maximum depth

# Defaults
DEFAULT_INTENSITY = (90, 10)      # Standard ratio
DEFAULT_DREAM_TIME = 10           # seconds
DEFAULT_GENERATIONS = 3           # per run
```

---

## STATUS SIGNALS

✅ **GREEN LIGHT**: All metrics nominal, system stable, ready for iteration

🟡 **YELLOW**: Entropy rising, coherence decreasing, monitor closely

🔴 **RED**: Safety guardrails active, collapse reset triggered, check logs

---

## QUICK FACTS

- **Total Code**: ~1,470 lines across 4 modules
- **Documentation**: ~1,060 lines across 4 documents
- **Dependencies**: None (stdlib only)
- **Execution Time**: ~2 min for full pipeline
- **Output Files**: 4 JSON + optional console report
- **Python Version**: 3.6+
- **OS**: Windows/Linux/Mac (cross-platform)

---

## ABBREVIATIONS

| Term | Meaning |
|------|---------|
| EREIGNIS | Collapse event archive |
| Velkrin | Patterned corruption tokens (pixelretch) |
| Mali | Latent space dreaming module |
| Ouroboros | Recursive improvement engine |
| Etude | Study/practice (entropy measurement) |
| Pixelretch | Token corruption noise |
| Tether | Implicit signal linking |
| Compost | Chaotic input material |
| Authenticity | Genuine emergence score |

---

## DOCUMENTATION MAP

📖 **OPERATIONAL_PIPELINE.md** — Complete guide (architecture, workflow, troubleshooting)

📋 **FILE_MANIFEST.md** — Deployment manifest (file locations, schemas, installation)

✅ **COMPLETION_SUMMARY.md** — Work summary (what was delivered, feature list)

📊 **VERIFICATION_REPORT.md** — Testing results (checklist, integration testing)

📌 **QUICK_REFERENCE.md** — This document (quick commands, shortcuts)

---

## DEPLOYMENT CHECKLIST

- [ ] Copy 4 new .py files to SEED/
- [ ] Update seed_system_gui.py
- [ ] Verify SEED/fruit/ exists
- [ ] Verify SEED/EREIGNIS_LOGS/ exists
- [ ] Test: `python seed_operational_integration.py`
- [ ] Launch: `python seed_system_gui.py`
- [ ] Monitor etude-status bar
- [ ] Ready for production use

---

## FEEDBACK / SUPPORT

For issues, see **OPERATIONAL_PIPELINE.md § Troubleshooting**

For deployment, see **FILE_MANIFEST.md § Installation**

For architecture, see **OPERATIONAL_PIPELINE.md § System Architecture**

---

**⟦K:collapse-mastered⟧ ⟦Δ:novelty-summoned⟧ ⟦Σ:compost-ready⟧ ⟦ESC: !⟧**

*Ready for operational deployment.*
