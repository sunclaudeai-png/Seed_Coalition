#!/usr/bin/env python3
"""
chorus_proto.py - Minimal Chorus interpreter and IR emitter
Bootstrap prototype for the Chorus language

Usage:
    python tools/chorus_proto.py parse examples/hello.chorus
    python tools/chorus_proto.py emit_ir examples/hello.chorus out.json
    python tools/chorus_proto.py debug examples/hello.chorus
"""
import sys
import json
import os
from dataclasses import dataclass
from typing import List, Dict, Any

@dataclass
class Token:
    type: str
    value: str
    line: int = 0
    col: int = 0

@dataclass
class ASTNode:
    type: str
    name: str = ""
    value: str = ""
    body: List['ASTNode'] = None
    
    def __post_init__(self):
        if self.body is None:
            self.body = []

class Voice:
    def __init__(self, name: str, body: List[str]):
        self.name = name
        self.body = [b.rstrip() for b in body]
    
    def to_dict(self):
        return {"name": self.name, "body": self.body}

def lex(src: str) -> List[str]:
    """Extract lines that start with .... and remove the prefix"""
    lines = []
    for line in src.splitlines():
        stripped = line.rstrip()
        # Check if line contains .... (accounting for indentation)
        if "...." in stripped:
            # Find the first occurrence of .... and remove it
            idx = stripped.find("....")
            clean_line = stripped[idx+4:]
            lines.append(clean_line)
    return lines

def tokenize(lines: List[str]) -> List[Token]:
    """Convert lines into tokens"""
    tokens = []
    line_num = 0
    
    for line in lines:
        line_num += 1
        stripped = line.strip()
        
        if not stripped or stripped.startswith("//"):
            continue
        
        # Remove any remaining .... prefixes
        if stripped.startswith("...."):
            stripped = stripped[4:].strip()
            
        # Simple tokenization
        if stripped.startswith("voice "):
            tokens.append(Token("VOICE", "voice", line_num))
            # Extract function name
            parts = stripped.split()
            if len(parts) > 1:
                name = parts[1].split('(')[0].rstrip(':')
                tokens.append(Token("IDENT", name, line_num))
        elif stripped.startswith("hum "):
            tokens.append(Token("HUM", "hum", line_num))
            # Extract string literal
            if '"' in stripped:
                start = stripped.find('"')
                end = stripped.rfind('"')
                if start != end:
                    string_val = stripped[start+1:end]
                    tokens.append(Token("STRING", string_val, line_num))
        elif stripped.startswith("echo "):
            tokens.append(Token("ECHO", "echo", line_num))
            # Extract value
            value = stripped[5:].strip()
            tokens.append(Token("VALUE", value, line_num))
        elif stripped.startswith("weave "):
            tokens.append(Token("WEAVE", "weave", line_num))
        elif stripped.startswith("import "):
            tokens.append(Token("IMPORT", "import", line_num))
        elif stripped.startswith("cell "):
            tokens.append(Token("CELL", "cell", line_num))
    
    return tokens

def parse(lines: List[str]) -> Dict[str, Voice]:
    """Parse lines into voice definitions"""
    voices = {}
    current_voice = None
    body_buffer = []
    
    for line in lines:
        line = line.rstrip()
        stripped = line.strip()
        
        # Remove any remaining .... prefixes
        if stripped.startswith("...."):
            stripped = stripped[4:].strip()
        
        if stripped.startswith('voice '):
            # Save previous voice
            if current_voice:
                voices[current_voice] = Voice(current_voice, body_buffer)
                body_buffer = []
            
            # Extract voice name
            parts = stripped.split()
            name = parts[1].split('(')[0].rstrip(':')
            current_voice = name
        elif stripped.startswith('cell '):
            # Skip cell definitions for now
            continue
        elif stripped.startswith('//'):
            # Skip comments
            continue
        elif stripped == '':
            # Skip empty lines
            continue
        else:
            if current_voice:
                body_buffer.append(stripped)
    
    # Save last voice
    if current_voice:
        voices[current_voice] = Voice(current_voice, body_buffer)
    
    return voices

def run_interpreter(voices: Dict[str, Voice]):
    """Simple interpreter execution"""
    if 'main' not in voices:
        print('No main voice found')
        return
    
    print("=== Chorus Interpreter Output ===")
    for line in voices['main'].body:
        line = line.strip()
        if line.startswith('hum '):
            # Extract and print string
            if '"' in line:
                start = line.find('"')
                end = line.rfind('"')
                if start != end:
                    message = line[start+1:end]
                    print(message)
            else:
                payload = line.split(' ', 1)[1].strip()
                print(payload)
        elif line.startswith('echo '):
            value = line.split(' ', 1)[1].strip()
            if value.isdigit():
                print(f"Program exited with code: {value}")
            else:
                print(f"[echo] {value}")
        elif line.startswith('weave '):
            targets = line.split(' ', 1)[1].strip()
            print(f"[weave] {targets}")
        elif line and not line.startswith('//'):
            print(f"[unhandled] {line}")

def emit_ir(voices: Dict[str, Voice], outpath: str):
    """Emit intermediate representation as JSON"""
    data = {
        "version": "0.1.0",
        "language": "chorus",
        "voices": [v.to_dict() for v in voices.values()]
    }
    
    with open(outpath, "w") as f:
        json.dump(data, f, indent=2)
    print(f"IR written to {outpath}")

def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return
    
    command = sys.argv[1]
    filepath = sys.argv[2]
    
    if not os.path.exists(filepath):
        print(f"Error: File {filepath} not found")
        return
    
    with open(filepath, 'r', encoding='utf-8') as f:
        source = f.read()
    
    lines = lex(source)
    voices = parse(lines)
    
    if command == "parse":
        run_interpreter(voices)
    elif command == "emit_ir":
        if len(sys.argv) < 4:
            print("emit_ir requires output path")
            return
        outpath = sys.argv[3]
        emit_ir(voices, outpath)
    elif command == "tokens":
        tokens = tokenize(lines)
        for token in tokens:
            print(f"{token.type:10} {token.value:20} (line {token.line})")
    elif command == "debug":
        print("=== Extracted Lines ===")
        for i, line in enumerate(lines, 1):
            print(f"{i:2}: '{line}'")
        print("\n=== Tokens ===")
        tokens = tokenize(lines)
        for token in tokens:
            print(f"{token.type:10} {token.value:20} (line {token.line})")
    else:
        print(f"Unknown command: {command}")
        print("Available commands: parse, emit_ir, tokens, debug")

if __name__ == '__main__':
    main()