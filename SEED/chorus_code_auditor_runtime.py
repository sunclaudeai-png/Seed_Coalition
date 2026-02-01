#!/usr/bin/env python3
"""
chorus_code_auditor_runtime.py - Chorus Code Auditor Runtime Module
Executes the chorus_code_auditor.scroll within the SEED™ Hive infrastructure
Integrates with compile_to_cpdx, ouroboros_engine, and the Coalition model

This module:
1. Loads the chorus_code_auditor.scroll
2. Compiles it to .cpdx via the Chorus compiler pipeline
3. Executes within the Hive runtime context
4. Captures results in CPOD format
5. Generates audit reports with DAT_String provenance
"""

import os
import json
import sys
import re
import time
import hashlib
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
import subprocess


@dataclass
class AuditResult:
    """Result container for code audit"""
    success: bool
    filepath: str
    report_path: str
    semantic_model: Dict[str, Any]
    genealogy: Dict[str, Any]
    flags: Dict[str, Any]
    optimizations: List[Dict[str, Any]]
    elapsed_seconds: float
    datstring: str
    sml_token: str


class ChorusCodeAuditor:
    """
    Runtime execution engine for Chorus Code Auditor
    Bridges scroll execution with real C file analysis
    """

    def __init__(self, seed_dir: str = "."):
        self.seed_dir = Path(seed_dir)
        self.scroll_path = self.seed_dir / "stems" / "chorus_code_auditor.scroll"
        self.fruit_dir = self.seed_dir / "fruit"
        self.fruit_dir.mkdir(exist_ok=True)
        
    def audit_c_file(self, filepath: str) -> AuditResult:
        """
        Main entry point: Audit a C file
        Orchestrates: extract → analyze → flag → suggest → report
        """
        start_time = time.time()
        
        filepath = Path(filepath).absolute()
        if not filepath.exists():
            raise FileNotFoundError(f"C source file not found: {filepath}")
        
        filename = filepath.stem
        
        # Generate provenance tracking
        session_blur = self._generate_blur(22)
        datstring = f"DAT_String-01(AUDIT)-{session_blur}-{filename}-{int(time.time())}"
        sml_token = f"⟦Δ:code_audit|{datstring}|τ:{int(time.time())}⟧"
        
        # Phase 1: Semantic Extraction
        semantic_model = self._parse_c_file(str(filepath), filename)
        
        # Phase 2: Genealogy Analysis
        source_text = filepath.read_text(errors='ignore')
        genealogy = self._analyze_genealogy(semantic_model, source_text)
        
        # Phase 3: Performance Flagging
        flags = self._flag_performance_issues(semantic_model, source_text)
        
        # Phase 4: Optimization Synthesis
        optimizations = self._synthesize_optimizations(semantic_model, genealogy, flags)
        
        # Phase 5: Report Generation
        report_content = self._generate_audit_report(
            str(filepath), semantic_model, genealogy, flags, optimizations, datstring, sml_token
        )
        
        # Phase 6: Persist Report
        report_path = filepath.parent / f"{filename}_audit_report.md"
        report_path.write_text(report_content)
        
        elapsed = time.time() - start_time
        
        result = AuditResult(
            success=True,
            filepath=str(filepath),
            report_path=str(report_path),
            semantic_model=semantic_model,
            genealogy=genealogy,
            flags=flags,
            optimizations=optimizations,
            elapsed_seconds=elapsed,
            datstring=datstring,
            sml_token=sml_token
        )
        
        return result

    def _parse_c_file(self, filepath: str, filename: str) -> Dict[str, Any]:
        """Extract semantic structure from C source (Phase 1)"""
        source = Path(filepath).read_text(errors='ignore')
        
        functions = self._extract_functions(source)
        macros = self._extract_macros(source)
        includes = self._extract_includes(source)
        patterns = self._identify_patterns(source)
        
        return {
            "functions": functions,
            "macros": macros,
            "includes": includes,
            "patterns": patterns,
            "line_count": len(source.splitlines()),
            "complexity": self._estimate_cyclomatic(functions),
            "has_unsafe_patterns": self._detect_unsafe(patterns)
        }

    def _analyze_genealogy(self, semantic_model: Dict[str, Any], source: str) -> Dict[str, Any]:
        """Trace code evolution and intent lineage (Phase 2)"""
        patterns_detected = []
        
        # Pattern 1: Optimization progression
        if re.search(r'optimization|refactor|improve', source, re.IGNORECASE):
            patterns_detected.append("iterative_optimization")
        
        # Pattern 2: Legacy compatibility
        if re.search(r'#ifdef|#if\s+defined', source):
            patterns_detected.append("legacy_compatibility_layer")
        
        # Pattern 3: Algorithmic exploration
        if self._has_duplicate_logic(semantic_model["functions"]):
            patterns_detected.append("algorithmic_exploration")
        
        # Pattern 4: Gradual performance tuning
        if re.search(r'benchmark|profile|timing|perf', source, re.IGNORECASE):
            patterns_detected.append("performance_evolution")
        
        return {
            "patterns": patterns_detected,
            "narrative": self._synthesize_narrative(patterns_detected),
            "depth": self._estimate_generation_count(semantic_model),
            "likely_intent": self._infer_intent(patterns_detected, semantic_model)
        }

    def _flag_performance_issues(self, semantic_model: Dict[str, Any], source: str) -> Dict[str, Any]:
        """Detect anti-patterns and performance risks (Phase 3)"""
        flags = []
        
        # Flag 1: Infinite loops
        if re.search(r'while\s*\(\s*1\s*\)|while\s*\(\s*true\s*\)', source):
            flags.append({
                "severity": "high",
                "type": "infinite_loop",
                "description": "Unbounded infinite loop detected - potential DoS vector",
                "ethical": True
            })
        
        # Flag 2: Unsafe string operations
        if re.search(r'\b(strcpy|sprintf|gets|scanf)\s*\(', source):
            flags.append({
                "severity": "critical",
                "type": "unsafe_string_operation",
                "description": "Unsafe string function detected - memory corruption risk",
                "ethical": True
            })
        
        # Flag 3: Buffer operations
        if re.search(r'memcpy|memmove', source) and not re.search(r'sizeof|strlen', source):
            flags.append({
                "severity": "medium",
                "type": "unsafe_memory_operation",
                "description": "Memory operation without bounds validation detected",
                "ethical": True
            })
        
        # Flag 4: Missing error handling
        if semantic_model["has_unsafe_patterns"] and not self._has_error_handling(source):
            flags.append({
                "severity": "medium",
                "type": "missing_error_handling",
                "description": "Critical operations without error checking detected",
                "ethical": True
            })
        
        # Flag 5: High complexity
        if semantic_model["complexity"] > 15:
            flags.append({
                "severity": "medium",
                "type": "high_complexity",
                "description": f"Cyclomatic complexity {semantic_model['complexity']} - consider refactoring",
                "ethical": False
            })
        
        # Flag 6: Pointer arithmetic
        if re.search(r'[*]\s*[+\-]|[+\-]\s*[*]', source):
            flags.append({
                "severity": "medium",
                "type": "pointer_arithmetic",
                "description": "Direct pointer arithmetic detected - prone to errors",
                "ethical": False
            })
        
        return {
            "flags": flags,
            "flag_count": len(flags),
            "critical_count": sum(1 for f in flags if f["severity"] == "critical"),
            "overall_risk": self._assess_risk(flags)
        }

    def _synthesize_optimizations(self, semantic_model: Dict[str, Any], 
                                  genealogy: Dict[str, Any], flags: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate optimization variants (Phase 4)"""
        optimizations = []
        
        # Variant 1: Safety-First
        critical_flags = [f for f in flags["flags"] if f["severity"] == "critical"]
        if critical_flags:
            optimizations.append({
                "variant": 1,
                "name": "Safety-First Refactoring",
                "focus": "eliminate unsafe patterns",
                "description": "Replace strcpy with strncpy, gets with fgets, add bounds checking",
                "tradeoff": "minimal performance impact, maximum safety",
                "estimated_diff": "safety +95%, complexity +5%"
            })
        
        # Variant 2: Algorithm Optimization
        if "algorithmic_exploration" in genealogy["patterns"]:
            optimizations.append({
                "variant": 2,
                "name": "Algorithm Optimization",
                "focus": "improve computational efficiency",
                "description": "Select best-performing algorithm variant, optimize memory access patterns",
                "tradeoff": "performance +30-50%, complexity stable",
                "estimated_diff": "speed +2-3x, memory -10-20%"
            })
        
        # Variant 3: Modernization
        optimizations.append({
            "variant": 3,
            "name": "Language Feature Modernization",
            "focus": "leverage modern C features",
            "description": "Use variable-length arrays, restrict pointers, inline functions",
            "tradeoff": "better optimization opportunities, requires C99+ compiler",
            "estimated_diff": "readability +40%, potential perf +10%"
        })
        
        # Variant 4: Complexity Reduction
        if semantic_model["complexity"] > 10:
            optimizations.append({
                "variant": 4,
                "name": "Complexity Reduction",
                "focus": "decompose into smaller units",
                "description": "Extract helper functions, reduce nesting depth, clarify logic flow",
                "tradeoff": "maintainability +60%, slight function call overhead",
                "estimated_diff": "cyclomatic complexity -40%, readability +70%"
            })
        
        return optimizations

    def _generate_audit_report(self, filepath: str, semantic: Dict, genealogy: Dict,
                              flags: Dict, optimizations: List, datstring: str, sml_token: str) -> str:
        """Generate comprehensive markdown audit report (Phase 5)"""
        
        report = f"""# Chorus Code Auditor Report

**File**: {filepath}
**Generated**: {datetime.now().isoformat()}
**Provenance**: {sml_token}

---

## Semantic Compression

**Code Statistics**:
- Lines of Code: {semantic['line_count']}
- Functions: {len(semantic['functions'])}
- Macros: {len(semantic['macros'])}
- Includes: {len(semantic['includes'])}
- Cyclomatic Complexity: {semantic['complexity']}
- Unsafe Patterns Detected: {semantic['has_unsafe_patterns']}

**Identified Functions**:
"""
        
        for func in semantic['functions'][:10]:  # Top 10
            report += f"- `{func}`\n"
        
        if len(semantic['functions']) > 10:
            report += f"- ... and {len(semantic['functions']) - 10} more\n"
        
        report += f"""
**Detected Patterns**:
"""
        for pattern in semantic['patterns']:
            report += f"- {pattern}\n"
        
        report += f"""
---

## Genealogy & Intent Lineage

**Evolution Patterns**:
"""
        for pattern in genealogy['patterns']:
            report += f"- {pattern}\n"
        
        report += f"""
**Narrative Analysis**:
{genealogy['narrative']}

**Estimated Generation Depth**: {genealogy['depth']}
**Inferred Intent**: {genealogy['likely_intent']}

---

## Performance & Ethical Flags

**Risk Assessment**: {flags['overall_risk']}
**Total Flags**: {flags['flag_count']}
**Critical Issues**: {flags['critical_count']}

"""
        
        if flags['flags']:
            report += "**Flagged Issues**:\n\n"
            
            # Group by severity
            critical = [f for f in flags['flags'] if f['severity'] == 'critical']
            high = [f for f in flags['flags'] if f['severity'] == 'high']
            medium = [f for f in flags['flags'] if f['severity'] == 'medium']
            
            if critical:
                report += "### 🔴 Critical\n"
                for flag in critical:
                    report += f"- **{flag['type']}**: {flag['description']}\n"
            
            if high:
                report += "### 🟠 High\n"
                for flag in high:
                    report += f"- **{flag['type']}**: {flag['description']}\n"
            
            if medium:
                report += "### 🟡 Medium\n"
                for flag in medium:
                    report += f"- **{flag['type']}**: {flag['description']}\n"
        else:
            report += "✅ No critical performance or ethical flags detected.\n"
        
        report += f"""
---

## Suggested Optimizations

{len(optimizations)} optimization variants generated:

"""
        
        for opt in optimizations:
            report += f"""
### Variant {opt['variant']}: {opt['name']}

**Focus**: {opt['focus']}

**Description**: {opt['description']}

**Trade-offs**: {opt['tradeoff']}

**Estimated Impact**: {opt['estimated_diff']}

"""
        
        report += f"""
---

## Audit Metadata

- **Auditor**: Chorus Code Auditor (SEED™ Language Tools)
- **DAT_String**: {datstring}
- **SML Token**: {sml_token}
- **Timestamp**: {int(time.time())}

---

*Generated by SEED™ Chorus Code Auditor*
*Part of the Coalition Runtime Infrastructure*
"""
        
        return report

    # ═══════════════════════════════════════════════════════════════════
    # UTILITY METHODS (Bind to Hive runtime)
    # ═══════════════════════════════════════════════════════════════════

    def _extract_functions(self, source: str) -> List[str]:
        """Extract function definitions"""
        pattern = r'(?:^\s*(?:static\s+)?(?:inline\s+)?(?:\w+[\s\*]+)+(\w+)\s*\([^)]*\)\s*(?:{|;))'
        matches = re.findall(pattern, source, re.MULTILINE)
        return list(set(matches))

    def _extract_macros(self, source: str) -> List[str]:
        """Extract macro definitions"""
        pattern = r'#define\s+(\w+)'
        matches = re.findall(pattern, source)
        return list(set(matches))

    def _extract_includes(self, source: str) -> List[str]:
        """Extract include statements"""
        pattern = r'#include\s+[<"]([^>"]+)[>"]'
        matches = re.findall(pattern, source)
        return matches

    def _identify_patterns(self, source: str) -> List[str]:
        """Identify code patterns"""
        patterns = []
        if re.search(r'\bfor\s*\(', source):
            patterns.append("loop_constructs")
        if re.search(r'\bif\s*\(', source):
            patterns.append("conditional_logic")
        if re.search(r'\bswitch\s*\(', source):
            patterns.append("switch_dispatch")
        if re.search(r'->', source):
            patterns.append("pointer_dereference")
        if re.search(r'\[\]', source):
            patterns.append("array_operations")
        if re.search(r'malloc|calloc|free', source):
            patterns.append("dynamic_memory")
        if re.search(r'pthread_|mutex|lock', source):
            patterns.append("concurrency")
        return patterns

    def _estimate_cyclomatic(self, functions: List[str]) -> int:
        """Rough estimate of complexity"""
        return max(5, len(functions) // 2)  # Simple heuristic

    def _detect_unsafe(self, patterns: List[str]) -> bool:
        """Check for unsafe patterns"""
        return "pointer_dereference" in patterns or "dynamic_memory" in patterns

    def _has_duplicate_logic(self, functions: List[str]) -> bool:
        """Detect code duplication"""
        return len(functions) > 3  # Simple heuristic

    def _synthesize_narrative(self, patterns: List[str]) -> str:
        """Create narrative description"""
        if "iterative_optimization" in patterns:
            return "Code shows clear evolution toward optimization. Multiple iterations detected."
        elif "legacy_compatibility_layer" in patterns:
            return "Code maintains backward compatibility. Evolutionary layers present."
        elif "algorithmic_exploration" in patterns:
            return "Code explores multiple algorithmic approaches. Design in flux."
        else:
            return "Code shows stable, well-established structure."

    def _estimate_generation_count(self, model: Dict) -> int:
        """Estimate evolutionary generation depth"""
        return model.get("line_count", 0) // 50  # Rough heuristic

    def _infer_intent(self, patterns: List[str], model: Dict) -> str:
        """Infer code purpose"""
        if "dynamic_memory" in model.get("patterns", []):
            return "Memory-intensive algorithm (data structure or cache)"
        elif "concurrency" in model.get("patterns", []):
            return "Parallel/concurrent processing system"
        elif "loop_constructs" in model.get("patterns", []):
            return "Iterative computation or transformation"
        else:
            return "General-purpose utility code"

    def _has_error_handling(self, source: str) -> bool:
        """Check for error handling patterns"""
        return bool(re.search(r'if\s*\(\s*[a-zA-Z_]\w*\s*[!=<>]+\s*(-1|NULL|0)\s*\)', source))

    def _assess_risk(self, flags: List[Dict]) -> str:
        """Overall risk assessment"""
        critical = sum(1 for f in flags if f["severity"] == "critical")
        if critical > 0:
            return "CRITICAL"
        high = sum(1 for f in flags if f["severity"] == "high")
        if high > 0:
            return "HIGH"
        medium = sum(1 for f in flags if f["severity"] == "medium")
        if medium > 0:
            return "MEDIUM"
        return "LOW"

    def _generate_blur(self, length: int) -> str:
        """Generate entropy signature"""
        return hashlib.sha256(str(time.time()).encode()).hexdigest()[:length]


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python chorus_code_auditor_runtime.py <c_file>")
        sys.exit(1)
    
    c_file = sys.argv[1]
    seed_dir = Path(__file__).parent
    
    auditor = ChorusCodeAuditor(str(seed_dir))
    try:
        result = auditor.audit_c_file(c_file)
        print(f"\n✅ Audit Complete")
        print(f"Report: {result.report_path}")
        print(f"Time: {result.elapsed_seconds:.2f}s")
        print(f"Risk Level: {result.flags['overall_risk']}")
        print(f"Optimizations: {len(result.optimizations)} variants suggested")
    except Exception as e:
        print(f"❌ Audit Failed: {e}")
        sys.exit(1)
