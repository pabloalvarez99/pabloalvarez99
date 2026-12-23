#!/usr/bin/env python3
"""Sirve site/ en local con las cabeceras de site/vercel.json, para ver la página como en producción.

    python3 scripts/servir.py          # http://localhost:8000
    python3 scripts/servir.py 9000     # en otro puerto
"""
import functools
import http.server
import json
import pathlib
import re
import sys

SITIO = pathlib.Path(__file__).resolve().parent.parent / "site"
REGLAS = [(re.compile(regla["source"]), regla["headers"]) for regla in json.loads((SITIO / "vercel.json").read_text())["headers"]]


class Servidor(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        for patron, cabeceras in REGLAS:
            if patron.fullmatch(self.path.partition("?")[0]):
                for cabecera in cabeceras:
                    self.send_header(cabecera["key"], cabecera["value"])
        super().end_headers()

    def send_error(self, code, message=None, explain=None):
        if code != 404:
            return super().send_error(code, message, explain)
        cuerpo = (SITIO / "404.html").read_bytes()
        self.send_response(404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)


if __name__ == "__main__":
    puerto = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"http://localhost:{puerto}")
    http.server.ThreadingHTTPServer(("127.0.0.1", puerto), functools.partial(Servidor, directory=SITIO)).serve_forever()
