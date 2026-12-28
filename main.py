import argparse
from pathlib import Path
from pprint import pprint

from minilang.lexer import Lexer
from minilang.parser import Parser
from minilang.errors import MiniLangError


def main():
    cli = argparse.ArgumentParser(description="MiniLang Interpreter")

    cli.add_argument("file", help="MiniLang source file")
    cli.add_argument("--tokens", action="store_true", help="Display lexer tokens")

    args = cli.parse_args()

    try:
        source = Path(args.file).read_text(encoding="utf-8")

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

        parser = Parser(tokens)
        statements = parser.parse()

        print("Syntax analysis successful.\n")
        pprint(statements, width=100)

    except (MiniLangError, OSError) as error:
        cli.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
    