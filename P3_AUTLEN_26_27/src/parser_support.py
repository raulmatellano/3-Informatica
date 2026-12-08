"""Infraestructura PLY suministrada: lexer explícito y errores sin recuperación.

Se construye la tabla al usar el parser por primera vez. No se escriben ni se
reutilizan parsetab.py. Una excepción de programación nunca se convierte en éxito.
La misma instancia se puede reutilizar secuencialmente, no concurrentemente.
"""
from pathlib import Path
import ply.yacc as yacc


class Parser:
    def __init__(self, module, lexer_factory, start, invalid_is_false=False):
        self.module = module
        self.lexer_factory = lexer_factory
        self.start = start
        self.invalid_is_false = invalid_is_false
        self._parser = None

    def build(self, debugfile=None, errorlog=None):
        options = dict(module=self.module, start=self.start, method='LALR',
                       write_tables=False, debug=debugfile is not None,
                       tabmodule='_p3_no_cache_' + self.module.__name__.replace('.', '_'))
        if debugfile is not None:
            path = Path(debugfile).resolve()
            path.parent.mkdir(parents=True, exist_ok=True)
            options.update(debugfile=str(path), outputdir=str(path.parent))
        if errorlog is not None:
            options['errorlog'] = errorlog
        if debugfile is not None:
            # PLY no cierra el archivo que abre por defecto; controlamos su vida.
            with path.open('w', encoding='utf-8') as stream:
                options['debuglog'] = yacc.PlyLogger(stream)
                self._parser = yacc.yacc(**options)
        else:
            self._parser = yacc.yacc(**options)
        return self._parser

    def parse(self, text, *, debug=False):
        if self._parser is None:
            self.build()
        lexer = self.lexer_factory()
        try:
            return self._parser.parse(text, lexer=lexer, debug=debug)
        except SyntaxError:
            if self.invalid_is_false:
                return False
            raise


def syntax_error(token):
    if token is None:
        raise SyntaxError('Fin de entrada inesperado')
    raise SyntaxError(f'Token inesperado {token.value!r} en posición {token.lexpos}')
