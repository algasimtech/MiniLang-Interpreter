from .tokens import TokenType
from .errors import ParserError
from . import ast_nodes as ast


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0
        self.function_depth = 0

    def parse(self):
        """Parse the entire program."""
        statements = []

        while not self.is_at_end():
            statements.append(self.statement())

        return statements

    # Statement parsing

    def statement(self):
        if self.match(TokenType.LET):
            return self.variable_declaration()

        if self.match(TokenType.PRINT):
            return self.print_statement()

        if self.match(TokenType.IF):
            return self.if_statement()

        if self.match(TokenType.WHILE):
            return self.while_statement()

        if self.match(TokenType.FUNCTION):
            return self.function_declaration()

        if self.match(TokenType.RETURN):
            return self.return_statement()

        if self.check(TokenType.LEFT_BRACE):
            return self.block()

        if self.match(TokenType.IDENTIFIER):
            name = self.previous()

            if self.match(TokenType.ASSIGN):
                value = self.expression()
                self.consume(
                    TokenType.SEMICOLON,
                    "Expected ';' after assignment."
                )
                return ast.Assignment(name, value)

            if self.check(TokenType.LEFT_PAREN):
                call = self.function_call(name)
                self.consume(
                    TokenType.SEMICOLON,
                    "Expected ';' after function call."
                )
                return ast.CallStatement(call)

            raise self.error("Expected assignment or function call.")

        raise self.error("Expected a statement.")

    def variable_declaration(self):
        name = self.consume(
            TokenType.IDENTIFIER,
            "Expected variable name."
        )

        self.consume(
            TokenType.ASSIGN,
            "Expected '=' after variable name."
        )

        initializer = self.expression()

        self.consume(
            TokenType.SEMICOLON,
            "Expected ';' after variable declaration."
        )

        return ast.VariableDeclaration(name, initializer)

    def print_statement(self):
        expression = self.expression()

        self.consume(
            TokenType.SEMICOLON,
            "Expected ';' after print statement."
        )

        return ast.PrintStatement(expression)

    def if_statement(self):
        self.consume(TokenType.LEFT_PAREN, "Expected '(' after 'if'.")

        condition = self.expression()

        self.consume(TokenType.RIGHT_PAREN, "Expected ')' after condition.")

        then_branch = self.block()
        else_branch = None

        if self.match(TokenType.ELSE):
            else_branch = self.block()

        return ast.IfStatement(condition, then_branch, else_branch)

    def while_statement(self):
        self.consume(TokenType.LEFT_PAREN, "Expected '(' after 'while'.")

        condition = self.expression()

        self.consume(TokenType.RIGHT_PAREN, "Expected ')' after condition.")

        body = self.block()

        return ast.WhileStatement(condition, body)

    def block(self):
        self.consume(TokenType.LEFT_BRACE, "Expected '{'.")

        statements = []

        while not self.check(TokenType.RIGHT_BRACE) and not self.is_at_end():
            statements.append(self.statement())

        self.consume(TokenType.RIGHT_BRACE, "Expected '}' after block.")

        return ast.Block(statements)

    def function_declaration(self):
        name = self.consume(
            TokenType.IDENTIFIER,
            "Expected function name."
        )

        self.consume(TokenType.LEFT_PAREN, "Expected '(' after function name.")

        parameters = []

        if not self.check(TokenType.RIGHT_PAREN):
            parameters.append(
                self.consume(TokenType.IDENTIFIER, "Expected parameter name.")
            )

            while self.match(TokenType.COMMA):
                parameters.append(
                    self.consume(TokenType.IDENTIFIER, "Expected parameter name.")
                )

        self.consume(TokenType.RIGHT_PAREN, "Expected ')' after parameters.")

        self.function_depth += 1

        try:
            body = self.block()
        finally:
            self.function_depth -= 1

        return ast.FunctionDeclaration(name, parameters, body)

    def return_statement(self):
        keyword = self.previous()

        if self.function_depth == 0:
            raise self.error(
                "Return statement must be inside a function.",
                keyword
            )

        value = self.expression()

        self.consume(
            TokenType.SEMICOLON,
            "Expected ';' after return value."
        )

        return ast.ReturnStatement(keyword, value)

    def function_call(self, name):
        self.consume(TokenType.LEFT_PAREN, "Expected '('.")

        arguments = []

        if not self.check(TokenType.RIGHT_PAREN):
            arguments.append(self.expression())

            while self.match(TokenType.COMMA):
                arguments.append(self.expression())

        self.consume(TokenType.RIGHT_PAREN, "Expected ')' after arguments.")

        return ast.Call(name, arguments)

    # Expression parsing

    def expression(self):
        return self.logical_or()

    def logical_or(self):
        return self.binary(self.logical_and, TokenType.OR)

    def logical_and(self):
        return self.binary(self.logical_not, TokenType.AND)

    def logical_not(self):
        if self.match(TokenType.NOT):
            operator = self.previous()
            operand = self.logical_not()
            return ast.Unary(operator, operand)

        return self.equality()

    def equality(self):
        return self.binary(
            self.comparison,
            TokenType.EQUAL,
            TokenType.NOT_EQUAL
        )

    def comparison(self):
        expression = self.term()

        if self.match(
            TokenType.GREATER,
            TokenType.LESS,
            TokenType.GREATER_EQUAL,
            TokenType.LESS_EQUAL
        ):
            operator = self.previous()
            right = self.term()
            expression = ast.Binary(expression, operator, right)

        return expression

    def term(self):
        return self.binary(
            self.factor,
            TokenType.PLUS,
            TokenType.MINUS
        )

    def factor(self):
        return self.binary(
            self.unary,
            TokenType.MULTIPLY,
            TokenType.DIVIDE
        )

    def unary(self):
        if self.match(TokenType.MINUS):
            operator = self.previous()
            operand = self.unary()
            return ast.Unary(operator, operand)

        return self.primary()

    def primary(self):
        if self.match(
            TokenType.INTEGER,
            TokenType.STRING,
            TokenType.TRUE,
            TokenType.FALSE
        ):
            return ast.Literal(self.previous())

        if self.match(TokenType.IDENTIFIER):
            name = self.previous()

            if self.check(TokenType.LEFT_PAREN):
                return self.function_call(name)

            return ast.Variable(name)

        if self.match(TokenType.LEFT_PAREN):
            expression = self.expression()

            self.consume(
                TokenType.RIGHT_PAREN,
                "Expected ')' after expression."
            )

            return expression

        raise self.error("Expected an expression.")

    def binary(self, operand_parser, *operators):
        """Build left-associative binary expressions."""
        left = operand_parser()

        while self.match(*operators):
            operator = self.previous()
            right = operand_parser()
            left = ast.Binary(left, operator, right)

        return left

    # Helper methods

    def peek(self):
        return self.tokens[self.current]

    def previous(self):
        return self.tokens[self.current - 1]

    def is_at_end(self):
        return self.peek().type == TokenType.EOF

    def advance(self):
        token = self.peek()

        if not self.is_at_end():
            self.current += 1

        return token

    def check(self, token_type):
        return self.peek().type == token_type

    def match(self, *token_types):
        if self.peek().type in token_types:
            self.advance()
            return True

        return False

    def consume(self, token_type, message):
        if self.check(token_type):
            return self.advance()

        raise self.error(message)

    def error(self, message, token=None):
        if token is None:
            token = self.peek()

        return ParserError(
            f"Syntax error at line {token.line}, "
            f"column {token.column}: {message}"
        )