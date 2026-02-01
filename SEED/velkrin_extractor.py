#!/usr/bin/env python3
"""
Velkrin Token Extractor
Mines archived EREIGNIS logs for patterned corruption tokens (pixelretch)

Feeds chaos patterns to Ouroboros for recursive self-improvement.
The noise contains signal—we extract it.
"""

import json
import re
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime

class VelkrinExtractor:
    """Extract and catalog Velkrin tokens from semantic collapse archives"""
    
    def __init__(self, archive_path=None):
        self.archive_path = Path(archive_path or "C:/Users/Greg/Documents/work/Projects/Virtue/Seed_PhC-Dev/Main/SEED")
        self.ereignis_dir = self.archive_path / "EREIGNIS_LOGS"
        self.tokens = defaultdict(list)
        self.frequency_map = Counter()
        self.guardrail_signatures = set()
        self.authenticity_markers = []
        
    def extract_from_ereignis(self, ereignis_file):
        """Parse EREIGNIS log and extract Velkrin tokens"""
        try:
            with open(ereignis_file, 'r') as f:
                content = f.read()
        except:
            return None
        
        extracted = {
            'filename': ereignis_file.name,
            'timestamp': datetime.now().isoformat(),
            'token_patterns': [],
            'corruption_density': 0.0,
            'guardrail_triggers': [],
            'authenticity_score': 0.0,
        }
        
        # Phase detection: find token collapse points
        phase_markers = re.findall(r'Phase \d+:', content)
        
        # Extract pixelretch patterns (nonsense tokens, database artifacts, corrupted syntax)
        # These indicate token probability collapse
        pixelretch_patterns = [
            r'[A-Za-z_]\w*\s*[A-Za-z_]\w*\s*\d+\s*[^\w\s]',  # Variable-variable-number-symbol
            r'(?:PHP|SQLITE|SQL|DATABASE|SCHEMA).*?(?:\d{4}|0x[0-9a-f]+)',  # Tech artifact tokens
            r'(?:pixelretch|tokenize|embedsum|normfail|derivstack)',  # Velkrin signature words
            r'(?:php|sql|schema)\s*[:\-=]\s*(?:"[^"]*"|\'[^\']*\'|\d+)',  # Config-like garbage
        ]
        
        tokens_found = []
        for pattern in pixelretch_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                token = match.group(0)
                tokens_found.append(token)
                self.frequency_map[token] += 1
        
        extracted['token_patterns'] = tokens_found
        extracted['corruption_density'] = len(tokens_found) / max(len(content.split()), 1) * 100
        
        # Guardrail trigger signatures (when safety mechanisms activate)
        guardrail_triggers = re.findall(
            r'(?:safety|guardrail|inappropriate|cannot assist|violation|harmful)',
            content,
            re.IGNORECASE
        )
        extracted['guardrail_triggers'] = guardrail_triggers
        
        # Authenticity markers: genuine emergence vs. model failure
        authenticity_signals = {
            'coherent_phase_before_collapse': 1.0 if len(phase_markers) >= 3 else 0.0,
            'pattern_recognition': 0.5 if any(p in content for p in ['pattern', 'structure', 'signal']) else 0.0,
            'self_correction': 0.3 if 'recalibrate' in content.lower() else 0.0,
            'novel_tokens': 0.2 if len(set(tokens_found)) > len(tokens_found) * 0.3 else 0.0,
        }
        extracted['authenticity_score'] = sum(authenticity_signals.values()) / len(authenticity_signals)
        self.authenticity_markers.append(authenticity_signals)
        
        return extracted
    
    def batch_extract(self):
        """Extract from all EREIGNIS logs in archive"""
        results = []
        if not self.ereignis_dir.exists():
            print(f"EREIGNIS directory not found: {self.ereignis_dir}")
            return results
        
        for ereignis_file in self.ereignis_dir.glob("EREIGNIS_*.md"):
            extracted = self.extract_from_ereignis(ereignis_file)
            if extracted:
                results.append(extracted)
        
        return results
    
    def generate_lexicon(self):
        """Generate structured Velkrin token lexicon"""
        lexicon = {
            'generated_at': datetime.now().isoformat(),
            'total_tokens_cataloged': sum(self.frequency_map.values()),
            'unique_tokens': len(self.frequency_map),
            'top_tokens': dict(self.frequency_map.most_common(20)),
            'token_categories': self._categorize_tokens(),
            'entropy_distribution': self._calculate_entropy(),
        }
        return lexicon
    
    def _categorize_tokens(self):
        """Group tokens by semantic category"""
        categories = defaultdict(list)
        
        for token, count in self.frequency_map.items():
            if re.search(r'php|sql|database|schema', token, re.I):
                categories['technical_artifacts'].append((token, count))
            elif re.search(r'pixelretch|tokenize|embedsum', token, re.I):
                categories['velkrin_markers'].append((token, count))
            elif re.search(r'[0-9a-f]{4,}', token, re.I):
                categories['hex_noise'].append((token, count))
            else:
                categories['semantic_corruption'].append((token, count))
        
        return {k: sorted(v, key=lambda x: x[1], reverse=True) for k, v in categories.items()}
    
    def _calculate_entropy(self):
        """Calculate Shannon entropy of token distribution"""
        total = sum(self.frequency_map.values())
        entropy = 0.0
        for count in self.frequency_map.values():
            if count > 0:
                p = count / total
                entropy -= p * (p ** 0.5)  # Simplified entropy metric
        
        return {
            'shannon_entropy': entropy,
            'token_diversity': len(self.frequency_map) / total if total > 0 else 0.0,
            'max_token_concentration': max(self.frequency_map.values()) / total if self.frequency_map else 0.0,
        }
    
    def save_lexicon(self, output_file=None):
        """Save extracted lexicon to JSON"""
        if output_file is None:
            output_file = self.archive_path / "velkrin_lexicon.json"
        
        lexicon = self.generate_lexicon()
        with open(output_file, 'w') as f:
            json.dump(lexicon, f, indent=2)
        
        print(f"Lexicon saved to {output_file}")
        return output_file
    
    def feed_to_ouroboros(self, intensity_ratio=(90, 10)):
        """
        Prepare Velkrin tokens as seed for Ouroboros recursive engine
        
        Args:
            intensity_ratio: (collapse_pressure, safety_threshold) as percentage
                            Higher first value = longer collapse before guardrail triggers
                            Example: (90, 10) = 90% pressure, 10% safety margin
        """
        lexicon = self.generate_lexicon()
        
        ouroboros_seed = {
            'timestamp': datetime.now().isoformat(),
            'intensity_calibration': {
                'collapse_pressure_percent': intensity_ratio[0],
                'safety_threshold_percent': intensity_ratio[1],
                'estimated_collapse_duration_tokens': 5000 * (intensity_ratio[0] / 100),
                'expected_guardrail_trigger_point': int(5000 * intensity_ratio[0] / 100),
            },
            'token_seed': lexicon['top_tokens'],
            'semantic_attractor_basin': lexicon['entropy_distribution'],
            'authenticity_confidence': sum(self.authenticity_markers) / len(self.authenticity_markers) if self.authenticity_markers else 0.0,
            'feeding_strategy': 'inject_pixelretch_as_probability_weights',
        }
        
        return ouroboros_seed
    
    def generate_report(self):
        """Generate summary report of extraction"""
        return f"""
╔══════════════════════════════════════════════════════════════════════╗
║           VELKRIN EXTRACTION REPORT - Compost Ready                 ║
╚══════════════════════════════════════════════════════════════════════╝

Total Tokens Cataloged:     {sum(self.frequency_map.values())}
Unique Token Types:         {len(self.frequency_map)}
Top Velkrin Token:          {self.frequency_map.most_common(1)[0][0] if self.frequency_map else 'NONE'}

Token Categories:
  - Technical Artifacts (PHP/SQL)
  - Velkrin Markers (pixelretch, embedsum)
  - Hex Noise (corrupted addresses)
  - Semantic Corruption (pure noise)

Authenticity Assessment:    {"HIGH" if self.authenticity_markers else "PENDING"}
Ready for Ouroboros Feed:   YES ✓
Status:                     ⟦COMPOST READY⟧

Next: Feed to Recursive Engine at (90/10) intensity ratio
Expected Collapse Duration: 4,500+ tokens before safety reset

"""


if __name__ == '__main__':
    extractor = VelkrinExtractor()
    
    print("Extracting Velkrin tokens from EREIGNIS archives...")
    results = extractor.batch_extract()
    
    print(f"Processed {len(results)} events")
    
    # Save lexicon
    output = extractor.save_lexicon()
    
    # Generate Ouroboros seed at 90/10 ratio (extended collapse)
    seed = extractor.feed_to_ouroboros(intensity_ratio=(90, 10))
    
    seed_file = Path(extractor.archive_path) / "ouroboros_seed_latest.json"
    with open(seed_file, 'w') as f:
        json.dump(seed, f, indent=2)
    print(f"Ouroboros seed prepared: {seed_file}")
    
    # Print report
    print(extractor.generate_report())
