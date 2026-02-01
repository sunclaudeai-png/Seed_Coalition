#!/usr/bin/env python3
"""
tools/test_parser.py - Test suite for Chorus lexer and parser
"""

import os
import sys
import json
import subprocess
from pathlib import Path

# Add tools directory to path for imports
sys.path.insert(0, os.path.dirname(__file__))

from lexer import ChorusLexer
from parser import ChorusParser, parse_file
from grammar import print_ast, ast_to_dict

def test_lexer():
    """Test the lexer with various inputs"""
    print("=== Testing Lexer ===")
    
    test_cases = [
        # Basic voice declaration
        """....voice main():
........hum "Hello World!"
........echo 0""",
        
        # Cell declaration
        """....cell TestCell:
........version "1.0"
........temperament "Test" """,
        
        # Complex expression
        """....voice greet(name string):
........result := "Hello, " + name + "!"
........hum result""",
        
        # Control structures
        """....if x > 0:
........hum "positive"
....else:
........hum "not positive" """
    ]
    
    lexer = ChorusLexer()
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n--- Test Case {i} ---")
        print("Source:")
        print(test_case)
        print("\nTokens:")
        
        try:
            tokens = lexer.lex(test_case)
            for token in tokens:
                if token.type not in ('NEWLINE', 'EOF'):
                    print(f"  {token.type:12} {repr(token.value):20} (line {token.line})")
        except Exception as e:
            print(f"  ERROR: {e}")

def test_parser():
    """Test the parser with various inputs"""
    print("\n=== Testing Parser ===")
    
    test_cases = [
        # Simple voice
        """....voice main():
........hum "Hello World!"
........echo 0""",
        
        # Voice with parameters
        """....voice greet(name string):
........hum "Hello, " + name + "!"
........echo name""",
        
        # Cell with metadata
        """....cell TestCell:
........version "1.0"
........temperament "Friendly"
........author "Chorus Team" """,
        
        # Complex program
        """....cell MyProgram:
........version "1.0"

....voice main():
........name := "World"
........greet(name)
........echo 0

....voice greet(name string):
........if name == "":
............hum "Hello, stranger!"
........else:
............hum "Hello, " + name + "!"
"""
    ]
    
    lexer = ChorusLexer()
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n--- Parser Test Case {i} ---")
        print("Source:")
        print(test_case)
        print("\nAST:")
        
        try:
            tokens = lexer.lex(test_case)
            parser = ChorusParser(tokens)
            ast = parser.parse()
            print_ast(ast, indent=1)
        except Exception as e:
            print(f"  ERROR: {e}")

def test_files():
    """Test parsing actual Chorus files"""
    print("\n=== Testing File Parsing ===")
    
    base_dir = Path(__file__).parent.parent
    test_files = [
        base_dir / "examples" / "hello.chorus",
        base_dir / "hive" / "Hive.chorus"
    ]
    
    for filepath in test_files:
        if filepath.exists():
            print(f"\n--- Testing {filepath.name} ---")
            try:
                ast = parse_file(str(filepath))
                print("[OK] Parsed successfully")
                print("AST structure:")
                print_ast(ast, indent=1)
                
                # Test JSON serialization
                ast_dict = ast_to_dict(ast)
                json_str = json.dumps(ast_dict, indent=2)
                print(f"[OK] JSON serialization successful ({len(json_str)} chars)")
                
            except Exception as e:
                print(f"[ERROR] Error: {e}")
        else:
            print(f"[WARN] File not found: {filepath}")

def test_round_trip():
    """Test that we can parse and serialize consistently"""
    print("\n=== Testing Round-trip Consistency ===")
    
    test_program = """....cell TestProgram:
........version "1.0"
........temperament "Test"

....voice main():
........hum "Starting test..."
........result := calculate(5, 3)
........hum "Result: " + result
........echo 0

....voice calculate(a int, b int):
........if a > b:
............echo a + b
........else:
............echo a * b
"""
    
    try:
        # Parse the program
        lexer = ChorusLexer()
        tokens = lexer.lex(test_program)
        parser = ChorusParser(tokens)
        ast = parser.parse()
        
        # Convert to dict and back to JSON
        ast_dict = ast_to_dict(ast)
        json_str = json.dumps(ast_dict, indent=2)
        
        # Parse JSON back
        parsed_dict = json.loads(json_str)
        
        print("[OK] Round-trip test successful")
        print(f"  Original program: {len(test_program)} chars")
        print(f"  JSON AST: {len(json_str)} chars")
        print(f"  AST nodes: {len(ast.nodes)}")
        
        # Show a sample of the JSON
        print("\nSample JSON structure:")
        print(json_str[:500] + "..." if len(json_str) > 500 else json_str)
        
    except Exception as e:
        print(f"[ERROR] Round-trip test failed: {e}")

def run_tool_tests():
    """Test the command-line tools"""
    print("\n=== Testing Command-line Tools ===")
    
    base_dir = Path(__file__).parent.parent
    hello_file = base_dir / "examples" / "hello.chorus"
    
    if not hello_file.exists():
        print("⚠ hello.chorus not found, skipping tool tests")
        return
    
    tools_dir = Path(__file__).parent
    lexer_tool = tools_dir / "lexer.py"
    parser_tool = tools_dir / "parser.py"
    
    # Test lexer tool
    print("\n--- Testing lexer.py ---")
    try:
        result = subprocess.run([
            sys.executable, str(lexer_tool), "tokens", str(hello_file)
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print("[OK] Lexer tool works")
            print(f"  Output lines: {len(result.stdout.splitlines())}")
        else:
            print(f"[ERROR] Lexer tool failed: {result.stderr}")
    except Exception as e:
        print(f"[ERROR] Lexer tool error: {e}")
    
    # Test parser tool
    print("\n--- Testing parser.py ---")
    try:
        result = subprocess.run([
            sys.executable, str(parser_tool), "ast", str(hello_file)
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print("[OK] Parser tool works")
            print(f"  Output lines: {len(result.stdout.splitlines())}")
        else:
            print(f"[ERROR] Parser tool failed: {result.stderr}")
    except Exception as e:
        print(f"[ERROR] Parser tool error: {e}")

def main():
    """Run all tests"""
    print("Chorus Language Parser Test Suite")
    print("=" * 50)
    
    try:
        test_lexer()
        test_parser()
        test_files()
        test_round_trip()
        run_tool_tests()
        
        print("\n" + "=" * 50)
        print("Test suite completed!")
        
    except KeyboardInterrupt:
        print("\nTest suite interrupted by user")
    except Exception as e:
        print(f"\nUnexpected error in test suite: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())