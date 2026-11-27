"""Motor de Análisis Estático de Seguridad (SAST) para aplicaciones web."""

import re
import shutil
import subprocess
import time
from typing import Any


def detectar_credenciales_inseguras(codigo_fuente: str) -> dict[str, Any]:
    """Analiza el código fuente en busca de credenciales en texto plano (HU-01)."""
    if not isinstance(codigo_fuente, str):
        raise TypeError("El código fuente debe ser una cadena de texto (str).")

    if not codigo_fuente.strip():
        return {"vulnerable": False, "hallazgos": []}

    patron = r"\b(password|passwd|api_key|secret)\b\s*=\s*['\"].*?['\"]"
    coincidencias = re.finditer(
        patron, codigo_fuente, re.IGNORECASE | re.MULTILINE
    )
    lineas_encontradas = [
        m.group(0) for m in coincidencias if "os.getenv" not in m.group(0)
    ]

    return {
        "vulnerable": len(lineas_encontradas) > 0,
        "hallazgos": lineas_encontradas,
    }


def analizar_owasp_top10(codigo_fuente: str) -> list[dict[str, Any]]:
    """Detecta vulnerabilidades OWASP Top 10 y sugiere correcciones (HU-01, HU-03)."""
    if not isinstance(codigo_fuente, str):
        raise TypeError("El código fuente debe ser una cadena de texto (str).")

    if not codigo_fuente.strip():
        return []

    reglas = [
        {
            "patron": r"\b(password|passwd|api_key|secret)\b\s*=\s*['\"].*?['\"]",
            "excluir": "os.getenv",
            "categoria": "A07:2021 - Identificación y Fallos de Autenticación",
            "nivel": "Critica",
            "sugerencia": "Usar variables de entorno con os.getenv('NOMBRE_VAR').",
        },
        {
            "patron": r"(SELECT|INSERT|UPDATE|DELETE).*?(\+|f['\"]|%s)",
            "excluir": None,
            "categoria": "A03:2021 - Inyección SQL (SQLi)",
            "nivel": "Critica",
            "sugerencia": "Usar consultas parametrizadas con placeholders (? o %s).",
        },
        {
            "patron": r"\beval\s*\(",
            "excluir": None,
            "categoria": "A03:2021 - Inyección de Código",
            "nivel": "Media",
            "sugerencia": "Reemplazar eval() por ast.literal_eval() o json.loads().",
        },
        {
            "patron": r"debug\s*=\s*True",
            "excluir": None,
            "categoria": "A05:2021 - Configuración de Seguridad Incorrecta",
            "nivel": "Leve",
            "sugerencia": "Desactivar debug=True antes de integrar a producción.",
        },
    ]

    hallazgos: list[dict[str, Any]] = []
    for num_linea, linea in enumerate(codigo_fuente.splitlines(), start=1):
        linea_limpia = linea.strip()
        if linea_limpia.startswith(('"patron":', '"sugerencia":')):
            continue
        for regla in reglas:
            if regla["excluir"] and regla["excluir"] in linea:
                continue
            if re.search(regla["patron"], linea, re.IGNORECASE):
                hallazgos.append(
                    {
                        "categoria_owasp": regla["categoria"],
                        "nivel_riesgo": regla["nivel"],
                        "linea_codigo": f"Línea {num_linea}: {linea_limpia}",
                        "sugerencia_correccion": regla["sugerencia"],
                    }
                )
    return hallazgos


def evaluar_puntaje_seguridad(
    hallazgos: list[dict[str, Any]],
    porcentaje_minimo: int = 80,
    tolerar_medias: bool = False,
) -> dict[str, Any]:
    """Calcula el porcentaje de seguridad y aprueba o rechaza (HU-04, HU-07)."""
    criticas = sum(1 for h in hallazgos if h["nivel_riesgo"] == "Critica")
    medias = sum(1 for h in hallazgos if h["nivel_riesgo"] == "Media")
    leves = sum(1 for h in hallazgos if h["nivel_riesgo"] == "Leve")

    penalizacion = (criticas * 40) + (medias * 15) + (leves * 7.5)
    porcentaje = max(0.0, round(100.0 - penalizacion, 1))

    if criticas > 0:
        estado = "Rechazado (Falla crítica bloqueante)"
    elif not tolerar_medias and medias > 0:
        estado = "Rechazado (Falla media no tolerada por umbral)"
    elif porcentaje < porcentaje_minimo:
        estado = "Rechazado (Porcentaje inferior al mínimo)"
    elif leves > 0:
        estado = "Aprobado con observaciones"
    else:
        estado = "Aprobado"

    return {
        "porcentaje": porcentaje,
        "estado": estado,
        "criticas": criticas,
        "medias": medias,
        "leves": leves,
    }


def obtener_git_diff() -> str:
    """Extrae únicamente las líneas modificadas en el último commit (HU-05, ADR-001)."""
    ruta_git = shutil.which("git")
    if not ruta_git:
        return ""
    resultado = subprocess.run(  # noqa: S603
        [ruta_git, "diff", "HEAD~1", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    return resultado.stdout


def analizar_con_reintentos(
    codigo_fuente: str, max_reintentos: int = 3, espera_base: float = 0.2
) -> dict[str, Any]:
    """Ejecuta el análisis con reintentos ante fallos de red/API externa (HU-06)."""
    ultimo_error = ""
    for intento in range(1, max_reintentos + 1):
        try:
            inicio = time.perf_counter()
            hallazgos = analizar_owasp_top10(codigo_fuente)
            evaluacion = evaluar_puntaje_seguridad(hallazgos)
            duracion_s = round(time.perf_counter() - inicio, 4)
            return {
                "intentos": intento,
                "duracion_segundos": duracion_s,
                "hallazgos": hallazgos,
                "evaluacion": evaluacion,
            }
        except ConnectionError as exc:
            ultimo_error = str(exc)
            if intento < max_reintentos:
                time.sleep(espera_base * intento)

    return {
        "estado": "Pendiente en cola local",
        "detalle": f"Sin conexión tras {max_reintentos} reintentos: {ultimo_error}",
    }