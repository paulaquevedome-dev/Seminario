# Sistema de Análisis Estático de Seguridad (SAST) en CI/CD

Herramienta en Python para analizar código fuente y cambios de commits en proyectos web universitarios, detectando vulnerabilidades alineadas con **OWASP Top 10** (credenciales en texto plano, inyección SQL, `eval()` y configuraciones inseguras), calculando un puntaje de seguridad y bloqueando integraciones riesgosas en el flujo de CI/CD sin modificar el código del estudiante.

## 1. Requisitos previos
- Python 3.10 o superior
- `pip` y `git`

## 2. Instalación
Clona el repositorio e instala las dependencias de desarrollo y pruebas:

`git clone [https://github.com/paulaquevedome-dev/Seminario.git]`
`cd Seminario`
`pip install pytest ruff`

## 3. Cómo ejecutar el proyecto

**Escaneo por línea de comandos (CLI)**
Analiza un archivo y devuelve código de salida `0` si es aprobado o `1` si es rechazado:
`python app.py escanear --archivo sast_engine.py`

**Panel docente y API REST local**
Inicia el servidor local en `[http://127.0.0.1:8080](http://127.0.0.1:8080)`:
`python app.py web`

**Pruebas automatizadas y revisión estática**
`pytest -v`
`ruff check .`

## 4. Estructura del repositorio
- `sast_engine.py`: motor de análisis estático (reglas OWASP Top 10, detección de credenciales, puntaje y reintentos).
- `database.py`: persistencia local en SQLite con cifrado/derivación (`SHA-256`) y variables de entorno.
- `app.py`: interfaz CLI, panel docente web y endpoints REST.
- `test_sast.py`: suite de pruebas unitarias y de integración con `pytest`.
- `pyproject.toml`: configuración del linter `ruff`.
- `.github/workflows/sast.yml`: pipeline de CI/CD en GitHub Actions.
- `docs/`: entregables de los módulos (propuesta, requisitos, diseño y revisión de seguridad).
- `bitacora_ia.md`: registro del uso de IA y verificación por fase.
- `informe_final.md` / `informe_final.pdf`: informe final del proyecto integrador.

## 5. Trazabilidad de hitos anteriores (Semanas 5 y 6)
- **Semana 5 (Contrato y función `detectar_credenciales_inseguras` — `HU-01`):** valida entradas `codigo_fuente: str -> dict` (`{"vulnerable": bool, "hallazgos": list}`), detectando credenciales en texto plano (`password`, `passwd`, `api_key`, `secret`) y excluyendo `os.getenv(...)`, verificado con `pytest -v`.
- **Semana 6 (Auditoría de seguridad y calidad):** revisión estática con `ruff`, informe de seguridad (`docs/06_revision_seguridad.md`) y limpieza de expresiones regulares.

## 6. Uso de IA
Se utilizó Gemini como apoyo en requisitos, diseño, código, pruebas y documentación, verificando cada salida mediante `pytest`, `ruff` y revisión humana registrada en `bitacora_ia.md`.

## 7. Autora y Licencia
- **Desarrolladora:** Paula Jimena Quevedo Medina
- **Institución:** Fundación Escuela Tecnológica de Neiva "Jesús Oviedo Pérez" (FET)
- **Licencia:** Uso académico / MIT