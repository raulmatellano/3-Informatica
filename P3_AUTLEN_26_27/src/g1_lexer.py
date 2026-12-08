"""Lexer suministrado para E5; no modificar."""
import sys
import ply.lex as lex

tokens = ('a', 'b', 'c')
t_a = r'a'
t_b = r'b'
t_c = r'c'
t_ignore = ' \t\n'


def t_error(t):
    raise SyntaxError(f"Carácter no válido {t.value[0]!r} en posición {t.lexpos}")


def new_lexer():
    return lex.lex(module=sys.modules[__name__])
