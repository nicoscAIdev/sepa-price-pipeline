"""Pasa los 3 CSV crudos de un comercio SEPA a Parquet usando DuckDB.

Todas las columnas quedan como texto: la conversión de tipos (precios,
coordenadas, fechas) corresponde a una capa posterior.

Uso: python src/explorar_duckdb.py
"""

from pathlib import Path

import duckdb

RAIZ = Path(__file__).resolve().parent.parent
DIR_CSV = RAIZ / "data" / "sepa_domingo" / "2026-12-06" / "PRUEBA"
DIR_PARQUET = RAIZ / "data" / "parquet"
TABLAS = ["comercio", "sucursales", "productos"]

# Cada CSV termina con una línea en blanco y otra con la fecha de actualización
FILAS_PIE = 2


def procesar_tabla(con: duckdb.DuckDBPyConnection, tabla: str) -> dict:
    """Lee un CSV, separa el pie y escribe el Parquet. Devuelve un resumen."""
    ruta_csv = DIR_CSV / f"{tabla}.csv"
    ruta_parquet = DIR_PARQUET / f"{tabla}.parquet"

    # all_varchar: conserva los IDs como texto, con sus ceros a la izquierda.
    # null_padding: el pie tiene una sola columna; completa el resto con NULL.
    # quote/escape vacíos: una comilla en una descripción es un carácter más.
    crudo = con.read_csv(
        str(ruta_csv),
        sep="|",
        header=True,
        all_varchar=True,
        null_padding=True,
        quotechar="",
        escapechar="",
    )
    crudo.create(f"crudo_{tabla}")

    # El pie se reconoce por la primera columna (id_comercio). El texto cambia
    # entre comercios ("Última actualización", "Ultima Actualizacion"...), por
    # eso se compara sin tildes ni mayúsculas.
    primera = f'trim(coalesce("{crudo.columns[0]}", \'\'))'
    es_fecha = f"lower(strip_accents({primera})) LIKE 'ultima actualizacion%'"
    es_pie = f"({primera} = '' OR {es_fecha})"

    # Fecha: lo que sigue al primer ":" (la hora también contiene ":")
    # (fetchall cierra el resultado; con fetchone la conexión queda ocupada)
    [(filas_pie, fecha)] = con.execute(f"""
        SELECT count(*),
               max(CASE WHEN {es_fecha}
                   THEN trim(substr({primera}, strpos({primera}, ':') + 1)) END)
        FROM crudo_{tabla}
        WHERE {es_pie}
    """).fetchall()

    # Si el pie no es el esperado, se corta en vez de descartar datos en silencio
    if filas_pie != FILAS_PIE or not fecha:
        raise ValueError(
            f"{ruta_csv.name}: se esperaban {FILAS_PIE} líneas de pie con fecha; "
            f"se encontraron {filas_pie} (fecha: {fecha!r})"
        )

    # La fecha del pie se guarda como una columna más, también en texto
    datos = con.sql(
        f"SELECT *, ?::VARCHAR AS archivo_ultima_actualizacion "
        f"FROM crudo_{tabla} WHERE NOT {es_pie}",
        params=[fecha],
    )
    datos.write_parquet(str(ruta_parquet))

    [(filas,)] = con.read_parquet(str(ruta_parquet)).count("*").fetchall()
    return {
        "tabla": tabla,
        "filas": filas,
        "fecha": fecha,
        "kb_csv": ruta_csv.stat().st_size / 1024,
        "kb_parquet": ruta_parquet.stat().st_size / 1024,
    }


def main() -> None:
    DIR_PARQUET.mkdir(parents=True, exist_ok=True)

    with duckdb.connect() as con:  # base en memoria
        resumen = [procesar_tabla(con, tabla) for tabla in TABLAS]

    print(f"{'tabla':<12}{'filas':>8}{'CSV (KB)':>12}{'Parquet (KB)':>14}  última actualización")
    for r in resumen:
        print(
            f"{r['tabla']:<12}{r['filas']:>8}{r['kb_csv']:>12.1f}"
            f"{r['kb_parquet']:>14.1f}  {r['fecha']}"
        )


if __name__ == "__main__":
    main()
