"""Command line calculator: ``python3 -m calc <add|mul|div> A B``.

Implements adr-pibtest D1 (one stdlib module, Python 3.8+), D2 (pure core, thin command
line), D3 (read sys.argv directly), D4 (number rules) and D5 (command line contract).
Pattern: dispatch table (``OPERATIONS``); only ``main`` prints and picks the exit code.
"""
import math
import re
import sys
from typing import List, Optional, Union

Number = Union[int, float]
USAGE = "usage: python3 -m calc <add|mul|div> A B"

# int() and float() accept too much ("+5", "1e5", "nan", "1_0"), so match the text first (D4).
_NUMBER = re.compile(r"-?([0-9]+(\.[0-9]+)?|\.[0-9]+)")


def add(a: Number, b: Number) -> Number:
    """Return a + b; may raise OverflowError or return a non-finite float."""
    return a + b


def mul(a: Number, b: Number) -> Number:
    """Return a * b; may raise OverflowError or return a non-finite float."""
    return a * b


def div(a: Number, b: Number) -> Number:
    """Return a / b, as an exact int for divisible ints; raise ZeroDivisionError if b is 0."""
    # "/" goes through float and would lose digits of large exact quotients.
    if isinstance(a, int) and isinstance(b, int) and a % b == 0:
        return a // b
    return a / b


def parse_number(text: str) -> Number:
    """Return text as int or float; raise ValueError (not a number) or OverflowError (too large)."""
    if not _NUMBER.fullmatch(text):
        raise ValueError("not a number: {!r}".format(text))
    if "." not in text:
        return int(text)
    value = float(text)
    # float() turns too many digits into inf instead of raising.
    if not math.isfinite(value):
        raise OverflowError("result too large")
    return value


def format_number(value: Number) -> str:
    """Return the printed form of a finite number: whole floats without ".0", never "-0"."""
    if isinstance(value, int):
        return str(value)
    text = repr(value)
    if text.endswith(".0"):
        text = text[:-2]
    return "0" if text == "-0" else text


OPERATIONS = {"add": add, "mul": mul, "div": div}


def _fail(code: int, *lines: str) -> int:
    for line in lines:
        print(line, file=sys.stderr)
    return code


def main(argv: Optional[List[str]] = None) -> int:
    """Run one calculation from argv (without program name); return exit code 0, 1 or 2."""
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 3:
        return _fail(2, USAGE)
    name, operands = args[0], args[1:]
    if name not in OPERATIONS:
        allowed = ", ".join(OPERATIONS)
        message = "error: unknown operation '{}' (allowed: {})".format(name, allowed)
        return _fail(2, message, USAGE)

    # Integers must stay exact at any size; newer Pythons cap int/str conversion at 4300 digits.
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)

    numbers = []
    try:
        for text in operands:
            try:
                numbers.append(parse_number(text))
            except ValueError:
                message = "error: '{}' is not a number".format(text)
                return _fail(2, message, USAGE)
        result = OPERATIONS[name](*numbers)
        # isfinite raises on a huge int, so only floats are checked.
        if isinstance(result, float) and not math.isfinite(result):
            raise OverflowError("result too large")
    except ZeroDivisionError:
        return _fail(1, "error: division by zero")
    except OverflowError:
        return _fail(1, "error: result too large")

    print(format_number(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
