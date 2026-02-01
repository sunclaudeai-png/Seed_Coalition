#!/usr/bin/env python3
"""
tools/lexer.py - Chorus Lexer (Phase 1.5)

Enhanced lexer with proper INDENT/DEDENT handling and comprehensive token support.
"""

import re
import sys
from dataclasses import dataclass, asdict
from typing import List, Iterator

# Token specification with precedence order
TokenSpec = [
    ('NUMBER',     r'\d+(\.\d+)?'),
    ('STRING',     r'"([^"\\]|\\.)*"'),
    ('COMMENT',    r'//.*'),
    ('STAVE',      r'\bstave\b'),
    ('VOICE',      r'\bvoice\b'),
    ('CELL',       r'\bcell\b'),
    ('HUM',        r'\bhum\b'),
    ('ECHO',       r'\becho\b'),
    ('WEAVE',      r'\bweave\b'),
    ('IMPORT',     r'\bimport\b'),
    ('IF',         r'\bif\b'),
    ('ELSE',       r'\belse\b'),
    ('RECUR',      r'\brecur\b'),
    ('TEMPERAMENT', r'\btemperament\b'),
    ('VERSION',    r'\bversion\b'),
    ('IGNITE',     r'\bignite\b'),
    ('LBRACE',     r'\{'),
    ('RBRACE',     r'\}'),
    ('IDENT',      r'[A-Za-z_][A-Za-z0-9_]*'),
    ('ASSIGN',     r':='),
    ('EQ',         r'=='),
    ('NE',         r'!='),
    ('LE',         r'<='),
    ('GE',         r'>='),
    ('LT',         r'<'),
    ('GT',         r'>'),
    ('PLUS',       r'\+'),
    ('MINUS',      r'-'),
    ('MULT',       r'\*'),
    ('DIV',        r'/'),
    ('LPAREN',     r'\('),
    ('RPAREN',     r'\)'),
    ('LBRACKET',   r'\['),
    ('RBRACKET',   r'\]'),
    ('COLON',      r':'),
    ('COMMA',      r','),
    ('DOT',        r'\.'),
    ('WS',         r'[ \t]+'),
    ('MISMATCH',   r'.'),
]

master_pat = re.compile('|'.join('(?P<%s>%s)' % pair for pair in TokenSpec))

@dataclass
class Token:
    type: str
    value: str
    line: int
    col: int

class LexerError(Exception):
    pass

class ChorusLexer:
    def __init__(self, tabsize=4):
        self.tabsize = tabsize

    def extract_active_lines(self, src: str) -> List[tuple]:
        """Extract lines containing '....' and return (line_no, cleaned_text, indent_level)"""
        out = []
        for i, raw in enumerate(src.splitlines(), start=1):
            stripped_line = raw.strip()
            if stripped_line.startswith('....'):
                # Count the number of dots at the beginning
                dot_count = 0
                for char in stripped_line:
                    if char == '.':
                        dot_count += 1
                    else:
                        break
                
                # Extract content after the dots
                content = stripped_line[dot_count:]
                # Convert tabs to spaces
                content = content.replace('\t', ' ' * self.tabsize)
                
                # Calculate indentation level based on dot count
                # Every 4 dots represents one indentation level
                indent_level = (dot_count - 4) // 4
                
                out.append((i, content, indent_level))
        return out

    def generate_tokens_from_line(self, text: str, line_no: int) -> Iterator[Token]:
        """Tokenize a single line of text"""
        pos = 0
        col = 0
        
        while pos < len(text):
            m = master_pat.match(text, pos)
            if not m:
                raise LexerError(f"Unexpected character '{text[pos]}' at line {line_no} col {col}")
            
            kind = m.lastgroup
            value = m.group(kind)
            
            if kind == 'WS':
                # Skip whitespace but track column
                pos = m.end()
                col += len(value)
                continue
            elif kind == 'COMMENT':
                # Emit comment token (content after //)
                token_value = value[2:].strip()
                yield Token('COMMENT', token_value, line_no, col)
                # stop tokenizing the rest of the line
                break
            elif kind == 'MISMATCH':
                raise LexerError(f"Invalid character '{value}' at line {line_no} col {col}")
            else:
                # Process token value
                token_value = value
                if kind == 'STRING':
                    # Remove surrounding quotes
                    token_value = value[1:-1]
                
                yield Token(kind, token_value, line_no, col)
            
            pos = m.end()
            col = pos

    def lex(self, src: str) -> List[Token]:
        """Main lexing function with INDENT/DEDENT handling"""
        active_lines = self.extract_active_lines(src)
        tokens = []
        indent_stack = [0]  # Stack to track indentation levels
        
        for line_no, line_text, current_indent in active_lines:
            # Skip empty lines
            if not line_text.strip():
                continue
            
            # Handle indentation changes
            if current_indent > indent_stack[-1]:
                # Increased indentation
                indent_stack.append(current_indent)
                tokens.append(Token('INDENT', '', line_no, 0))
            elif current_indent < indent_stack[-1]:
                # Decreased indentation - may need multiple DEDENTs
                while indent_stack and current_indent < indent_stack[-1]:
                    indent_stack.pop()
                    tokens.append(Token('DEDENT', '', line_no, 0))
                
                # Check if indentation matches a previous level
                if not indent_stack or current_indent != indent_stack[-1]:
                    if current_indent > 0:
                        indent_stack.append(current_indent)
            
            # Tokenize the line content
            for token in self.generate_tokens_from_line(line_text, line_no):
                tokens.append(token)
            
            # Add NEWLINE token
            tokens.append(Token('NEWLINE', '\\n', line_no, len(line_text)))
        
        # Close any remaining indentation levels
        while len(indent_stack) > 1:
            indent_stack.pop()
            tokens.append(Token('DEDENT', '', active_lines[-1][0] if active_lines else 1, 0))
        
        # Add EOF token
        tokens.append(Token('EOF', '', active_lines[-1][0] if active_lines else 1, 0))
        
        return tokens

def tokens_to_dicts(tokens: List[Token]) -> List[dict]:
    """Convert tokens to dictionary format for JSON serialization"""
    return [asdict(t) for t in tokens]

def main(argv):
    import argparse
    import json
    
    parser = argparse.ArgumentParser(description='Chorus Language Lexer')
    parser.add_argument('mode', choices=['tokens', 'json', 'debug'], 
                       help='Output mode')
    parser.add_argument('path', help='Source file path')
    parser.add_argument('--out', help='Output JSON path (for json mode)')
    
    args = parser.parse_args(argv)
    
    try:
        with open(args.path, 'r', encoding='utf-8') as f:
            source = f.read()
    except FileNotFoundError:
        print(f"Error: File '{args.path}' not found")
        return 1
    except Exception as e:
        print(f"Error reading file: {e}")
        return 1
    
    try:
        lexer = ChorusLexer()
        tokens = lexer.lex(source)
        
        if args.mode in ('tokens', 'debug'):
            print(f"=== Tokens from {args.path} ===")
            for token in tokens:
                print(f"{token.type:12} {repr(token.value):25} (line {token.line:3}, col {token.col:3})")
        
        if args.mode == 'json':
            output_path = args.out or (args.path + '.tokens.json')
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(tokens_to_dicts(tokens), f, indent=2)
            print(f"Tokens written to {output_path}")
        
        return 0
        
    except LexerError as e:
        print(f"Lexer error: {e}")
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}")
        return 1

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))