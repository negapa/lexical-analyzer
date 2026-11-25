import os
import sys
import unittest

# expr_parser.py and lexer.py are in the folder above
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from expr_parser import (Binary, Boolean, Name, Number, ParseError, Unary,
                         parse_expression, tree_lines)


class TestStructure(unittest.TestCase):
    def test_multiplication_binds_tighter_than_addition(self):
        self.assertEqual(parse_expression('1 + 2 * 3'),
                         Binary('+', Number(1), Binary('*', Number(2), Number(3))))

    def test_parentheses_change_the_order(self):
        self.assertEqual(parse_expression('(1 + 2) * 3'),
                         Binary('*', Binary('+', Number(1), Number(2)), Number(3)))

    def test_subtraction_is_left_associative(self):
        self.assertEqual(parse_expression('10 - 4 - 3'),
                         Binary('-', Binary('-', Number(10), Number(4)), Number(3)))

    def test_unary_minus_and_not(self):
        self.assertEqual(parse_expression('-x * 2'),
                         Binary('*', Unary('-', Name('x')), Number(2)))
        self.assertEqual(parse_expression('!done'), Unary('!', Name('done')))

    def test_comparison_and_logic(self):
        self.assertEqual(
            parse_expression('a < b && c == d || !e'),
            Binary('||',
                   Binary('&&', Binary('<', Name('a'), Name('b')), Binary('==', Name('c'), Name('d'))),
                   Unary('!', Name('e'))))

    def test_literals(self):
        self.assertEqual(parse_expression('3.5'), Number(3.5))
        self.assertEqual(parse_expression('true'), Boolean(True))
        self.assertEqual(parse_expression('false'), Boolean(False))

    def test_modulo(self):
        self.assertEqual(parse_expression('7 % 2'), Binary('%', Number(7), Number(2)))


class TestTreeText(unittest.TestCase):
    def test_tree_drawing(self):
        self.assertEqual(tree_lines(parse_expression('1 + 2 * 3')), [
            'Binary +',
            '|-- Number 1',
            '`-- Binary *',
            '    |-- Number 2',
            '    `-- Number 3',
        ])


class TestErrors(unittest.TestCase):
    def check_error(self, text, expected_part):
        with self.assertRaises(ParseError) as context:
            parse_expression(text)
        self.assertIn(expected_part, str(context.exception))

    def test_missing_closing_parenthesis(self):
        self.check_error('(1 + 2', "expected ')'")

    def test_missing_operand(self):
        self.check_error('1 +', 'the input ended')

    def test_two_numbers_in_a_row(self):
        self.check_error('1 2', "found '2'")

    def test_unexpected_closing_parenthesis(self):
        self.check_error('1 + 2)', "found ')'")

    def test_empty_input(self):
        self.check_error('', 'nothing to parse')

    def test_invalid_lexeme_is_reported(self):
        self.check_error('3 $ 4', "invalid lexeme '$'")


if __name__ == '__main__':
    unittest.main()
