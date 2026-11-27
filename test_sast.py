"""Pruebas unitarias del motor SAST, base de datos y flujo CLI."""

from pathlib import Path

import pytest

from app import ejecutar_escaneo
from database import (
    actualizar_umbral_grupo,
    consultar_reporte_owasp_grupo,
    guardar_auditoria,
    obtener_umbral_grupo,
)
from sast_engine import (
    analizar_owasp_top10,
    detectar_credenciales_inseguras,
    evaluar_puntaje_seguridad,
)


# --- CASOS NORMALES (HU-01) ---
def test_detectar_password_texto_plano_normal() -> None:
    codigo = "password = 'admin12345'"
    resultado = detectar_credenciales_inseguras(codigo)
    assert resultado["vulnerable"] is True
    assert len(resultado["hallazgos"]) > 0


# --- CASOS LÍMITE (HU-01) ---
def test_codigo_seguro_con_variables_de_entorno() -> None:
    codigo = "db_password = os.getenv('DB_PASS')"
    resultado = detectar_credenciales_inseguras(codigo)
    assert resultado["vulnerable"] is False
    assert resultado["hallazgos"] == []


def test_codigo_fuente_vacio_limite() -> None:
    codigo = ""
    resultado = detectar_credenciales_inseguras(codigo)
    assert resultado["vulnerable"] is False
    assert resultado["hallazgos"] == []


def test_contrasena_con_caracteres_especiales_limite() -> None:
    codigo = "api_key = 'sk-proj-12345!#$@_ABC'"
    resultado = detectar_credenciales_inseguras(codigo)
    assert resultado["vulnerable"] is True


# --- CASO DE ERROR (HU-01) ---
def test_archivo_codigo_invalido_tipo_error() -> None:
    with pytest.raises(TypeError):
        detectar_credenciales_inseguras(["codigo", "roto"])  # type: ignore[arg-type]


# --- OWASP, PUNTAJE, BASE DE DATOS Y CLI (HU-03, HU-04, HU-07) ---
def test_analizar_owasp_y_rechazo_por_critica() -> None:
    codigo = "consulta = 'SELECT * FROM usuarios WHERE id = ' + user_id"
    hallazgos = analizar_owasp_top10(codigo)
    assert len(hallazgos) == 1
    evaluacion = evaluar_puntaje_seguridad(hallazgos)
    assert evaluacion["estado"].startswith("Rechazado")


def test_persistencia_sqlite_y_umbral_grupo(tmp_path: Path) -> None:
    db_file = str(tmp_path / "test_sast.db")
    actualizar_umbral_grupo(1, porcentaje_minimo=75, tolerar_medias=True, ruta_db=db_file)
    umbral = obtener_umbral_grupo(1, ruta_db=db_file)
    assert umbral["porcentaje_minimo"] == 75
    assert umbral["tolerar_medias"] is True

    evaluacion = {"porcentaje": 100.0, "estado": "Aprobado"}
    guardar_auditoria("abc1234", 1, evaluacion, [], ruta_db=db_file)
    reporte = consultar_reporte_owasp_grupo(1, ruta_db=db_file)
    assert len(reporte) == 1
    assert reporte[0]["commit_hash"] == "abc1234"


def test_ejecutar_escaneo_archivo_seguro(tmp_path: Path) -> None:
    archivo_seguro = tmp_path / "limpio.py"
    archivo_seguro.write_text("clave = os.getenv('CLAVE_SEGURA')\n", encoding="utf-8")
    db_file = str(tmp_path / "test_cli.db")

    salida = ejecutar_escaneo(
        archivo=str(archivo_seguro),
        commit_hash="commit-limpio",
        ruta_db=db_file,
    )
    assert salida["evaluacion"]["estado"] == "Aprobado"
    assert salida["hallazgos"] == []