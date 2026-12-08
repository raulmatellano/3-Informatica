from __future__ import annotations

from collections import deque
from typing import AbstractSet, Collection, MutableSet, Optional, Dict, List, Optional

class RepeatedCellError(Exception):
    """Exception for repeated cells in LL(1) tables."""

class SyntaxError(Exception):
    """Exception for parsing errors."""

class Grammar:
    """
    Class that represents a grammar.

    Args:
        terminals: Terminal symbols of the grammar.
        non_terminals: Non terminal symbols of the grammar.
        productions: Dictionary with the production rules for each non terminal
          symbol of the grammar.
        axiom: Axiom of the grammar.

    """

    def __init__(
        self,
        terminals: AbstractSet[str],
        non_terminals: AbstractSet[str],
        productions: Dict[str, List[str]],
        axiom: str,
    ) -> None:
        if terminals & non_terminals:
            raise ValueError(
                "Intersection between terminals and non terminals "
                "must be empty.",
            )

        if axiom not in non_terminals:
            raise ValueError(
                "Axiom must be included in the set of non terminals.",
            )

        if non_terminals != set(productions.keys()):
            raise ValueError(
                f"Set of non-terminals and productions keys should be equal."
            )
        
        for nt, rhs in productions.items():
            if not rhs:
                raise ValueError(
                    f"No production rules for non terminal symbol {nt} "
                )
            for r in rhs:
                for s in r:
                    if (
                        s not in non_terminals
                        and s not in terminals
                    ):
                        raise ValueError(
                            f"Invalid symbol {s}.",
                        )

        self.terminals = terminals
        self.non_terminals = non_terminals
        self.productions = productions
        self.axiom = axiom

        # Cachés para no recalcular PRIMERO y SIGUIENTE varias veces
        self._first_cache: Optional[Dict[str, set[str]]] = None
        self._follow_cache: Optional[Dict[str, set[str]]] = None

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}("
            f"terminals={self.terminals!r}, "
            f"non_terminals={self.non_terminals!r}, "
            f"axiom={self.axiom!r}, "
            f"productions={self.productions!r})"
        )

    def _compute_first_of_sequence(
        self,
        sequence: str,
        first_nt: Dict[str, set[str]],
    ) -> set[str]:
        """
        Calcula el conjunto PRIMERO de una secuencia de símbolos (ej. 'TX' o 'Y+i')
        a partir de los conjuntos PRIMERO ya conocidos de los no terminales.
        """
        if sequence == "":
            return {""}

        result: set[str] = set()

        for symbol in sequence:
            if symbol in self.terminals:
                result.add(symbol)
                return result
            else:
                symbol_first = first_nt[symbol]
                for item in symbol_first:
                    if item != "":
                        result.add(item)

                if "" not in symbol_first:
                    return result

        result.add("")
        return result

    def _build_first_sets(self) -> Dict[str, set[str]]:
        """
        Calcula el conjunto PRIMERO de todos los no terminales mediante pasadas
        sucesivas hasta que ningún conjunto cambie.
        """
        first_nt: Dict[str, set[str]] = {nt: set() for nt in self.non_terminals}

        changed = True
        while changed:
            changed = False
            for nt, rules in self.productions.items():
                for rhs in rules:
                    rhs_first = self._compute_first_of_sequence(rhs, first_nt)
                    if not rhs_first.issubset(first_nt[nt]):
                        first_nt[nt].update(rhs_first)
                        changed = True

        return first_nt

    def _build_follow_sets(self) -> Dict[str, set[str]]:
        """
        Calcula el conjunto SIGUIENTE de todos los no terminales mediante pasadas
        sucesivas hasta que ningún conjunto cambie.
        """
        if self._first_cache is None:
            self._first_cache = self._build_first_sets()

        follow_nt: Dict[str, set[str]] = {nt: set() for nt in self.non_terminals}
        follow_nt[self.axiom].add("$")

        changed = True
        while changed:
            changed = False
            for nt, rules in self.productions.items():
                for rhs in rules:
                    for i, symbol in enumerate(rhs):
                        if symbol in self.non_terminals:
                            rest = rhs[i + 1 :]
                            first_rest = self._compute_first_of_sequence(
                                rest, self._first_cache
                            )

                            for item in first_rest:
                                if item != "" and item not in follow_nt[symbol]:
                                    follow_nt[symbol].add(item)
                                    changed = True

                            if "" in first_rest:
                                if not follow_nt[nt].issubset(follow_nt[symbol]):
                                    follow_nt[symbol].update(follow_nt[nt])
                                    changed = True

        return follow_nt


    def compute_first(self, sentence: str) -> AbstractSet[str]:
        """
        Method to compute the first set of a string.

        Args:
            str: string whose first set is to be computed.

        Returns:
            First set of str.
        """
        valid_symbols = self.terminals | self.non_terminals
        for symbol in sentence:
            if symbol not in valid_symbols:
                raise ValueError(f"Invalid symbol {symbol!r}.")

        if self._first_cache is None:
            self._first_cache = self._build_first_sets()

        return self._compute_first_of_sequence(sentence, self._first_cache)


    def compute_follow(self, symbol: str) -> AbstractSet[str]:
        """
        Method to compute the follow set of a non-terminal symbol.

        Args:
            symbol: non-terminal whose follow set is to be computed.

        Returns:
            Follow set of symbol.
        """
        if symbol not in self.non_terminals:
            raise ValueError(f"Invalid non-terminal symbol {symbol!r}.")

        if self._follow_cache is None:
            self._follow_cache = self._build_follow_sets()

        return set(self._follow_cache[symbol])


    def get_ll1_table(self) -> Optional[LL1Table]:
        """
        Method to compute the LL(1) table.

        Returns:
            LL(1) table for the grammar, or None if the grammar is not LL(1).
        """
        table = LL1Table(self.non_terminals, self.terminals | {"$"})

        for nt, rules in self.productions.items():
            for rhs in rules:
                first_rhs = self.compute_first(rhs)

                for terminal in first_rhs:
                    if terminal != "":
                        try:
                            table.add_cell(nt, terminal, rhs)
                        except RepeatedCellError:
                            return None

                if "" in first_rhs:
                    follow_nt = self.compute_follow(nt)
                    for terminal in follow_nt:
                        try:
                            table.add_cell(nt, terminal, rhs)
                        except RepeatedCellError:
                            return None

        return table


    def is_ll1(self) -> bool:
        return self.get_ll1_table() is not None


class LL1Table:
    """
    LL1 table. Initially all cells are set to None (empty). Table cells
    must be filled by calling the method add_cell.

    Args:
        non_terminals: Set of non terminal symbols.
        terminals: Set of terminal symbols.

    """

    def __init__(
        self,
        non_terminals: AbstractSet[str],
        terminals: AbstractSet[str],
    ) -> None:

        if terminals & non_terminals:
            raise ValueError(
                "Intersection between terminals and non terminals "
                "must be empty.",
            )

        self.terminals: AbstractSet[str] = terminals
        self.non_terminals: AbstractSet[str] = non_terminals
        self.cells: Dict[str, Dict[str, Optional[str]]] = {nt: {t: None for t in terminals} for nt in non_terminals}

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}("
            f"terminals={self.terminals!r}, "
            f"non_terminals={self.non_terminals!r}, "
            f"cells={self.cells!r})"
        )

    def add_cell(self, non_terminal: str, terminal: str, cell_body: str) -> None:
        """
        Adds a cell to an LL(1) table.

        Args:
            non_terminal: Non termial symbol (row)
            terminal: Terminal symbol (column)
            cell_body: content of the cell 

        Raises:
            RepeatedCellError: if trying to add a cell already filled.
        """
        if non_terminal not in self.non_terminals:
            raise ValueError(
                "Trying to add cell for non terminal symbol not included "
                "in table.",
            )
        if terminal not in self.terminals:
            raise ValueError(
                "Trying to add cell for terminal symbol not included "
                "in table.",
            )
        if not all(x in self.terminals | self.non_terminals for x in cell_body):
            raise ValueError(
                "Trying to add cell whose body contains elements that are "
                "not either terminals nor non terminals.",
            )            
        if self.cells[non_terminal][terminal] is not None:
            raise RepeatedCellError(
                f"Repeated cell ({non_terminal}, {terminal}).")
        else:
            self.cells[non_terminal][terminal] = cell_body

    def analyze(self, input_string: str, start: str) -> ParseTree:
        """
        Method to analyze a string using the LL(1) table.

        Args:
            input_string: string to analyze.
            start: initial symbol.

        Returns:
            Complete derivation tree. Epsilon leaves have root ""; the end marker
            "$" is not a tree node. input_string includes one trailing "$".

        Raises:
            SyntaxError: if the input string is not syntactically correct.
        """
        # 1. El símbolo inicial debe ser un no terminal válido de la tabla
        if start not in self.non_terminals:
            raise ValueError(f"Start symbol {start!r} is not a non-terminal.")

        # 2. La entrada debe acabar con exactamente un '$' y no tener más '$' dentro
        if not input_string.endswith("$") or input_string.count("$") != 1:
            raise SyntaxError("Input string must end with a single '$' marker.")

        # 3. Todos los caracteres de la entrada deben existir en las columnas de la tabla
        for ch in input_string:
            if ch not in self.terminals:
                raise SyntaxError(f"Unknown terminal symbol {ch!r} in input.")

        # 4. Preparamos la raíz del árbol y la pila con ('$', None) en el fondo y (start, root) encima
        root = ParseTree(start)
        stack: List[tuple[str, Optional[ParseTree]]] = [("$", None), (start, root)]
        pos = 0

        # 5. Bucle principal de análisis descendente
        while stack:
            top_symbol, top_node = stack.pop()
            current_char = input_string[pos]

            if top_symbol == "$":
                # Solo aceptamos si también hemos llegado al '$' final de la entrada
                if current_char == "$":
                    return root
                raise SyntaxError("Unexpected trailing input after end marker.")

            elif top_symbol in self.terminals:
                # Si la cima es un terminal, debe coincidir con el carácter actual
                if top_symbol == current_char:
                    pos += 1
                else:
                    raise SyntaxError(
                        f"Expected {top_symbol!r}, found {current_char!r}."
                    )

            else:
                # Si la cima es un no terminal, consultamos la regla en la tabla
                production = self.cells[top_symbol].get(current_char)
                if production is None:
                    raise SyntaxError(
                        f"No production for ({top_symbol!r}, {current_char!r})."
                    )

                assert top_node is not None
                if production == "":
                    # Producción vacía: colgamos un único hijo "" y no apilamos nada
                    top_node.add_children([ParseTree("")])
                else:
                    # Creamos los hijos de izquierda a derecha para el árbol...
                    children = [ParseTree(sym) for sym in production]
                    top_node.add_children(children)
                    # ...pero los apilamos en orden inverso para procesar primero el de la izquierda
                    for sym, child in reversed(list(zip(production, children))):
                        stack.append((sym, child))

        raise SyntaxError("Unexpected end of stack during parsing.")
    
    
class ParseTree():
    """
    Parse Tree.

    Args:
        root: root node of the tree.
        children: list of children, which are also ParseTree objects.
    """
    def __init__(self, root: str, children: Optional[Collection[ParseTree]] = None) -> None:
        self.root = root
        self.children = list(children) if children is not None else []

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}({self.root!r}: {self.children})"
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, type(self)):
            return NotImplemented
        return (
            self.root == other.root
            and len(self.children) == len(other.children)
            and all([x.__eq__(y) for x, y in zip(self.children, other.children)])
        )

    def add_children(self, children: Collection[ParseTree]) -> None:
        self.children = list(children) if children is not None else []