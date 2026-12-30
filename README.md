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

En PowerShell (Windows):

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Si `py` no existe, usar `python`. Si `Activate.ps1` está bloqueado por la
política de ejecución, habilitar scripts para el usuario actual
(`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`) o usar directamente
`.\.venv\Scripts\python.exe` en lugar de activar el entorno.

## Uso

El script espera `comercio.csv`, `sucursales.csv` y `productos.csv` en
`data/sepa_domingo/2026-12-06/PRUEBA/`. Para usar otra carpeta, cambiar `DIR_CSV`
en el script.

```bash
python src/explorar_duckdb.py
```

En PowerShell:

```powershell
python src\explorar_duckdb.py
```

Sin activar el entorno: `.\.venv\Scripts\python.exe src\explorar_duckdb.py`.

Escribe `data/parquet/<tabla>.parquet` e imprime filas y tamaño CSV vs Parquet.
Todas las columnas quedan como texto. La fecha del pie de cada archivo se guarda en
`archivo_ultima_actualizacion`.
