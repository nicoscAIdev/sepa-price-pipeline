# sepa-price-pipeline

Pipeline de precios SEPA (Precios Claros, Argentina). Por ahora convierte los CSV
crudos de un comercio a Parquet, sin convertir tipos.

## Estructura

```
data/        Datos locales (no se versionan)
docs/        Documentación; reglas de calidad en calidad.md
notebooks/   Exploración
src/         Scripts
```

## Instalación

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Uso

El script espera `comercio.csv`, `sucursales.csv` y `productos.csv` en
`data/sepa_domingo/2026-12-06/PRUEBA/`. Para usar otra carpeta, cambiar `DIR_CSV`
en el script.

```bash
python src/explorar_duckdb.py
```

Escribe `data/parquet/<tabla>.parquet` e imprime filas y tamaño CSV vs Parquet.
Todas las columnas quedan como texto. La fecha del pie de cada archivo se guarda en
`archivo_ultima_actualizacion`.
