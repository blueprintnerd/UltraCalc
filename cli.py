import sys
import functools
import argparse
import math
import history
import re

import extensionhandler
from mathexpansion import div, mod, multistep

VERSION = "0.5.0"


def add(a, b):
    return a + b
def sub(a, b):
    return a - b
def mul(a, b):
    return a * b


# TODO: add 3 digit number suport 


OPERATORS = {"add": add, "sub": sub, "mul": mul, "div": div, "mod": mod}
SYMBOLS = {"+": "add", "-": "sub", "*": "mul", "x": "mul", "/": "div", "÷": "div", "%": "mod"}


def save_history(result):
    """A history problem should never cost the user their answer."""
    try:
        history.save_to_history(result)
    except ValueError as exc:
        # The windowed exe has no stderr
        if sys.stderr:
            print(f"Warning: history not saved. {exc}", file=sys.stderr)


def print_history():
    entries = history.read_off_history()
    if not entries:
        print("No history yet.")
    for entry in entries:
        print(entry["result"] if isinstance(entry, dict) and "result" in entry else entry)


def parse_number(text):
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
        answer = functools.reduce(OPERATORS[op], numbers)
        result = format_number(answer)
    except OverflowError:
        raise ValueError("Numeric value out of range") from None
    save_history(answer)
    return result


def evaluate(text):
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

    answer = multistep(text)
    result = format_number(answer)
    save_history(answer)
    return result


def print_help():
    print("Commands\n"
          " add 3, 4        (or 3 + 4)\n"
          " sub 10, 3       (or 10 - 3, sub 3 from 10)\n"
          " mul 6, 7        (or 6 * 7)\n"
          " div 8, 2        (or 8 / 2, div 8 by 2)\n"
          " mod 17, 5       (or 17 % 5, mod 17 by 5)\n"
          " 3(9 / 3) + 8    Full equations, with ( ) and ^ for powers\n"
          " ext help        Extension commands\n"
          " history         Show earlier results\n"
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
        elif words == ["history"]:
            print_history()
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
    sys.stdout.reconfigure(errors="replace")

    parser = argparse.ArgumentParser(
        description="UltraCalc, a modular calculator. Starts interactively when run without arguments.",
        epilog="Extensions: %(prog)s ext <subcommand> [...], see %(prog)s ext help",
    )
    parser.add_argument("--version", action="version", version=f"UltraCalc {VERSION}")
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
