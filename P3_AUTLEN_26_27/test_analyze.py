# Autores: Raúl Matellano  y Jorge Palomino

import unittest

from src.grammar import Grammar, LL1Table, ParseTree, SyntaxError
from src.utils import GrammarFormat
from typing import Optional, Type

class TestAnalyze(unittest.TestCase):
    def _check_analyze(
            self,
            table: LL1Table,
            input_string: str,
            start: str,
            exception: Optional[Type[Exception]] = None
    ) -> None:
        with self.subTest(string=input_string):
            if exception is None:
                self.assertTrue(table.analyze(input_string, start) is not None)
            else:
                with self.assertRaises(exception):
                    table.analyze(input_string, start)

    def _check_analyze_from_grammar(
            self,
            grammar: Grammar,
            input_string: str,
            start: str,
            exception: Optional[Type[Exception]] = None
    ) -> None:
        with self.subTest(string=input_string):
            table = grammar.get_ll1_table()
            self.assertTrue(table is not None)
            if table is not None:
                if exception is None:
                    self.assertTrue(table.analyze(input_string, start) is not None)
                else:
                    with self.assertRaises(exception):
                        table.analyze(input_string, start)

    def _check_parse_tree(
            self,
            table: LL1Table,
            input_string: str,
            start: str,
            tree: ParseTree,
            exception: Optional[Type[Exception]] = None
    ) -> None:
        with self.subTest(string=input_string):
            if exception is None:
                self.assertEqual(table.analyze(input_string, start), tree)
            else:
                with self.assertRaises(exception):
                    table.analyze(input_string, start)

    def test_case1(self) -> None:
        """Test for syntax analysis from table."""
        terminals = {"(", ")", "i", "+", "*", "$"}
        non_terminals = {"E", "T", "X", "Y"}
        cells = [('E', '(', 'TX'),
                 ('E', 'i', 'TX'),
                 ('T', '(', '(E)'),
                 ('T', 'i', 'iY'),
                 ('X', '+', '+E'),
                 ('X', ')', ''),
                 ('X', '$', ''),
                 ('Y', '*', '*T'),
                 ('Y', '+', ''),
                 ('Y', ')', ''),
                 ('Y', '$', '')]
        table = LL1Table(non_terminals, terminals)
        for (nt, t, body) in cells:
            table.add_cell(nt, t, body)

        self._check_analyze(table, "i*i$", "E")
        self._check_analyze(table, "i*i+i$", "E")
        self._check_analyze(table, "i*i+i+(i*i)$", "E")
        self._check_analyze(table, "a", "E", exception=SyntaxError)
        self._check_analyze(table, "(i$", "E", exception=SyntaxError)
        self._check_analyze(table, "i*i$i", "E", exception=SyntaxError)
        self._check_analyze(table, "i*i", "E", exception=SyntaxError)
        self._check_analyze(table, "+i*i", "E", exception=SyntaxError)

    def test_case2(self) -> None:
        """Test for syntax analysis from grammar."""
        grammar_str = """
        E -> TX
        X -> +E
        X ->
        T -> iY
        T -> (E)
        Y -> *T
        Y ->
        """

        grammar = GrammarFormat.read(grammar_str)

        self._check_analyze_from_grammar(grammar, "i*i$", "E")
        self._check_analyze_from_grammar(grammar, "i*i+i$", "E")
        self._check_analyze_from_grammar(grammar, "i*i+i+(i*i)$", "E")
        self._check_analyze_from_grammar(grammar, "a", "E", exception=SyntaxError)
        self._check_analyze_from_grammar(grammar, "(i$", "E", exception=SyntaxError)
        self._check_analyze_from_grammar(grammar, "i*i$i", "E", exception=SyntaxError)
        self._check_analyze_from_grammar(grammar, "i*i", "E", exception=SyntaxError)
        self._check_analyze_from_grammar(grammar, "+i*i", "E", exception=SyntaxError)

    def test_case3(self) -> None:
        """Test for parse tree construction."""
        terminals = {"(", ")", "i", "+", "*", "$"}
        non_terminals = {"E", "T", "X", "Y"}
        cells = [('E', '(', 'TX'),
                 ('E', 'i', 'TX'),
                 ('T', '(', '(E)'),
                 ('T', 'i', 'iY'),
                 ('X', '+', '+E'),
                 ('X', ')', ''),
                 ('X', '$', ''),
                 ('Y', '*', '*T'),
                 ('Y', '+', ''),
                 ('Y', ')', ''),
                 ('Y', '$', '')]
        table = LL1Table(non_terminals, terminals)
        for (nt, t, body) in cells:
            table.add_cell(nt, t, body)

        t01 = ParseTree("")
        t02 = ParseTree("X", [t01])
        t03 = ParseTree("")
        t04 = ParseTree("Y", [t03])
        t05 = ParseTree("i")
        t06 = ParseTree("T", [t05, t04])
        t07 = ParseTree("*")
        t08 = ParseTree("Y", [t07, t06])
        t09 = ParseTree("i")
        t10 = ParseTree("T", [t09, t08])
        tree = ParseTree("E", [t10, t02])
        
        self._check_parse_tree(table, "i*i$", "E", tree)

    def test_parenthesized_expression_tree(self) -> None:
        """Comprueba la construcción exacta del árbol de derivación para '(i)$'."""
        grammar = GrammarFormat.read("""
        E -> TX
        X -> +E
        X ->
        T -> iY
        T -> (E)
        Y -> *T
        Y ->
        """)
        table = grammar.get_ll1_table()
        self.assertIsNotNone(table)

        inner_e = ParseTree("E", [
            ParseTree("T", [ParseTree("i"), ParseTree("Y", [ParseTree("")])]),
            ParseTree("X", [ParseTree("")]),
        ])
        expected_tree = ParseTree("E", [
            ParseTree("T", [ParseTree("("), inner_e, ParseTree(")")]),
            ParseTree("X", [ParseTree("")]),
        ])
        self._check_parse_tree(table, "(i)$", "E", expected_tree)

    def test_terminal_mismatch_raises_syntax_error(self) -> None:
        """Comprueba que un terminal inesperado en la pila lanza SyntaxError."""
        grammar = GrammarFormat.read("S -> ab")
        table = grammar.get_ll1_table()
        self.assertIsNotNone(table)
        self._check_analyze(table, "aa$", "S", exception=SyntaxError)


if __name__ == '__main__':
    unittest.main()