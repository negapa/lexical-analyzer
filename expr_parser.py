import sys
from dataclasses import dataclass

from lexer import tokenize


class ParseError(Exception):
    pass


@dataclass(frozen=True)
class Number:
    value: float


@dataclass(frozen=True)
class Name:
    name: str


@dataclass(frozen=True)
class Boolean:
    value: bool


@dataclass(frozen=True)
class Unary:
    op: str
    operand: object


@dataclass(frozen=True)
class Binary:
    op: str
    left: object
    right: object


# Binary operators from the loosest binding to the tightest. Every level is
# left-associative, so 10 - 4 - 3 is read as (10 - 4) - 3.
LEVELS = [
    ['OR'],
    ['AND'],
    ['EQUALITY', 'NOT_EQUAL'],
    ['GREATER', 'LESS', 'GREATER_EQUAL', 'LESS_EQUAL'],
    ['PLUS', 'MINUS'],
    ['MULTIPLY', 'DIVIDE', 'MODULO'],
]


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0

    def current(self):
        if self.position < len(self.tokens):
            return self.tokens[self.position]
        return None

    def take(self, *types):
        token = self.current()
        if token is not None and token.type in types:
            self.position += 1
            return token
        return None

    def error(self, expected):
        token = self.current()
        if token is None:
            raise ParseError(f'expected {expected} but the input ended')
        raise ParseError(f"line {token.line}, column {token.column}: "
                         f"expected {expected} but found '{token.value}'")

    def parse(self):
        if not self.tokens:
            raise ParseError('there is nothing to parse')
        tree = self.parse_level(0)
        if self.current() is not None:
            self.error('an operator or the end of the input')
        return tree

    def parse_level(self, level):
        if level == len(LEVELS):
            return self.parse_unary()
        left = self.parse_level(level + 1)
        while True:
            operator = self.take(*LEVELS[level])
            if operator is None:
                return left
            right = self.parse_level(level + 1)
            left = Binary(operator.value, left, right)

    def parse_unary(self):
        operator = self.take('MINUS', 'LOGICAL_NOT')
        if operator is not None:
            return Unary(operator.value, self.parse_unary())
        return self.parse_primary()

    def parse_primary(self):
        token = self.take('INTEGER')
        if token is not None:
            return Number(int(token.value))
        token = self.take('FLOAT')
        if token is not None:
            return Number(float(token.value))
        token = self.take('IDENTIFIER')
        if token is not None:
            return Name(token.value)
        token = self.take('TRUE', 'FALSE')
        if token is not None:
            return Boolean(token.type == 'TRUE')
        if self.take('LPAREN') is not None:
            inner = self.parse_level(0)
            if self.take('RPAREN') is None:
                self.error("')'")
            return inner
        self.error("a number, a name or '('")


def parse_expression(text):
    tokens, errors = tokenize(text)
    if errors:
        first = errors[0]
        raise ParseError(f"line {first.line}, column {first.column}: invalid lexeme '{first.text}'")
    return Parser(tokens).parse()


def label(node):
    if isinstance(node, Number):
        return f'Number {node.value}'
    if isinstance(node, Name):
        return f'Name {node.name}'
    if isinstance(node, Boolean):
        return f'Boolean {str(node.value).lower()}'
    if isinstance(node, Unary):
        return f'Unary {node.op}'
    return f'Binary {node.op}'


def children(node):
    if isinstance(node, Unary):
        return [node.operand]
    if isinstance(node, Binary):
        return [node.left, node.right]
    return []


def tree_lines(node, prefix='', last=True, root=True):
    if root:
        lines = [label(node)]
        child_prefix = ''
    else:
        lines = [prefix + ('`-- ' if last else '|-- ') + label(node)]
        child_prefix = prefix + ('    ' if last else '|   ')
    kids = children(node)
    for index, kid in enumerate(kids):
        lines += tree_lines(kid, child_prefix, index == len(kids) - 1, False)
    return lines


def main():
    if len(sys.argv) > 1:
        text = ' '.join(sys.argv[1:])
    else:
        text = input('Enter an expression: ')

    try:
        tree = parse_expression(text)
    except ParseError as problem:
        print(f'Error: {problem}')
        return
    print('\n'.join(tree_lines(tree)))


if __name__ == '__main__':
    main()
