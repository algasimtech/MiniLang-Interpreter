from .environment import Environment
from .errors import ReturnSignal


class MiniLangFunction:
    def __init__(self, declaration, closure):
        self.declaration = declaration
        self.closure = closure

    def arity(self):
        """Return the number of expected arguments."""
        return len(self.declaration.parameters)

    def call(self, interpreter, arguments):
        """Execute the function in its local environment."""

        environment = Environment(self.closure)

        # Bind parameter names to argument values
        for parameter, argument in zip(
            self.declaration.parameters,
            arguments
        ):
            environment.define(parameter, argument)

        try:
            interpreter.execute_block(
                self.declaration.body,
                environment
            )

        except ReturnSignal as result:
            return result.value

        # Function completed without a return statement
        return None
