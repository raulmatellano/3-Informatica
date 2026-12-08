# Autores: Raúl Matellano  y Jorge Palomino

import unittest
from typing import AbstractSet

from src.grammar import Grammar
from src.utils import GrammarFormat


class TestFollow(unittest.TestCase):
    def _check_follow(
        self,
        grammar: Grammar,
        symbol: str,
        follow_set: AbstractSet[str],
    ) -> None:
        with self.subTest(string=f"Follow({symbol}), expected {follow_set}"):
            computed_follow = grammar.compute_follow(symbol)
            self.assertEqual(computed_follow, follow_set)

    def test_case1(self) -> None:
        """Test Case 1."""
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
        self._check_follow(grammar, "E", {'$', ')'})
        self._check_follow(grammar, "T", {'$', ')', '+'})
        self._check_follow(grammar, "X", {'$', ')'})
        self._check_follow(grammar, "Y", {'$', ')', '+'})

    def test_repeated_nonterminal_and_nullable_suffix(self) -> None:
        """Comprueba un no terminal repetido en una regla y sufijos anulables."""
        grammar_str = """
        S -> ABaA
        A -> b
        A ->
        B -> c
        B ->
        """
        grammar = GrammarFormat.read(grammar_str)
        self._check_follow(grammar, "S", {'$'})
        self._check_follow(grammar, "A", {'c', 'a', '$'})
        self._check_follow(grammar, "B", {'a'})

    def test_invalid_symbol_raises_value_error(self) -> None:
        """Comprueba que pedir SIGUIENTE de un terminal o símbolo inexistente lanza ValueError."""
        grammar = GrammarFormat.read("S -> a")
        for invalid in ["a", "$", "", "?"]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                grammar.compute_follow(invalid)


if __name__ == '__main__':
    unittest.main()