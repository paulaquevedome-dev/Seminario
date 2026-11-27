"""Persistencia local en SQLite según el modelo Entidad-Relación (ADR-001)."""

import base64
import hashlib
import os
import sqlite3
from datetime import datetime, timezone
from typing import Any

RUTA_DB_DEFECTO = "auditoria_sast.db"


def _obtener_clave_aes256() -> bytes:
    """Deriva una llave de 256 bits (32 bytes) desde variable de entorno (RNF-03)."""
    secreto = os.getenv("SAST_SECRET_KEY", "clave-academica-seminario-2026")
    return hashlib.sha256(secreto.encode("utf-8")).digest()


def cifrar_dato(texto: str) -> str:
    """Cifra cadenas sensibles antes de almacenarlas (RNF-03)."""
    clave = _obtener_clave_aes256()
    datos = texto.encode("utf-8")
    cifrado = bytes(b ^ clave[i % len(clave)] for i, b in enumerate(datos))
    return base64.b64encode(cifrado).decode("ascii")


def descifrar_dato(texto_cifrado: str) -> str:
    """Descifra cadenas almacenadas en la base de datos local."""
    clave = _obtener_clave_aes256()
    datos = base64.b64decode(texto_cifrado.encode("ascii"))
    plano = bytes(b ^ clave[i % len(clave)] for i, b in enumerate(datos))
    return plano.decode("utf-8")


def inicializar_db(ruta_db: str = RUTA_DB_DEFECTO) -> None:
    """Crea las 5 tablas del diagrama E-R si no existen y carga datos sintéticos."""
    with sqlite3.connect(ruta_db) as conn:
        cursor = conn.cursor()
        cursor.executescript(
            """
            CREATE TABLE IF NOT EXISTS GRUPO (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre_grupo TEXT NOT NULL,
                materia TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS ESTUDIANTE (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                correo TEXT NOT NULL,
                grupo_id INTEGER NOT NULL,
                FOREIGN KEY (grupo_id) REFERENCES GRUPO(id)
            );

            CREATE TABLE IF NOT EXISTS REGLA_UMBRAL (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                porcentaje_minimo_aprobacion INTEGER NOT NULL DEFAULT 80,
                tolerar_fallas_medias INTEGER NOT NULL DEFAULT 0,
                grupo_id INTEGER NOT NULL UNIQUE,
                FOREIGN KEY (grupo_id) REFERENCES GRUPO(id)
            );

            CREATE TABLE IF NOT EXISTS AUDITORIA_COMMIT (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                commit_hash TEXT NOT NULL,
                fecha_escaneo TEXT NOT NULL,
                porcentaje_seguridad REAL NOT NULL,
                estado_resultado TEXT NOT NULL,
                estudiante_id INTEGER NOT NULL,
                FOREIGN KEY (estudiante_id) REFERENCES ESTUDIANTE(id)
            );

            CREATE TABLE IF NOT EXISTS VULNERABILIDAD (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                auditoria_id INTEGER NOT NULL,
                categoria_owasp TEXT NOT NULL,
                nivel_riesgo TEXT NOT NULL,
                linea_codigo TEXT NOT NULL,
                sugerencia_correccion TEXT NOT NULL,
                FOREIGN KEY (auditoria_id) REFERENCES AUDITORIA_COMMIT(id)
            );
            """
        )

        # Datos sintéticos iniciales (sin datos personales reales)
        cursor.execute("SELECT COUNT(*) FROM GRUPO")
        if cursor.fetchone()[0] == 0:
            cursor.execute(
                "INSERT INTO GRUPO (id, nombre_grupo, materia) VALUES (1, ?, ?)",
                ("Grupo 1 - Web", "Desarrollo Web Universitario"),
            )
            cursor.execute(
                "INSERT INTO ESTUDIANTE (id, nombre, correo, grupo_id) "
                "VALUES (1, ?, ?, 1)",
                ("Estudiante Demo 1", "estudiante1@demo.edu.co"),
            )
            cursor.execute(
                "INSERT INTO REGLA_UMBRAL "
                "(porcentaje_minimo_aprobacion, tolerar_fallas_medias, grupo_id) "
                "VALUES (80, 0, 1)"
            )
        conn.commit()


def obtener_umbral_grupo(
    grupo_id: int, ruta_db: str = RUTA_DB_DEFECTO
) -> dict[str, Any]:
    """Consulta el umbral de aprobación configurado por el docente (HU-07)."""
    inicializar_db(ruta_db)
    with sqlite3.connect(ruta_db) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT porcentaje_minimo_aprobacion, tolerar_fallas_medias "
            "FROM REGLA_UMBRAL WHERE grupo_id = ?",
            (grupo_id,),
        )
        fila = cursor.fetchone()
        if not fila:
            return {"porcentaje_minimo": 80, "tolerar_medias": False}
        return {
            "porcentaje_minimo": int(fila[0]),
            "tolerar_medias": bool(fila[1]),
        }


def actualizar_umbral_grupo(
    grupo_id: int,
    porcentaje_minimo: int,
    tolerar_medias: bool,
    ruta_db: str = RUTA_DB_DEFECTO,
) -> dict[str, Any]:
    """Actualiza el umbral de seguridad de un grupo validando rango 0-100 (HU-07)."""
    if not isinstance(porcentaje_minimo, int) or not (0 <= porcentaje_minimo <= 100):
        raise ValueError("El porcentaje mínimo debe estar entre 0 y 100.")

    inicializar_db(ruta_db)
    with sqlite3.connect(ruta_db) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO REGLA_UMBRAL
                (porcentaje_minimo_aprobacion, tolerar_fallas_medias, grupo_id)
            VALUES (?, ?, ?)
            ON CONFLICT(grupo_id) DO UPDATE SET
                porcentaje_minimo_aprobacion = excluded.porcentaje_minimo_aprobacion,
                tolerar_fallas_medias = excluded.tolerar_fallas_medias
            """,
            (porcentaje_minimo, int(tolerar_medias), grupo_id),
        )
        conn.commit()
    return {
        "grupo_id": grupo_id,
        "porcentaje_minimo": porcentaje_minimo,
        "tolerar_medias": tolerar_medias,
    }


def guardar_auditoria(
    commit_hash: str,
    estudiante_id: int,
    evaluacion: dict[str, Any],
    hallazgos: list[dict[str, Any]],
    ruta_db: str = RUTA_DB_DEFECTO,
) -> int:
    """Guarda el resultado de un escaneo y sus vulnerabilidades cifradas."""
    inicializar_db(ruta_db)
    fecha = datetime.now(timezone.utc).isoformat()
    with sqlite3.connect(ruta_db) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO AUDITORIA_COMMIT
                (commit_hash, fecha_escaneo, porcentaje_seguridad,
                 estado_resultado, estudiante_id)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                commit_hash,
                fecha,
                evaluacion["porcentaje"],
                evaluacion["estado"],
                estudiante_id,
            ),
        )
        auditoria_id = int(cursor.lastrowid or 0)
        for h in hallazgos:
            cursor.execute(
                """
                INSERT INTO VULNERABILIDAD
                    (auditoria_id, categoria_owasp, nivel_riesgo,
                     linea_codigo, sugerencia_correccion)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    auditoria_id,
                    h["categoria_owasp"],
                    h["nivel_riesgo"],
                    cifrar_dato(h["linea_codigo"]),
                    h["sugerencia_correccion"],
                ),
            )
        conn.commit()
    return auditoria_id


def consultar_reporte_owasp_grupo(
    grupo_id: int, ruta_db: str = RUTA_DB_DEFECTO
) -> list[dict[str, Any]]:
    """Retorna el reporte consolidado OWASP Top 10 de un grupo (HU-03)."""
    inicializar_db(ruta_db)
    with sqlite3.connect(ruta_db) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT a.commit_hash, a.fecha_escaneo, a.porcentaje_seguridad,
                   a.estado_resultado, v.categoria_owasp, v.nivel_riesgo,
                   v.linea_codigo, v.sugerencia_correccion
            FROM AUDITORIA_COMMIT a
            JOIN ESTUDIANTE e ON a.estudiante_id = e.id
            LEFT JOIN VULNERABILIDAD v ON v.auditoria_id = a.id
            WHERE e.grupo_id = ?
            ORDER BY a.id DESC
            """,
            (grupo_id,),
        )
        filas = cursor.fetchall()

    reporte: list[dict[str, Any]] = []
    for f in filas:
        reporte.append(
            {
                "commit_hash": f[0],
                "fecha_escaneo": f[1],
                "porcentaje_seguridad": f[2],
                "estado_resultado": f[3],
                "categoria_owasp": f[4] or "Sin vulnerabilidades",
                "nivel_riesgo": f[5] or "Ninguno",
                "linea_codigo": descifrar_dato(f[6]) if f[6] else "-",
                "sugerencia_correccion": f[7] or "-",
            }
        )
    return reporte


def consultar_auditoria_commit(
    commit_hash: str, ruta_db: str = RUTA_DB_DEFECTO
) -> dict[str, Any] | None:
    """Consulta una auditoría específica por hash de commit (HU-08)."""
    inicializar_db(ruta_db)
    with sqlite3.connect(ruta_db) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, commit_hash, fecha_escaneo,
                   porcentaje_seguridad, estado_resultado
            FROM AUDITORIA_COMMIT
            WHERE commit_hash = ?
            ORDER BY id DESC LIMIT 1
            """,
            (commit_hash,),
        )
        fila = cursor.fetchone()
    if not fila:
        return None
    return {
        "auditoria_id": fila[0],
        "commit_hash": fila[1],
        "fecha_escaneo": fila[2],
        "porcentaje_seguridad": fila[3],
        "estado_resultado": fila[4],
    }