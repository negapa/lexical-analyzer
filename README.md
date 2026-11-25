# Lexical analyzer

A lexical analyzer in Python, the first stage of a compiler. It reads source code and splits it into tokens (identifiers,
numbers, keywords, operators), prints a token table and a symbol table, and reports invalid lexemes with their line and
column. The latest version also has a small parser that turns an expression into a syntax tree. The project started as an
exercise for a compiler design course in January 2024.

## Running it
You need Python 3 and nothing else.

```
python lexer.py examples/sample.txt
```

Without a file name, it asks for one line of code.

## Example
```
python lexer.py
Enter code: total = 3.14 * 2; 4x
```
```
Token table
Line  Col  Type            Value
   1    1  IDENTIFIER      total
   1    7  EQUAL           =
   1    9  FLOAT           3.14
   1   14  MULTIPLY        *
   1   16  INTEGER         2
   1   17  SEMICOLON       ;

Symbol table
  #  Name          First seen  Count
  1  total         1:1         1

Invalid lexemes
  line 1, column 19: '4x' (an identifier cannot start with a digit)
```

## Parsing an expression
```
python expr_parser.py "3 + 4 * (2 - 1)"
```
```
Binary +
|-- Number 3
`-- Binary *
    |-- Number 4
    `-- Binary -
        |-- Number 2
        `-- Number 1
```
The parser handles numbers, names, `true` and `false`, `+ - * / %`, comparisons, `&&`, `||`, `!`, unary minus and
parentheses. It reports errors with the line and column.

## Versions
Each version is also a git tag (`v1.0` to `v3.0`).

| Version | Where | What it is |
|---|---|---|
| v1.0 | `earlier-versions/v1.0_original` | The original course version, unchanged (the file is dated 9 January 2024). It tries the patterns in dictionary order, so `>=`, `==`, `++`, `->`, `3.14` and `//` comments come out as the wrong tokens. |
| v1.1 | `earlier-versions/v1.1_fixed-matching` | The same program with the matching fixed: the longest match wins. A word like `4x` is reported as one invalid lexeme. |
| v2.0 | `lexer.py`, `tests/test_lexer.py` | Rewritten around one regular expression with named groups. Adds the token table, the symbol table, line and column numbers, input from a file, and tests. Comments are skipped, and keywords are case-sensitive. |
| v3.0 | `expr_parser.py`, `tests/test_expr_parser.py` | The expression parser. |

This is v1.0 running on `while ( 4x= 3+4) if a4 ture ?`. The errors for `4x=` and `?` are printed first, and the `=` after
`4x` is lost inside the error. The other tokens are printed afterwards.

![v1.0 running in VS Code](earlier-versions/v1.0_original/screenshot.jpg)

## Tests
```
python -m unittest discover -s tests
```
