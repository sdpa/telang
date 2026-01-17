"""
Parser for తెనుగు (Telugu) Programming Language.
Implements recursive descent parsing to build AST from tokens.
"""

from typing import List, Optional
from src.lexer import Token, TokenType
from src.ast_nodes import *


class ParseError(Exception):
    """Exception raised for parsing errors."""
    pass


class Parser:
    """
    Recursive descent parser for Telugu.
    Converts token stream into Abstract Syntax Tree.
    """
    
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
    
    def error(self, message: str):
        """Raise a parse error with Telugu message."""
        current = self.current()
        raise ParseError(
            f"పార్సర్ దోషం ({current.line}:{current.column}): {message}"
        )
    
    def current(self) -> Token:
        """Get current token without consuming."""
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return self.tokens[-1]  # EOF
    
    def peek(self, offset: int = 1) -> Token:
        """Peek at a future token."""
        pos = self.pos + offset
        if pos < len(self.tokens):
            return self.tokens[pos]
        return self.tokens[-1]  # EOF
    
    def advance(self) -> Token:
        """Consume and return current token."""
        token = self.current()
        if self.pos < len(self.tokens) - 1:
            self.pos += 1
        return token
    
    def expect(self, token_type: TokenType) -> Token:
        """Consume a token of expected type or raise error."""
        token = self.current()
        if token.type != token_type:
            self.error(
                f"ఆశించినది {token_type}, కానీ వచ్చినది {token.type}"
            )
        return self.advance()
    
    def match(self, *token_types: TokenType) -> bool:
        """Check if current token matches any of the given types."""
        return self.current().type in token_types
    
    def parse(self) -> Program:
        """Parse the entire program."""
        statements = []
        
        while not self.match(TokenType.EOF):
            stmt = self.parse_statement()
            if stmt:
                statements.append(stmt)
        
        return Program(statements=statements)
    
    def parse_statement(self) -> Optional[ASTNode]:
        """Parse a single statement."""
        
        # Function definition
        if self.match(TokenType.FUNCTION):
            return self.parse_function_def()
        
        # Variable declaration
        if self.match(TokenType.IDHIGO):
            return self.parse_variable_declaration()
        
        # Conditional
        if self.match(TokenType.OKAVELA):
            return self.parse_conditional()
        
        # Expression statement (might be followed by ఇచ్చేయి for postfix return)
        expr = self.parse_expression()
        
        # Check for postfix return: value ఇచ్చేయి
        if self.match(TokenType.ICHEYI):
            self.advance()  # consume ఇచ్చేయి
            return ReturnStatement(value=expr)
        
        return expr
    
    def parse_function_def(self) -> FunctionDef:
        """
        Parse function definition:
        ఫంక్షన్ name(param1, param2) { statements }
        """
        start_token = self.advance()  # consume 'ఫంక్షన్'
        
        # Function name
        name_token = self.expect(TokenType.IDENTIFIER)
        name = name_token.value
        
        # Parameters
        self.expect(TokenType.LPAREN)
        params = []
        
        if not self.match(TokenType.RPAREN):
            params.append(self.expect(TokenType.IDENTIFIER).value)
            
            while self.match(TokenType.COMMA):
                self.advance()  # consume comma
                params.append(self.expect(TokenType.IDENTIFIER).value)
        
        self.expect(TokenType.RPAREN)
        
        # Body
        self.expect(TokenType.LBRACE)
        body = []
        
        while not self.match(TokenType.RBRACE):
            if self.match(TokenType.EOF):
                self.error("ఆశించిన '}' దొరకలేదు")
            stmt = self.parse_statement()
            if stmt:
                body.append(stmt)
        
        self.expect(TokenType.RBRACE)
        
        return FunctionDef(
            name=name,
            params=params,
            body=body
        )
    
    def parse_variable_declaration(self) -> VariableDeclaration:
        """
        Parse variable declaration:
        ఇదిగో name = expression
        """
        start_token = self.advance()  # consume 'ఇదిగో'
        
        name_token = self.expect(TokenType.IDENTIFIER)
        name = name_token.value
        
        self.expect(TokenType.ASSIGN)
        
        value = self.parse_expression()
        
        return VariableDeclaration(
            name=name,
            value=value
        )
    
    

    def parse_conditional(self) -> Conditional:
        """
        Parse conditional with else-if support:
        ఒకవేళ (condition) { then_body } లేదంటే (condition2) { elif_body } లేకపోతే { else_body }
        """
        start_token = self.advance()  # consume 'ఒకవేళ'
        
        # Require parentheses around condition (JavaScript-style)
        self.expect(TokenType.LPAREN)
        condition = self.parse_expression()
        self.expect(TokenType.RPAREN)
        
        self.expect(TokenType.LBRACE)
        then_body = []
        
        while not self.match(TokenType.RBRACE):
            if self.match(TokenType.EOF):
                self.error("ఆశించిన '}' దొరకలేదు")
            stmt = self.parse_statement()
            if stmt:
                then_body.append(stmt)
        
        self.expect(TokenType.RBRACE)
        
        # Handle else-if (లేదంటే) and else (లేకపోతే)
        else_body = None
        
        # Check for else-if chains
        while self.match(TokenType.LEDANTE):
            self.advance()  # consume 'లేదంటే'
            
            # Parse else-if condition
            self.expect(TokenType.LPAREN)
            elif_condition = self.parse_expression()
            self.expect(TokenType.RPAREN)
            
            self.expect(TokenType.LBRACE)
            elif_body = []
            
            while not self.match(TokenType.RBRACE):
                if self.match(TokenType.EOF):
                    self.error("ఆశించిన '}' దొరకలేదు")
                stmt = self.parse_statement()
                if stmt:
                    elif_body.append(stmt)
            
            self.expect(TokenType.RBRACE)
            
            # Create nested conditional for else-if
            # This transforms: if A {} else if B {} else if C {} else {}
            # Into: if A {} else { if B {} else { if C {} else {} } }
            elif_conditional = Conditional(
                condition=elif_condition,
                then_body=elif_body,
                else_body=None  # Will be filled by next iteration or final else
            )
            
            # If we already have an else_body, it means we're chaining
            # We need to update the deepest else_body
            if else_body is None:
                else_body = [elif_conditional]
            else:
                # Find the deepest conditional and set its else_body
                current = else_body[0]
                while isinstance(current, Conditional) and current.else_body:
                    current = current.else_body[0]
                current.else_body = [elif_conditional]
        
        # Optional final else branch
        if self.match(TokenType.LEKAPOTHEY):
            self.advance()
            self.expect(TokenType.LBRACE)
            final_else_body = []
            
            while not self.match(TokenType.RBRACE):
                if self.match(TokenType.EOF):
                    self.error("ఆశించిన '}' దొరకలేదు")
                stmt = self.parse_statement()
                if stmt:
                    final_else_body.append(stmt)
            
            self.expect(TokenType.RBRACE)
            
            # Attach final else to the deepest elif or main if
            if else_body is None:
                else_body = final_else_body
            else:
                # Find deepest conditional
                current = else_body[0]
                while isinstance(current, Conditional) and current.else_body:
                    current = current.else_body[0]
                current.else_body = final_else_body
        
        return Conditional(
            condition=condition,
            then_body=then_body,
            else_body=else_body
        )
    
    def parse_expression(self) -> ASTNode:
        """Parse an expression."""
        return self.parse_logical_or()
    
    def parse_logical_or(self) -> ASTNode:
        """Parse logical OR: expr లేదా expr."""
        left = self.parse_logical_and()
        
        while self.match(TokenType.LEDA):
            op_token = self.advance()
            right = self.parse_logical_and()
            left = BinaryOp(
                operator="లేదా",
                left=left,
                right=right
            )
        
        return left
    
    def parse_logical_and(self) -> ASTNode:
        """Parse logical AND: expr మరియు expr."""
        left = self.parse_equality()
        
        while self.match(TokenType.MARIYU):
            op_token = self.advance()
            right = self.parse_equality()
            left = BinaryOp(
                operator="మరియు",
                left=left,
                right=right
            )
        
        return left
    
    def parse_equality(self) -> ASTNode:
        """Parse equality: expr == expr, expr != expr."""
        left = self.parse_comparison()
        
        while self.match(TokenType.EQUALS, TokenType.NOT_EQUALS):
            op_token = self.advance()
            right = self.parse_comparison()
            left = BinaryOp(
                operator=op_token.value,
                left=left,
                right=right
            )
        
        return left
    
    def parse_comparison(self) -> ASTNode:
        """Parse comparison: <, >, <=, >=."""
        left = self.parse_addition()
        
        while self.match(
            TokenType.LESS_THAN,
            TokenType.GREATER_THAN,
            TokenType.LESS_EQUAL,
            TokenType.GREATER_EQUAL
        ):
            op_token = self.advance()
            right = self.parse_addition()
            left = BinaryOp(
                operator=op_token.value,
                left=left,
                right=right
            )
        
        return left
    
    def parse_addition(self) -> ASTNode:
        """Parse addition and subtraction."""
        left = self.parse_multiplication()
        
        while self.match(TokenType.PLUS, TokenType.MINUS):
            op_token = self.advance()
            right = self.parse_multiplication()
            left = BinaryOp(
                operator=op_token.value,
                left=left,
                right=right
            )
        
        return left
    
    def parse_multiplication(self) -> ASTNode:
        """Parse multiplication, division, and modulo."""
        left = self.parse_unary()
        
        while self.match(TokenType.MULTIPLY, TokenType.DIVIDE, TokenType.MODULO):
            op_token = self.advance()
            right = self.parse_unary()
            left = BinaryOp(
                operator=op_token.value,
                left=left,
                right=right
            )
        
        return left
    
    def parse_unary(self) -> ASTNode:
        """Parse unary operations: -expr, కాదు expr."""
        if self.match(TokenType.MINUS, TokenType.KAADU):
            op_token = self.advance()
            operand = self.parse_unary()
            return UnaryOp(
                operator=op_token.value if op_token.type == TokenType.MINUS else "కాదు",
                operand=operand
            )
        
        return self.parse_primary()
    
    def parse_primary(self) -> ASTNode:
        """Parse primary expressions: literals, identifiers, function calls."""
        
        # Numbers
        if self.match(TokenType.NUMBER):
            token = self.advance()
            return NumberLiteral(
                value=token.value
            )
        
        # Strings
        if self.match(TokenType.STRING):
            token = self.advance()
            return StringLiteral(
                value=token.value
            )
        
        # Booleans
        if self.match(TokenType.SATYAM):
            token = self.advance()
            return BooleanLiteral(
                value=True
            )
        
        if self.match(TokenType.ABADAM):
            token = self.advance()
            return BooleanLiteral(
                value=False
            )
        
        # Lists
        if self.match(TokenType.LBRACKET):
            return self.parse_list()
        
        # Parenthesized expressions
        if self.match(TokenType.LPAREN):
            self.advance()
            expr = self.parse_expression()
            self.expect(TokenType.RPAREN)
            return expr
        
        # Identifiers and function calls
        if self.match(TokenType.IDENTIFIER):
            name_token = self.advance()
            name = name_token.value
            
            # Check for function call
            if self.match(TokenType.LPAREN):
                return self.parse_function_call(name, name_token)
            
            # Just an identifier
            return Identifier(
                name=name
            )
        
        # Print statement (built-in function)
        if self.match(TokenType.MUDRINCHU):
            return self.parse_print_statement()
        
        self.error(f"అనుకోని చిహ్నం: {self.current().type}")
    
    def parse_list(self) -> ListLiteral:
        """Parse list literal: [expr1, expr2, ...]."""
        start_token = self.advance()  # consume '['
        
        elements = []
        
        if not self.match(TokenType.RBRACKET):
            elements.append(self.parse_expression())
            
            while self.match(TokenType.COMMA):
                self.advance()  # consume comma
                if self.match(TokenType.RBRACKET):
                    break
                elements.append(self.parse_expression())
        
        self.expect(TokenType.RBRACKET)
        
        return ListLiteral(
            elements=elements
        )
    
    def parse_function_call(self, name: str, name_token: Token) -> FunctionCall:
        """Parse function call: name(arg1, arg2, ...)."""
        self.expect(TokenType.LPAREN)
        
        arguments = []
        
        if not self.match(TokenType.RPAREN):
            arguments.append(self.parse_expression())
            
            while self.match(TokenType.COMMA):
                self.advance()  # consume comma
                if self.match(TokenType.RPAREN):
                    break
                arguments.append(self.parse_expression())
        
        self.expect(TokenType.RPAREN)
        
        return FunctionCall(
            name=name,
            arguments=arguments
        )
    
    def parse_print_statement(self) -> PrintStatement:
        """Parse print statement: ముద్రించు(value)."""
        start_token = self.advance()  # consume 'ముద్రించు'
        
        self.expect(TokenType.LPAREN)
        value = self.parse_expression()
        self.expect(TokenType.RPAREN)
        
        return PrintStatement(
            value=value
        )


def parse(tokens: List[Token]) -> Program:
    """Convenience function to parse tokens into AST."""
    parser = Parser(tokens)
    return parser.parse()
