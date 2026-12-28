from . import ast_nodes as ast
from .tokens import TokenType
from .environment import Environment
from .errors import MiniLangRuntimeError


class Interpreter:
    def __init__(self):
        self.globals = Environment()
        self.environment = self.globals

    def interpret(self, statements):
        """Execute all statements in a program."""
        for statement in statements:
            self.execute(statement)

    # Statement execution

    def execute(self, statement):
        if isinstance(statement, ast.VariableDeclaration):
            value = self.evaluate(statement.initializer)
            self.environment.define(statement.name, value)

        elif isinstance(statement, ast.Assignment):
            value = self.evaluate(statement.value)
            self.environment.assign(statement.name, value)

        elif isinstance(statement, ast.PrintStatement):
            value = self.evaluate(statement.expression)
            print(self.stringify(value))

        elif isinstance(statement, ast.Block):
            self.execute_block(
                statement,
                Environment(self.environment)
            )

        else:
            raise MiniLangRuntimeError(
                f"Statement not yet supported: "
                f"{type(statement).__name__}."
            )

    def execute_block(self, block, environment):
        """Execute a block using its own environment."""
        previous = self.environment
        self.environment = environment

        try:
            for statement in block.statements:
                self.execute(statement)
        finally:
            self.environment = previous

    # Expression evaluation

    def evaluate(self, expression):
        if isinstance(expression, ast.Literal):
            return expression.token.literal

        if isinstance(expression, ast.Variable):
            return self.environment.get(expression.name)

        if isinstance(expression, ast.Unary):
            return self.evaluate_unary(expression)

        if isinstance(expression, ast.Binary):
            return self.evaluate_binary(expression)

        raise MiniLangRuntimeError(
            f"Expression not yet supported: "
            f"{type(expression).__name__}."
        )

    def evaluate_unary(self, expression):
        value = self.evaluate(expression.operand)
        operator = expression.operator

        if operator.type == TokenType.MINUS:
            self.require_integer(value, operator)
            return -value

        if operator.type == TokenType.NOT:
            self.require_boolean(value, operator)
            return not value

        raise MiniLangRuntimeError("Invalid unary operator.", operator)

    def evaluate_binary(self, expression):
        operator = expression.operator
        op = operator.type

        left = self.evaluate(expression.left)

        # Logical AND with short-circuit evaluation
        if op == TokenType.AND:
            self.require_boolean(left, operator)

            if not left:
                return False

            right = self.evaluate(expression.right)
            self.require_boolean(right, operator)
            return right

        # Logical OR with short-circuit evaluation
        if op == TokenType.OR:
            self.require_boolean(left, operator)

            if left:
                return True

            right = self.evaluate(expression.right)
            self.require_boolean(right, operator)
            return right

        right = self.evaluate(expression.right)

        # Equality operators
        if op in (TokenType.EQUAL, TokenType.NOT_EQUAL):
            if type(left) is not type(right):
                raise MiniLangRuntimeError(
                    "Cannot compare incompatible data types.",
                    operator
                )

            if op == TokenType.EQUAL:
                return left == right

            return left != right

        # String concatenation
        if op == TokenType.PLUS:
            if type(left) is str and type(right) is str:
                return left + right

        # Remaining arithmetic and comparison operators
        self.require_integer(left, operator)
        self.require_integer(right, operator)

        if op == TokenType.PLUS:
            return left + right

        if op == TokenType.MINUS:
            return left - right

        if op == TokenType.MULTIPLY:
            return left * right

        if op == TokenType.DIVIDE:
            if right == 0:
                raise MiniLangRuntimeError("Division by zero.", operator)

            # Integer division truncated towards zero
            result = abs(left) // abs(right)

            if (left < 0) != (right < 0):
                return -result

            return result

        if op == TokenType.GREATER:
            return left > right

        if op == TokenType.LESS:
            return left < right

        if op == TokenType.GREATER_EQUAL:
            return left >= right

        if op == TokenType.LESS_EQUAL:
            return left <= right

        raise MiniLangRuntimeError("Invalid binary operator.", operator)

    # Helper methods

    def require_integer(self, value, token):
        if type(value) is not int:
            raise MiniLangRuntimeError(
                f"Operator '{token.lexeme}' requires integer operands.",
                token
            )

    def require_boolean(self, value, token):
        if type(value) is not bool:
            raise MiniLangRuntimeError(
                f"'{token.lexeme}' requires Boolean operands.",
                token
            )

    def stringify(self, value):
        if type(value) is bool:
            return "true" if value else "false"

        return str(value)