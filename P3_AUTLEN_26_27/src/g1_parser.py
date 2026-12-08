"""Ejercicio 5: contadores como atributos sintetizados."""
# Autores: Raúl Matellano  y Jorge Palomino 

import sys
from .g1_lexer import tokens, new_lexer
from .parser_support import Parser, syntax_error


def p_language(p):
    'Language : A B C'
    p[0] = (p[1] == p[2]) and (p[3] >= p[1] + 1)


def p_a(p):
    """A : a A
         | empty"""
    p[0] = 1 + p[2] if len(p) == 3 else 0


def p_b(p):
    """B : b B
         | empty"""
    p[0] = 1 + p[2] if len(p) == 3 else 0


def p_c(p):
    """C : c C
         | empty"""
    # Ejemplo suministrado: contar las c.
    p[0] = 1 + p[2] if len(p) == 3 else 0


def p_empty(p):
    'empty :'
    p[0] = 0


def p_error(token):
    syntax_error(token)


# Infraestructura suministrada: no modificar.
parser = Parser(sys.modules[__name__], new_lexer, 'Language', invalid_is_false=True)