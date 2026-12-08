"""Ejercicio 6: JSON simplificado, construido mediante atributos sintetizados."""
import sys
from .json_lexer import tokens, literals, new_lexer
from .parser_support import Parser, syntax_error


def p_value_string(p):
    'value : STRING'
    # Ejemplo resuelto: el lexer ya ha retirado las comillas.
    p[0] = p[1]


def p_value_number(p):
    'value : NUMBER'
    # El lexer ya convierte el texto a int (si no tiene punto) o float (si tiene punto).
    p[0] = p[1]


def p_value_boolean(p):
    """value : TRUE
             | FALSE"""
    # Convertimos los tokens 'true' y 'false' a booleanos reales de Python.
    p[0] = True if p[1] == 'true' else False


def p_value_null(p):
    'value : NULL'
    # El token 'null' corresponde a None en Python.
    p[0] = None


def p_value_container(p):
    """value : object
             | array"""
    # Un valor puede ser directamente un diccionario (object) o una lista (array).
    p[0] = p[1]


def p_object(p):
    """object : '{' '}'
              | '{' members '}'"""
    # Si tiene 3 elementos ('{', '}'), es un diccionario vacío {}.
    # Si tiene 4 elementos ('{', members, '}'), devolvemos el dict construido en members.
    if len(p) == 3:
        p[0] = {}
    else:
        p[0] = p[2]


def p_members(p):
    """members : pair
               | members ',' pair"""
    if len(p) == 2:
        # Primera pareja del objeto: creamos un diccionario nuevo con esa clave y valor.
        key, val = p[1]
        p[0] = {key: val}
    else:
        # Siguiente pareja ('members , pair'): comprobamos que la clave no esté repetida.
        obj = p[1]
        key, val = p[3]
        if key in obj:
            raise ValueError(f"Clave duplicada en el mismo objeto: {key!r}")
        obj[key] = val
        p[0] = obj


def p_pair(p):
    "pair : STRING ':' value"
    # Devolvemos una tupla (clave, valor) para que p_members la inserte en el dict.
    p[0] = (p[1], p[3])


def p_array(p):
    """array : '[' ']'
             | '[' elements ']'"""
    # Si tiene 3 elementos ('[', ']'), es una lista vacía [].
    # Si tiene 4 elementos ('[', elements, ']'), devolvemos la lista construida en elements.
    if len(p) == 3:
        p[0] = []
    else:
        p[0] = p[2]


def p_elements(p):
    """elements : value
                | elements ',' value"""
    if len(p) == 2:
        # Primer elemento de la lista: iniciamos la lista con ese valor.
        p[0] = [p[1]]
    else:
        # Siguiente elemento ('elements , value'): lo añadimos al final manteniendo el orden.
        p[1].append(p[3])
        p[0] = p[1]


def p_error(token):
    syntax_error(token)


# Infraestructura suministrada: no modificar.
parser = Parser(sys.modules[__name__], new_lexer, 'value')