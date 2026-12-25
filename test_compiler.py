import unittest

from compiler_core import (
    tokenize, parse, generate_tac, format_tac, optimize_tac, generate_target,
)


class CompilerTests(unittest.TestCase):
    def compile_tokens(self, source):
        tokens, error = tokenize(source)
        self.assertIsNone(error)
        self.assertTrue(parse(tokens)["success"])
        return tokens

    def test_addition_and_multiplication_precedence(self):
        tokens = self.compile_tokens("float y = x + 3.5 * 2;")
        self.assertEqual(format_tac(generate_tac(tokens)), [
            "t1 = 3.5 * 2", "t2 = x + t1", "y = t2"
        ])

    def test_left_associativity(self):
        tokens = self.compile_tokens("int value = 20 / 5 * 2;")
        self.assertEqual(format_tac(generate_tac(tokens)), [
            "t1 = 20 / 5", "t2 = t1 * 2", "value = t2"
        ])

    def test_multiple_declarations(self):
        tokens = self.compile_tokens("int a = 5; int b = 2 + 3 * 4;")
        self.assertEqual(format_tac(generate_tac(tokens)), [
            "a = 5", "t1 = 3 * 4", "t2 = 2 + t1", "b = t2"
        ])

    def test_constant_folding(self):
        tokens = self.compile_tokens("int result = 2 + 3 * 4;")
        optimized = optimize_tac(generate_tac(tokens))
        self.assertEqual(format_tac(optimized), ["result = 14"])

    def test_lexical_error(self):
        _, error = tokenize("int pay = salary @ 2;")
        self.assertIsNotNone(error)

    def test_syntax_error(self):
        tokens, error = tokenize("int x = ;")
        self.assertIsNone(error)
        self.assertFalse(parse(tokens)["success"])

    def test_target_code(self):
        tokens = self.compile_tokens("int y = x + 2 * 3;")
        target = generate_target(generate_tac(tokens))
        self.assertIn("MUL R1, 3", target)
        self.assertIn("ADD R1, t1", target)


if __name__ == "__main__":
    unittest.main(verbosity=2)
