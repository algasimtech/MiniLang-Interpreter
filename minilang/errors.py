class MiniLangError(Exception):
    """Base exception for MiniLang errors."""
    pass


class LexerError(MiniLangError):
    """Raised when invalid characters or tokens are encountered."""
    pass

class ParserError(MiniLangError):
    """Raised when the source code violates MiniLang grammar."""
    pass

class MiniLangRuntimeError(MiniLangError):
    """Raised when an error occurs during program execution."""

    def __init__(self, message, token=None):
        if token is not None:
            message = (
                f"Runtime error at line {token.line}, "
                f"column {token.column}: {message}"
            )
        else:
            message = f"Runtime error: {message}"

        super().__init__(message)
