## Funcionalidad de la semana 5

### Historia de usuario
- **ID:** HU-01
- **Historia:** Como estudiante desarrollador, quiero que el sistema escanee el código fuente en busca de contraseñas sin cifrar, para evitar integrar fallas críticas de seguridad al repositorio principal[cite: 19].
- **Criterio de aceptación:** Dado que el archivo de código contiene una credencial escrita en texto plano (ej. `password = "12345"`), cuando se ejecuta el análisis estático en el commit, entonces el sistema identifica la vulnerabilidad y bloquea la integración[cite: 19].

### Contrato de la función (`detectar_credenciales_inseguras`)
- **Firma:** `detectar_credenciales_inseguras(codigo_fuente: str) -> dict`
- **Entradas:** 
  - `codigo_fuente` (str): El contenido del archivo de código fuente a analizar.
- **Devuelve:** Un diccionario con el resultado del análisis:
  - `vulnerable` (bool): `True` si encuentra contraseñas en texto plano, `False` en caso contrario.
  - `hallazgos` (list): Lista de cadenas con las líneas o patrones detectados.
- **Supuestos:** El analizador busca patrones comunes de asignación insegura (ej. `password =`, `passwd =`, `api_key =`) seguidos de cadenas de texto sin cifrar. Se ignoran los comentarios y variables de entorno (`os.environ`).
- **Casos límite:** 
  1. Cadena de código vacía (`""`).
  2. Código que usa variables de entorno seguras (`os.getenv()`).
  3. Contraseñas con caracteres especiales o espacios.
- **Ejemplos de entrada y salida:**
  1. *Entrada:* `password = "123456"` $\rightarrow$ *Salida:* `{"vulnerable": True, "hallazgos": ["password = \"123456\""]}`
  2. *Entrada:* `db_pass = os.getenv("DB_PASS")` $\rightarrow$ *Salida:* `{"vulnerable": False, "hallazgos": []}`
  3. *Entrada:* `""` (vacío) $\rightarrow$ *Salida:* `{"vulnerable": False, "hallazgos": []}`

### Cómo ejecutar las pruebas
Asegúrate de tener instalado `pytest` y ejecuta el siguiente comando en la terminal:
```bash
pytest -v



# Sistema de Análisis Estático de Seguridad (SAST)

## 1. Qué es
Herramienta de análisis estático de código en Python diseñada para detectar de forma automática credenciales, contraseñas y claves de API expuestas en texto plano dentro del código fuente, ayudando a prevenir brechas de seguridad antes de integrar cambios al repositorio principal.

## 2. Requisitos
- Python 3.10 o superior.
- Gestor de paquetes `pip`.

## 3. Instalación
Clona el repositorio e instala las dependencias de desarrollo y pruebas en tu entorno local:
```bash
git clone [https://github.com/paulaquevedome-dev/Seminario.git](https://github.com/paulaquevedome-dev/Seminario.git)
cd Proyecto_sast
pip install pytest ruff