import pytest
from sast_engine import detectar_credenciales_inseguras

# --- CASOS NORMALES (2 pruebas) ---
def test_detectar_password_texto_plano_normal():
    codigo = "password = 'admin12345'"
    resultado = detectar_credenciales_inseguras(codigo)
    assert resultado["vulnerable"] is True
    assert len(resultado["hallazgos"]) > 0

def test_codigo_seguro_con_variables_de_entorno():
    codigo = "db_password = os.getenv('DB_PASS')"
    resultado = detectar_credenciales_inseguras(codigo)
    assert resultado["vulnerable"] is False
    assert resultado["hallazgos"] == []

# --- CASOS LÍMITE (2 pruebas) ---
def test_codigo_fuente_vacio_limite():
    codigo = ""
    resultado = detectar_credenciales_inseguras(codigo)
    assert resultado["vulnerable"] is False
    assert resultado["hallazgos"] == []

def test_contrasena_con_caracteres_especiales_limite():
    codigo = "api_key = 'sk-proj-12345!#$@_ABC'"
    resultado = detectar_credenciales_inseguras(codigo)
    assert resultado["vulnerable"] is True

# --- CASO DE ERROR (1 prueba) ---
def test_archivo_codigo_invalido_tipo_error():
    with pytest.raises(TypeError):
        # Pasar un tipo de dato no válido (ej. una lista en lugar de string)
        detectar_credenciales_inseguras(["codigo", "roto"])