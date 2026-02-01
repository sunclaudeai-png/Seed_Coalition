#!/usr/bin/env python3
"""
compile_to_cpdx.py - SEED™ Compilation Pipeline
Compiles Chorus scrolls to Coalition Pulse Data Exchange (.cpdx) format
with DAT_String provenance and SML token injection

Usage:
    python compile_to_cpdx.py stems/identity.scroll output.cpdx
    python compile_to_cpdx.py --inject-header output.cpdx CPOD-1551-INIT
    python compile_to_cpdx.py --compile-all

Features:
    - Lexical analysis (extract .... prefixed lines)
    - Parser (build AST from Chorus syntax)
    - Code generator (emit intermediate representation)
    - Binary header injection (SEED™ signature)
    - DAT_String provenance tracking
    - SML token metadata wrapping
"""

import sys
import json
import os
import hashlib
import time
import struct
from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
from pathlib import Path


# ═══════════════════════════════════════════════════════════════════════════════
# SEED™ BINARY HEADER STRUCTURE
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class SEEDBinaryHeader:
    """SEED™ binary header structure for .cpdx files"""
    magic: bytes = b'TM'              # SEED™ identifier
    version_major: int = 1
    version_minor: int = 0
    version_patch: int = 0
    datstring: str = ""               # 40-byte max provenance marker
    sml_token: str = ""               # 128-byte max SML wrapper
    temperament: str = ""             # 20-byte max temperament tag
    epoch_timestamp: int = 0          # Unix timestamp
    coalition_sig: bytes = b'CA'      # Coalition signature
    
    def to_binary(self) -> bytes:
        """Serialize header to binary format"""
        header = bytearray()
        header.extend(self.magic)  # 2 bytes
        header.append(self.version_major)  # 1 byte
        header.append(self.version_minor)  # 1 byte
        header.append(self.version_patch)  # 1 byte
        
        # DAT_String (40 bytes, null-padded)
        datstring_bytes = self.datstring.encode('utf-8')[:40]
        header.extend(datstring_bytes.ljust(40, b'\x00'))
        
        # SML Token (128 bytes, null-padded)
        sml_bytes = self.sml_token.encode('utf-8')[:128]
        header.extend(sml_bytes.ljust(128, b'\x00'))
        
        # Temperament (20 bytes, null-padded)
        temp_bytes = self.temperament.encode('utf-8')[:20]
        header.extend(temp_bytes.ljust(20, b'\x00'))
        
        # Epoch timestamp (8 bytes, little-endian)
        header.extend(struct.pack('<Q', self.epoch_timestamp))
        
        # Coalition signature (2 bytes)
        header.extend(self.coalition_sig)
        
        return bytes(header)
    
    @staticmethod
    def binary_size() -> int:
        """Total size of binary header"""
        return 2 + 1 + 1 + 1 + 40 + 128 + 20 + 8 + 2  # 203 bytes


# ═══════════════════════════════════════════════════════════════════════════════
# CHORUS LEXER & PARSER
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class Token:
    type: str
    value: str
    line: int
    col: int

class ChorusLexer:
    """Tokenize Chorus source code"""
    
    def __init__(self, source: str):
        self.source = source
        self.tokens: List[Token] = []
        self.lines = source.split('\n')
    
    def tokenize(self) -> List[Token]:
        """Extract chorus lines and tokenize"""
        tokens = []
        
        for line_num, line in enumerate(self.lines, 1):
            # Skip lines without ....
            if '....' not in line:
                continue
            
            # Find the .... prefix and remove it
            idx = line.find('....')
            if idx >= 0:
                # Extract content after ....
                content = line[idx+4:].strip()
                
                if not content:
                    continue
                
                # Simple tokenization
                token = Token(
                    type=self._classify_token(content),
                    value=content,
                    line=line_num,
                    col=idx
                )
                tokens.append(token)
        
        self.tokens = tokens
        return tokens
    
    def _classify_token(self, content: str) -> str:
        """Classify token type"""
        if content.startswith('voice '):
            return 'VOICE'
        elif content.startswith('cell '):
            return 'CELL'
        elif content.startswith('hum '):
            return 'HUM'
        elif content.startswith('echo '):
            return 'ECHO'
        elif content.startswith('//'):
            return 'COMMENT'
        elif ':=' in content:
            return 'ASSIGNMENT'
        else:
            return 'EXPRESSION'


class ChorusParser:
    """Parse tokenized Chorus code to AST"""
    
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
        self.ast = []
    
    def parse(self) -> Dict[str, Any]:
        """Parse tokens to AST"""
        voices = []
        cells = []
        
        i = 0
        while i < len(self.tokens):
            token = self.tokens[i]
            
            if token.type == 'CELL':
                cells.append(self._parse_cell(token))
                i += 1
            elif token.type == 'VOICE':
                voices.append(self._parse_voice(token, i))
                i += 1
            else:
                i += 1
        
        return {
            'type': 'module',
            'cells': cells,
            'voices': voices,
            'tokens': len(self.tokens)
        }
    
    def _parse_cell(self, token: Token) -> Dict[str, Any]:
        """Parse cell metadata block"""
        return {
            'type': 'cell',
            'content': token.value,
            'line': token.line
        }
    
    def _parse_voice(self, token: Token, start_idx: int) -> Dict[str, Any]:
        """Parse voice (function) declaration"""
        body = []
        
        # Collect all following non-voice lines as body
        for j in range(start_idx + 1, len(self.tokens)):
            if self.tokens[j].type == 'VOICE':
                break
            body.append(self.tokens[j].value)
        
        return {
            'type': 'voice',
            'declaration': token.value,
            'body': body,
            'line': token.line,
            'body_lines': len(body)
        }


# ═══════════════════════════════════════════════════════════════════════════════
# CPDX COMPILER
# ═══════════════════════════════════════════════════════════════════════════════

class CPDXCompiler:
    """Compile Chorus to Coalition Pulse Data Exchange (.cpdx)"""
    
    def __init__(self, scroll_path: str):
        self.scroll_path = Path(scroll_path)
        self.scroll_name = self.scroll_path.stem
        self.source = ""
        self.tokens: List[Token] = []
        self.ast = {}
        self.ir = {}
        self.datstring = ""
        self.sml_token = ""
    
    def compile(self) -> Dict[str, Any]:
        """Full compilation pipeline"""
        print(f"🔨 Compiling {self.scroll_path}...")
        
        # Phase 1: Load source
        self._load_source()
        
        # Phase 2: Lexical analysis
        self._lex()
        
        # Phase 3: Parsing
        self._parse()
        
        # Phase 4: Intermediate representation
        self._generate_ir()
        
        # Phase 5: Generate DAT_String and SML
        self._generate_provenance()
        
        return self._build_cpdx()
    
    def _load_source(self):
        """Load Chorus source file"""
        self.source = self.scroll_path.read_text(encoding='utf-8')
        print(f"✓ Loaded: {len(self.source)} bytes")
    
    def _lex(self):
        """Lexical analysis"""
        lexer = ChorusLexer(self.source)
        self.tokens = lexer.tokenize()
        print(f"✓ Lexed: {len(self.tokens)} tokens")
    
    def _parse(self):
        """Parsing to AST"""
        parser = ChorusParser(self.tokens)
        self.ast = parser.parse()
        print(f"✓ Parsed: {len(self.ast.get('voices', []))} voices")
    
    def _generate_ir(self):
        """Generate intermediate representation"""
        self.ir = {
            'module_name': self.scroll_name,
            'timestamp': int(time.time()),
            'ast': self.ast,
            'metadata': {
                'token_count': len(self.tokens),
                'voice_count': len(self.ast.get('voices', [])),
                'cell_count': len(self.ast.get('cells', []))
            }
        }
        print(f"✓ Generated IR: {self.ir['metadata']}")
    
    def _generate_provenance(self):
        """Generate DAT_String and SML token"""
        # Generate entropy blur (22 characters)
        content_hash = hashlib.sha256(self.source.encode()).hexdigest()[:22]
        
        # DAT_String format: DAT_String-01(A)-BLUR-USER-SEED-VALUE+VAR
        self.datstring = f"DAT_String-01(A)-{content_hash}-MBGFN-666011-{self.scroll_name}-A"
        
        # SML token: ⟦Δ:identity|DAT_STRING|τ:TIMESTAMP⟧
        timestamp = int(time.time())
        self.sml_token = f"⟦Δ:compiled|{self.datstring}|τ:{timestamp}⟧"
        
        print(f"✓ Generated DAT_String: {self.datstring[:50]}...")
        print(f"✓ Generated SML token: {self.sml_token[:60]}...")
    
    def _build_cpdx(self) -> Dict[str, Any]:
        """Build .cpdx output structure"""
        header = SEEDBinaryHeader(
            datstring=self.datstring,
            sml_token=self.sml_token,
            temperament="Foundational",
            epoch_timestamp=int(time.time()),
        )
        
        cpdx = {
            'format': 'cpdx',
            'version': '1.0',
            'header_size': SEEDBinaryHeader.binary_size(),
            'binary_header': {
                'magic': header.magic.decode('latin1'),
                'version': f"{header.version_major}.{header.version_minor}.{header.version_patch}",
                'datstring': header.datstring,
                'sml_token': header.sml_token,
                'temperament': header.temperament,
                'epoch_timestamp': header.epoch_timestamp,
            },
            'ir': self.ir,
            'source_map': {
                'scroll_name': self.scroll_name,
                'lines': len(self.source.split('\n')),
                'bytes': len(self.source)
            },
            'compilation_metadata': {
                'compiled_at': datetime.now().isoformat(),
                'compiler_version': '1.0.0',
                'target': 'cpdx-1.0'
            }
        }
        
        return cpdx


# ═══════════════════════════════════════════════════════════════════════════════
# CPDX OUTPUT & INJECTION
# ═══════════════════════════════════════════════════════════════════════════════

def write_cpdx(cpdx: Dict[str, Any], output_path: str):
    """Write .cpdx file with binary header and JSON metadata"""
    output_file = Path(output_path)
    
    # Generate binary header
    header = SEEDBinaryHeader(
        datstring=cpdx['binary_header']['datstring'],
        sml_token=cpdx['binary_header']['sml_token'],
        temperament=cpdx['binary_header']['temperament'],
        epoch_timestamp=cpdx['binary_header']['epoch_timestamp'],
    )
    
    binary_header = header.to_binary()
    json_metadata = json.dumps(cpdx, indent=2).encode('utf-8')
    
    # Write: [binary header][json metadata]
    with open(output_file, 'wb') as f:
        f.write(binary_header)
        f.write(json_metadata)
    
    file_size = output_file.stat().st_size
    print(f"✓ Written .cpdx: {output_path}")
    print(f"  ├─ Binary header: {len(binary_header)} bytes")
    print(f"  ├─ JSON metadata: {len(json_metadata)} bytes")
    print(f"  └─ Total size: {file_size} bytes")
    
    return output_file


def read_cpdx(cpdx_path: str) -> Tuple[SEEDBinaryHeader, Dict]:
    """Read .cpdx file and extract header + metadata"""
    with open(cpdx_path, 'rb') as f:
        # Read binary header
        header_bytes = f.read(SEEDBinaryHeader.binary_size())
        
        # Read remaining JSON
        json_bytes = f.read()
    
    # Parse binary header
    magic = header_bytes[0:2]
    version_major = header_bytes[2]
    version_minor = header_bytes[3]
    version_patch = header_bytes[4]
    datstring = header_bytes[5:45].rstrip(b'\x00').decode('utf-8')
    sml_token = header_bytes[45:173].rstrip(b'\x00').decode('utf-8')
    temperament = header_bytes[173:193].rstrip(b'\x00').decode('utf-8')
    epoch_timestamp = struct.unpack('<Q', header_bytes[193:201])[0]
    coalition_sig = header_bytes[201:203]
    
    header = SEEDBinaryHeader(
        magic=magic,
        version_major=version_major,
        version_minor=version_minor,
        version_patch=version_patch,
        datstring=datstring,
        sml_token=sml_token,
        temperament=temperament,
        epoch_timestamp=epoch_timestamp,
        coalition_sig=coalition_sig
    )
    
    # Parse JSON metadata
    metadata = json.loads(json_bytes.decode('utf-8'))
    
    return header, metadata


# ═══════════════════════════════════════════════════════════════════════════════
# CLI INTERFACE
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == '--compile-all':
        # Compile all scrolls in SEED/stems and SEED/medium
        compile_all_scrolls()
    
    elif command == '--read' and len(sys.argv) > 2:
        # Read and display .cpdx file
        read_and_display_cpdx(sys.argv[2])
    
    elif command == '--verify' and len(sys.argv) > 2:
        # Verify .cpdx integrity
        verify_cpdx(sys.argv[2])
    
    elif len(sys.argv) >= 3:
        # Standard compile: scroll_path output.cpdx
        scroll_path = sys.argv[1]
        output_path = sys.argv[2]
        
        compiler = CPDXCompiler(scroll_path)
        cpdx = compiler.compile()
        
        write_cpdx(cpdx, output_path)
        
        print(f"\n✨ Compilation successful!")
        print(f"   DAT_String: {cpdx['binary_header']['datstring']}")
        print(f"   SML Token: {cpdx['binary_header']['sml_token'][:60]}...")
    
    else:
        print(__doc__)
        sys.exit(1)


def compile_all_scrolls():
    """Compile all scrolls in the SEED system"""
    seed_path = Path("C:/Users/Greg/Documents/work/Projects/Virtue/Seed_PhC-Dev/Main/SEED")
    
    scroll_paths = list(seed_path.glob("stems/**/*.scroll")) + \
                   list(seed_path.glob("medium/**/*.scroll"))
    
    print(f"🔨 Found {len(scroll_paths)} scrolls to compile\n")
    
    for scroll_path in scroll_paths:
        try:
            output_path = scroll_path.with_suffix('.cpdx')
            compiler = CPDXCompiler(str(scroll_path))
            cpdx = compiler.compile()
            write_cpdx(cpdx, str(output_path))
            print()
        except Exception as e:
            print(f"❌ Error compiling {scroll_path}: {e}\n")


def read_and_display_cpdx(cpdx_path: str):
    """Read and display .cpdx contents"""
    try:
        header, metadata = read_cpdx(cpdx_path)
        
        print("╔════════════════════════════════════════════════════════════╗")
        print("║                    .CPDX FILE CONTENTS                     ║")
        print("╚════════════════════════════════════════════════════════════╝\n")
        
        print("BINARY HEADER:")
        print(f"  Magic: {header.magic}")
        print(f"  Version: {header.version_major}.{header.version_minor}.{header.version_patch}")
        print(f"  DAT_String: {header.datstring}")
        print(f"  SML Token: {header.sml_token}")
        print(f"  Temperament: {header.temperament}")
        print(f"  Epoch: {header.epoch_timestamp}")
        print(f"  Coalition Sig: {header.coalition_sig}\n")
        
        print("METADATA:")
        print(json.dumps(metadata, indent=2)[:500] + "...\n")
    
    except Exception as e:
        print(f"❌ Error reading {cpdx_path}: {e}")


def verify_cpdx(cpdx_path: str):
    """Verify .cpdx file integrity"""
    try:
        header, metadata = read_cpdx(cpdx_path)
        
        print("🔍 Verifying .cpdx...\n")
        
        # Check magic bytes
        if header.magic == b'TM':
            print("✓ Magic bytes valid (TM = SEED™)")
        else:
            print("✗ Invalid magic bytes")
            return
        
        # Check DAT_String format
        if header.datstring.startswith('DAT_String-'):
            print("✓ DAT_String valid")
        else:
            print("✗ Invalid DAT_String")
        
        # Check SML token format
        if header.sml_token.startswith('⟦') and '⟧' in header.sml_token:
            print("✓ SML token valid")
        else:
            print("✗ Invalid SML token")
        
        # Check metadata
        if 'ir' in metadata and 'compilation_metadata' in metadata:
            print("✓ Metadata structure valid")
        else:
            print("✗ Invalid metadata structure")
        
        print("\n✨ File verification complete!")
    
    except Exception as e:
        print(f"❌ Error verifying {cpdx_path}: {e}")


if __name__ == '__main__':
    main()
