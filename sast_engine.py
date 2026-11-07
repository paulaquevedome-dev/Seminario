import re

def detectar_credenciales_inseguras(codigo_fuente: str) -> dict:
    if not isinstance(codigo_fuente, str):
        raise TypeError("El código fuente debe ser una cadena de texto (str).")
    
    if not codigo_fuente.strip():
        return {"vulnerable": False, "hallazgos": []}
    
    # Patrón básico para buscar asignaciones de contraseñas o api_keys en texto plano
    patron = r"(password|passwd|api_key|secret)\s*=\s*['\"].*?['\"]"
    
    coincidencias = re.findall(patron, codigo_fuente, re.IGNORECASE)
    hallazgos = [match[0] if isinstance(match, tuple) else match for match in re.finditer(patron, codigo_fuente, re.IGNORECASE)]
    lineas_encontradas = [line.group(0) for line in re.finditer(patron, codigo_fuente, re.IGNORECASE)]

    if coincidencias:
        return {"vulnerable": True, "hallazgos": lineas_encontradas}
    
    return {"vulnerable": False, "hallazgos": []}