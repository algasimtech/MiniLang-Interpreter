import unittest
from io import StringIO
from contextlib import redirect_stdout

from minilang.lexer import Lexer
from minilang.parser import Parser
from minilang.interpreter import Interpreter
from minilang.tokens import TokenType
from minilang.errors import (
    LexerError,
    ParserError,
    MiniLangRuntimeError
)


def run_program(source):
    """Execute a MiniLang program and capture its output."""
    tokens = Lexer(source).tokenize()
    statements = Parser(tokens).parse()

    output = StringIO()

    with redirect_stdout(output):
        Interpreter().interpret(statements)

    return output.getvalue()


class TestMiniLang(unittest.TestCase):

    # Successful execution tests

    def test_lexer(self):
        tokens = Lexer("let x = 10;").tokenize()

        expected = [
            TokenType.LET,
            TokenType.IDENTIFIER,
            TokenType.ASSIGN,
            TokenType.INTEGER,
            TokenType.SEMICOLON,
            TokenType.EOF
        ]

        self.assertEqual(
            [token.type for token in tokens],
            expected
        )

    def test_arithmetic_and_precedence(self):
        source = """
            let x = 10 + 5 * 2;
            print x;
            x = x - 5;
            print x;
            print -7 / 2;
        """

        self.assertEqual(run_program(source), "20\n15\n-3\n")

    def test_data_types_and_logic(self):
        source = """
            let name = "Algasim";
            let registered = true;

            print "Hello, " + name;
            print registered AND true;
            print NOT false;
            print false OR true;
        """

        self.assertEqual(
            run_program(source),
            "Hello, Algasim\ntrue\ntrue\ntrue\n"
        )

    def test_short_circuit(self):
        source = """
            print false AND (10 / 0 > 1);
            print true OR (10 / 0 > 1);
        """

        self.assertEqual(run_program(source), "false\ntrue\n")

    def test_control_structures(self):
        source = """
            let age = 20;

            if (age >= 18) {
                print "Eligible";
            } else {
                print "Not Eligible";
            }

            let counter = 1;

            while (counter <= 3) {
                print counter;
                counter = counter + 1;
            }
        """

        self.assertEqual(
            run_program(source),
            "Eligible\n1\n2\n3\n"
        )

    def test_recursion(self):
        source = """
            function factorial(n) {
                if (n <= 1) {
                    return 1;
                }

                return n * factorial(n - 1);
            }

            print factorial(5);
        """

        self.assertEqual(run_program(source), "120\n")

    def test_lexical_scoping(self):
        source = """
            let x = 10;

            function readX() {
                return x;
            }

            function caller() {
                let x = 99;
                return readX();
            }

            print caller();
        """

        self.assertEqual(run_program(source), "10\n")

    def test_call_by_value(self):
        source = """
            let x = 10;

            function modify(value) {
                value = 100;
                return value;
            }

            print modify(x);
            print x;
        """

        self.assertEqual(run_program(source), "100\n10\n")

    # Error handling tests

    def test_lexical_error(self):
        with self.assertRaisesRegex(
            LexerError, "Unexpected character"
        ):
            run_program("let x = @;")

    def test_syntax_error(self):
        with self.assertRaisesRegex(
            ParserError, "Expected an expression"
        ):
            run_program("let x = ;")

    def test_undefined_variable(self):
        with self.assertRaisesRegex(
            MiniLangRuntimeError, "Undefined variable"
        ):
            run_program("print unknown;")

    def test_division_by_zero(self):
        with self.assertRaisesRegex(
            MiniLangRuntimeError, "Division by zero"
        ):
            run_program("print 10 / 0;")

    def test_incorrect_argument_count(self):
        source = """
            function add(a, b) {
                return a + b;
            }

            print add(5);
        """

        with self.assertRaisesRegex(
            MiniLangRuntimeError, "expects 2 argument"
        ):
            run_program(source)

    def test_incompatible_data_types(self):
        with self.assertRaisesRegex(
            MiniLangRuntimeError, "requires integer operands"
        ):
            run_program('print 10 + "Hello";')

    def test_undefined_function(self):
        with self.assertRaisesRegex(
            MiniLangRuntimeError, "Undefined function"
        ):
            run_program("print unknown();")

    def test_invalid_condition(self):
        with self.assertRaisesRegex(
            MiniLangRuntimeError, "condition must be Boolean"
        ):
            run_program('if (10) { print "Hello"; }')

    def test_variable_visibility(self):
        source = """
            {
                let secret = 42;
            }

            print secret;
        """

        with self.assertRaisesRegex(
            MiniLangRuntimeError, "Undefined variable"
        ):
            run_program(source)


if __name__ == "__main__":
    unittest.main()