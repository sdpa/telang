"""
Tests for the Lexer (Tokenizer)
"""

import sys
sys.path.insert(0, '/Users/saipatibandla/Desktop/dev/telugu-lang')

from src.lexer import Lexer, TokenType, LexerError


def test_numbers():
    """Test number tokenization."""
    lexer = Lexer("123 45.67")
    tokens = lexer.tokenize()
    
    assert tokens[0].type == TokenType.NUMBER
    assert tokens[0].value == 123
    
    assert tokens[1].type == TokenType.NUMBER
    assert tokens[1].value == 45.67
    
    print("✓ Number tokenization works")


def test_strings():
    """Test string tokenization."""
    lexer = Lexer('"నమస్కారం" "Hello"')
    tokens = lexer.tokenize()
    
    assert tokens[0].type == TokenType.STRING
    assert tokens[0].value == "నమస్కారం"
    
    assert tokens[1].type == TokenType.STRING
    assert tokens[1].value == "Hello"
    
    print("✓ String tokenization works")


def test_keywords():
    """Test Telugu keyword recognition."""
    lexer = Lexer("ఫంక్షన్ ఒకవేళ లేకపోతే సత్యం అబద్ధం")
    tokens = lexer.tokenize()
    
    assert tokens[0].type == TokenType.FUNCTION
    assert tokens[1].type == TokenType.OKAVELA
    assert tokens[2].type == TokenType.LEKAPOTHEY
    assert tokens[3].type == TokenType.SATYAM
    assert tokens[4].type == TokenType.ABADAM
    
    print("✓ Keyword recognition works")


def test_identifiers():
    """Test Telugu and English identifiers."""
    lexer = Lexer("ఇదిగో variable_name")
    tokens = lexer.tokenize()
    
    assert tokens[0].type == TokenType.IDHIGO
    assert tokens[0].value == "ఇదిగో"
    
    assert tokens[1].type == TokenType.IDENTIFIER
    assert tokens[1].value == "variable_name"
    
    print("✓ Identifier recognition works")

def test_identifiers():
    """Test Telugu and English identifiers."""
    lexer = Lexer("సంఖ్య నిమ్మకాయలు")
    tokens = lexer.tokenize()
    
    assert tokens[0].type == TokenType.IDENTIFIER
    assert tokens[0].value == "సంఖ్య"
    
    assert tokens[1].type == TokenType.IDENTIFIER
    assert tokens[1].value == "నిమ్మకాయలు"
    
    print("✓ Identifier recognition works")


def test_operators():
    """Test operator tokenization."""
    lexer = Lexer("+ - * / == != < > <= >=")
    tokens = lexer.tokenize()
    
    assert tokens[0].type == TokenType.PLUS
    assert tokens[1].type == TokenType.MINUS
    assert tokens[2].type == TokenType.MULTIPLY
    assert tokens[3].type == TokenType.DIVIDE
    assert tokens[4].type == TokenType.EQUALS
    assert tokens[5].type == TokenType.NOT_EQUALS
    assert tokens[6].type == TokenType.LESS_THAN
    assert tokens[7].type == TokenType.GREATER_THAN
    assert tokens[8].type == TokenType.LESS_EQUAL
    assert tokens[9].type == TokenType.GREATER_EQUAL
    
    print("✓ Operator tokenization works")


def test_comments():
    """Test comment handling."""
    lexer = Lexer("123 // This is a comment\n456")
    tokens = lexer.tokenize()
    
    # Comments should be skipped
    assert tokens[0].type == TokenType.NUMBER
    assert tokens[0].value == 123
    
    assert tokens[1].type == TokenType.NUMBER
    assert tokens[1].value == 456
    
    print("✓ Comment handling works")


def test_complete_program():
    """Test tokenizing a complete program."""
    program = '''
    ఫంక్షన్ క్రమగుణకం(సంఖ్య) {
      ఎది సంఖ్య <= 1 {
        1 ఇచ్చేయి
      }
    }
    '''
    
    lexer = Lexer(program)
    tokens = lexer.tokenize()
    
    # Should have multiple tokens ending with EOF
    assert len(tokens) > 10
    assert tokens[-1].type == TokenType.EOF
    
    print("✓ Complete program tokenization works")


if __name__ == '__main__':
    test_numbers()
    test_strings()
    test_keywords()
    test_identifiers()
    test_operators()
    test_comments()
    test_complete_program()
    
    print("\n✅ All lexer tests passed!")
