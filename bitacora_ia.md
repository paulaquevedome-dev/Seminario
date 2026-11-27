# Bitácora de uso de IA

Proyecto: Sistema de Análisis Estático de Seguridad (SAST)[cite: 17]
Estudiante: Paula Jimena Quevedo Medina[cite: 17]
Funcionalidad: HU-01 Detección automática de contraseñas en texto plano[cite: 19]
Asistente usado: Gemini (Modo Chat)

## Entradas

### Entrada 1
- **Fecha:** 2026-11-06
- **Prompt o sugerencia:** "Escribe una expresión regular en Python que detecte variables como password = '123' o api_key = 'abc' sin atrapar funciones como os.getenv()"
- **Decisión:** Aceptada
- **Por qué:** Resuelve directamente el requisito de la HU-01 de identificar credenciales estáticas de manera eficiente.
- **Verificación:** Pasaron las pruebas normales y límite en pytest.
- **Commit relacionado:** Implementación de detección de contraseñas (en verde)

### Entrada 2
- **Fecha:** 2026-11-06
- **Prompt o sugerencia:** La IA sugirió guardar los resultados de las credenciales escaneadas directamente en una base de datos local en la nube (AWS RDS).
- **Decisión:** Rechazada
- **Por qué:** Viola el ADR-001 y las restricciones del proyecto (presupuesto bajo, red inestable y uso de SQLite local cifrada).
- **Verificación:** Se mantuvo el diseño local estipulado en los entregables anteriores.
- **Commit relacionado:** N/A (Descartado antes de codificar)

### Entrada 3
- **Fecha:** 2026-11-07
- **Prompt o sugerencia:** "Propón una prueba unitaria para validar cuando el usuario ingresa un tipo de dato erróneo (como una lista en vez de string)"
- **Decisión:** Aceptada con cambios
- **Por qué:** Ayuda a cubrir de forma robusta el caso de error solicitado en la rúbrica de la semana 5.
- **Verificación:** El test `test_archivo_codigo_invalido_tipo_error` atrapó correctamente la excepción con `pytest.raises`.
- **Commit relacionado:** Pruebas de detección de contraseñas (en rojo)

### Entrada 4
- **Fecha:** 2026-11-07
- **Prompt o sugerencia:** La IA sugirió estructurar la función dividiéndola en múltiples clases y archivos separados (arquitectura modular compleja).
- **Decisión:** Ajustada
- **Por qué:** Es una sobreingeniería innecesaria para una sola función pequeña del MVP; se simplificó a un script modular limpio.
- **Verificación:** El código se mantiene legible y fácil de mantener por un solo desarrollador.
- **Commit relacionado:** Refactor: optimización de regex y limpieza de código SAST

### Entrada 5
- **Fecha:** 2026-11-07
- **Prompt o sugerencia:** "Ayúdame a formatear el diccionario de salida para que devuelva un booleano y una lista de hallazgos."
- **Decisión:** Aceptada
- **Por qué:** Coincide exactamente con el contrato de la función definido en el README.
- **Verificación:** Comprobado mediante la ejecución exitosa de todas las aserciones en `pytest`.
- **Commit relacionado:** Refactor: optimización de regex y limpieza de código SAST

## Resumen

| Decisión | Cantidad |
|---|---|
| Aceptadas | 3 |
| Aceptadas con cambios | 1 |
| Rechazadas | 1 |

## Errores que atraparon las pruebas
La primera versión de la expresión regular consideraba válida una contraseña asignada a una variable de entorno (`os.getenv('PASS')`). La prueba unitaria del caso límite detectó este falso positivo, lo cual nos obligó a agregar una condición en el código para filtrar y excluir las líneas que contuvieran `os.getenv`.

## Reflexión final (5 a 8 líneas)
El asistente de código me ayudó significativamente a diseñar expresiones regulares robustas y a estructurar con rapidez los casos de prueba iniciales. El uso de TDD (escribir las pruebas en rojo primero) fue clave para atrapar errores lógicos de falsos positivos antes de consolidar el código final. Aprendí que la supervisión humana es indispensable para rechazar propuestas de la IA que caen en sobreingeniería y no se adaptan a las restricciones de hardware y red del proyecto.


# Bitácora de uso de IA

Proyecto: Sistema de Análisis Estático de Seguridad (SAST)
Estudiante: Paula Jimena Quevedo Medina
Funcionalidad: HU-01 Detección automática de contraseñas en texto plano
Asistente usado: Gemini (Modo Chat)

## Entradas

### Entrada 1
- **Fecha:** 2026-11-06
- **Prompt o sugerencia:** "Escribe una expresión regular en Python que detecte variables como password = '123' o api_key = 'abc' sin atrapar funciones como os.getenv()"
- **Decisión:** Aceptada
- **Por qué:** Resuelve directamente el requisito de la HU-01 de identificar credenciales estáticas de manera eficiente.
- **Verificación:** Pasaron las pruebas normales y límite en pytest.
- **Commit relacionado:** Implementación de detección de contraseñas (en verde)

### Entrada 2
- **Fecha:** 2026-11-06
- **Prompt o sugerencia:** La IA sugirió guardar los resultados de las credenciales escaneadas directamente en una base de datos local en la nube (AWS RDS).
- **Decisión:** Rechazada
- **Por qué:** Viola el ADR-001 y las restricciones del proyecto (presupuesto bajo, red inestable y uso de SQLite local cifrada).
- **Verificación:** Se mantuvo el diseño local estipulado en los entregables anteriores.
- **Commit relacionado:** N/A (Descartado antes de codificar)

### Entrada 3
- **Fecha:** 2026-11-07
- **Prompt o sugerencia:** "Propón una prueba unitaria para validar cuando el usuario ingresa un tipo de dato erróneo (como una lista en vez de string)"
- **Decisión:** Aceptada con cambios
- **Por qué:** Ayuda a cubrir de forma robusta el caso de error solicitado en la rúbrica de la semana 5.
- **Verificación:** El test `test_archivo_codigo_invalido_tipo_error` atrapó correctamente la excepción con `pytest.raises`.
- **Commit relacionado:** Pruebas de detección de contraseñas (en rojo)

### Entrada 4
- **Fecha:** 2026-11-07
- **Prompt o sugerencia:** La IA sugirió estructurar la función dividiéndola en múltiples clases y archivos separados (arquitectura modular compleja).
- **Decisión:** Ajustada
- **Por qué:** Es una sobreingeniería innecesaria para una sola función pequeña del MVP; se simplificó a un script modular limpio.
- **Verificación:** El código se mantiene legible y fácil de mantener por un solo desarrollador.
- **Commit relacionado:** Refactor: optimización de regex y limpieza de código SAST

### Entrada 5
- **Fecha:** 2026-11-07
- **Prompt o sugerencia:** "Ayúdame a formatear el diccionario de salida para que devuelva un booleano y una lista de hallazgos."
- **Decisión:** Aceptada
- **Por qué:** Coincide exactamente con el contrato de la función definido en el README.
- **Verificación:** Comprobado mediante la ejecución exitosa de todas las aserciones en `pytest`.
- **Commit relacionado:** Refactor: optimización de regex y limpieza de código SAST

## Resumen

| Decisión | Cantidad |
|---|---|
| Aceptadas | 3 |
| Aceptadas con cambios | 1 |
| Rechazadas | 1 |

## Errores que atraparon las pruebas
La primera versión de la expresión regular consideraba válida una contraseña asignada a una variable de entorno (`os.getenv('PASS')`). La prueba unitaria del caso límite detectó este falso positivo, lo cual nos obligó a agregar una condición en el código para filtrar y excluir las líneas que contuvieran `os.getenv`.

## Reflexión final (5 a 8 líneas)
El asistente de código me ayudó significativamente a diseñar expresiones regulares robustas y a estructurar con rapidez los casos de prueba iniciales. El uso de TDD (escribir las pruebas en rojo primero) fue clave para atrapar errores lógicos de falsos positivos antes de consolidar el código final. Aprendí que la supervisión humana es indispensable para rechazar propuestas de la IA que caen en sobreingeniería y no se adaptan a las restricciones de hardware y red del proyecto.


### Entrada 6
- **Fecha:** 2026-11-14
- **Prompt o sugerencia:** "Actúa como revisor de código Python con experiencia en seguridad para evaluar el motor SAST..."
- **Decisión:** Aceptada con ajustes
- **Por qué:** Permitió identificar puntos de mejora en la gestión de falsos positivos (comentarios) y la estructura del informe de seguridad.
- **Verificación:** Integrado en el informe `revision_seguridad.md`.
- **Commit relacionado:** Documentación e informe de seguridad SAST

### Entrada 7
- **Fecha:** 2026-11-14
- **Prompt o sugerencia:** La IA sugirió aplicar el linter Ruff con selectores específicos de seguridad (`--select E,F,B,S`).
- **Decisión:** Aceptada
- **Por qué:** Cumple directamente con los requerimientos del Paso 1 de la tarea de la semana 6.
- **Verificación:** Ejecución exitosa de `ruff check --select E,F,B,S .`.
- **Commit relacionado:** Configuración de linter y limpieza de código

### Entrada 8
- **Fecha:** 2026-11-14
- **Prompt o sugerencia:** "Ayúdame a redactar las 8 secciones estándar del README exigidas para el incremento final."
- **Decisión:** Aceptada
- **Por qué:** Garantiza que el repositorio cumpla con todas las especificaciones formales de la rúbrica institucional.
- **Verificación:** Comprobado que los comandos de instalación y pruebas funcionan en una carpeta limpia.
- **Commit relacionado:** Actualización de README con especificaciones del proyecto