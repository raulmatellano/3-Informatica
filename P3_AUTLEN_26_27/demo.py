#!/usr/bin/env python3
"""Demostraciones de P3 usando el código seleccionado (no implementa un parser)."""
import argparse
import importlib
from pathlib import Path
import pprint
import sys


def display_tree(tree, level=0):
    print('  ' * level + (tree.root or 'ε'))
    for child in tree.children:
        display_tree(child, level + 1)


def display_derivation(tree):
    if tree.children:
        rhs = ''.join(child.root for child in tree.children) or 'ε'
        print(f'  {tree.root} -> {rhs}')
        for child in tree.children:
            display_derivation(child)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--code-dir', type=Path, default=Path(__file__).resolve().parent,
                     help='Directorio que contiene src/ (por defecto, este material)')
    commands = cli.add_subparsers(dest='mode', required=True)
    ll1 = commands.add_parser('ll1', help='Gramática LL(1), conjuntos, tabla y árbol')
    source = ll1.add_mutually_exclusive_group(required=True)
    source.add_argument('--grammar', type=Path, help='Archivo: una producción por línea')
    source.add_argument('--grammar-text', help='Producciones separadas por ; o saltos de línea')
    for mode in (ll1, commands.add_parser('g1'), commands.add_parser('json')):
        mode.add_argument('--input', nargs='+', default=[], help='Una o varias entradas literales')
        mode.add_argument('--input-file', type=Path, help='Una entrada completa desde un archivo UTF-8')
        mode.add_argument('--trace', action='store_true', help='Derivación LL(1) o traza LALR de PLY')
        if mode is not ll1:
            mode.add_argument('--parser-out', type=Path, help='Generar estados y tabla LALR en este archivo')
            mode.add_argument('--summary', action='store_true', help='Resumir resultados grandes')
    args = cli.parse_args(argv)
    code = args.code_dir.resolve()
    if not (code / 'src').is_dir():
        cli.error(f'No existe src/ en {code}')
    sys.path.insert(0, str(code))
    inputs = [(repr(s), s) for s in args.input]
    try:
        if args.input_file:
            inputs.append((str(args.input_file), args.input_file.read_text(encoding='utf-8')))
        if args.mode == 'll1':
            from src.grammar import SyntaxError as LL1SyntaxError
            from src.utils import GrammarFormat, FormatParseError
            description = (args.grammar.read_text(encoding='utf-8') if args.grammar
                           else args.grammar_text.replace(';', '\n'))
            # Comentarios y λ en archivos de demostración se adaptan al formato original.
            description = '\n'.join(line for line in description.splitlines()
                                    if line.strip() and not line.lstrip().startswith('#'))
            description = description.replace('λ', '')
            try:
                grammar = GrammarFormat.read(description)
            except FormatParseError as exc:
                cli.error(str(exc))
            print(f'Axioma: {grammar.axiom}')
            for symbol in sorted(grammar.non_terminals):
                first = ', '.join('ε' if x == '' else x for x in sorted(grammar.compute_first(symbol)))
                follow = ', '.join(sorted(grammar.compute_follow(symbol)))
                print(f'FIRST({symbol}) = {{{first}}}; FOLLOW({symbol}) = {{{follow}}}')
            table = grammar.get_ll1_table()
            if table is None:
                print('La gramática no es LL(1): hay conflictos en la tabla.')
                return 1
            print('Tabla LL(1), casillas no vacías:')
            for nt in sorted(table.non_terminals):
                for terminal in sorted(table.terminals):
                    rhs = table.cells[nt][terminal]
                    if rhs is not None:
                        print(f'  M[{nt}, {terminal}] = {nt} -> {rhs or "ε"}')
            parse = lambda text: table.analyze(text, grammar.axiom)
            errors = (LL1SyntaxError, ValueError)
        else:
            module = importlib.import_module(f'src.{"g1" if args.mode == "g1" else "json"}_parser')
            if args.parser_out:
                module.parser.build(debugfile=args.parser_out)
                print(f'Tabla LALR escrita en {args.parser_out}')
            parse = lambda text: module.parser.parse(text, debug=args.trace)
            errors = (SyntaxError, ValueError)
        if not inputs and args.mode != 'll1':
            cli.error('Indica --input o --input-file')
        rejected = False
        for label, text in inputs:
            print(f'\nEntrada: {label}', flush=True)
            try:
                result = parse(text)
            except errors as exc:
                print(f'RECHAZADA ({type(exc).__name__}): {exc}')
                rejected = True
                continue
            if args.mode == 'g1' and result is False:
                print('RECHAZADA: False')
                rejected = True
            elif args.mode == 'll1':
                print('ACEPTADA. Árbol:')
                display_tree(result)
                if args.trace:
                    print('Producciones aplicadas (derivación por la izquierda):')
                    display_derivation(result)
            else:
                print(f'ACEPTADA. Tipo Python: {type(result).__name__}')
                if args.summary and isinstance(result, (dict, list, str)):
                    print(f'Elementos/caracteres: {len(result)}')
                else:
                    pprint.pprint(result, sort_dicts=False, width=90)
        return int(rejected)
    except NotImplementedError as exc:
        print(f'PENDIENTE: {exc}. Completa el ejercicio o selecciona una solución con --code-dir.', file=sys.stderr)
        return 2
    except (OSError, ValueError, AssertionError) as exc:
        print(f'Error de configuración: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
