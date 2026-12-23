import sys
import functools
import argparse
import math
import re

import extensionhandler

VERSION = "0.5.0"


def add(a, b):
    return a + b


def sub(a, b):
    return a - b


def mul(a, b):
    return a * b


def div(a, b):
    if b == 0:
        raise ValueError("Division by zero")
    # Keep whole results exact, a / b would lose digits on big ints
    if isinstance(a, int) and isinstance(b, int) and a % b == 0:
        return a // b
    return a / b


def mod(a, b):
    if b == 0:
        raise ValueError("Modulo by zero")
    if isinstance(a, int) and isinstance(b, int):
        # Same sign rule as C++: -7 mod 3 is -1 (Python's % would say 2)
        remainder = abs(a) % abs(b)
        return -remainder if a < 0 else remainder
    return math.fmod(a, b)


OPERATORS = {"add": add, "sub": sub, "mul": mul, "div": div, "mod": mod}
SYMBOLS = {"+": "add", "-": "sub", "*": "mul", "x": "mul", "/": "div", "÷": "div", "%": "mod"}


def parse_number(text):
    """Whole numbers become int, decimals become float."""
    text = text.strip()
    if not re.fullmatch(r"[+-]?([0-9]+(\.[0-9]*)?|\.[0-9]+)", text):
        raise ValueError(f"Invalid number '{text}'")
    return float(text) if "." in text else int(text)


def format_number(value):
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("Numeric value out of range")
        if value.is_integer() and abs(value) < 1e15:
            return str(int(value))
        return f"{value:.15g}"
    return str(value)


def calculate(op, operands):
    """Run one operator over two or more operand strings, returns the result as text."""
    op = op.lower()
    op = SYMBOLS.get(op, op)
    if op not in OPERATORS:
        raise ValueError(f"Unknown operator '{op}'")
    if len(operands) < 2:
        raise ValueError(f"'{op}' needs at least two numbers")
    numbers = [parse_number(n) for n in operands]
    try:
        return format_number(functools.reduce(OPERATORS[op], numbers))
    except OverflowError:
        raise ValueError("Numeric value out of range") from None


def evaluate(text):
    """Evaluate `add 3, 4`, `sub 12 from 32`, `div 8 by 2` or `3 + 4`. guiqt.py uses this too."""
    text = text.strip().lower()
    words = text.replace(",", " ").split()
    if not words:
        raise ValueError("Nothing to calculate")

    if words[0] in OPERATORS:
        op, operands = words[0], words[1:]
        if len(operands) == 3:
            if op == "sub" and operands[1] == "from":
                operands = [operands[2], operands[0]]
            elif op in ("div", "mod") and operands[1] == "by":
                operands = [operands[0], operands[2]]
        return calculate(op, operands)

    # Start at 1 so a leading minus belongs to the first number
    for i in range(1, len(text)):
        if text[i] in SYMBOLS:
            return calculate(text[i], [text[:i], text[i + 1:]])

    raise ValueError(f"Invalid syntax '{text}'. Type 'help' for usage")


def print_help():
    print("Commands\n"
          " add 3, 4        (or 3 + 4)\n"
          " sub 10, 3       (or 10 - 3, sub 3 from 10)\n"
          " mul 6, 7        (or 6 * 7)\n"
          " div 8, 2        (or 8 / 2, div 8 by 2)\n"
          " mod 17, 5       (or 17 % 5, mod 17 by 5)\n"
          " ext help        Extension commands\n"
          " help            Show this text\n"
          " exit, quit      Leave UltraCalc")


def parse_buffer(buffer):
    """Run one REPL line. Returns False when the user wants to leave."""
    words = buffer.lower().split()
    if not words:
        return True
    if words in (["exit"], ["quit"]):
        return False

    try:
        if words == ["help"]:
            print_help()
        elif words[0] == "ext":
            extensionhandler.run_command(extensionhandler.split_args(buffer)[1:])
        else:
            print(evaluate(buffer))
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
    return True


def repl():
    print(f"Ultracalc {VERSION} Run help for commands. \n")
    while True:
        try:
            if not parse_buffer(input("uc> ")):
                break
        except (EOFError, KeyboardInterrupt):
            print()
            break


def main():
    # Extension names can hold characters the console can't print
    sys.stdout.reconfigure(errors="replace")

    parser = argparse.ArgumentParser(
        description="UltraCalc, a modular calculator. Starts interactively when run without arguments.",
        epilog="Extensions: %(prog)s ext <subcommand> [...], see %(prog)s ext help",
    )
    parser.add_argument(
        "--calcapi",
        nargs=3,
        metavar=("OP", "A", "B"),
        help="Programmatic API for UltraCalc, prints only the result",
    )

    try:
        # Handled before argparse, ext has its own options
        if sys.argv[1:2] == ["ext"]:
            extensionhandler.run_command(sys.argv[2:])
            return 0

        args = parser.parse_args()
        if args.calcapi:
            op, a, b = args.calcapi
            print(calculate(op, [a, b]))
            return 0
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    repl()
    return 0


if __name__ == "__main__":
    sys.exit(main())
