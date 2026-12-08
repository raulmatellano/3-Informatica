"""Lexer del subconjunto JSON del enunciado; no modificar."""
import math
import sys
import ply.lex as lex

tokens = ('STRING', 'NUMBER', 'TRUE', 'FALSE', 'NULL')
literals = '{}[]:,'
t_ignore = ' \t\r\n'
t_TRUE = r'true'
t_FALSE = r'false'
t_NULL = r'null'


def t_STRING(t):
    r'"[^"\\\x00-\x1f]*"'
    t.value = t.value[1:-1]
    return t


def t_NUMBER(t):
    r'-?(0|[1-9][0-9]*)(\.[0-9]+)?'
    try:
        t.value = float(t.value) if '.' in t.value else int(t.value)
    except ValueError as exc:
        raise SyntaxError('Número fuera de los límites de Python') from exc
    if isinstance(t.value, float) and not math.isfinite(t.value):
        raise SyntaxError('El número debe ser finito')
    return t


def t_error(t):
    raise SyntaxError(f"Carácter no válido {t.value[0]!r} en posición {t.lexpos}")


def new_lexer():
    return lex.lex(module=sys.modules[__name__])
