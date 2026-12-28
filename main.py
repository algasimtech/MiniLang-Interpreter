import argparse
from pathlib import Path
from pprint import pprint

from minilang.lexer import Lexer
from minilang.parser import Parser
from minilang.interpreter import Interpreter
from minilang.errors import MiniLangError


def main():
    cli = argparse.ArgumentParser(description="MiniLang Interpreter")

    cli.add_argument("file", help="MiniLang source file")

    options = cli.add_mutually_exclusive_group()

    options.add_argument(
        "--tokens",
        action="store_true",
        help="Display lexer tokens"
    )

    options.add_argument(
        "--ast",
        action="store_true",
        help="Display the abstract syntax tree"
    )

    args = cli.parse_args()

    try:
        source = Path(args.file).read_text(encoding="utf-8")

        # Lexical analysis
        lexer = Lexer(source)
        tokens = lexer.tokenize()

        if args.tokens:
            for token in tokens:
                print(
                    f"{token.type.name:<16} "
                    f"{token.lexeme!r:<15} "
                    f"Line {token.line}, Column {token.column}"
                )
            return

        # Syntax analysis
        parser = Parser(tokens)
        statements = parser.parse()

        if args.ast:
            pprint(statements, width=100)
            return

        # Program execution
        interpreter = Interpreter()
        interpreter.interpret(statements)

    except (MiniLangError, OSError) as error:
        cli.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()