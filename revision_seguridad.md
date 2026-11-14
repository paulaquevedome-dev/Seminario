# Informe de revisión de código y seguridad

Proyecto: Sistema de Análisis Estático de Seguridad (SAST)
Estudiante: Paula Jimena Quevedo Medina
Fecha: 2026-11-14
Commit revisado: (El hash de tu último commit de la semana 5)

## 1. Herramientas y criterios

- **Linter:** ruff con las reglas [E, F, B, S]. Configuración en pyproject.toml.
- **Auditoría de dependencias:** pip-audit — resultado: sin vulnerabilidades (proyecto basado en librería estándar `re`).
- **Lista de revisión:** Corrección y pruebas, diseño y legibilidad, seguridad (inyección, secretos, contraseñas, control de acceso, dependencias).
- **Revisión con IA:** Gemini (Modo Chat) con el prompt de revisión de la semana.

### Puntos de seguridad revisados

| Punto | ¿Aplica? | Resultado |
|---|---|---|
| Inyección (consultas con parámetros) | Sí (Validación de expresiones regulares) | Sin hallazgos de ReDoS crítico gracias al uso de cuantificadores no codiciosos (`.*?`). |
| Secretos (código, historial, .gitignore, .env.example) | Sí | Sin claves reales en el código ni en el historial de Git; se usan datos simulados en las pruebas. |
| Contraseñas (scrypt, bcrypt o argon2 con sal) | No aplica | El proyecto no almacena contraseñas de usuarios, audita código fuente en texto plano[cite: 14]. |
| Control de acceso (rol verificado y prueba de abuso) | No aplica | Es una herramienta de análisis estático local (CLI/función puramente lógica sin roles web)[cite: 14]. |
| Dependencias (existen, necesarias, versión fijada, pip-audit) | Sí | Uso estricto de la librería estándar `re` y herramientas estándar de desarrollo (`pytest`, `ruff`). |

## 2. Tabla de hallazgos

| Id | Archivo y línea | Problema | Categoría (OWASP o tipo) | Severidad | Corrección | Commit |
|---|---|---|---|---|---|---|
| H-01 | sast_engine.py:14 | Exposición del secreto literal detectado en la lista de hallazgos | Privacidad / Logs | Media | Retornar patrones enmascarados o metadatos de línea | (hash_commit) |
| H-02 | sast_engine.py:8 | Falta de validación de tipo estricto inicial | Robustez del código | Baja | Validación previa de tipo `str` con `TypeError` | (hash_commit) |

## 3. Revisión con IA

**Prompt usado:** Actúa como revisor de código Python con experiencia en seguridad. Módulo: Sistema de Análisis Estático de Seguridad (SAST)...

| Hallazgo de la IA | ¿Real o falso positivo? | Cómo lo verifiqué |
|---|---|---|
| Detección en líneas comentadas | Real | Probando el motor con un archivo que contenía `# password = "123"` |
| Posible lentitud con textos masivos | Falsa alarma / Falso positivo | Las pruebas límite con cadenas de tamaño estándar responden de forma instantánea. |

**Lo que la IA no encontró:** La IA no detectó la necesidad de filtrar automáticamente las llamadas a variables de entorno legítimas (`os.getenv`), un filtro crítico que tuvimos que implementar manualmente para evitar falsos positivos.

## 4. Pendientes

| Pendiente | Por qué no se corrigió todavía | Plan |
|---|---|---|
| Enmascaramiento avanzado de secretos en los reportes | Se priorizó el cumplimiento del MVP funcional de la HU-01 | Implementar en el incremento de la semana 7 |

**Claves expuestas:** Ninguna.