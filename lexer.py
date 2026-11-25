import re
import sys
from collections import namedtuple

Token = namedtuple('Token', ['type', 'value', 'line', 'column'])
LexError = namedtuple('LexError', ['line', 'column', 'text', 'message'])

# int and float get the types INT_TYPE and FLOAT_TYPE, because FLOAT is already
# the type of a number like 3.14.
KEYWORDS = {
    'if': 'IF', 'else': 'ELSE', 'while': 'WHILE', 'return': 'RETURN',
    'print': 'PRINT', 'for': 'FOR', 'in': 'IN', 'def': 'DEF',
    'true': 'TRUE', 'false': 'FALSE', 'int': 'INT_TYPE', 'float': 'FLOAT_TYPE',
}

# The master regex takes the first alternative that matches, so the order matters:
# two-character operators (==, >=, ++, ->) come before the single characters they
# start with, FLOAT comes before INTEGER, and comments come before DIVIDE.
TOKEN_SPEC = [
    ('COMMENT', r'(?:#|//)[^\n]*'),
    ('FLOAT', r'\d+\.\d+'),
    ('INVALID_NUMBER', r'\d+[A-Za-z_]\w*'),
    ('INTEGER', r'\d+'),
    ('IDENTIFIER', r'[A-Za-z_]\w*'),
    ('AND', r'&&'),
    ('OR', r'\|\|'),
    ('EQUALITY', r'=='),
    ('NOT_EQUAL', r'!='),
    ('GREATER_EQUAL', r'>='),
    ('LESS_EQUAL', r'<='),
    ('INCREMENT', r'\+\+'),
    ('DECREMENT', r'--'),
    ('ARROW', r'->'),
    ('PLUS', r'\+'),
    ('MINUS', r'-'),
    ('MULTIPLY', r'\*'),
    ('DIVIDE', r'/'),
    ('MODULO', r'%'),
    ('EQUAL', r'='),
    ('GREATER', r'>'),
    ('LESS', r'<'),
    ('LOGICAL_NOT', r'!'),
    ('LOGICAL_AND', r'&'),
    ('LOGICAL_OR', r'\|'),
    ('LPAREN', r'\('),
    ('RPAREN', r'\)'),
    ('SEMICOLON', r';'),
    ('COLON', r':'),
    ('COMMA', r','),
    ('DOT', r'\.'),
    ('NEWLINE', r'\n'),
    ('SKIP', r'[ \t\r]+'),
    ('MISMATCH', r'.'),
]
MASTER_REGEX = re.compile('|'.join(f'(?P<{name}>{pattern})' for name, pattern in TOKEN_SPEC))


def tokenize(source):
    tokens = []
    errors = []
    line = 1
    line_start = 0

    for match in MASTER_REGEX.finditer(source):
        kind = match.lastgroup
        text = match.group()
        column = match.start() - line_start + 1

        if kind == 'NEWLINE':
            line += 1
            line_start = match.end()
        elif kind in ('SKIP', 'COMMENT'):
            continue
        elif kind == 'INVALID_NUMBER':
            errors.append(LexError(line, column, text, 'an identifier cannot start with a digit'))
        elif kind == 'MISMATCH':
            errors.append(LexError(line, column, text, 'unknown character'))
        else:
            if kind == 'IDENTIFIER' and text in KEYWORDS:
                kind = KEYWORDS[text]
            tokens.append(Token(kind, text, line, column))

    return tokens, errors


def make_symbol_table(tokens):
    table = {}
    for token in tokens:
        if token.type != 'IDENTIFIER':
            continue
        if token.value not in table:
            table[token.value] = {'line': token.line, 'column': token.column, 'count': 0}
        table[token.value]['count'] += 1
    return table


def print_token_table(tokens):
    print('Token table')
    print(f"{'Line':>4}  {'Col':>3}  {'Type':<14}  Value")
    for token in tokens:
        print(f"{token.line:>4}  {token.column:>3}  {token.type:<14}  {token.value}")


def print_symbol_table(table):
    print('Symbol table')
    print(f"{'#':>3}  {'Name':<12}  {'First seen':<10}  Count")
    for number, (name, info) in enumerate(table.items(), start=1):
        position = f"{info['line']}:{info['column']}"
        print(f"{number:>3}  {name:<12}  {position:<10}  {info['count']}")


def print_errors(errors):
    print('Invalid lexemes')
    for error in errors:
        print(f"  line {error.line}, column {error.column}: '{error.text}' ({error.message})")


def main():
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding='utf-8') as source_file:
            source = source_file.read()
    else:
        source = input('Enter code: ')

    tokens, errors = tokenize(source)
    print_token_table(tokens)
    print()
    print_symbol_table(make_symbol_table(tokens))
    if errors:
        print()
        print_errors(errors)


if __name__ == '__main__':
    main()
