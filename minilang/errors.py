class MiniLangError(Exception):
    """Base exception for MiniLang errors."""
    pass


class LexerError(MiniLangError):
    """Raised when invalid characters or tokens are encountered."""
    pass

class ParserError(MiniLangError):
    """Raised when the source code violates MiniLang grammar."""
    pass
