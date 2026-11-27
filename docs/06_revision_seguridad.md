# Revisión de Calidad y Seguridad del Código

## 1. Herramientas Ejecutadas
* **Pruebas unitarias y de integración:** `pytest -v` → **8/8 pruebas aprobadas** (`sast_engine.py`, `database.py`, `app.py`).
* **Análisis estático y seguridad:** `ruff check --select E,F,B,S sast_engine.py database.py app.py`.

## 2. Hallazgos Detectados y Resueltos
1. **`E501` (Líneas > 88 caracteres en `sast_engine.py` y `app.py`):** se dividieron las cadenas y expresiones largas para cumplir con `line-length = 88` definido en `pyproject.toml`.
2. **`S607` (Ejecución parcial de proceso en `sast_engine.py`):** se reemplazó la llamada directa `"git"` en `subprocess.run` por `shutil.which("git")` para validar la ruta absoluta del ejecutable antes de invocarlo.
3. **Falso positivo en auto-escaneo:** al escanear `sast_engine.py`, las líneas que definen patrones (`"patron":` y `"sugerencia":`) activaban alertas; se excluyeron dichas claves de configuración en `analizar_owasp_top10`.

## 3. Hallazgos Documentados (No Bloqueantes)
* **`S101` (`Use of assert detected` en `test_sast.py`):** esperado y válido en suites de pruebas ejecutadas con `pytest`.
* **Protección de datos (`RNF-03`):** no existen credenciales reales ni secretos quemados en el repositorio; los fragmentos almacenados en SQLite se cifran con clave derivada de 256 bits (`SAST_SECRET_KEY` vía variable de entorno).