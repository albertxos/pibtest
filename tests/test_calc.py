"""Tests for calc.py (task-1; adr-pibtest D6: unittest, so pib needs nothing installed).

Pattern: table-driven checks through ``main``, plus a few subprocess tests for the real entry point.
"""
import contextlib
import io
import os
import subprocess
import sys
import unittest

import calc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USAGE_LINE = "usage: python3 -m calc <add|mul|div> A B\n"
TOO_LARGE = (1, "", "error: result too large\n")


def run(*argv):
    """Call calc.main with argv; return (exit code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = calc.main(list(argv))
    return code, out.getvalue(), err.getvalue()


class SuccessTest(unittest.TestCase):
    def test_results(self):
        cases = [
            (("add", "2", "3"), "5"),
            (("mul", "4", "2.5"), "10"),
            (("add", "-2", "0.5"), "-1.5"),
            (("add", ".5", "1"), "1.5"),
            (("add", "0.1", "0.2"), "0.30000000000000004"),
            (("mul", "-1", "0.0"), "0"),
            (("div", "6", "3"), "2"),
            (("div", "7", "2"), "3.5"),
        ]
        for argv, expected in cases:
            with self.subTest(argv=argv):
                self.assertEqual(run(*argv), (0, expected + "\n", ""))

    def test_add_and_mul_stay_exact_over_4300_digits(self):
        nines = "9" * 5000
        total = "1" + "0" * 5000
        self.assertEqual(run("add", nines, "1"), (0, total + "\n", ""))
        self.assertEqual(run("mul", nines, "1"), (0, nines + "\n", ""))

    def test_divisible_ints_give_exact_quotient(self):
        self.assertEqual(
            run("div", "1" + "0" * 30, "10"), (0, "1" + "0" * 29 + "\n", "")
        )


class ErrorTest(unittest.TestCase):
    def test_division_by_zero(self):
        for a, b in (("1", "0"), ("0", "0.0"), ("1", "-0")):
            with self.subTest(a=a, b=b):
                self.assertEqual(
                    run("div", a, b), (1, "", "error: division by zero\n")
                )

    def test_wrong_argument_count(self):
        for argv in ((), ("add", "1"), ("add", "1", "2", "3")):
            with self.subTest(argv=argv):
                self.assertEqual(run(*argv), (2, "", USAGE_LINE))

    def test_unknown_operation(self):
        message = "error: unknown operation 'sub' (allowed: add, mul, div)\n"
        self.assertEqual(run("sub", "1", "2"), (2, "", message + USAGE_LINE))

    def test_not_a_number(self):
        for text in ("two", "-inf", "-two", "nan", "1e5", "+5", "5.", " 5", "1_0", "5\n"):
            message = "error: '{}' is not a number\n".format(text)
            expected = (2, "", message + USAGE_LINE)
            with self.subTest(text=text):
                self.assertEqual(run("add", text, "3"), expected)
                self.assertEqual(run("add", "3", text), expected)

    def test_result_too_large(self):
        huge_int = "1" + "0" * 400
        big_float = "1" + "0" * 200 + ".0"
        cases = [
            ("div", huge_int, "7"),
            ("add", huge_int, "0.5"),
            ("mul", big_float, big_float),
            ("add", huge_int + ".0", "1"),
            ("add", "1", huge_int + ".0"),
        ]
        for argv in cases:
            with self.subTest(op=argv[0]):
                self.assertEqual(run(*argv), TOO_LARGE)


class EntryPointTest(unittest.TestCase):
    def python(self, *args):
        return subprocess.run(
            [sys.executable] + list(args),
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
        )

    def test_success(self):
        done = self.python("-m", "calc", "add", "2", "3")
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "5\n", ""))

    def test_division_by_zero_has_no_traceback(self):
        done = self.python("-m", "calc", "div", "1", "0")
        self.assertEqual(
            (done.returncode, done.stdout, done.stderr),
            (1, "", "error: division by zero\n"),
        )

    def test_import_is_silent(self):
        done = self.python("-c", "import calc")
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "", ""))

    def test_add_import(self):
        from calc import add

        self.assertEqual(add(2, 3), 5)


if __name__ == "__main__":
    unittest.main()
