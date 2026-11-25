import re

def keywords(j):
    keyword = ['if', 'else', 'while', 'return', 'print', 'for', 'in', 'def', 'true', 'false', 'int', 'float']
    return j.lower() in keyword

def tokenize(input_code):
    patterns = {
        'INTEGER': r'\d+',
        'IDENTIFIER': r'[a-zA-Z_]\w*',
        'PLUS': r'\+',
        'MINUS': r'-',
        'EQUAL': r'=',
        'MULTIPLY': r'\*',
        'DIVIDE': r'/',
        'LPAREN': r'\(',
        'RPAREN': r'\)',
        'FLOAT': r'\d+\.\d+',
        'BOOL_TRUE': r'true',
        'BOOL_FALSE': r'false',
        'SEMICOLON': r';',
        'COMMENT': r'#.*|\/\/.*',
        'AND': r'&&',
        'OR': r'\|\|',
        'GREATER': r'>',
        'LESS': r'<',
        'GREATER_EQUAL': r'>=',
        'LESS_EQUAL': r'<=',
        'NOT_EQUAL': r'!=',
        'EQUALITY': r'==',
        'LOGICAL_NOT': r'!',
        'LOGICAL_AND': r'&',
        'LOGICAL_OR': r'\|',
        'INCREMENT': r'\+\+',
        'DECREMENT': r'--',
        'MODULO': r'%',
        'COLON': r':',
        'ARROW': r'->',
        'DOT': r'\.',
        'COMMA': r',',
        'RETURN': r'return',
        'PRINT': r'print',
        'FOR': r'for',
        'IN': r'in',
        'DEF': r'def',
        'WHITESPACE': r'\s+',
    }

    tokens = []
    while input_code:
        match = re.match(r'\s+', input_code)
        if match:
            input_code = input_code[match.end():]
            continue

        if re.match(r'\d+[a-zA-Z_]+', input_code):
            unrecognized_chars = re.match(r'\S+', input_code).group()
            print(f"Error: Unrecognized character '{unrecognized_chars}'")
            input_code = input_code[len(unrecognized_chars):]
        else:
            matched = False
            for token_type, pattern in patterns.items():
                match = re.match(pattern, input_code)
                if match:
                    if token_type == 'IDENTIFIER' and keywords(match.group()):
                        tokens.append({'type': match.group().upper(), 'value': match.group()})
                    else:
                        tokens.append({'type': token_type, 'value': match.group()})
                    input_code = input_code[match.end():]
                    matched = True
                    break

            if not matched:
                print(f"Error: Unrecognized character '{input_code[0]}'")
                input_code = input_code[1:]

    return tokens

input_code = input('Enter lexemes: ')
result_tokens = tokenize(input_code)

for i in result_tokens:
    print(i)
