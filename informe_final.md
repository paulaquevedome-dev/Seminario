# Informe final del proyecto integrador

Proyecto: Sistema de Análisis Estático de Seguridad (SAST) en CI/CD para Laboratorios Web Universitarios

Estudiante: Paula Jimena Quevedo Medina

Repositorio: https://github.com/paulaquevedome-dev/Seminario

Fecha: 2026-11-27

## 1. Resumen

En los laboratorios de desarrollo web universitarios, los estudiantes suelen integrar código al repositorio principal con contraseñas en texto plano, inyecciones SQL o configuraciones inseguras por falta de controles automatizados previos al commit. Para resolverlo, se implementó un sistema SAST ligero en Python integrado en CI/CD que evalúa reglas OWASP Top 10, calcula un puntaje de seguridad y bloquea integraciones riesgosas sin modificar el código del estudiante. Se apoyó con IA (Gemini) en requisitos, diseño, código, pruebas y documentación, verificando cada propuesta con `pytest`, `ruff`, revisión humana y criterios de aceptación, logrando pruebas unitarias aprobadas y correcciones documentadas en bitácora y commits.

## 2. Problema y usuario

El problema afecta principalmente a dos usuarios en los laboratorios universitarios: los **estudiantes desarrolladores**, que necesitan saber antes de integrar si su código expone secretos o vulnerabilidades básicas, y los **docentes/administradores**, que requieren visibilidad y control sobre los riesgos de seguridad en los repositorios. Antes de contar con una revisión automatizada en el flujo de trabajo, estas fallas solían detectarse tarde durante revisiones manuales o pruebas tardías.

El sistema soluciona esto ejecutando verificaciones estáticas en el flujo de integración (`GitHub Actions` y CLI `app.py`) y ofreciendo un panel/API local para consultar reportes por grupo y auditorías (`database.py` y `sast_engine.py`). Documentos de referencia en el repositorio:
- Propuesta del proyecto: https://github.com/paulaquevedome-dev/Seminario/blob/principal/docs/01_propuesta.pdf
- Requisitos e historias de usuario: https://github.com/paulaquevedome-dev/Seminario/blob/principal/docs/02-requisitos.pdf

## 3. La IA en el ciclo de vida

| Módulo y fase | Qué hiciste con IA | Herramienta | Evidencia (enlace) | Cómo verificaste |
|---|---|---|---|---|
| 1. Fundamentos | Definir el problema del laboratorio web, enfoque SAST en CI/CD y estructura inicial del proyecto | Gemini | https://github.com/paulaquevedome-dev/Seminario/blob/principal/docs/01_banco.pdf y https://github.com/paulaquevedome-dev/Seminario/blob/principal/docs/01_propuesta.pdf | Contraste con el contexto del seminario y validación del alcance con el docente |
| 2. Requisitos | Estructurar actores, historias de usuario (`HU-01` a `HU-08`), criterios Gherkin y requisitos no funcionales | Gemini | https://github.com/paulaquevedome-dev/Seminario/blob/principal/docs/02-requisitos.pdf y https://github.com/paulaquevedome-dev/Seminario/blob/principal/bitacora_ia.md | Revisión de criterios de aceptación, priorización MoSCoW y coherencia con necesidades del usuario |
| 3. Diseño | Comparar alternativas arquitectónicas, definir ADR-001, modelo de datos en SQLite y endpoints/flujo CLI-web | Gemini | https://github.com/paulaquevedome-dev/Seminario/blob/principal/docs/03_diseno.pdf y https://github.com/paulaquevedome-dev/Seminario/blob/principal/bitacora_ia.md | Evaluación contra RNF-01, RNF-02 y RNF-03; descarte de componentes innecesarios |
| 4. Código | Generar y refactorizar funciones de análisis estático (`sast_engine.py`), persistencia (`database.py`) y CLI/web (`app.py`) | Gemini | https://github.com/paulaquevedome-dev/Seminario/blob/principal/sast_engine.py, https://github.com/paulaquevedome-dev/Seminario/blob/principal/database.py y https://github.com/paulaquevedome-dev/Seminario/blob/principal/app.py | Ejecución de `ruff` (`E,F,B,S`), revisión manual línea por línea y pruebas de integración |
| 5. Pruebas | Proponer casos de prueba y pruebas unitarias con `pytest` para escenarios normales, bordes y errores | Gemini | https://github.com/paulaquevedome-dev/Seminario/blob/principal/test_sast.py y https://github.com/paulaquevedome-dev/Seminario/blob/principal/bitacora_ia.md | Ejecución de `pytest -v` comprobando fallos ante errores y aprobación de casos válidos |
| 6. Operación | Apoyar configuración de pipeline CI/CD (`.github/workflows/sast.yml`), auditoría de seguridad y documentación | Gemini | https://github.com/paulaquevedome-dev/Seminario/blob/principal/.github/workflows/sast.yml, https://github.com/paulaquevedome-dev/Seminario/blob/principal/docs/06_revision_seguridad.md y https://github.com/paulaquevedome-dev/Seminario/blob/principal/README.md | Verificación de ejecución en workflow, revisión de seguridad y pruebas locales en CLI/web |

## 4. Verificación: lo que la IA hizo mal y cómo lo encontraste

### Caso 1: Propuesta de auto-modificar el código del estudiante y definición de contrato/alcance en requisitos

- **Fase:** Requisitos
- **Qué propuso la IA:** Sugirió que el sistema modificara automáticamente el código fuente del estudiante y concentró un alto porcentaje de historias críticas (*Must*) por encima de la restricción definida.
- **Qué estaba mal:** Alterar automáticamente el código del estudiante vulnera la autoría académica y puede introducir cambios no deseados; además, sobrecargar las *Must* desordenaba la priorización del alcance.
- **Cómo lo detectaste:** Mediante revisión crítica frente a los criterios de aceptación, límites del proyecto y reglas de priorización.
- **Qué hiciste:** Se descartó la modificación automática del código (dejando alertas y sugerencias sin tocar el archivo del estudiante) y se formalizó el contrato y alcance en el repositorio. Commit de referencia: https://github.com/paulaquevedome-dev/Seminario/commit/8862a24.

### Caso 2: Observaciones de revisión de seguridad y ajustes de diseño y documentación

- **Fase:** Diseño
- **Qué propuso la IA:** Propuso componentes de infraestructura distribuida/pesada (como microservicios, colas o caché externa) y convenciones de rutas con verbos en lugar de recursos limpios.
- **Qué estaba mal:** Añadía complejidad operativa innecesaria para un entorno universitario con un solo mantenedor, afectando simplicidad y tiempos de respuesta (`RNF-01` y `RNF-02`).
- **Cómo lo detectaste:** Mediante análisis arquitectónico comparativo (ADR-001) y auditoría/revisión de seguridad del proyecto.
- **Qué hiciste:** Se optó por una arquitectura ligera y autocontenida con SQLite local, CLI/web y lógica verificable sin dependencias pesadas, documentando la revisión de seguridad. Commit de referencia: https://github.com/paulaquevedome-dev/Seminario/commit/f02e319.

### Caso 3: Expresiones regulares y limpieza de código SAST en verificación y pruebas

- **Fase:** Código / Pruebas
- **Qué propuso la IA:** Generó expresiones regulares iniciales y llamadas/reglas de escaneo que requerían ajuste para evitar falsos positivos y mantener limpieza y seguridad en el código.
- **Qué estaba mal:** Las reglas o expresiones iniciales presentaban limitaciones de cobertura/precisión y requerían depuración frente a casos límite y análisis estático.
- **Cómo lo detectaste:** Al ejecutar pruebas (`pytest`), revisar el código SAST y aplicar controles de calidad y seguridad.
- **Qué hiciste:** Se refactorizaron y optimizaron las expresiones regulares y la limpieza del código SAST, validando su comportamiento con pruebas. Commit de referencia: https://github.com/paulaquevedome-dev/Seminario/commit/4ae1624.

## 5. Estado final del sistema

- **Arquitectura:** Motor de análisis estático en Python (`sast_engine.py`), persistencia local en SQLite (`database.py`) y ejecución vía CLI / panel web local (`app.py`), automatizada con GitHub Actions (`.github/workflows/sast.yml`). Enlaces a diseño y motor: https://github.com/paulaquevedome-dev/Seminario/blob/principal/docs/03_diseno.pdf y https://github.com/paulaquevedome-dev/Seminario/blob/principal/sast_engine.py.
- **Funcionalidades terminadas:** Detección de credenciales en texto plano y reglas OWASP Top 10, cálculo de puntaje/estado (`Aprobado` / `Rechazado`), registro de auditorías en SQLite y ejecución automatizada en pipeline: https://github.com/paulaquevedome-dev/Seminario/blob/principal/app.py y https://github.com/paulaquevedome-dev/Seminario/blob/principal/database.py.
- **Pruebas:** Suite de pruebas automatizadas ejecutada con `pytest -v` (https://github.com/paulaquevedome-dev/Seminario/blob/principal/test_sast.py) y revisión estática con `ruff` (https://github.com/paulaquevedome-dev/Seminario/blob/principal/pyproject.toml), con ejecuciones del pipeline en https://github.com/paulaquevedome-dev/Seminario/actions.
- **Pendientes:** La actividad formal de la Semana 7 (diseño tabular exhaustivo de particiones/límites/tablas de decisión en `registro_pruebas.md` y ruptura sistemática documentada) no se completó en su entrega separada; además, quedan pendientes mejoras futuras como análisis AST multi-lenguaje, integración opcional con LLMs en línea y reportes exportables adicionales.

## 6. Reflexión ética y legal

| Principio | Decisión en mi proyecto | Evidencia |
|---|---|---|
| Datos personales (Ley 1581 de 2012) | Se utilizan exclusivamente datos sintéticos y ficticios en pruebas, ejemplos, capturas y documentación; no se almacenan datos personales reales de estudiantes ni docentes, y las líneas analizadas en auditoría se protegen con cifrado/derivación (`SHA-256`) y variables de entorno | https://github.com/paulaquevedome-dev/Seminario/blob/principal/database.py y https://github.com/paulaquevedome-dev/Seminario/blob/principal/test_sast.py |
| Sesgo | Al basarse en reglas deterministas de patrones de código y no en un modelo entrenado sobre grupos demográficos, se reduce el sesgo sobre personas, pero persiste el riesgo de sesgo técnico (falsos positivos o negativos según el estilo de programación o el lenguaje) | https://github.com/paulaquevedome-dev/Seminario/blob/principal/sast_engine.py |
| Transparencia | Se informa claramente qué reglas se evalúan, cómo se calcula el resultado/estado y qué hallazgos se reportan, evitando "cajas negras" opacas para el estudiante y el docente | https://github.com/paulaquevedome-dev/Seminario/blob/principal/README.md y https://github.com/paulaquevedome-dev/Seminario/blob/principal/app.py |
| Responsabilidad | La herramienta apoya la detección de riesgos, pero la responsabilidad final sobre el código integrado y la evaluación académica recae en el estudiante y el docente, no en la herramienta ni en la IA | https://github.com/paulaquevedome-dev/Seminario/blob/principal/bitacora_ia.md |
| Propiedad intelectual y política de uso | El sistema no reescribe ni altera automáticamente el código del estudiante (respetando su autoría), declara el uso de IA en `bitacora_ia.md` y mantiene el código del proyecto bajo licencia académica/MIT | https://github.com/paulaquevedome-dev/Seminario/blob/principal/bitacora_ia.md y https://github.com/paulaquevedome-dev/Seminario/blob/principal/README.md|

El dilema ético más importante que enfrenté fue decidir si el sistema debía corregir o modificar automáticamente el código del estudiante cuando detectaba una vulnerabilidad o si debía limitarse a alertar y proponer cómo corregirlo. Decidí **no modificar automáticamente el código** para proteger la autoría y el aprendizaje del estudiante y evitar introducir errores silenciosos en su entrega, priorizando la transparencia y la orientación mediante reportes y sugerencias verificables.

## 7. Aprendizajes

Aprendí a estructurar un proyecto de software integrando IA de forma controlada y a no dar por válida ninguna salida sin contrastarla con criterios claros, pruebas automatizadas y linters. Confié de más en la IA cuando asumí que sus propuestas iniciales de arquitectura o casos de prueba estaban completas o libres de supuestos erróneos sin revisar el detalle. Si volviera a empezar, definiría desde el principio las reglas de exclusión de archivos/rutas, los casos límite y la estructura de evidencias y pruebas antes de generar código, y mantendría al día la bitácora y el repositorio en cada hito.

## 8. Anexos

- Bitácora de uso de IA: https://github.com/paulaquevedome-dev/Seminario/blob/principal/bitacora_ia.md
- Documentos de cada módulo (`docs/`): https://github.com/paulaquevedome-dev/Seminario/tree/principal/docs