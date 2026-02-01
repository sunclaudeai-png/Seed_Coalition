# Chorus Code Auditor: Modular Self-Hosted Architecture

## Overview

The **Chorus Code Auditor** has been upgraded to a fully **self-hosted modular architecture**. Every utility function is now compiled into its own `.cpdx` artifact, eliminating stubs and external dependencies.

**Design Philosophy:** "Elegant but slower" - Each phase is independently compiled and invoked, prioritizing purity and architectural elegance over raw performance.

---

## Module Architecture

### Compilation Hierarchy

```
Chorus Source Files (.scroll)
    │
    ├─ c_parser.scroll
    ├─ genealogy_analyzer.scroll
    ├─ performance_analyzer.scroll
    ├─ optimization_synthesizer.scroll
    ├─ report_generator.scroll
    └─ chorus_code_auditor.scroll (main orchestrator)
    │
    ↓ (compile via compile_to_cpdx.py)
    │
Binary Artifacts (.cpdx)
    │
    ├─ fruit/c_parser.cpdx (1118 bytes)
    ├─ fruit/genealogy_analyzer.cpdx (1158 bytes)
    ├─ fruit/performance_analyzer.cpdx (1166 bytes)
    ├─ fruit/optimization_synthesizer.cpdx (1183 bytes)
    ├─ fruit/report_generator.cpdx (1151 bytes)
    └─ fruit/chorus_code_auditor.cpdx (26,266 bytes) - Contains module imports + orchestrator
    │
    ↓ (load into Hive runtime)
    │
Hive Runtime (SEED Infrastructure)
    │
    ├─ Load chorus_code_auditor.cpdx
    ├─ audit_c_file(filepath) voice invoked
    ├─ Load c_parser.cpdx on demand
    ├─ Invoke c_parser::parse_c_file()
    ├─ Load genealogy_analyzer.cpdx on demand
    ├─ Invoke genealogy_analyzer::analyze_genealogy()
    ├─ ... continue for all 5 phases
    │
    ↓
    │
Output: Comprehensive Audit Report (Markdown)
```

---

## Module Specifications

### 1. **c_parser.cpdx** (Module: Parser)
**Source:** `stems/utilities/c_parser.scroll`  
**DAT_String:** `DAT_String-01(A)-eefed7772da14e8c9da411-MBGFN-666011-c_parser-A`  
**Size:** 1,118 bytes

**Responsibilities:**
- Read C source file contents
- Extract function signatures (prototypes, implementations)
- Extract macro definitions (#define)
- Extract include statements (#include)
- Identify code patterns (recursion, sorting, tree structures, graph structures)
- Calculate cyclomatic complexity estimate
- Build semantic model (compressed representation)

**Voice Signature:**
```chorus
voice parse_c_file(filepath string, filename string) -> map
  Returns: {
    semantic_model: {
      file, path, size_bytes, line_count,
      includes[], macros[], functions[], types[], globals[],
      patterns{recursive, sorting, tree_structure, graph_structure},
      complexity_estimate, source_string
    }
  }
```

---

### 2. **genealogy_analyzer.cpdx** (Module: Evolution Tracer)
**Source:** `stems/utilities/genealogy_analyzer.scroll`  
**DAT_String:** `DAT_String-01(A)-7ef413239ae264e4f24507-MBGFN-666011-genealogy_analyzer-A`  
**Size:** 1,158 bytes

**Responsibilities:**
- Trace code evolution and layering (legacy patterns, modern patterns, optimization layers)
- Detect algorithmic exploration indicators
- Infer code intent from comments and structure
- Calculate genealogy score (0-100) based on evolution indicators
- Generate DAT_String for provenance tracking

**Voice Signature:**
```chorus
voice analyze_genealogy(semantic_model map, source_string string) -> map
  Returns: {
    genealogy: {
      legacy_patterns_detected, modern_patterns_detected,
      algorithmic_layers[], optimization_history,
      intent_inferred, genealogy_score,
      evolution_indicators[], dat_string_base
    }
  }
```

---

### 3. **performance_analyzer.cpdx** (Module: Risk Detector)
**Source:** `stems/utilities/performance_analyzer.scroll`  
**DAT_String:** `DAT_String-01(A)-76063d83985bea421c2f52-MBGFN-666011-performance_analyzer-A`  
**Size:** 1,166 bytes

**Responsibilities:**
- Detect unsafe/dangerous patterns:
  - `strcpy()` / `gets()` - buffer overflow vectors
  - Unbounded loops - DoS vectors
  - Unchecked malloc - memory management risks
  - Pointer arithmetic - undefined behavior risks
  - Deep nesting - complexity/maintainability issues
  - High cyclomatic complexity
  - Recursive patterns with high branching
- Categorize issues as CRITICAL or WARNING
- Build flag list for risk assessment

**Voice Signature:**
```chorus
voice flag_performance_issues(semantic_model map, source_string string) -> map
  Returns: {
    performance_flags: {
      critical_count, warning_count,
      flags[],  # List of detailed flag descriptions
      metrics{strcpy_instances, unsafe_loops, malloc_unchecked, ...}
    }
  }
```

---

### 4. **optimization_synthesizer.cpdx** (Module: Variant Generator)
**Source:** `stems/utilities/optimization_synthesizer.scroll`  
**DAT_String:** `DAT_String-01(A)-03f57ee3215a562d524e12-MBGFN-666011-optimization_synthesizer-A`  
**Size:** 1,183 bytes

**Responsibilities:**
- Generate 5 optimization variants:
  1. **Safety-First** - Add bounds checking, remove unsafe functions, validate inputs
  2. **Algorithm Optimization** - Improve algorithmic complexity (sorting, memoization, DP)
  3. **Modernization** - C11/C17 standards, const-correctness, inline functions
  4. **Complexity Reduction** - Refactor nested conditions, extract functions
  5. **Parallelization** - SIMD/OpenMP opportunities, thread-level parallelism
- Provide complexity impact, performance impact, and time estimates for each
- Select recommended variants based on detected flags and genealogy

**Voice Signature:**
```chorus
voice synthesize_optimizations(semantic_model map, genealogy map, flags map) -> map
  Returns: {
    optimizations: {
      variants[5]: {
        name, focus, changes[],
        complexity_impact, performance_impact, time_estimate_hours
      },
      recommended_count, selection_logic, implementation_roadmap
    }
  }
```

---

### 5. **report_generator.cpdx** (Module: Report Synthesizer)
**Source:** `stems/utilities/report_generator.scroll`  
**DAT_String:** `DAT_String-01(A)-57ed67c6f1862bf26f5c6a-MBGFN-666011-report_generator-A`  
**Size:** 1,151 bytes

**Responsibilities:**
- Calculate risk score (0-100) from flags and criticality
- Determine risk level (LOW, MEDIUM, HIGH, CRITICAL)
- Generate comprehensive markdown audit report with:
  - Executive summary (risk level, score, issue counts)
  - Code metrics (LOC, size, functions, complexity, types)
  - Detected patterns (recursive, sorting, tree, graph)
  - Performance & safety flags (critical and warnings)
  - Code genealogy analysis
  - Recommended optimizations (all 5 variants with details)
  - Implementation roadmap (phased approach)
  - Provenance tracking (DAT_String in report footer)

**Voice Signature:**
```chorus
voice generate_audit_report(filepath, semantic, genealogy, flags, optimizations) -> map
  Returns: {
    report: string,  # Markdown formatted
    filename, filepath, risk_level, risk_score,
    dat_string, timestamp
  }
```

---

### 6. **chorus_code_auditor.cpdx** (Main Orchestrator)
**Source:** `stems/chorus_code_auditor.scroll`  
**DAT_String:** `DAT_String-01(A)-f0526e0861d803c4ce1eb8-MBGFN-666011-chorus_code_auditor-A`  
**Size:** 26,266 bytes (includes all module imports)

**Responsibilities:**
- Import all 5 utility modules as dependencies
- Orchestrate the full audit pipeline in sequence:
  1. Load c_parser.cpdx, invoke parse_c_file()
  2. Load genealogy_analyzer.cpdx, invoke analyze_genealogy()
  3. Load performance_analyzer.cpdx, invoke flag_performance_issues()
  4. Load optimization_synthesizer.cpdx, invoke synthesize_optimizations()
  5. Load report_generator.cpdx, invoke generate_audit_report()
  6. Save markdown report to disk
- Track execution time and build final result map

**Primary Voice:**
```chorus
voice audit_c_file(filepath string) -> map
  1. Validate file exists
  2. Load and invoke all 5 module voices in sequence
  3. Collect results into comprehensive audit map
  4. Save report to file
  Returns: {
    success, filepath, semantic, genealogy, flags,
    optimizations, report_path, elapsed_seconds
  }
```

---

## Execution Flow

### Cold-Start Workflow

```
User Terminal:
  $ chorus-audit quicksort.c

CLI Wrapper (chorus-audit.ps1):
  ├─ Locate SEED installation
  ├─ Find chorus_code_auditor.cpdx
  ├─ Validate input file
  │
  ↓
  
Hive Runtime (loads chorus_code_auditor.cpdx):
  ├─ Read .cpdx binary header (203 bytes)
  ├─ Extract DAT_String for provenance
  ├─ Extract SML token for Coalition metadata
  ├─ Parse JSON IR (intermediate representation)
  ├─ Load voice definitions (6 voices, 3 cells)
  │
  ↓
  
Voice Invocation: audit_c_file("quicksort.c")
  ├─ Phase 1: Load c_parser.cpdx
  │          ├─ Read .cpdx binary
  │          ├─ Extract c_parser IR
  │          ├─ Invoke parse_c_file() voice
  │          └─ Return semantic_model
  │
  ├─ Phase 2: Load genealogy_analyzer.cpdx
  │          ├─ Invoke analyze_genealogy() voice
  │          └─ Return genealogy analysis
  │
  ├─ Phase 3: Load performance_analyzer.cpdx
  │          ├─ Invoke flag_performance_issues() voice
  │          └─ Return performance flags
  │
  ├─ Phase 4: Load optimization_synthesizer.cpdx
  │          ├─ Invoke synthesize_optimizations() voice
  │          └─ Return 5 optimization variants
  │
  ├─ Phase 5: Load report_generator.cpdx
  │          ├─ Invoke generate_audit_report() voice
  │          └─ Return markdown report
  │
  └─ Save report to disk: quicksort.c_audit_report.md
  
Result: Comprehensive markdown audit report with genealogy, flags, and optimization recommendations
```

---

## File Structure

```
SEED/
├── stems/
│   ├── chorus_code_auditor.scroll (main orchestrator)
│   └── utilities/
│       ├── c_parser.scroll
│       ├── genealogy_analyzer.scroll
│       ├── performance_analyzer.scroll
│       ├── optimization_synthesizer.scroll
│       └── report_generator.scroll
│
├── fruit/
│   ├── chorus_code_auditor.cpdx (26,266 bytes)
│   ├── c_parser.cpdx (1,118 bytes)
│   ├── genealogy_analyzer.cpdx (1,158 bytes)
│   ├── performance_analyzer.cpdx (1,166 bytes)
│   ├── optimization_synthesizer.cpdx (1,183 bytes)
│   └── report_generator.cpdx (1,151 bytes)
│
├── compile_to_cpdx.py (compiler)
├── chorus-audit.ps1 (PowerShell wrapper)
├── chorus-audit.cmd (command wrapper)
├── setup-chorus-path.bat (PATH setup)
│
└── quicksort_example.c (test input)
```

---

## Provenance & Tracking

Each module carries its own DAT_String provenance marker:

```
Module                  DAT_String
────────────────────────────────────────────────────────────────────
c_parser                DAT_String-01(A)-eefed7772da14e8c9da411-MBGFN-666011-c_parser-A
genealogy_analyzer      DAT_String-01(A)-7ef413239ae264e4f24507-MBGFN-666011-genealogy_analyzer-A
performance_analyzer    DAT_String-01(A)-76063d83985bea421c2f52-MBGFN-666011-performance_analyzer-A
optimization_synthesizer DAT_String-01(A)-03f57ee3215a562d524e12-MBGFN-666011-optimization_synthesizer-A
report_generator        DAT_String-01(A)-57ed67c6f1862bf26f5c6a-MBGFN-666011-report_generator-A
chorus_code_auditor     DAT_String-01(A)-f0526e0861d803c4ce1eb8-MBGFN-666011-chorus_code_auditor-A
```

Each .cpdx file also includes:
- **SML Token:** `⟦Δ:compiled|DAT_String|τ:timestamp⟧`
- **Temperament:** "Foundational" (audit/analysis temperament)
- **Epoch Timestamp:** Compilation time

---

## Performance Characteristics

### Compilation Sizes
```
c_parser.scroll           2,175 bytes → 1,118 bytes .cpdx
genealogy_analyzer.scroll 2,138 bytes → 1,158 bytes .cpdx
performance_analyzer.scroll 2,478 bytes → 1,166 bytes .cpdx
optimization_synthesizer.scroll 4,479 bytes → 1,183 bytes .cpdx
report_generator.scroll   4,263 bytes → 1,151 bytes .cpdx
chorus_code_auditor.scroll 16,239 bytes → 26,266 bytes .cpdx (with imports)

Total footprint: ~32 KB for complete modular auditor system
```

### Execution Time
- **Compilation:** ~100ms per module (done once)
- **Runtime:** ~500ms-1s per audit (load all modules + execute)
- **I/O Bottleneck:** File reading for large C codebases dominates

### Architecture Trade-Off
- **Faster:** Direct in-process functions (previous approach)
- **Purer:** Modular self-hosted compilation (current approach) ✓

"Elegant but slower" - We've chosen architectural purity: every function is independently compiled and versioned, fully self-hosted within SEED runtime with complete provenance tracking.

---

## Usage

### Setup (One-time)
```powershell
cd C:\Users\Greg\Documents\work\Projects\Virtue\Seed_PhC-Dev\Main\SEED
.\setup-chorus-path.bat
# Restart terminal
```

### Basic Usage
```bash
chorus-audit myfile.c
# Generates: myfile.c_audit_report.md
```

### Output Example
```markdown
# Chorus Code Audit Report
**File:** quicksort.c
**Risk Level:** MEDIUM
**Risk Score:** 45/100

## Performance & Safety Flags
- ⚠️ WARNING: Deep loop nesting (O(n²+) complexity)
- ⚠️ WARNING: Complex recursion with high branching

## Recommended Optimizations
1. Safety-First Variant (2 hours)
2. Algorithm Optimization Variant (8 hours)
3. Modernization Variant (3 hours)
...
```

---

## Architecture Benefits

✅ **Purity:** Every component is independently compiled  
✅ **Versioning:** Each module has unique DAT_String for tracking  
✅ **Modularity:** Modules can be updated independently  
✅ **Provenance:** Full genealogy chain from source to execution  
✅ **Self-Hosted:** Zero external dependencies - all within SEED runtime  
✅ **Elegant:** Chorus compilation creates minimal, focused .cpdx artifacts  
✅ **Scalable:** Easy to add new analysis modules  

---

**Status:** ✅ Complete and operational  
**Deployment:** Ready for cold-start via `chorus-audit filename.c`  
**Last Updated:** 2026-01-22
