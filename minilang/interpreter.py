from . import ast_nodes as ast
from .tokens import TokenType
from .environment import Environment
from .errors import MiniLangRuntimeError, ReturnSignal
from .functions import MiniLangFunction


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
          existing = self.environment.get(statement.name)

          if isinstance(existing, MiniLangFunction):
              raise MiniLangRuntimeError(
                  "Cannot reassign a function name.",
                  statement.name
              )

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

      # Conditional statements
      elif isinstance(statement, ast.IfStatement):
          if self.check_condition(statement.condition, "if"):
              self.execute(statement.then_branch)

          elif statement.else_branch is not None:
              self.execute(statement.else_branch)

      # While loops
      elif isinstance(statement, ast.WhileStatement):
          while self.check_condition(statement.condition, "while"):
              self.execute(statement.body)

      # Function declarations
      elif isinstance(statement, ast.FunctionDeclaration):
          parameter_names = set()

          for parameter in statement.parameters:
              if parameter.lexeme in parameter_names:
                  raise MiniLangRuntimeError(
                      f"Duplicate parameter '{parameter.lexeme}'.",
                      parameter
                  )

              parameter_names.add(parameter.lexeme)

          function = MiniLangFunction(
              statement,
              self.environment
          )

          self.environment.define(statement.name, function)

      # Return statements
      elif isinstance(statement, ast.ReturnStatement):
          value = self.evaluate(statement.value)
          raise ReturnSignal(value)

      # Standalone function calls
      elif isinstance(statement, ast.CallStatement):
          self.call_function(
              statement.call,
              require_value=False
          )

      else:
          raise MiniLangRuntimeError(
              f"Unsupported statement: {type(statement).__name__}."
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
          value = self.environment.get(expression.name)

          if isinstance(value, MiniLangFunction):
              raise MiniLangRuntimeError(
                  "A function must be called using parentheses.",
                  expression.name
              )

          return value

      if isinstance(expression, ast.Unary):
          return self.evaluate_unary(expression)

      if isinstance(expression, ast.Binary):
          return self.evaluate_binary(expression)

      if isinstance(expression, ast.Call):
          return self.call_function(expression)

      raise MiniLangRuntimeError(
          f"Unsupported expression: {type(expression).__name__}."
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
    
    def check_condition(self, expression, structure):
        value = self.evaluate(expression)

        if type(value) is not bool:
            raise MiniLangRuntimeError(
                f"'{structure}' condition must be Boolean."
            )

        return value

    def call_function(self, expression, require_value=True):
        function = self.environment.get(
            expression.name,
            kind="function"
        )

        if not isinstance(function, MiniLangFunction):
            raise MiniLangRuntimeError(
                f"'{expression.name.lexeme}' is not a function.",
                expression.name
            )

        expected = function.arity()
        received = len(expression.arguments)

        if expected != received:
            raise MiniLangRuntimeError(
                f"Function '{expression.name.lexeme}' expects "
                f"{expected} argument(s), but received {received}.",
                expression.name
            )

        arguments = [
            self.evaluate(argument)
            for argument in expression.arguments
        ]

        result = function.call(self, arguments)

        if result is None and require_value:
            raise MiniLangRuntimeError(
                f"Function '{expression.name.lexeme}' "
                "did not return a value.",
                expression.name
            )

        return result
