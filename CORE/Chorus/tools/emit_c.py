#!/usr/bin/env python3
"""
tools/emit_c.py - Chorus AST -> C Code Emitter (Phase 2A)

Usage:
  python tools/emit_c.py <ast.json> <output.c>

This emitter converts Chorus AST JSON into valid C code with a minimal runtime.
Supports:
- VoiceDecl (functions) -> C functions
- HumStmt -> hive_hum("string") calls
- EchoStmt -> return statements or exit calls
- WeaveStmt -> sequential function calls (concurrency placeholder)
- CallStmt -> function calls
- Basic expressions and literals
"""

import sys
import json
from pathlib import Path

def load_ast(path):
    """Load AST JSON from file"""
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def c_escape(s):
    """Escape string for C literal"""
    return s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\t', '\\t')

def emit_expression(expr):
    """Convert expression AST node to C code"""
    if expr['type'] == 'Literal':
        value = expr['value']
        if isinstance(value, str):
            return f'"{c_escape(value)}"'
        else:
            return str(value)
    elif expr['type'] == 'Identifier':
        return expr['name']
    elif expr['type'] == 'BinaryOp':
        left = emit_expression(expr['left'])
        right = emit_expression(expr['right'])
        op = expr['op']
        # For string concatenation, use hive_concat
        if op == '+':
            return f'hive_concat({left}, {right})'
        else:
            return f'({left} {op} {right})'
    elif expr['type'] == 'CallExpr':
        callee = expr['callee']
        args = [emit_expression(arg) for arg in expr.get('args', [])]
        return f'{callee}({", ".join(args)})'
    else:
        return f'/* unsupported expr: {expr["type"]} */'

def emit_statement(stmt, indent=1):
    """Convert statement AST node to C code"""
    ind = "    " * indent
    
    if stmt['type'] == 'HumStmt':
        expr_code = emit_expression(stmt['expr'])
        return f'{ind}hive_hum({expr_code});\n'
    
    elif stmt['type'] == 'EchoStmt':
        expr_code = emit_expression(stmt['expr'])
        if stmt['expr']['type'] == 'Literal' and isinstance(stmt['expr']['value'], (int, float)):
            return f'{ind}return {expr_code};\n'
        else:
            return f'{ind}hive_echo({expr_code});\n{ind}return 0;\n'
    
    elif stmt['type'] == 'WeaveStmt':
        # For now, weave is sequential execution
        code = f'{ind}/* weave: concurrent execution */\n'
        for target in stmt['targets']:
            if target['type'] == 'Identifier':
                code += f'{ind}voice_{target["name"]}();\n'
        return code
    
    elif stmt['type'] == 'CallStmt':
        callee = stmt['callee']
        args = [emit_expression(arg) for arg in stmt.get('args', [])]
        return f'{ind}voice_{callee}({", ".join(args)});\n'
    
    elif stmt['type'] == 'AssignStmt':
        target = stmt['target']
        value_code = emit_expression(stmt['value'])
        return f'{ind}const char* {target} = {value_code};\n'
    
    elif stmt['type'] == 'IfStmt':
        condition = emit_expression(stmt['condition'])
        code = f'{ind}if ({condition}) {{\n'
        for body_stmt in stmt['body']:
            code += emit_statement(body_stmt, indent + 1)
        code += f'{ind}}}'
        if stmt.get('else_body'):
            code += ' else {\n'
            for else_stmt in stmt['else_body']:
                code += emit_statement(else_stmt, indent + 1)
            code += f'{ind}}}'
        code += '\n'
        return code
    
    else:
        return f'{ind}/* unsupported stmt: {stmt["type"]} */\n'

def emit_voice(voice):
    """Convert VoiceDecl to C function"""
    name = voice['name']
    params = voice.get('params', [])
    body = voice.get('body', [])
    
    # Generate parameter list
    param_list = []
    for param in params:
        if isinstance(param, dict):
            param_type = param.get('type_hint', param.get('type', 'void*'))
            param_name = param.get('name', 'param')
        else:
            # Handle simple parameter format
            param_type = 'void*'
            param_name = str(param)
        
        # Map Chorus types to C types
        if param_type == 'string':
            param_type = 'const char*'
        elif param_type == 'int':
            param_type = 'int'
        elif param_type == 'float':
            param_type = 'double'
        param_list.append(f'{param_type} {param_name}')
    
    params_str = ', '.join(param_list) if param_list else 'void'
    
    # Generate function
    code = f'int voice_{name}({params_str}) {{\n'
    
    for stmt in body:
        code += emit_statement(stmt)
    
    # Ensure function returns
    if not any(stmt.get('type') == 'EchoStmt' for stmt in body):
        code += '    return 0;\n'
    
    code += '}\n\n'
    return code

def emit_c_runtime():
    """Generate minimal C runtime functions (SML-aware, low resource)"""
    return '''#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

/* SML safety macro - ensures every voice runs under a validation marker */
#define SML_VALIDATE() /* ⟦Σ: VALIDATED⟧ */ (void)0

#define MAX_VOICES 8
#define MAX_STAVES 8

/* Chorus Runtime Functions */
void hive_hum(const char* message) {
    printf("%s\\n", message);
}

void hive_echo(const char* message) {
    printf("%s\\n", message);
}

const char* hive_concat(const char* a, const char* b) {
    static char buffer[1024];
    snprintf(buffer, sizeof(buffer), "%s%s", a, b);
    return buffer;
}

const char* int_to_string(int value) {
    static char buffer[32];
    snprintf(buffer, sizeof(buffer), "%d", value);
    return buffer;
}

/* Minimal stave runtime: portrait for old CPUs (sequential, low-mem) */
typedef struct {
    const char* name;
    const char* meta;
    int (*voices[MAX_VOICES])(void);
    int voice_count;
    int priority; /* higher runs first */
} chorus_stave_t;

void play_stave(const chorus_stave_t* stave) {
    if (!stave) return;
    for (int i = 0; i < stave->voice_count && i < MAX_VOICES; ++i) {
        SML_VALIDATE();
        if (stave->voices[i]) stave->voices[i]();
    }
}

void run_staves(chorus_stave_t* staves, int count) {
    /* simple in-place selection sort by priority desc */
    for (int i = 0; i < count - 1; ++i) {
        int best = i;
        for (int j = i + 1; j < count; ++j) {
            if (staves[j].priority > staves[best].priority) best = j;
        }
        if (best != i) {
            chorus_stave_t tmp = staves[i]; staves[i] = staves[best]; staves[best] = tmp;
        }
    }
    for (int i = 0; i < count; ++i) {
        play_stave(&staves[i]);
    }
}

/* Chorus Compiler API */
const char* compiler_compile_buffer(const char* src) {
    static char result[4096];
    snprintf(result, sizeof(result), "Compiled: %d chars", (int)strlen(src));
    return result;
}

/* Generated Chorus Functions */
'''

def emit_main_function(ast):
    """Generate main() function that calls voice_main or first voice"""
    voices = []
    for node in ast.get('nodes', []):
        if node['type'] == 'VoiceDecl':
            voices.append(node['name'])
    
    main_voice = 'main' if 'main' in voices else (voices[0] if voices else None)
    
    if main_voice:
        return f'''int main(int argc, char* argv[]) {{
    return voice_{main_voice}();
}}
'''
    else:
        return '''int main(int argc, char* argv[]) {
    printf("No voices found to execute\\n");
    return 1;
}
'''

def emit_c_code(ast):
    """Convert entire AST to C code with stave support"""
    code = emit_c_runtime()

    # Collect all voice names for forward declarations (including staves)
    voices = set()
    staves = []
    for node in ast.get('nodes', []):
        if node['type'] == 'VoiceDecl':
            voices.add(node['name'])
        elif node['type'] == 'StaveDecl':
            staves.append(node)
            for v in node.get('voices', []):
                if v.get('type') == 'VoiceDecl':
                    voices.add(v['name'])

    # Add forward declarations
    if voices:
        code += '/* Forward Declarations */\n'
        for voice_name in sorted(list(voices)):
            code += f'int voice_{voice_name}(void);\n'
        code += '\n'

    # Emit all voice functions (top-level and within staves)
    for node in ast.get('nodes', []):
        if node['type'] == 'VoiceDecl':
            code += emit_voice(node)
        elif node['type'] == 'StaveDecl':
            for v in node.get('voices', []):
                if v.get('type') == 'VoiceDecl':
                    code += emit_voice(v)
        elif node['type'] == 'CellDecl':
            # Cell metadata as comments
            code += f'/* Cell: {node["name"]} */\n'
            for meta in node.get('metadata', []):
                code += f'/* {meta["key"]}: {meta["value"]} */\n'
            code += '\n'

    # Emit stave table initializer
    if staves:
        code += '/* Stave table and initializer */\n'
        code += 'static chorus_stave_t chorus_staves[MAX_STAVES];\n\n'
        code += 'void init_staves() {\n'
        for i, st in enumerate(staves):
            sname = st.get('name', f'stave_{i}')
            meta = st.get('meta', '')
            voices_in_stave = [v['name'] for v in st.get('voices', []) if v.get('type') == 'VoiceDecl']
            code += f'    /* Stave: {sname} meta: {meta} */\n'
            code += f'    chorus_staves[{i}].name = "{sname}";\n'
            code += f'    chorus_staves[{i}].meta = "{meta}";\n'
            code += f'    chorus_staves[{i}].voice_count = {len(voices_in_stave)};\n'
            for vi, vname in enumerate(voices_in_stave):
                code += f'    chorus_staves[{i}].voices[{vi}] = voice_{vname};\n'
            # fill rest with NULL
            code += f'    for (int _i = {len(voices_in_stave)}; _i < MAX_VOICES; ++_i) chorus_staves[{i}].voices[_i] = NULL;\n'
            # simple priority parse
            pr = 0
            if 'priority=high' in meta:
                pr = 10
            elif 'priority=low' in meta:
                pr = 1
            code += f'    chorus_staves[{i}].priority = {pr};\n\n'
        code += '}\n\n'
    
    # Generate main function that initializes and runs staves if any
    if staves:
        code += 'int main(int argc, char* argv[]) {\n'
        code += '    init_staves();\n'
        code += f'    run_staves(chorus_staves, {len(staves)});\n'
        code += '    return 0;\n'
        code += '}\n'
    else:
        code += emit_main_function(ast)

    return code

def main():
    if len(sys.argv) != 3:
        print("Usage: python emit_c.py <ast.json> <output.c>")
        sys.exit(1)
    
    ast_path = sys.argv[1]
    output_path = sys.argv[2]
    
    try:
        ast = load_ast(ast_path)
        c_code = emit_c_code(ast)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(c_code)
        
        print(f"C code generated: {output_path}")
        
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()