import re

def detectar_credenciales_inseguras(codigo_fuente: str) -> dict:
    """Analiza el código fuente en busca de credenciales en texto plano (HU-01)."""
    if not isinstance(codigo_fuente, str):
        raise TypeError("El código fuente debe ser una cadena de texto (str).")
    
    if not codigo_fuente.strip():
        return {"vulnerable": False, "hallazgos": []}
    
    # Expresión regular optimizada para buscar contraseñas literales evitando variables de entorno
    patron = r"\b(password|passwd|api_key|secret)\b\s*=\s*['\"].*?['\"]"
    
    lineas_encontradas = [
        line.group(0) for line in re.finditer(patron, codigo_fuente, re.IGNORECASE | re.MULTILINE)
        if "os.getenv" not in line.group(0)
    ]

    return {
        "vulnerable": len(lineas_encontradas) > 0,
        "hallazgos": lineas_encontradas
    }