from .tokens import Token, TokenType
from .errors import LexerError


class Lexer:
    KEYWORDS = {
        "let": TokenType.LET,
        "print": TokenType.PRINT,
        "if": TokenType.IF,
        "else": TokenType.ELSE,
        "while": TokenType.WHILE,
        "function": TokenType.FUNCTION,
        "return": TokenType.RETURN,
        "true": TokenType.TRUE,
        "false": TokenType.FALSE,
        "AND": TokenType.AND,
        "OR": TokenType.OR,
        "NOT": TokenType.NOT,
    }

    SYMBOLS = {
        "+": TokenType.PLUS,
        "-": TokenType.MINUS,
        "*": TokenType.MULTIPLY,
        "/": TokenType.DIVIDE,
        "(": TokenType.LEFT_PAREN,
        ")": TokenType.RIGHT_PAREN,
        "{": TokenType.LEFT_BRACE,
        "}": TokenType.RIGHT_BRACE,
        ";": TokenType.SEMICOLON,
        ",": TokenType.COMMA,
    }

    def __init__(self, source):
        self.source = source
        self.tokens = []

        self.position = 0
        self.line = 1
        self.column = 1

        self.start = 0
        self.start_line = 1
        self.start_column = 1

    def tokenize(self):
        """Convert the source code into a list of tokens."""
        while not self.is_at_end():
            self.start = self.position
            self.start_line = self.line
            self.start_column = self.column

            self.scan_token()

        self.tokens.append(
            Token(TokenType.EOF, "", None, self.line, self.column)
        )

        return self.tokens

    def is_at_end(self):
        return self.position >= len(self.source)

    def advance(self):
        """Read the current character and move forward."""
        char = self.source[self.position]
        self.position += 1

        if char == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1

        return char

    def peek(self):
        """Look at the next character without consuming it."""
        if self.is_at_end():
            return "\0"

        return self.source[self.position]

    def match(self, expected):
        """Consume the next character if it matches."""
        if self.peek() != expected:
            return False

        self.advance()
        return True

    def add_token(self, token_type, literal=None):
        lexeme = self.source[self.start:self.position]

        self.tokens.append(
            Token(
                token_type,
                lexeme,
                literal,
                self.start_line,
                self.start_column,
            )
        )

    def scan_token(self):
        char = self.advance()

        # Ignore whitespace
        if char in (" ", "\t", "\r", "\n"):
            return

        # Single-character operators and symbols
        if char in self.SYMBOLS:
            self.add_token(self.SYMBOLS[char])

        # Assignment and equality
        elif char == "=":
            if self.match("="):
                self.add_token(TokenType.EQUAL)
            else:
                self.add_token(TokenType.ASSIGN)

        # Not equal
        elif char == "!":
            if self.match("="):
                self.add_token(TokenType.NOT_EQUAL)
            else:
                self.error("Expected '=' after '!'.")

        # Comparison operators
        elif char == ">":
            if self.match("="):
                self.add_token(TokenType.GREATER_EQUAL)
            else:
                self.add_token(TokenType.GREATER)

        elif char == "<":
            if self.match("="):
                self.add_token(TokenType.LESS_EQUAL)
            else:
                self.add_token(TokenType.LESS)

        # String literals
        elif char == '"':
            self.read_string()

        # Integer literals
        elif char.isdecimal():
            self.read_number()

        # Identifiers and keywords
        elif char.isalpha() or char == "_":
            self.read_identifier()

        else:
            self.error(f"Unexpected character '{char}'.")

    def read_number(self):
        while self.peek().isdecimal():
            self.advance()

        value = int(self.source[self.start:self.position])
        self.add_token(TokenType.INTEGER, value)

    def read_identifier(self):
        while self.peek().isalnum() or self.peek() == "_":
            self.advance()

        text = self.source[self.start:self.position]
        token_type = self.KEYWORDS.get(text, TokenType.IDENTIFIER)

        if token_type == TokenType.TRUE:
            self.add_token(token_type, True)
        elif token_type == TokenType.FALSE:
            self.add_token(token_type, False)
        else:
            self.add_token(token_type)

    def read_string(self):
        while self.peek() != '"' and not self.is_at_end():
            if self.peek() == "\n":
                self.error("Unterminated string.")

            self.advance()

        if self.is_at_end():
            self.error("Unterminated string.")

        # Consume the closing quotation mark
        self.advance()

        value = self.source[self.start + 1:self.position - 1]
        self.add_token(TokenType.STRING, value)

    def error(self, message):
        raise LexerError(
            f"Lexical error at line {self.start_line}, "
            f"column {self.start_column}: {message}"
        )