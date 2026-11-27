"""Interfaz CLI y servidor web/API local del analizador SAST universitario."""

import argparse
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs, urlparse

from database import (
    RUTA_DB_DEFECTO,
    actualizar_umbral_grupo,
    consultar_auditoria_commit,
    consultar_reporte_owasp_grupo,
    guardar_auditoria,
    obtener_umbral_grupo,
)
from sast_engine import (
    analizar_con_reintentos,
    evaluar_puntaje_seguridad,
    obtener_git_diff,
)


def ejecutar_escaneo(
    archivo: str | None = None,
    usar_diff: bool = False,
    commit_hash: str = "local-dev",
    estudiante_id: int = 1,
    grupo_id: int = 1,
    ruta_db: str = RUTA_DB_DEFECTO,
) -> dict[str, Any]:
    """Ejecuta el análisis SAST sobre un archivo o git diff y guarda auditoría."""
    if usar_diff:
        codigo = obtener_git_diff()
        if not codigo.strip():
            codigo = "config_ok = True"
    elif archivo:
        with open(archivo, encoding="utf-8") as f:
            codigo = f.read()
    else:
        raise ValueError("Debes indicar --archivo o --diff para escanear.")

    analisis = analizar_con_reintentos(codigo)
    if analisis.get("estado") == "Pendiente en cola local":
        return analisis

    umbral = obtener_umbral_grupo(grupo_id, ruta_db=ruta_db)
    evaluacion = evaluar_puntaje_seguridad(
        analisis["hallazgos"],
        porcentaje_minimo=umbral["porcentaje_minimo"],
        tolerar_medias=umbral["tolerar_medias"],
    )
    auditoria_id = guardar_auditoria(
        commit_hash=commit_hash,
        estudiante_id=estudiante_id,
        evaluacion=evaluacion,
        hallazgos=analisis["hallazgos"],
        ruta_db=ruta_db,
    )
    return {
        "auditoria_id": auditoria_id,
        "commit_hash": commit_hash,
        "duracion_segundos": analisis["duracion_segundos"],
        "evaluacion": evaluacion,
        "hallazgos": analisis["hallazgos"],
    }


def _renderizar_panel_html(grupo_id: int, ruta_db: str) -> bytes:
    """Genera una vista HTML sencilla para que el docente consulte y configure."""
    umbral = obtener_umbral_grupo(grupo_id, ruta_db=ruta_db)
    reporte = consultar_reporte_owasp_grupo(grupo_id, ruta_db=ruta_db)

    filas_html = ""
    for item in reporte:
        filas_html += (
            f"<tr>"
            f"<td>{item['commit_hash']}</td>"
            f"<td>{item['porcentaje_seguridad']}%</td>"
            f"<td>{item['estado_resultado']}</td>"
            f"<td>{item['categoria_owasp']}</td>"
            f"<td>{item['nivel_riesgo']}</td>"
            f"<td>{item['linea_codigo']}</td>"
            f"<td>{item['sugerencia_correccion']}</td>"
            f"</tr>"
        )
    if not filas_html:
        filas_html = (
            "<tr><td colspan='7'>No existen registros de análisis previos.</td></tr>"
        )

    checked = "checked" if umbral["tolerar_medias"] else ""
    min_pct = umbral["porcentaje_minimo"]
    tolerar_txt = "Sí" if umbral["tolerar_medias"] else "No"
    html = f"""<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <title>Panel Docente SAST</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 24px; color: #1f2937; }}
    table {{ border-collapse: collapse; width: 100%; margin-top: 16px; }}
    th, td {{ border: 1px solid #d1d5db; padding: 8px; text-align: left; }}
    th {{ background: #1e3a8a; color: #fff; }}
    form {{ background: #f3f4f6; padding: 16px; border-radius: 8px; }}
  </style>
</head>
<body>
  <h1>Sistema SAST Universitario — Panel Docente (Grupo {grupo_id})</h1>
  <p><strong>Umbral actual:</strong> {min_pct}% mínimo |
     <strong>Tolerar medias:</strong> {tolerar_txt}</p>

  <form method="POST" action="/umbral">
    <label>Grupo ID:
      <input type="number" name="grupo_id" value="{grupo_id}" min="1">
    </label>
    <label>Porcentaje mínimo (0-100):
      <input type="number" name="porcentaje_minimo"
             value="{min_pct}" min="0" max="100">
    </label>
    <label>
      <input type="checkbox" name="tolerar_medias" {checked}> Tolerar medias
    </label>
    <button type="submit">Guardar umbral</button>
  </form>

  <table>
    <thead>
      <tr>
        <th>Commit</th><th>Seguridad</th><th>Estado</th>
        <th>Categoría OWASP</th><th>Riesgo</th><th>Línea</th><th>Sugerencia</th>
      </tr>
    </thead>
    <tbody>{filas_html}</tbody>
  </table>
</body>
</html>"""
    return html.encode("utf-8")


def iniciar_servidor_web(
    host: str = "127.0.0.1",
    puerto: int = 8080,
    ruta_db: str = RUTA_DB_DEFECTO,
) -> None:
    """Inicia el servidor local para el panel docente y endpoints REST."""

    class Handler(BaseHTTPRequestHandler):
        def _enviar_json(self, codigo_http: int, payload: Any) -> None:
            cuerpo = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
            self.send_response(codigo_http)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(cuerpo)))
            self.end_headers()
            self.wfile.write(cuerpo)

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            qs = parse_qs(parsed.query)
            partes = [p for p in parsed.path.split("/") if p]

            if parsed.path == "/":
                grupo_id = int(qs.get("grupo_id", ["1"])[0])
                cuerpo = _renderizar_panel_html(grupo_id, ruta_db)
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(cuerpo)))
                self.end_headers()
                self.wfile.write(cuerpo)
                return

            if (
                len(partes) == 5
                and partes[:3] == ["api", "v1", "reportes"]
                and partes[3] == "owasp"
            ):
                grupo_id = int(partes[4])
                datos = consultar_reporte_owasp_grupo(grupo_id, ruta_db=ruta_db)
                if not datos:
                    self._enviar_json(404, {"error": "Grupo sin registros de análisis"})
                    return
                self._enviar_json(200, {"grupo_id": grupo_id, "hallazgos": datos})
                return

            if (
                len(partes) == 5
                and partes[:3] == ["api", "v1", "reportes"]
                and partes[3] == "auditorias"
            ):
                commit_hash = partes[4]
                auditoria = consultar_auditoria_commit(commit_hash, ruta_db=ruta_db)
                if not auditoria:
                    self._enviar_json(
                        404, {"error": "Registro de auditoría inexistente"}
                    )
                    return
                self._enviar_json(200, auditoria)
                return

            self._enviar_json(404, {"error": "Ruta no encontrada"})

        def do_POST(self) -> None:
            longitud = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(longitud).decode("utf-8")

            if self.path == "/umbral":
                form = parse_qs(raw)
                grupo_id = int(form.get("grupo_id", ["1"])[0])
                minimo = int(form.get("porcentaje_minimo", ["80"])[0])
                tolerar = "tolerar_medias" in form
                try:
                    actualizar_umbral_grupo(grupo_id, minimo, tolerar, ruta_db=ruta_db)
                except ValueError as exc:
                    self._enviar_json(400, {"error": str(exc)})
                    return
                self.send_response(303)
                self.send_header("Location", f"/?grupo_id={grupo_id}")
                self.end_headers()
                return

            if self.path == "/api/v1/analisis/escaneo":
                try:
                    data = json.loads(raw or "{}")
                    codigo = data.get("codigo", "")
                    commit_hash = data.get("commit_hash", "api-commit")
                    estudiante_id = int(data.get("estudiante_id", 1))
                    grupo_id = int(data.get("grupo_id", 1))
                    analisis = analizar_con_reintentos(codigo)
                    umbral = obtener_umbral_grupo(grupo_id, ruta_db=ruta_db)
                    evaluacion = evaluar_puntaje_seguridad(
                        analisis["hallazgos"],
                        porcentaje_minimo=umbral["porcentaje_minimo"],
                        tolerar_medias=umbral["tolerar_medias"],
                    )
                    auditoria_id = guardar_auditoria(
                        commit_hash=commit_hash,
                        estudiante_id=estudiante_id,
                        evaluacion=evaluacion,
                        hallazgos=analisis["hallazgos"],
                        ruta_db=ruta_db,
                    )
                    self._enviar_json(
                        201,
                        {
                            "auditoria_id": auditoria_id,
                            "evaluacion": evaluacion,
                            "hallazgos": analisis["hallazgos"],
                        },
                    )
                except (json.JSONDecodeError, ValueError, TypeError) as exc:
                    self._enviar_json(400, {"error": f"Solicitud inválida: {exc}"})
                return

            if self.path == "/api/v1/analisis/evaluar-puntaje":
                try:
                    data = json.loads(raw or "{}")
                    minimo = int(data.get("porcentaje_minimo", 80))
                    tolerar = bool(data.get("tolerar_medias", False))
                    hallazgos = data.get("hallazgos", [])
                    res = evaluar_puntaje_seguridad(hallazgos, minimo, tolerar)
                    self._enviar_json(200, res)
                except (json.JSONDecodeError, ValueError, KeyError, TypeError) as exc:
                    self._enviar_json(400, {"error": str(exc)})
                return

            self._enviar_json(404, {"error": "Ruta no encontrada"})

        def do_PUT(self) -> None:
            if self.path == "/api/v1/configuracion/umbrales":
                longitud = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(longitud).decode("utf-8")
                try:
                    data = json.loads(raw or "{}")
                    grupo_id = int(data["grupo_id"])
                    minimo = int(data["porcentaje_minimo"])
                    tolerar = bool(data.get("tolerar_medias", False))
                    actualizado = actualizar_umbral_grupo(
                        grupo_id, minimo, tolerar, ruta_db=ruta_db
                    )
                    self._enviar_json(200, actualizado)
                except (json.JSONDecodeError, ValueError, KeyError, TypeError) as exc:
                    self._enviar_json(400, {"error": str(exc)})
                return
            self._enviar_json(404, {"error": "Ruta no encontrada"})

        def log_message(self, format: str, *args: Any) -> None:
            return

    servidor = ThreadingHTTPServer((host, puerto), Handler)
    print(f"Servidor SAST activo en http://{host}:{puerto}")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
    finally:
        servidor.server_close()


def main(argv: list[str] | None = None) -> int:
    """Punto de entrada por línea de comandos (CLI)."""
    parser = argparse.ArgumentParser(description="Analizador SAST Universitario")
    subparsers = parser.add_subparsers(dest="comando", required=True)

    scan_parser = subparsers.add_parser("escanear", help="Escanea código o diff")
    scan_parser.add_argument("--archivo", type=str, help="Ruta a archivo a analizar")
    scan_parser.add_argument(
        "--diff", action="store_true", help="Analiza cambios de git diff"
    )
    scan_parser.add_argument("--commit", type=str, default="local-commit")
    scan_parser.add_argument("--estudiante-id", type=int, default=1)
    scan_parser.add_argument("--grupo-id", type=int, default=1)
    scan_parser.add_argument("--db", type=str, default=RUTA_DB_DEFECTO)

    web_parser = subparsers.add_parser("web", help="Inicia panel docente y API")
    web_parser.add_argument("--host", type=str, default="127.0.0.1")
    web_parser.add_argument("--puerto", type=int, default=8080)
    web_parser.add_argument("--db", type=str, default=RUTA_DB_DEFECTO)

    args = parser.parse_args(argv)

    if args.comando == "escanear":
        resultado = ejecutar_escaneo(
            archivo=args.archivo,
            usar_diff=args.diff,
            commit_hash=args.commit,
            estudiante_id=args.estudiante_id,
            grupo_id=args.grupo_id,
            ruta_db=args.db,
        )
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
        estado = resultado.get("evaluacion", {}).get("estado", "")
        return 1 if estado.startswith("Rechazado") else 0

    if args.comando == "web":
        iniciar_servidor_web(host=args.host, puerto=args.puerto, ruta_db=args.db)
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))