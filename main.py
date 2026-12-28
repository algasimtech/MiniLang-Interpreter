import argparse
from pathlib import Path

from minilang.lexer import Lexer
from minilang.errors import MiniLangError


def main():
    parser = argparse.ArgumentParser(description="MiniLang Interpreter")
    parser.add_argument("file", help="MiniLang source file")
    args = parser.parse_args()

    try:
        source = Path(args.file).read_text(encoding="utf-8")

        lexer = Lexer(source)
        tokens = lexer.tokenize()

        for token in tokens:
            print(
                f"{token.type.name:<16} "
                f"{token.lexeme!r:<15} "
                f"Line {token.line}, Column {token.column}"
            )

    except (MiniLangError, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()