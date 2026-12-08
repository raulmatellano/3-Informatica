# Ejemplos JSON para clase

`movies.json`, `properties.json` y `stays.json` son proyecciones pequeñas de los
archivos facilitados por el profesor. Se conservan los valores de los campos
seleccionados; no se sustituyen caracteres ni se redondean números. Se omite un
campo seleccionado completo si no es representable en el subconjunto del enunciado.
No son copias completas de los documentos originales.

- `movies.json`: `movielens_sample_json/movies_small.json`. Primeros 3 registros; campos seleccionados: `_id`, `title`, `original_title`, `genres`, `budget`, `vote_average`, `vote_count`, `adult`. Campos seleccionados omitidos por incompatibilidad: ninguno.
- `properties.json`: `idealista_sample_json/20251116_175700_Madrid_dist_3.0_sale.json`. Primeros 3 registros; campos seleccionados: `propertyCode`, `price`, `size`, `rooms`, `bathrooms`, `municipality`, `propertyType`, `features`. Campos seleccionados omitidos por incompatibilidad: ninguno.
- `stays.json`: `airbnb_sample_json/sample_airbnb_small.json`. Primeros 3 registros; campos seleccionados: `_id`, `name`, `property_type`, `room_type`, `accommodates`, `bedrooms`, `beds`, `amenities`. Campos seleccionados omitidos por incompatibilidad: ninguno.

Los archivos originales se conservan en `Reference_Material/json-data` en el
repositorio docente y no se incluyen en el ZIP del alumnado. La extracción se
regenera con `tools/prepare_json_examples.py` desde el directorio de P3.

- `invalid_duplicate.json`: debe lanzar ValueError.
- `invalid_syntax.json`: debe lanzar SyntaxError.
- `outside_subset.json`: es JSON estándar válido, pero contiene un escape no
  admitido; debe lanzar SyntaxError en esta práctica.

Estos ejemplos son material de prueba, no la definición del lenguaje. La solución
no debe depender de los nombres de campos ni de la forma de estos documentos.
