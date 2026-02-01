#!/usr/bin/env python3
"""
tools/parser.py - Chorus Parser (Phase 1.5)

Recursive descent parser that converts tokens into AST nodes.
"""

import sys
import json
from typing import List, Optional, Union
from dataclasses import asdict

from lexer import Token, ChorusLexer
from grammar import *

class ParseError(Exception):
    def __init__(self, message: str, token: Optional[Token] = None):
        self.message = message
        self.token = token
        super().__init__(self.format_message())
    
    def format_message(self) -> str:
        if self.token:
            return f"Parse error at line {self.token.line}, col {self.token.col}: {self.message}"
        return f"Parse error: {self.message}"

class ChorusParser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
        self.current_token = tokens[0] if tokens else None
    
    def advance(self) -> Token:
        """Move to the next token"""
        if self.pos < len(self.tokens) - 1:
            self.pos += 1
            self.current_token = self.tokens[self.pos]
        return self.current_token
    
    def peek(self, offset: int = 1) -> Optional[Token]:
        """Look ahead at future tokens"""
        peek_pos = self.pos + offset
        if peek_pos < len(self.tokens):
            return self.tokens[peek_pos]
        return None
    
    def match(self, *token_types: str) -> bool:
        """Check if current token matches any of the given types"""
        if self.current_token and self.current_token.type in token_types:
            return True
        return False
    
    def consume(self, token_type: str, message: str = None) -> Token:
        """Consume a token of the expected type or raise error"""
        if not self.current_token:
            raise ParseError(message or f"Expected {token_type} but reached end of input")
        
        if self.current_token.type != token_type:
            expected_msg = message or f"Expected {token_type}"
            raise ParseError(expected_msg, self.current_token)
        
        token = self.current_token
        self.advance()
        return token
    
    def skip_newlines(self):
        """Skip over NEWLINE tokens"""
        while self.match('NEWLINE'):
            self.advance()
    
    def parse(self) -> Program:
        """Parse the token stream into an AST"""
        nodes = []
        self.skip_newlines()
        
        while self.current_token and not self.match('EOF'):
            if self.match('NEWLINE'):
                self.advance()
                continue
            
            stmt = self.parse_statement()
            if stmt:
                nodes.append(stmt)
            
            self.skip_newlines()
        
        return Program(nodes=nodes)
    
    def parse_statement(self) -> Optional[Statement]:
        """Parse a statement"""
        if self.match('STAVE'):
            return self.parse_stave_decl()
        if self.match('VOICE'):
            return self.parse_voice_decl()
        elif self.match('CELL'):
            return self.parse_cell_decl()
        elif self.match('IMPORT'):
            return self.parse_import_stmt()
        elif self.match('HUM'):
            return self.parse_hum_stmt()
        elif self.match('ECHO'):
            return self.parse_echo_stmt()
        elif self.match('WEAVE'):
            return self.parse_weave_stmt()
        elif self.match('IF'):
            return self.parse_if_stmt()
        elif self.match('RECUR'):
            return self.parse_recur_stmt()
        elif self.match('IDENT'):
            # Could be assignment or function call
            return self.parse_ident_stmt()
        else:
            if self.current_token:
                raise ParseError(f"Unexpected token '{self.current_token.type}'", self.current_token)
            return None
    
    def parse_voice_decl(self) -> VoiceDecl:
        """Parse voice declaration"""
        self.consume('VOICE')
        name_token = self.consume('IDENT')
        self.consume('LPAREN')
        
        params = []
        if not self.match('RPAREN'):
            params = self.parse_param_list()
        
        self.consume('RPAREN')
        self.consume('COLON')
        self.consume('NEWLINE')
        self.consume('INDENT')
        
        body = []
        while not self.match('DEDENT', 'EOF'):
            if self.match('NEWLINE'):
                self.advance()
                continue
            stmt = self.parse_statement()
            if stmt:
                body.append(stmt)
        
        if self.match('DEDENT'):
            self.advance()
        
        return VoiceDecl(
            name=name_token.value,
            params=params,
            body=body,
            line=name_token.line,
            col=name_token.col
        )
    
    def parse_param_list(self) -> List[Param]:
        """Parse function parameter list"""
        params = []
        
        name_token = self.consume('IDENT')
        type_hint = None
        
        # Check for type hint
        if self.match('IDENT'):
            type_hint = self.current_token.value
            self.advance()
        
        params.append(Param(name=name_token.value, type_hint=type_hint))
        
        while self.match('COMMA'):
            self.advance()
            name_token = self.consume('IDENT')
            type_hint = None
            
            if self.match('IDENT'):
                type_hint = self.current_token.value
                self.advance()
            
            params.append(Param(name=name_token.value, type_hint=type_hint))
        
        return params

    def parse_stave_decl(self) -> StaveDecl:
        """Parse stave declaration grouping voices"""
        self.consume('STAVE')
        name = 'default'
        meta = ''

        # optional braced name
        if self.match('LBRACE'):
            self.consume('LBRACE')
            if self.match('IDENT'):
                name_tok = self.consume('IDENT')
                name = name_tok.value
            self.consume('RBRACE')

        # optional inline comment as meta
        if self.match('COMMENT'):
            comment_tok = self.consume('COMMENT')
            meta = comment_tok.value

        # Stave body expects NEWLINE + INDENT
        if self.match('COLON'):
            # legacy style: stave: then indented block
            self.consume('COLON')
            self.consume('NEWLINE')
            self.consume('INDENT')
        elif self.match('NEWLINE'):
            self.consume('NEWLINE')
            if self.match('INDENT'):
                self.consume('INDENT')

        voices = []
        if self.match('INDENT'):
            # Indented block style
            while not self.match('DEDENT', 'EOF'):
                if self.match('NEWLINE'):
                    self.advance()
                    continue
                if self.match('VOICE'):
                    v = self.parse_voice_decl()
                    voices.append(v)
                else:
                    # skip unknown statements for now
                    self.advance()

            if self.match('DEDENT'):
                self.advance()
        else:
            # Non-indented style: collect until next STAVE or EOF
            while self.current_token and not self.match('STAVE', 'EOF'):
                if self.match('NEWLINE'):
                    self.advance()
                    continue
                if self.match('VOICE'):
                    v = self.parse_voice_decl()
                    voices.append(v)
                else:
                    # Skip tokens until we find voice or stave
                    self.advance()

        return StaveDecl(name=name, meta=meta, voices=voices)
    
    def parse_cell_decl(self) -> CellDecl:
        """Parse cell declaration"""
        self.consume('CELL')
        name_token = self.consume('IDENT')
        self.consume('COLON')
        self.consume('NEWLINE')
        self.consume('INDENT')
        
        metadata = []
        while not self.match('DEDENT', 'EOF'):
            if self.match('NEWLINE'):
                self.advance()
                continue
            
            # Handle metadata keys (can be IDENT, VERSION, TEMPERAMENT, IGNITE, etc.)
            if self.match('IDENT', 'VERSION', 'TEMPERAMENT', 'IGNITE'):
                key_token = self.current_token
                self.advance()
            else:
                raise ParseError(f"Expected metadata key, got {self.current_token.type}", self.current_token)
            
            value_token = self.consume('STRING')
            self.skip_newlines()
            
            metadata.append(MetaStmt(
                key=key_token.value,
                value=value_token.value,
                line=key_token.line,
                col=key_token.col
            ))
        
        if self.match('DEDENT'):
            self.advance()
        
        return CellDecl(
            name=name_token.value,
            metadata=metadata,
            line=name_token.line,
            col=name_token.col
        )
    
    def parse_import_stmt(self) -> ImportStmt:
        """Parse import statement"""
        import_token = self.consume('IMPORT')
        path_token = self.consume('STRING')
        self.skip_newlines()
        
        return ImportStmt(
            path=path_token.value,
            line=import_token.line,
            col=import_token.col
        )
    
    def parse_hum_stmt(self) -> HumStmt:
        """Parse hum statement"""
        hum_token = self.consume('HUM')
        expr = self.parse_expression()
        self.skip_newlines()
        
        return HumStmt(
            expr=expr,
            line=hum_token.line,
            col=hum_token.col
        )
    
    def parse_echo_stmt(self) -> EchoStmt:
        """Parse echo statement"""
        echo_token = self.consume('ECHO')
        expr = self.parse_expression()
        self.skip_newlines()
        
        return EchoStmt(
            expr=expr,
            line=echo_token.line,
            col=echo_token.col
        )
    
    def parse_weave_stmt(self) -> WeaveStmt:
        """Parse weave statement"""
        weave_token = self.consume('WEAVE')
        targets = []
        
        targets.append(self.parse_expression())
        
        while self.match('COMMA'):
            self.advance()
            targets.append(self.parse_expression())
        
        self.skip_newlines()
        
        return WeaveStmt(
            targets=targets,
            line=weave_token.line,
            col=weave_token.col
        )
    
    def parse_ident_stmt(self) -> Union[AssignStmt, CallStmt]:
        """Parse identifier-based statement (assignment or call)"""
        ident_token = self.consume('IDENT')
        
        if self.match('ASSIGN'):
            # Assignment statement
            self.advance()
            value = self.parse_expression()
            self.skip_newlines()
            
            return AssignStmt(
                target=ident_token.value,
                value=value,
                line=ident_token.line,
                col=ident_token.col
            )
        elif self.match('LPAREN'):
            # Function call statement
            self.advance()
            args = []
            
            if not self.match('RPAREN'):
                args.append(self.parse_expression())
                while self.match('COMMA'):
                    self.advance()
                    args.append(self.parse_expression())
            
            self.consume('RPAREN')
            self.skip_newlines()
            
            return CallStmt(
                callee=ident_token.value,
                args=args,
                line=ident_token.line,
                col=ident_token.col
            )
        else:
            raise ParseError(f"Expected assignment or function call after identifier", ident_token)
    
    def parse_if_stmt(self) -> IfStmt:
        """Parse if statement"""
        if_token = self.consume('IF')
        condition = self.parse_expression()
        self.consume('COLON')
        self.consume('NEWLINE')
        self.consume('INDENT')
        
        body = []
        while not self.match('DEDENT', 'EOF'):
            if self.match('NEWLINE'):
                self.advance()
                continue
            stmt = self.parse_statement()
            if stmt:
                body.append(stmt)
        
        if self.match('DEDENT'):
            self.advance()
        
        else_body = []
        if self.match('ELSE'):
            self.advance()
            self.consume('COLON')
            self.consume('NEWLINE')
            self.consume('INDENT')
            
            while not self.match('DEDENT', 'EOF'):
                if self.match('NEWLINE'):
                    self.advance()
                    continue
                stmt = self.parse_statement()
                if stmt:
                    else_body.append(stmt)
            
            if self.match('DEDENT'):
                self.advance()
        
        return IfStmt(
            condition=condition,
            body=body,
            else_body=else_body,
            line=if_token.line,
            col=if_token.col
        )
    
    def parse_recur_stmt(self) -> RecurStmt:
        """Parse recur statement"""
        recur_token = self.consume('RECUR')
        condition = self.parse_expression()
        self.consume('COLON')
        self.consume('NEWLINE')
        self.consume('INDENT')
        
        body = []
        while not self.match('DEDENT', 'EOF'):
            if self.match('NEWLINE'):
                self.advance()
                continue
            stmt = self.parse_statement()
            if stmt:
                body.append(stmt)
        
        if self.match('DEDENT'):
            self.advance()
        
        return RecurStmt(
            condition=condition,
            body=body,
            line=recur_token.line,
            col=recur_token.col
        )
    
    def parse_expression(self) -> Expression:
        """Parse expression with operator precedence"""
        return self.parse_logical_or()
    
    def parse_logical_or(self) -> Expression:
        """Parse logical OR expression"""
        expr = self.parse_logical_and()
        
        while self.match('IDENT') and self.current_token.value == 'or':
            op_token = self.current_token
            self.advance()
            right = self.parse_logical_and()
            expr = BinaryOp(left=expr, op=op_token.value, right=right)
        
        return expr
    
    def parse_logical_and(self) -> Expression:
        """Parse logical AND expression"""
        expr = self.parse_equality()
        
        while self.match('IDENT') and self.current_token.value == 'and':
            op_token = self.current_token
            self.advance()
            right = self.parse_equality()
            expr = BinaryOp(left=expr, op=op_token.value, right=right)
        
        return expr
    
    def parse_equality(self) -> Expression:
        """Parse equality expression"""
        expr = self.parse_comparison()
        
        while self.match('EQ', 'NE'):
            op_token = self.current_token
            self.advance()
            right = self.parse_comparison()
            expr = BinaryOp(left=expr, op=op_token.value, right=right)
        
        return expr
    
    def parse_comparison(self) -> Expression:
        """Parse comparison expression"""
        expr = self.parse_term()
        
        while self.match('LT', 'GT', 'LE', 'GE'):
            op_token = self.current_token
            self.advance()
            right = self.parse_term()
            expr = BinaryOp(left=expr, op=op_token.value, right=right)
        
        return expr
    
    def parse_term(self) -> Expression:
        """Parse term (addition/subtraction)"""
        expr = self.parse_factor()
        
        while self.match('PLUS', 'MINUS'):
            op_token = self.current_token
            self.advance()
            right = self.parse_factor()
            expr = BinaryOp(left=expr, op=op_token.value, right=right)
        
        return expr
    
    def parse_factor(self) -> Expression:
        """Parse factor (multiplication/division)"""
        expr = self.parse_unary()
        
        while self.match('MULT', 'DIV'):
            op_token = self.current_token
            self.advance()
            right = self.parse_unary()
            expr = BinaryOp(left=expr, op=op_token.value, right=right)
        
        return expr
    
    def parse_unary(self) -> Expression:
        """Parse unary expression"""
        if self.match('PLUS', 'MINUS') or (self.match('IDENT') and self.current_token.value == 'not'):
            op_token = self.current_token
            self.advance()
            operand = self.parse_unary()
            return UnaryOp(op=op_token.value, operand=operand)
        
        return self.parse_primary()
    
    def parse_primary(self) -> Expression:
        """Parse primary expression"""
        if self.match('STRING'):
            token = self.current_token
            self.advance()
            return Literal(value=token.value, line=token.line, col=token.col)
        
        if self.match('NUMBER'):
            token = self.current_token
            self.advance()
            # Convert to appropriate numeric type
            value = float(token.value) if '.' in token.value else int(token.value)
            return Literal(value=value, line=token.line, col=token.col)
        
        if self.match('IDENT'):
            token = self.current_token
            self.advance()
            
            # Check for function call
            if self.match('LPAREN'):
                self.advance()
                args = []
                
                if not self.match('RPAREN'):
                    args.append(self.parse_expression())
                    while self.match('COMMA'):
                        self.advance()
                        args.append(self.parse_expression())
                
                self.consume('RPAREN')
                return CallExpr(callee=token.value, args=args, line=token.line, col=token.col)
            else:
                return Identifier(name=token.value, line=token.line, col=token.col)
        
        if self.match('LBRACKET'):
            # List literal
            bracket_token = self.current_token
            self.advance()
            elements = []
            
            if not self.match('RBRACKET'):
                elements.append(self.parse_expression())
                while self.match('COMMA'):
                    self.advance()
                    elements.append(self.parse_expression())
            
            self.consume('RBRACKET')
            return ListExpr(elements=elements, line=bracket_token.line, col=bracket_token.col)
        
        if self.match('LPAREN'):
            self.advance()
            expr = self.parse_expression()
            self.consume('RPAREN')
            return expr
        
        if self.current_token:
            raise ParseError(f"Unexpected token '{self.current_token.type}'", self.current_token)
        else:
            raise ParseError("Unexpected end of input")

def parse_file(filepath: str) -> Program:
    """Parse a Chorus file and return the AST"""
    with open(filepath, 'r', encoding='utf-8') as f:
        source = f.read()
    
    lexer = ChorusLexer()
    tokens = lexer.lex(source)
    
    parser = ChorusParser(tokens)
    return parser.parse()

def main(argv):
    import argparse
    
    parser = argparse.ArgumentParser(description='Chorus Language Parser')
    parser.add_argument('mode', choices=['ast', 'json', 'debug'], 
                       help='Output mode')
    parser.add_argument('path', help='Source file path')
    parser.add_argument('--out', help='Output JSON path (for json mode)')
    
    args = parser.parse_args(argv)
    
    try:
        ast = parse_file(args.path)
        
        if args.mode in ('ast', 'debug'):
            print(f"=== AST for {args.path} ===")
            print_ast(ast)
        
        if args.mode == 'json':
            output_path = args.out or (args.path + '.ast.json')
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(ast_to_dict(ast), f, indent=2)
            print(f"AST written to {output_path}")
        
        return 0
        
    except (ParseError, FileNotFoundError) as e:
        print(f"Error: {e}")
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}")
        return 1

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))