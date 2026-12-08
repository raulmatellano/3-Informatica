"""Tests públicos E5. Añadid vuestros propios casos."""
# Autores: Raúl Matellano  y Jorge Palomino

import unittest
from src.g1_parser import parser


class TestG1(unittest.TestCase):
    def test_valid_words(self):
        for text in ['c', 'ccc', 'abcc', 'aabbccc', ' a b c c\n']:
            with self.subTest(text=text):
                self.assertIs(parser.parse(text), True)

    def test_counter_constraints(self):
        for text in ['', 'ab', 'aabbcc', 'acc', 'abbccc']:
            with self.subTest(text=text):
                self.assertIs(parser.parse(text), False)

    def test_syntax_and_lexical_errors(self):
        for text in ['abaaabbccc', 'ab?cc', 'cabcc', 'abcc$']:
            with self.subTest(text=text):
                self.assertIs(parser.parse(text), False)

    def test_calls_after_error(self):
        self.assertIs(parser.parse('ab?cc'), False)
        self.assertIs(parser.parse('abcc'), True)
        self.assertIs(parser.parse('abaaabbccc'), False)
        self.assertIs(parser.parse('c'), True)

    def test_boundary_and_whitespace_inputs(self):
        """Comprueba casos límite con n=0, n grande y múltiples espacios/tabuladores."""
        self.assertIs(parser.parse(' \t\n c \t '), True)
        self.assertIs(parser.parse('aaabbbcccc'), True)
        self.assertIs(parser.parse('aaabbbccc'), False)
        self.assertIs(parser.parse('   \t\n  '), False)

    def test_only_prefix_or_wrong_order(self):
        """Comprueba rechazo cuando faltan bloques obligatorios o se invierte el orden."""
        for text in ['a', 'b', 'aaa', 'bbb', 'ba', 'cba', 'abbc']:
            with self.subTest(text=text):
                self.assertIs(parser.parse(text), False)


if __name__ == '__main__':
    unittest.main()