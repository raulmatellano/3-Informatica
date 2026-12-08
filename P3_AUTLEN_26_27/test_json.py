"""Tests públicos E6.1/E6.2: valores, tipos, estructuras y errores."""
# Autores: Raúl Matellano  y Jorge Palomino

import unittest
from src.json_parser import parser


class TestJSON(unittest.TestCase):
    def test_primitives(self):
        for text, expected in [('"hola"', 'hola'), ('12', 12), ('-2.5', -2.5),
                               ('true', True), ('false', False), ('null', None)]:
            with self.subTest(text=text):
                result = parser.parse(text)
                self.assertEqual(result, expected)
                self.assertIs(type(result), type(expected))

    def test_containers(self):
        self.assertEqual(parser.parse('{}'), {})
        self.assertEqual(parser.parse('[]'), [])
        self.assertEqual(parser.parse('{"a": [1, false, null, {"b": "ñ"}]}'),
                         {'a': [1, False, None, {'b': 'ñ'}]})

    def test_duplicate_keys(self):
        with self.assertRaises(ValueError):
            parser.parse('{"a": 1, "a": 2}')
        self.assertEqual(parser.parse('{"a": {"a": 1}}'), {'a': {'a': 1}})

    def test_syntax(self):
        for text in ['', '  ', '{"a":1,}', '[1,]', '{"a" 1}', '{} []', '01', '1e3', '+1', '"a\\n"']:
            with self.subTest(text=text), self.assertRaises(SyntaxError):
                parser.parse(text)

    def test_calls_after_errors(self):
        with self.assertRaises(SyntaxError):
            parser.parse('[1,]')
        self.assertIsNone(parser.parse('null'))
        with self.assertRaises(ValueError):
            parser.parse('{"a":0,"a":1}')
        self.assertEqual(parser.parse('{"a":2}'), {'a': 2})

    def test_empty_string_and_zero_numbers_6_1(self):
        """(6.1) Comprueba cadenas vacías, cero entero/negativo y decimales exactos."""
        self.assertEqual(parser.parse('""'), '')
        self.assertEqual(parser.parse('0'), 0)
        self.assertIs(type(parser.parse('0')), int)
        self.assertEqual(parser.parse('-0.0'), 0.0)
        self.assertIs(type(parser.parse('-0.0')), float)

    def test_deeply_nested_structures_6_1(self):
        """(6.1) Comprueba listas dentro de listas y objetos dentro de listas."""
        data = '[[], [1, [2, 3]], {"vacio": {}, "lista": [{"k": true}]}]'
        expected = [[], [1, [2, 3]], {'vacio': {}, 'lista': [{'k': True}]}]
        self.assertEqual(parser.parse(data), expected)

    def test_duplicate_keys_inside_array_objects_6_2(self):
        """(6.2) Permite misma clave en objetos distintos dentro de un array, pero falla si se repite en el mismo."""
        self.assertEqual(parser.parse('[{"id": 1}, {"id": 2}]'), [{'id': 1}, {'id': 2}])
        with self.assertRaises(ValueError):
            parser.parse('[{"id": 1}, {"x": 0, "id": 2, "id": 3}]')

    def test_unclosed_delimiters_and_comments_6_2(self):
        """(6.2) Rechaza llaves/corchetes sin cerrar, claves no string y comentarios."""
        for invalid in ['{"a": 1', '[1, 2', '{1: "a"}', '{"a": 1} // comentario']:
            with self.subTest(invalid=invalid), self.assertRaises(SyntaxError):
                parser.parse(invalid)


if __name__ == '__main__':
    unittest.main()