"""
CLI for తెనుగు (Telugu) Programming Language.
Provides command-line interface for running programs and REPL.
"""

import sys
import argparse
from pathlib import Path
from src.lexer import tokenize, LexerError
from src.parser import parse, ParseError
from src.interpreter import interpret, RuntimeError as TeluguRuntimeError


def run_file(filepath: str):
    """Execute a Telugu source file."""
    try:
        # Handle both relative and absolute paths
        path = Path(filepath)
        if not path.is_absolute():
            path = Path.cwd() / path
        
        if not path.exists():
            print(f"దోషం: ఫైల్ '{filepath}' కనుగొనబడలేదు")
            sys.exit(1)
        
        source = path.read_text(encoding='utf-8')

        run_source(source, str(path))
        
    except FileNotFoundError:
        print(f"దోషం: ఫైల్ '{filepath}' కనుగొనబడలేదు")
        sys.exit(1)
    except Exception as e:
        print(f"దోషం: {e}")
        sys.exit(1)


def run_source(source: str, filename: str = "<stdin>"):
    """Execute Telugu source code."""
    try:
        # Lexical analysis
        tokens = tokenize(source)
        
        # Parsing
        ast = parse(tokens)
        
        # Interpretation
        interpret(ast)
        
    except LexerError as e:
        print(f"లెక్సర్ దోషం: {e}")
        sys.exit(1)
    except ParseError as e:
        print(f"పార్సర్ దోషం: {e}")
        sys.exit(1)
    except TeluguRuntimeError as e:
        print(f"రన్‌టైమ్ దోషం: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nనిర్గమించు")
        sys.exit(0)


def run_repl():
    """Run interactive REPL (Read-Eval-Print Loop)."""
    print("తెనుగు REPL v0.1.0")
    print("నిర్గమించడానికి 'exit' లేదా Ctrl+D టైప్ చేయండి")
    print()
    
    from src.lexer import tokenize
    from src.parser import parse
    from src.interpreter import Interpreter
    
    interpreter = Interpreter()
    
    while True:
        try:
            # Read
            line = input(">>> ")
            
            if line.strip() in ['exit', 'నిర్గమణ']:
                print("వీడ్కోలు!")
                break
            
            if not line.strip():
                continue
            
            # Tokenize
            tokens = tokenize(line)
            
            # Parse
            ast = parse(tokens)
            
            # Evaluate
            interpreter.clear_output()
            result = interpreter.interpret(ast)
            
            # Print (if not None and not already printed)
            if result is not None and not interpreter.output:
                print(interpreter.stringify(result))
            
        except (LexerError, ParseError, TeluguRuntimeError) as e:
            print(f"దోషం: {e}")
        except EOFError:
            print("\nవీడ్కోలు!")
            break
        except KeyboardInterrupt:
            print("\nనిర్గమించారు")
            break


def check_syntax(filepath: str):
    """Check syntax of a Telugu file without executing."""
    try:
        path = Path(filepath)
        
        if not path.exists():
            print(f"దోషం: ఫైల్ '{filepath}' కనుగొనబడలేదు")
            sys.exit(1)
        
        source = path.read_text(encoding='utf-8')
        
        # Lexical analysis
        tokens = tokenize(source)
        print(f"✓ లెక్సర్: {len(tokens)} టోకెన్లు")
        
        # Parsing
        ast = parse(tokens)
        print(f"✓ పార్సర్: {len(ast.statements)} స్టేట్‌మెంట్లు")
        
        print("\n✓ సింటాక్స్ సరిగ్గా ఉంది!")
        
    except LexerError as e:
        print(f"✗ లెక్సర్ దోషం: {e}")
        sys.exit(1)
    except ParseError as e:
        print(f"✗ పార్సర్ దోషం: {e}")
        sys.exit(1)


def main():
    """Main entry point for CLI."""
    parser = argparse.ArgumentParser(
        description='తెనుగు (Telugu) - Telugu Functional Programming Language',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
ఉదాహరణలు:
  telugu run program.tg        ప్రోగ్రామ్ నడపండి
  telugu repl                   REPL ప్రారంభించండి
  telugu check program.tg      సింటాక్స్ తనిఖీ చేయండి
        """
    )
    
    parser.add_argument(
        '--version', '-v',
        action='version',
        version='తెనుగు 0.1.0'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='ఆదేశాలు')
    
    # Run command
    run_parser = subparsers.add_parser('run', help='ఫైల్ నడపండి')
    run_parser.add_argument('file', help='నడపడానికి ఫైల్')
    
    # REPL command
    subparsers.add_parser('repl', help='REPL ప్రారంభించండి')
    
    # Check command
    check_parser = subparsers.add_parser('check', help='సింటాక్స్ తనిఖీ')
    check_parser.add_argument('file', help='తనిఖీ చేయడానికి ఫైల్')
    
    args = parser.parse_args()
    
    if args.command == 'run':
        run_file(args.file)
    elif args.command == 'repl':
        run_repl()
    elif args.command == 'check':
        check_syntax(args.file)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
