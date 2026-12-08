# Guion breve para clase

Órdenes desde el directorio del material; se necesita una implementación completada.
El profesor puede ejecutar los mismos argumentos con `python tools/demo.py` desde
P3 para usar la referencia, anteponiendo `Reference_Material/` a las rutas de ejemplos.
El material público no contiene la solución.

## 1. Pasar una gramática y comparar entradas

```bash
python demo.py ll1 --grammar-text 'S -> aSb; S ->' --input '$' 'ab$' 'aabb$' 'aab$' --trace
```

Antes de ejecutar, preguntar qué cadenas se aceptarán y por qué FOLLOW(S) contiene
`b` y `$`. Se muestran los conjuntos, la tabla, los árboles y las producciones
aplicadas. La última cadena se rechaza (código de salida 1).

## 2. Expresiones desde un archivo

```bash
python demo.py ll1 --grammar examples/grammars/expressions.txt --input 'i+i*i$' '(i+i)*i$' '(i$' --trace
```

Comparar el árbol de suma con el de producto. La última entrada no tiene el
paréntesis de cierre. El `$` se pasa explícitamente y no es un nodo del árbol.

```bash
python demo.py ll1 --grammar examples/grammars/conflict.txt
```

Preguntar qué sucede en M[A,a]: A -> a compite con A -> ε porque a pertenece a FOLLOW(A).

## 3. Sintaxis frente a atributos

```bash
python demo.py g1 --input 'c' 'abcc' 'aabbcc' 'abaaabbccc'
```

`aabbcc` tiene la estructura a*b*c*, pero falla la condición de contadores.
`abaaabbccc` falla sintácticamente y no debe aceptarse por tener un sufijo válido.

## 4. JSON: valores, duplicados y una traza corta

```bash
python demo.py json --input '{"title":"Toy Story","genres":["Animation"],"rating":null}'
python demo.py json --input '{"a":1,"a":2}' '{"a":{"a":1}}' '[1,]' 'null'
python demo.py json --input '[1,true]' --trace --parser-out /tmp/p3-json-parser.out
```

Preguntar qué tipo de Python se sintetiza en `pair`, `members` y `elements`.
Distinguir `ValueError` por duplicados, `SyntaxError` por sintaxis y `None` válido.
La traza PLY va a stderr y el resultado a stdout; para proyectarlos en una única
secuencia puede añadirse `2>&1` al comando. Reservar las trazas para entradas cortas.

## 5. Datos reales y test fácil de repetir

```bash
python demo.py json --input-file examples/json/movies.json
python demo.py json --input-file examples/json/properties.json --summary
python demo.py json --input-file examples/json/stays.json --summary
python -m unittest -v test_json_examples
```

Los tres archivos son proyecciones pequeñas de las muestras originales del profesor.
El test compara los valores con `json.loads`; el parser que se evalúa sigue siendo
el implementado con PLY. Los detalles de selección están en `examples/json/README.md`.

```bash
python demo.py json --input-file examples/json/outside_subset.json
```

Este último es JSON estándar válido, pero utiliza un escape prohibido en la práctica.
Sirve para recordar que estamos implementando un subconjunto deliberado.
