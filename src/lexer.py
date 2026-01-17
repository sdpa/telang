"""
Lexer (Tokenizer) for తెనుగు (Telugu) Programming Language
Handles Telugu Unicode characters and produces token stream.
"""

from dataclasses import dataclass
from enum import Enum, auto
from typing import List, Optional


class TokenType(Enum):
    """Token types for Telugu language."""
    
    # Keywords (Telugu) - using auto() for values
    FUNCTION = auto()            # ఫంక్షన్ - function
    OKAVELA = auto()             # ఒకవేళ - if
    LEKAPOTHEY = auto()          # లేకపోతే - else
    LEDANTE = auto()             # లేదంటే - else if
    SATYAM = auto()              # సత్యం - true
    ABADAM = auto()              # అబద్ధం - false
    ICHEYI = auto()              # ఇచ్చేయి - return
    MUDRINCHU = auto()           # ముద్రించు - print
    IDHIGO = auto()              # ఇదిగో - let/variable
    MARIYU = auto()              # మరియు - and
    LEDA = auto()                # లేదా - or
    KAADU = auto()               # కాదు - not
    
    # Literals
    NUMBER = auto()
    STRING = auto()
    IDENTIFIER = auto()
    
    # Operators
    PLUS = auto()           # +
    MINUS = auto()          # -
    MULTIPLY = auto()       # *
    DIVIDE = auto()         # /
    MODULO = auto()         # %
    
    # Comparison
    EQUALS = auto()         # ==
    NOT_EQUALS = auto()     # !=
    LESS_THAN = auto()      # <
    GREATER_THAN = auto()   # >
    LESS_EQUAL = auto()     # <=
    GREATER_EQUAL = auto()  # >=
    
    # Assignment
    ASSIGN = auto()         # =
    
    # Delimiters
    LPAREN = auto()         # (
    RPAREN = auto()         # )
    LBRACE = auto()         # {
    RBRACE = auto()         # }
    LBRACKET = auto()       # [
    RBRACKET = auto()       # ]
    COMMA = auto()          # ,
    SEMICOLON = auto()      # ;
    
    # Special
    NEWLINE = auto()
    EOF = auto()
    COMMENT = auto()



@dataclass
class Token:
    """Represents a single token in the source code."""
    type: TokenType
    value: any
    line: int
    column: int
    
    def __repr__(self):
        return f"Token({self.type}, {self.value!r}, {self.line}:{self.column})"


class LexerError(Exception):
    """Exception raised for lexical errors."""
    pass


class Lexer:
    """
    Tokenizes Telugu source code into a stream of tokens.
    Supports Telugu Unicode characters for keywords and identifiers.
    """
    
    # Telugu keyword mappings
    KEYWORDS = {
        "ఫంక్షన్": TokenType.FUNCTION,
        "ఒకవేళ": TokenType.OKAVELA,
        "లేకపోతే": TokenType.LEKAPOTHEY,
        "లేదంటే": TokenType.LEDANTE,
        "సత్యం": TokenType.SATYAM,
        "అబద్ధం": TokenType.ABADAM,
        "ఇచ్చేయి": TokenType.ICHEYI,
        "ముద్రించు": TokenType.MUDRINCHU,
        "ఇదిగో": TokenType.IDHIGO,
        "మరియు": TokenType.MARIYU,
        "లేదా": TokenType.LEDA,
        "కాదు": TokenType.KAADU,
    }
    
    def __init__(self, source: str):
        self.source = source
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens: List[Token] = []
    
    def error(self, message: str):
        """Raise a lexical error with Telugu message."""
        raise LexerError(f"లెక్సర్ దోషం ({self.line}:{self.column}): {message}")
    
    def peek(self, offset: int = 0) -> Optional[str]:
        """Peek at a character without consuming it."""
        pos = self.pos + offset
        if pos < len(self.source):
            return self.source[pos]
        return None
    
    def advance(self) -> Optional[str]:
        """Consume and return the current character."""
        if self.pos >= len(self.source):
            return None
        
        char = self.source[self.pos]
        self.pos += 1
        
        if char == '\n':
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        
        return char
    
    def skip_whitespace(self):
        """Skip whitespace characters except newlines."""
        while self.peek() and self.peek() in ' \t\r':
            self.advance()
    
    def skip_comment(self):
        """Skip single-line comments starting with //."""
        if self.peek() == '/' and self.peek(1) == '/':
            while self.peek() and self.peek() != '\n':
                self.advance()
    
    def read_number(self) -> Token:
        """Read a number literal."""
        start_line = self.line
        start_column = self.column
        num_str = ""
        
        while self.peek() and (self.peek().isdigit() or self.peek() == '.'):
            num_str += self.advance()
        
        try:
            if '.' in num_str:
                value = float(num_str)
            else:
                value = int(num_str)
        except ValueError:
            self.error(f"చెల్లని సంఖ్య: {num_str}")
        
        return Token(TokenType.NUMBER, value, start_line, start_column)
    
    def read_string(self) -> Token:
        """Read a string literal."""
        start_line = self.line
        start_column = self.column
        
        # Skip opening quote
        quote_char = self.advance()
        string_value = ""
        
        while self.peek() and self.peek() != quote_char:
            char = self.advance()
            if char == '\\':
                # Handle escape sequences
                next_char = self.advance()
                if next_char == 'n':
                    string_value += '\n'
                elif next_char == 't':
                    string_value += '\t'
                elif next_char == '\\':
                    string_value += '\\'
                elif next_char == quote_char:
                    string_value += quote_char
                else:
                    string_value += next_char
            else:
                string_value += char
        
        if not self.peek():
            self.error("అసంపూర్ణ స్ట్రింగ్")
        
        # Skip closing quote
        self.advance()
        
        return Token(TokenType.STRING, string_value, start_line, start_column)
    
    def is_telugu_char(self, char: str) -> bool:
        """Check if a character is a Telugu Unicode character."""
        if not char:
            return False
        code = ord(char)
        return  0x0C00 <= code <= 0x0C7F
    
    def read_identifier(self) -> Token:
        """Read an identifier or keyword (Telugu or English)."""
        start_line = self.line
        start_column = self.column
        identifier = ""
        
        # Identifiers can be Telugu characters or ASCII letters/underscore
        while self.peek() and (
            self.is_telugu_char(self.peek()) or 
            self.peek().isalnum() or 
            self.peek() == '_'
        ):
            identifier += self.advance()
        
        # Check if it's a keyword
        token_type = self.KEYWORDS.get(identifier, TokenType.IDENTIFIER)
        value = identifier if token_type == TokenType.IDENTIFIER else identifier
        
        return Token(token_type, value, start_line, start_column)
    
    def tokenize(self) -> List[Token]:
        """
        Tokenize the entire source code.
        Returns a list of tokens including EOF.
        """
        while self.pos < len(self.source):
            self.skip_whitespace()
            
            if self.pos >= len(self.source):
                break
            
            char = self.peek()
            
            # Skip comments
            if char == '/' and self.peek(1) == '/':
                self.skip_comment()
                continue
            
            # Numbers
            if char.isdigit():
                self.tokens.append(self.read_number())
                continue
            
            # Strings
            if char in '"\'':
                self.tokens.append(self.read_string())
                continue
            
            # Identifiers and keywords
            if self.is_telugu_char(char) or char.isalpha() or char == '_':
                self.tokens.append(self.read_identifier())
                continue
            
            # Single and double character operators
            start_line = self.line
            start_column = self.column
            
            if char == '+':
                self.advance()
                self.tokens.append(Token(TokenType.PLUS, '+', start_line, start_column))
            elif char == '-':
                self.advance()
                self.tokens.append(Token(TokenType.MINUS, '-', start_line, start_column))
            elif char == '*':
                self.advance()
                self.tokens.append(Token(TokenType.MULTIPLY, '*', start_line, start_column))
            elif char == '/':
                self.advance()
                self.tokens.append(Token(TokenType.DIVIDE, '/', start_line, start_column))
            elif char == '%':
                self.advance()
                self.tokens.append(Token(TokenType.MODULO, '%', start_line, start_column))
            elif char == '(':
                self.advance()
                self.tokens.append(Token(TokenType.LPAREN, '(', start_line, start_column))
            elif char == ')':
                self.advance()
                self.tokens.append(Token(TokenType.RPAREN, ')', start_line, start_column))
            elif char == '{':
                self.advance()
                self.tokens.append(Token(TokenType.LBRACE, '{', start_line, start_column))
            elif char == '}':
                self.advance()
                self.tokens.append(Token(TokenType.RBRACE, '}', start_line, start_column))
            elif char == '[':
                self.advance()
                self.tokens.append(Token(TokenType.LBRACKET, '[', start_line, start_column))
            elif char == ']':
                self.advance()
                self.tokens.append(Token(TokenType.RBRACKET, ']', start_line, start_column))
            elif char == ',':
                self.advance()
                self.tokens.append(Token(TokenType.COMMA, ',', start_line, start_column))
            elif char == ';':
                self.advance()
                self.tokens.append(Token(TokenType.SEMICOLON, ';', start_line, start_column))
            elif char == '=':
                self.advance()
                if self.peek() == '=':
                    self.advance()
                    self.tokens.append(Token(TokenType.EQUALS, '==', start_line, start_column))
                else:
                    self.tokens.append(Token(TokenType.ASSIGN, '=', start_line, start_column))
            elif char == '!':
                self.advance()
                if self.peek() == '=':
                    self.advance()
                    self.tokens.append(Token(TokenType.NOT_EQUALS, '!=', start_line, start_column))
                else:
                    self.error(f"చెల్లని అక్షరం: {char}")
            elif char == '<':
                self.advance()
                if self.peek() == '=':
                    self.advance()
                    self.tokens.append(Token(TokenType.LESS_EQUAL, '<=', start_line, start_column))
                else:
                    self.tokens.append(Token(TokenType.LESS_THAN, '<', start_line, start_column))
            elif char == '>':
                self.advance()
                if self.peek() == '=':
                    self.advance()
                    self.tokens.append(Token(TokenType.GREATER_EQUAL, '>=', start_line, start_column))
                else:
                    self.tokens.append(Token(TokenType.GREATER_THAN, '>', start_line, start_column))
            elif char == '\n':
                self.advance()
                # Optionally track newlines for statement separation
                # self.tokens.append(Token(TokenType.NEWLINE, '\n', start_line, start_column))
            else:
                self.error(f"చెల్లని అక్షరం: {char}")
        
        # Add EOF token
        self.tokens.append(Token(TokenType.EOF, None, self.line, self.column))
        return self.tokens


def tokenize(source: str) -> List[Token]:
    """Convenience function to tokenize source code."""
    lexer = Lexer(source)
    return lexer.tokenize()
