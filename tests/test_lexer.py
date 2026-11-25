import os
import sys
import unittest

# lexer.py is in the folder above
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from lexer import make_symbol_table, tokenize


def types(source):
    tokens, _ = tokenize(source)
    return [token.type for token in tokens]


def values(source):
    tokens, _ = tokenize(source)
    return [token.value for token in tokens]


class TestOperators(unittest.TestCase):
    def test_two_character_operators_are_one_token(self):
        cases = {
            '==': 'EQUALITY', '!=': 'NOT_EQUAL', '>=': 'GREATER_EQUAL', '<=': 'LESS_EQUAL',
            '&&': 'AND', '||': 'OR', '++': 'INCREMENT', '--': 'DECREMENT', '->': 'ARROW',
        }
        for text, expected in cases.items():
            self.assertEqual(types(text), [expected], text)

    def test_single_character_operators(self):
        self.assertEqual(
            types('+ - * / % = > < ! & |'),
            ['PLUS', 'MINUS', 'MULTIPLY', 'DIVIDE', 'MODULO', 'EQUAL',
             'GREATER', 'LESS', 'LOGICAL_NOT', 'LOGICAL_AND', 'LOGICAL_OR'])

    def test_operators_without_spaces(self):
        self.assertEqual(types('a>=b'), ['IDENTIFIER', 'GREATER_EQUAL', 'IDENTIFIER'])
        self.assertEqual(types('i++ +j'), ['IDENTIFIER', 'INCREMENT', 'PLUS', 'IDENTIFIER'])


class TestNumbers(unittest.TestCase):
    def test_float_is_one_token(self):
        self.assertEqual(types('3.14'), ['FLOAT'])
        self.assertEqual(values('3.14'), ['3.14'])

    def test_integer(self):
        self.assertEqual(types('42'), ['INTEGER'])

    def test_dot_after_integer_is_a_separate_token(self):
        self.assertEqual(types('3.'), ['INTEGER', 'DOT'])

    def test_number_with_float_and_comparison(self):
        self.assertEqual(types('x = 3.14 >= 2'),
                         ['IDENTIFIER', 'EQUAL', 'FLOAT', 'GREATER_EQUAL', 'INTEGER'])


class TestKeywords(unittest.TestCase):
    def test_keywords(self):
        self.assertEqual(types('if else while'), ['IF', 'ELSE', 'WHILE'])
        self.assertEqual(types('true false'), ['TRUE', 'FALSE'])

    def test_int_and_float_keywords_do_not_clash_with_number_types(self):
        self.assertEqual(types('int float'), ['INT_TYPE', 'FLOAT_TYPE'])

    def test_word_that_starts_with_a_keyword_is_an_identifier(self):
        self.assertEqual(types('iffy forest index'), ['IDENTIFIER', 'IDENTIFIER', 'IDENTIFIER'])

    def test_keywords_are_case_sensitive(self):
        self.assertEqual(types('If'), ['IDENTIFIER'])


class TestComments(unittest.TestCase):
    def test_hash_comment(self):
        self.assertEqual(types('# only a comment'), [])

    def test_double_slash_comment_is_not_two_divides(self):
        self.assertEqual(types('x = 1 // note'), ['IDENTIFIER', 'EQUAL', 'INTEGER'])

    def test_comment_stops_at_the_end_of_the_line(self):
        self.assertEqual(values('a # first\nb'), ['a', 'b'])


class TestPositions(unittest.TestCase):
    def test_line_and_column(self):
        tokens, _ = tokenize('x = 1\n  yy = 22')
        positions = [(t.value, t.line, t.column) for t in tokens]
        self.assertEqual(positions, [
            ('x', 1, 1), ('=', 1, 3), ('1', 1, 5),
            ('yy', 2, 3), ('=', 2, 6), ('22', 2, 8),
        ])


class TestErrors(unittest.TestCase):
    def test_identifier_starting_with_a_digit(self):
        tokens, errors = tokenize('4x = 5')
        self.assertEqual([(e.line, e.column, e.text) for e in errors], [(1, 1, '4x')])
        self.assertEqual([t.type for t in tokens], ['EQUAL', 'INTEGER'])

    def test_unknown_character_does_not_stop_the_scan(self):
        tokens, errors = tokenize('a $ b')
        self.assertEqual([(e.line, e.column, e.text) for e in errors], [(1, 3, '$')])
        self.assertEqual([t.type for t in tokens], ['IDENTIFIER', 'IDENTIFIER'])

    def test_error_position_on_a_later_line(self):
        _, errors = tokenize('a = 1\nb = ?')
        self.assertEqual([(e.line, e.column, e.text) for e in errors], [(2, 5, '?')])

    def test_valid_code_has_no_errors(self):
        _, errors = tokenize('if x >= 10 && y != 0 : print x;')
        self.assertEqual(errors, [])


class TestSymbolTable(unittest.TestCase):
    def test_counts_and_first_position(self):
        tokens, _ = tokenize('a = b + a')
        table = make_symbol_table(tokens)
        self.assertEqual(list(table), ['a', 'b'])
        self.assertEqual(table['a'], {'line': 1, 'column': 1, 'count': 2})
        self.assertEqual(table['b'], {'line': 1, 'column': 5, 'count': 1})

    def test_keywords_are_not_symbols(self):
        tokens, _ = tokenize('if a')
        self.assertEqual(list(make_symbol_table(tokens)), ['a'])


if __name__ == '__main__':
    unittest.main()
