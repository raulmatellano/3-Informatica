# P3 2026/27: material del alumnado

El enunciado completo está en `Enunciado_P3.pdf` (fuente: `Enunciado_P3.md`).
El paquete contiene los esqueletos de **todos los ejercicios de programación**,
lexers e infraestructura de PLY, tests públicos y ejemplos pequeños para clase.

Usad Python 3.10 o posterior en vuestro entorno habitual:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -v
```

No es necesario crear un entorno nuevo. Los tests fallan con `NotImplementedError`
hasta completar los ejercicios. Las gramáticas LALR están escritas en los docstrings
para orientar la implementación de las acciones; se incluye un ejemplo resuelto
para contar las c y otro para transformar un token STRING en su valor.

Completad `src/grammar.py`, `src/g1_parser.py` y `src/json_parser.py`. Conservad las
interfaces. No modifiquéis `src/utils.py`, los lexers ni `src/parser_support.py`.
La infraestructura vincula cada parser a su lexer y no reutiliza tablas antiguas.

Para ejecutar solo un bloque:

```bash
# E1–E4; no requieren PLY
python -m unittest -v test_analyze test_first test_follow test_ll1_table test_contracts
# E5
python -m unittest -v test_g1
# E6.1/E6.2
python -m unittest -v test_json test_json_examples
```

Las pruebas públicas no son exhaustivas. Añadid los casos solicitados y sus breves
explicaciones. Los tests de integración de `test_analyze.py` necesitan E2–E4, pero
las pruebas de tabla suministrada y de casillas permiten comprobar E1/E4 por separado.

## Demostraciones

Desde este directorio, una vez completado el ejercicio correspondiente:

```bash
python demo.py ll1 --grammar examples/grammars/expressions.txt --input 'i+i*i$' '(i$' --trace
python demo.py ll1 --grammar-text 'S -> aSb; S ->' --input '$' 'aabb$' 'aab$'
python demo.py g1 --input 'abcc' 'aabbcc'
python demo.py json --input '{"title":"Toy Story","genres":["Animation"]}'
python demo.py json --input-file examples/json/movies.json --summary
```

`--grammar` recibe un archivo con una producción por línea, igual que el formato
original de `utils.py`; el axioma es el primer no terminal. `--grammar-text` permite
separar producciones con `;`. Para alternativas se repite la parte izquierda (no
se usa `|` dentro del archivo). Se admiten comentarios de línea y `λ` como notación
de producción vacía en esta utilidad de demostración.

En LL(1) se muestran FIRST, FOLLOW, las casillas no vacías y el árbol devuelto por
vuestra implementación. `--trace` muestra las producciones de ese árbol en orden
de derivación por la izquierda; no es una traza de la pila interna del alumno.
En LALR, `--trace` muestra la traza real de desplazamientos/reducciones de PLY en
stderr. `--parser-out ruta` guarda la tabla y los estados LALR.

Salida: 0 si todas las entradas se aceptan; 1 si alguna se rechaza o la gramática no
es LL(1); 2 para código pendiente o errores de configuración. Un rechazo esperado
es normal al demostrar ejemplos inválidos. `null` es aceptado y produce `None`.

Los datos pequeños están documentados en `examples/json/README.md`. Se incluyen
casos válidos, un duplicado, un error de sintaxis y JSON estándar fuera del subconjunto.
Véase `DEMO_CLASE.md` para una secuencia de demostración.
