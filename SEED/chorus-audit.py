#!/usr/bin/env python3
"""
chorus-audit - CLI tool for Chorus Code Auditor
Executes via SEED™ runtime infrastructure

Usage:
    python chorus-audit <c_file>
    
Example:
    python chorus-audit quicksort.c
"""

import sys
import click
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from chorus_code_auditor_runtime import ChorusCodeAuditor, AuditResult


@click.command()
@click.argument('c_file', type=click.Path(exists=True))
@click.option('--output', '-o', type=click.Path(), default=None, help='Output report path')
@click.option('--verbose', '-v', is_flag=True, help='Verbose output')
def audit(c_file: str, output: str, verbose: bool):
    """
    Chorus Code Auditor - Analyze C codebases for semantic intent, genealogy, and optimization
    
    Produces:
    - Semantic compression of code structure
    - Genealogy/evolution analysis
    - Performance & ethical flags
    - Optimization suggestions
    - Comprehensive markdown report
    
    Part of the SEED™ Language Tools (Chorus) Infrastructure
    """
    
    c_file = Path(c_file).absolute()
    seed_dir = Path(__file__).parent
    
    click.echo("🎵 Chorus Code Auditor", fg='cyan', bold=True)
    click.echo(f"File: {c_file}")
    click.echo()
    
    auditor = ChorusCodeAuditor(str(seed_dir))
    
    try:
        with click.progressbar(length=100, label='Auditing') as bar:
            # Simulate progress (actual work happens in audit_c_file)
            result = auditor.audit_c_file(str(c_file))
            bar.update(100)
        
        # Output results
        click.echo()
        click.secho("✅ Audit Complete", fg='green', bold=True)
        click.echo()
        
        # Report location
        click.echo(f"📋 Report: {result.report_path}")
        
        # Semantic summary
        click.echo()
        click.secho("Semantic Analysis:", fg='cyan', bold=True)
        click.echo(f"  Lines of Code: {result.semantic_model['line_count']}")
        click.echo(f"  Functions: {len(result.semantic_model['functions'])}")
        click.echo(f"  Complexity: {result.semantic_model['complexity']}")
        click.echo(f"  Unsafe Patterns: {'Yes' if result.semantic_model['has_unsafe_patterns'] else 'No'}")
        
        # Genealogy summary
        click.echo()
        click.secho("Genealogy:", fg='cyan', bold=True)
        for pattern in result.genealogy['patterns']:
            click.echo(f"  • {pattern}")
        
        # Flags summary
        click.echo()
        click.secho(f"Risk Assessment: {result.flags['overall_risk']}", fg='red' if result.flags['overall_risk'] in ['CRITICAL', 'HIGH'] else 'yellow' if result.flags['overall_risk'] == 'MEDIUM' else 'green')
        click.echo(f"  Critical Issues: {result.flags['critical_count']}")
        click.echo(f"  Total Flags: {result.flags['flag_count']}")
        
        if result.flags['flags']:
            click.echo()
            click.secho("Top Issues:", fg='cyan')
            for flag in result.flags['flags'][:5]:
                severity_color = 'red' if flag['severity'] == 'critical' else 'yellow' if flag['severity'] in ['high', 'medium'] else 'cyan'
                click.secho(f"  [{flag['severity'].upper()}] {flag['type']}", fg=severity_color)
                click.echo(f"    {flag['description']}")
        
        # Optimizations summary
        click.echo()
        click.secho(f"Optimizations: {len(result.optimizations)} variants suggested", fg='cyan', bold=True)
        for opt in result.optimizations:
            click.echo(f"  {opt['variant']}. {opt['name']}")
            click.echo(f"     Focus: {opt['focus']}")
        
        # Provenance
        click.echo()
        click.secho("Provenance:", fg='cyan', bold=True)
        click.echo(f"  DAT_String: {result.datstring}")
        click.echo(f"  SML Token: {result.sml_token}")
        
        # Timing
        click.echo()
        click.echo(f"⏱️  Elapsed: {result.elapsed_seconds:.2f}s")
        
        if verbose:
            click.echo()
            click.secho("Full Results:", fg='cyan', bold=True)
            import json
            click.echo(json.dumps({
                "semantic_model": result.semantic_model,
                "genealogy": result.genealogy,
                "flags": result.flags,
                "optimizations": result.optimizations
            }, indent=2))
        
    except FileNotFoundError as e:
        click.secho(f"❌ Error: {e}", fg='red')
        sys.exit(1)
    except Exception as e:
        click.secho(f"❌ Audit Failed: {e}", fg='red')
        if verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    audit()
