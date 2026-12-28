from .errors import MiniLangRuntimeError


class Environment:
    def __init__(self, parent=None):
        self.values = {}
        self.parent = parent

    def define(self, name, value):
        """Declare a variable in the current environment."""
        if name.lexeme in self.values:
            raise MiniLangRuntimeError(
                f"'{name.lexeme}' is already declared in this scope.",
                name
            )

        self.values[name.lexeme] = value

    def get(self, name, kind="variable"):
      """Retrieve a binding from the nearest enclosing scope."""

      if name.lexeme in self.values:
          return self.values[name.lexeme]

      if self.parent is not None:
          return self.parent.get(name, kind)

      raise MiniLangRuntimeError(
          f"Undefined {kind} '{name.lexeme}'.",
          name
    )

    def assign(self, name, value):
        """Update an existing variable."""
        if name.lexeme in self.values:
            self.values[name.lexeme] = value
            return

        if self.parent is not None:
            self.parent.assign(name, value)
            return

        raise MiniLangRuntimeError(
            f"Undefined variable '{name.lexeme}'.",
            name
        )