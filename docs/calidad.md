# Reglas de calidad de datos SEPA

Hallazgos sobre los archivos del 2026-12-06. Salvo que se indique otra cosa, los
ejemplos son del comercio 3 (DEHEZA), carpeta `PRUEBA`.

| # | Regla | Estado |
|---|-------|--------|
| 1 | Descartar el pie de 2 líneas y guardar su fecha | Aplicada en `src/explorar_duckdb.py` |
| 2 | Leer los IDs como texto | Aplicada en `src/explorar_duckdb.py` |
| 3 | Usar `productos_ean` para distinguir EAN de código interno | Pendiente, capa posterior |
| 4 | Marcar comercios con fecha de actualización vieja | Pendiente, capa posterior |
| 5 | No calcular $/kg o $/litro si la presentación no lo permite | Pendiente, capa posterior |

## 1. Pie de 2 líneas

Cada CSV termina con una línea vacía y otra con la fecha:

```
 
Ultima actualizacion: 2026-12-05T16:00:01-03:00
```

- La línea "vacía" puede contener un espacio.
- El texto varía entre comercios: `Ultima actualizacion`, `Última actualización`,
  `Ultima Actualizacion`. Se compara sin tildes ni mayúsculas.

**Tratamiento:** se descartan ambas filas y la fecha se guarda como texto en la
columna `archivo_ultima_actualizacion`. Si no hay exactamente 2 líneas de pie, o
falta la fecha, el script termina con error.

## 2. IDs como texto

`id_comercio`, `id_producto` (EAN o código interno) y `comercio_cuit` son
identificadores, no cantidades. Leído como número, `0000000023897` pasa a ser
`23897` y deja de coincidir con el original.

**Tratamiento:** se leen todas las columnas como texto (`all_varchar`).

## 3. `productos_ean`: EAN o código interno

| Valor | Significado de `id_producto` | Filas | Ejemplo |
|-------|------------------------------|------:|---------|
| 1 | EAN (código de barras) | 7420 | `7791813434412` |
| 0 | Código interno del comercio | 1530 | `0000000023897` |

Los dos tienen 13 dígitos en este archivo, así que el largo no los distingue.

**Tratamiento:** comparar productos entre comercios solo con `productos_ean = 1`.
Un código interno solo tiene sentido junto con su `id_comercio`.

## 4. Fecha de actualización vieja

Que un archivo esté en la publicación del día no garantiza precios de ese día.
Hay dos fechas y pueden no coincidir:

| Comercio | `comercio_ultima_actualizacion` | Pie de `comercio.csv` |
|----------|---------------------------------|-----------------------|
| 47 (Cooperativa de Patagones y Viedma) | 2025-06-11 | 2025-06-11 |
| 11 (DORINKA) | 2021-04-03 | 2026-12-06 |

El 47 parece desactualizado. En el 11, la fecha vieja está solo en la columna, por
lo que esa columna sola no alcanza para descartar un comercio.

**Tratamiento:** comparar la fecha del pie con la de publicación y marcar los
comercios atrasados, sin borrarlos. Falta definir cuántos días se toleran.

## 5. Presentaciones que no permiten calcular $/kg o $/litro

Las 8950 filas de productos informan `1.00 unidad` como presentación y `1 unidad`
como referencia. El contenido real aparece, a veces, solo en la descripción:

| Descripción | Presentación informada |
|-------------|------------------------|
| `7UP FREE PET X 1.5L` | 1.00 unidad |
| `AGUILA EXTRAFINO 60% CACAO X 150 GR` | 1.00 unidad |
| `AFEITADORA BIC COMFORT  3` | 1.00 unidad |

En estas filas `productos_precio_referencia` es un precio por unidad, no por kg o litro.

**Tratamiento:** calcular $/kg o $/litro solo si la unidad es de peso o volumen; si
no, dejarlo nulo. Extraer el contenido desde la descripción sería un paso aparte,
marcado como dato inferido.
