"""Ejercicio 5: contadores como atributos sintetizados."""
import sys
from .g1_lexer import tokens, new_lexer
from .parser_support import Parser, syntax_error


def p_language(p):
    'Language : A B C'
    # p[1] es el número de 'a' (n_a)
    # p[2] es el número de 'b' (n_b)
    # p[3] es el número de 'c' (k)
    # Comprobamos la condición del lenguaje: n_a == n_b y k >= n_a + 1
    p[0] = (p[1] == p[2]) and (p[3] >= p[1] + 1)


def p_a(p):
    """A : a A
         | empty"""
    # Si la regla es 'A : a A' (len(p) == 3), sumamos 1 al contador acumulado en p[2].
    # Si la regla es 'A : empty' (len(p) == 2), el contador empieza en 0.
    p[0] = 1 + p[2] if len(p) == 3 else 0


def p_b(p):
    """B : b B
         | empty"""
    # Misma lógica que en A: contamos cuántas 'b' aparecen en total.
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