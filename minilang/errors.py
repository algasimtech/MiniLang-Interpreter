class MiniLangError(Exception):
    """Base exception for MiniLang errors."""
    pass


class LexerError(MiniLangError):
    """Raised when invalid characters or tokens are encountered."""
    pass