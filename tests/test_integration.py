"""
Integration tests - Run complete Telugu programs
"""

import sys
sys.path.insert(0, '/Users/saipatibandla/Desktop/dev/telugu-lang')

from src.lexer import tokenize
from src.parser import parse
from src.interpreter import interpret


def test_hello_world():
    """Test simple print statement."""
    source = 'ముద్రించు("నమస్కారం, ప్రపంచం!")'
    
    tokens = tokenize(source)
    ast = parse(tokens)
    interpreter = interpret(ast)
    
    output = interpreter.get_output()
    assert "నమస్కారం, ప్రపంచం!" in output
    
    print("✓ Hello World test passed")


def test_arithmetic():
    """Test arithmetic operations."""
    source = '''
    ఇదిగో result = 10 + 5 * 2
    ముద్రించు(result)
    '''
    
    tokens = tokenize(source)
    ast = parse(tokens)
    interpreter = interpret(ast)
    
    output = interpreter.get_output()
    assert "20" in output
    
    print("✓ Arithmetic test passed")


def test_factorial():
    """Test factorial function."""
    source = '''
    ఫంక్షన్ క్రమగుణకం(సంఖ్య) {
      ఒకవేళ (సంఖ్య <= 1) {
        1 ఇచ్చేయి
      } లేకపోతే {
        సంఖ్య * క్రమగుణకం(సంఖ్య - 1) ఇచ్చేయి
      }
    }
    
    ముద్రించు(క్రమగుణకం(5))
    '''
    
    tokens = tokenize(source)
    ast = parse(tokens)
    interpreter = interpret(ast)
    
    output = interpreter.get_output()
    assert "120" in output
    
    print("✓ Factorial test passed")


def test_fibonacci():
    """Test Fibonacci function."""
    source = '''
    ఫంక్షన్ ఫిబొనాచీ(n) {
      ఒకవేళ (n <= 1) {
        n ఇచ్చేయి
      } లేకపోతే {
        ఫిబొనాచీ(n - 1) + ఫిబొనాచీ(n - 2) ఇచ్చేయి
      }
    }
    
    ముద్రించు(ఫిబొనాచీ(7))
    '''
    
    tokens = tokenize(source)
    ast = parse(tokens)
    interpreter = interpret(ast)
    
    output = interpreter.get_output()
    assert "13" in output
    
    print("✓ Fibonacci test passed")


def test_conditionals():
    """Test conditional logic."""
    source = '''
    ఫంక్షన్ గరిష్ఠం(a, b) {
      ఒకవేళ (a > b) {
        a ఇచ్చేయి
      } లేకపోతే {
        b ఇచ్చేయి
      }
    }
    
    ముద్రించు(గరిష్ఠం(15, 23))
    '''
    
    tokens = tokenize(source)
    ast = parse(tokens)
    interpreter = interpret(ast)
    
    output = interpreter.get_output()
    assert "23" in output
    
    print("✓ Conditionals test passed")


def test_booleans():
    """Test boolean values and logic."""
    source = '''
    ఇదిగో a = సత్యం
    ఇదిగో b = అబద్ధం
    
    ముద్రించు(a మరియు b)
    ముద్రించు(a లేదా b)
    ముద్రించు(కాదు b)
    '''
    
    tokens = tokenize(source)
    ast = parse(tokens)
    interpreter = interpret(ast)
    
    output = interpreter.get_output()
    assert "అబద్ధం" in output
    assert "సత్యం" in output
    
    print("✓ Boolean logic test passed")


def test_string_concatenation():
    """Test string concatenation."""
    source = '''
    ఇదిగో greeting = "నమస్కారం" + ", " + "మిత్రులారా!"
    ముద్రించు(greeting)
    '''
    
    tokens = tokenize(source)
    ast = parse(tokens)
    interpreter = interpret(ast)
    
    output = interpreter.get_output()
    assert "నమస్కారం, మిత్రులారా!" in output
    
    print("✓ String concatenation test passed")


if __name__ == '__main__':
    test_hello_world()
    test_arithmetic()
    test_factorial()
    test_fibonacci()
    test_conditionals()
    test_booleans()
    test_string_concatenation()
    
    print("\n✅ All integration tests passed!")
