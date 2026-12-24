import math
import re

# NOTE: written just like a programming language: split the text into tokens, then parse them.
# There is one method per precedence level, and each one calls the next tighter level first:
#   expression  + -
#   term        * / %  and implied multiplication, like 3(4)
#   unary       leading - or +
#   power       ^ or **, right to left
#   atom        a number or (expression)

TOKEN = re.compile(r"\s*(?:([0-9]+(?:\.[0-9]*)?|\.[0-9]+)|(\*\*|[-+*/%^()x÷]))")
ALIASES = {"x": "*", "÷": "/", "**": "^"}

MAX_POWER_BITS = 10000


def div(a, b):
    if b == 0:
        raise ValueError("Division by zero")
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


def power(a, b):
    if a == 0 and b < 0:
        raise ValueError("Division by zero")
    if a < 0 and not float(b).is_integer():
        raise ValueError("Can't raise a negative number to a fractional power")
    # Whole numbers have no size limit in Python, so 9^9^9 would hang without this
    if isinstance(a, int) and isinstance(b, int) and abs(a) > 1 and a.bit_length() * b > MAX_POWER_BITS:
        raise ValueError("Numeric value out of range")
    return a ** b


def tokenize(equation):
    """Split "3(4 + 1)" into [3, "(", 4, "+", 1, ")"]."""
    equation = equation.strip().lower()
    tokens = []
    position = 0
    while position < len(equation):
        match = TOKEN.match(equation, position)
        if not match:
            raise ValueError(f"Invalid syntax '{equation}'. Type 'help' for usage")
        number, symbol = match.groups()
        if number:
            tokens.append(float(number) if "." in number else int(number))
        else:
            tokens.append(ALIASES.get(symbol, symbol))
        position = match.end()
    return tokens


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0

    def peek(self):
        return self.tokens[self.position] if self.position < len(self.tokens) else None

    def take(self):
        token = self.peek()
        self.position += 1
        return token

    def parse(self):
        value = self.expression()
        if self.peek() is not None:
            raise ValueError(f"Unexpected '{self.peek()}'")
        return value

    def expression(self):
        value = self.term()
        while self.peek() in ("+", "-"):
            if self.take() == "+":
                value += self.term()
            else:
                value -= self.term()
        return value

    def term(self):
        value = self.unary()
        while True:
            token = self.peek()
            if token == "*":
                self.take()
                value *= self.unary()
            elif token == "/":
                self.take()
                value = div(value, self.unary())
            elif token == "%":
                self.take()
                value = mod(value, self.unary())
            elif token == "(" or (isinstance(token, (int, float)) and self.tokens[self.position - 1] == ")"):
                # Implied multiplication: 3(4), (1 + 2)(3 + 4) or (1 + 2)3
                value *= self.power()
            else:
                return value

    def unary(self):
        if self.peek() == "-":
            self.take()
            return -self.unary()
        if self.peek() == "+":
            self.take()
            return self.unary()
        return self.power()

    def power(self):
        base = self.atom()
        if self.peek() == "^":
            self.take()
            # unary() comes back here for the next ^, which makes 2^3^2 mean 2^(3^2)
            return power(base, self.unary())
        return base

    def atom(self):
        token = self.take()
        if token is None:
            raise ValueError("The equation ends too early")
        if token == "(":
            value = self.expression()
            if self.take() != ")":
                raise ValueError("Missing ')'")
            return value
        if isinstance(token, str):
            raise ValueError(f"Unexpected '{token}'")
        return token


def multistep(equation):
    """Solve an equation with the order of operations, returns a number. multistep("3(9 / 3) + 8") is 17."""
    try:
        return Parser(tokenize(equation)).parse()
    except OverflowError:
        raise ValueError("Numeric value out of range") from None
    except RecursionError:
        raise ValueError("Too many nested parentheses") from None
