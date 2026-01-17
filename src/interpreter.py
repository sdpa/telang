"""
Interpreter for తెనుగు (Telugu) Programming Language.
Tree-walking interpreter that evaluates AST.
"""

from typing import Any, Dict, List, Optional
from src.ast_nodes import *


class RuntimeError(Exception):
    """Exception raised for runtime errors."""
    pass


class ReturnValue(Exception):
    """Exception used to implement return statements."""
    def __init__(self, value):
        self.value = value


class Environment:
    """
    Environment for variable and function bindings.
    Supports lexical scoping with parent environments.
    """
    
    def __init__(self, parent: Optional['Environment'] = None):
        self.bindings: Dict[str, Any] = {}
        self.parent = parent
    
    def define(self, name: str, value: Any):
        """Define a new binding in this environment."""
        if name in self.bindings:
            raise RuntimeError(
                f"చరరాశి '{name}' ఇప్పటికే నిర్వచించబడింది"
            )
        self.bindings[name] = value
    
    def get(self, name: str) -> Any:
        """Get a binding value, searching parent scopes if needed."""
        if name in self.bindings:
            return self.bindings[name]
        
        if self.parent:
            return self.parent.get(name)
        
        raise RuntimeError(f"చరరాశి '{name}' కనుగొనబడలేదు")
    
    def set(self, name: str, value: Any):
        """Set a binding value (for reassignment)."""
        if name in self.bindings:
            raise RuntimeError(
                f"చరరాశి '{name}' మార్చుకోలేరు - అన్నీ స్థిరమైనవి"
            )
        
        if self.parent:
            return self.parent.set(name, value)
        
        raise RuntimeError(f"చరరాశి '{name}' కనుగొనబడలేదు")


class Function:
    """Represents a user-defined function."""
    
    def __init__(self, name: str, params: List[str], body: List[ASTNode], closure: Environment):
        self.name = name
        self.params = params
        self.body = body
        self.closure = closure
    
    def __repr__(self):
        return f"<క్రియ {self.name}>"


class Interpreter:
    """
    Tree-walking interpreter for Telugu.
    Evaluates AST nodes and manages execution state.
    """
    
    def __init__(self):
        self.global_env = Environment()
        self.current_env = self.global_env
        self.output: List[str] = []  # Captured print output
    
    def interpret(self, program: Program) -> Any:
        """Interpret a program (list of statements)."""
        result = None
        
        for statement in program.statements:
            result = self.eval(statement)
        
        return result
    
    def eval(self, node: ASTNode) -> Any:
        """Evaluate an AST node."""
        
        # Literals
        if isinstance(node, NumberLiteral):
            return node.value
        
        if isinstance(node, StringLiteral):
            return node.value
        
        if isinstance(node, BooleanLiteral):
            return node.value
        
        if isinstance(node, ListLiteral):
            return [self.eval(elem) for elem in node.elements]
        
        # Identifiers
        if isinstance(node, Identifier):
            return self.current_env.get(node.name)
        
        # Variable Declaration
        if isinstance(node, VariableDeclaration):
            value = self.eval(node.value)
            self.current_env.define(node.name, value)
            return value
        
        # Binary Operations
        if isinstance(node, BinaryOp):
            return self.eval_binary_op(node)
        
        # Unary Operations
        if isinstance(node, UnaryOp):
            return self.eval_unary_op(node)
        
        # Function Definition
        if isinstance(node, FunctionDef):
            func = Function(
                name=node.name,
                params=node.params,
                body=node.body,
                closure=self.current_env
            )
            self.current_env.define(node.name, func)
            return func
        
        # Function Call
        if isinstance(node, FunctionCall):
            return self.eval_function_call(node)
        
        # Return Statement
        if isinstance(node, ReturnStatement):
            value = None
            if node.value:
                value = self.eval(node.value)
            raise ReturnValue(value)
        
        # Conditional
        if isinstance(node, Conditional):
            return self.eval_conditional(node)
        
        # Print Statement
        if isinstance(node, PrintStatement):
            value = self.eval(node.value)
            output = self.stringify(value)
            self.output.append(output)
            print(output)
            return None
        
        raise RuntimeError(f"తెలియని నోడ్ రకం: {type(node).__name__}")
    
    def eval_binary_op(self, node: BinaryOp) -> Any:
        """Evaluate binary operations."""
        left = self.eval(node.left)
        right = self.eval(node.right)
        op = node.operator
        
        # Arithmetic
        if op == '+':
            if isinstance(left, str) or isinstance(right, str):
                return str(left) + str(right)
            return left + right
        
        if op == '-':
            return left - right
        
        if op == '*':
            return left * right
        
        if op == '/':
            if right == 0:
                raise RuntimeError("శూన్యంతో భాగించలేరు")
            return left / right
        
        if op == '%':
            return left % right
        
        # Comparison
        if op == '==':
            return left == right
        
        if op == '!=':
            return left != right
        
        if op == '<':
            return left < right
        
        if op == '>':
            return left > right
        
        if op == '<=':
            return left <= right
        
        if op == '>=':
            return left >= right
        
        # Logical
        if op == 'మరియు':
            return self.is_truthy(left) and self.is_truthy(right)
        
        if op == 'లేదా':
            return self.is_truthy(left) or self.is_truthy(right)
        
        raise RuntimeError(f"తెలియని ఆపరేటర్: {op}")
    
    def eval_unary_op(self, node: UnaryOp) -> Any:
        """Evaluate unary operations."""
        operand = self.eval(node.operand)
        op = node.operator
        
        if op == '-':
            return -operand
        
        if op == 'కాదు':
            return not self.is_truthy(operand)
        
        raise RuntimeError(f"తెలియని ఆపరేటర్: {op}")
    
    def eval_conditional(self, node: Conditional) -> Any:
        """Evaluate conditional (if/else)."""
        condition = self.eval(node.condition)
        
        if self.is_truthy(condition):
            result = None
            for stmt in node.then_body:
                result = self.eval(stmt)
            return result
        elif node.else_body:
            result = None
            for stmt in node.else_body:
                result = self.eval(stmt)
            return result
        
        return None
    
    def eval_function_call(self, node: FunctionCall) -> Any:
        """Evaluate function call."""
        func = self.current_env.get(node.name)
        
        if not isinstance(func, Function):
            raise RuntimeError(
                f"'{node.name}' క్రియ కాదు"
            )
        
        # Evaluate arguments
        args = [self.eval(arg) for arg in node.arguments]
        
        # Check arity
        if len(args) != len(func.params):
            raise RuntimeError(
                f"క్రియ '{func.name}' కు {len(func.params)} పరామితులు కావాలి, "
                f"కానీ {len(args)} ఇచ్చారు"
            )
        
        # Create new environment for function execution
        func_env = Environment(parent=func.closure)
        
        # Bind parameters
        for param, arg in zip(func.params, args):
            func_env.define(param, arg)
        
        # Execute function body
        prev_env = self.current_env
        self.current_env = func_env
        
        try:
            result = None
            for stmt in func.body:
                result = self.eval(stmt)
            return result
        except ReturnValue as ret:
            return ret.value
        finally:
            self.current_env = prev_env
    
    def is_truthy(self, value: Any) -> bool:
        """Determine if a value is truthy."""
        if value is None:
            return False
        if isinstance(value, bool):
            return value
        if isinstance(value, (int, float)):
            return value != 0
        if isinstance(value, str):
            return len(value) > 0
        if isinstance(value, list):
            return len(value) > 0
        return True
    
    def stringify(self, value: Any) -> str:
        """Convert a value to string for printing."""
        if value is None:
            return "శూన్యం"
        if isinstance(value, bool):
            return "సత్యం" if value else "అబద్ధం"
        if isinstance(value, list):
            elements = [self.stringify(elem) for elem in value]
            return "[" + ", ".join(elements) + "]"
        return str(value)
    
    def get_output(self) -> str:
        """Get all captured output as a single string."""
        return "\n".join(self.output)
    
    def clear_output(self):
        """Clear captured output."""
        self.output = []


def interpret(program: Program) -> Interpreter:
    """Convenience function to interpret a program."""
    interpreter = Interpreter()
    interpreter.interpret(program)
    return interpreter
