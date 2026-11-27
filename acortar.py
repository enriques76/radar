#!/usr/bin/env python3
"""Acortador de links del Radar Tech (HUB Negocios Tecnológicos Alumni UAI).

Crea una página de redirección por cada link en este repositorio, servida
por GitHub Pages en https://enriques76.github.io/radar/<código>

Uso:
    python3 acortar.py links.json
links.json es una lista de objetos: [{"url": "...", "titulo": "..."}, ...]
Imprime un JSON con la URL corta de cada link (mismo orden).
Después: git add -A && git commit && git push.
"""
import hashlib
import html
import json
import os
import string
import sys

BASE = "https://enriques76.github.io/radar"
ALPHABET = string.ascii_letters + string.digits
REPO = os.path.dirname(os.path.abspath(__file__))
RESERVADOS = {"assets", "index.html", "README.md", "acortar.py", ".git", ".nojekyll"}

PAGE = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>{titulo}</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="Radar Tech · HUB Negocios Tecnológicos Alumni UAI">
<meta property="og:image" content="{base}/assets/cabecera.jpg">
<meta property="og:url" content="{base}/{codigo}/">
<meta name="twitter:card" content="summary_large_image">
<meta http-equiv="refresh" content="0; url={url}">
<script>location.replace({url_js});</script>
</head>
<body style="font-family:sans-serif;background:#05080f;color:#fff;padding:2rem">
<p>Redirigiendo a la noticia… <a style="color:#5c96ff" href="{url}">Abrir</a></p>
</body>
</html>
"""


def codigo_para(url: str, largo: int = 5) -> str:
    n = int(hashlib.sha256(url.encode()).hexdigest(), 16)
    out = ""
    while len(out) < 12:
        n, r = divmod(n, len(ALPHABET))
        out += ALPHABET[r]
    return out[:largo]


def destino_actual(codigo: str):
    """URL de destino ya guardada para un código, o None."""
    p = os.path.join(REPO, codigo, "index.html")
    if not os.path.exists(p):
        return None
    s = open(p, encoding="utf-8").read()
    i = s.find('rel="canonical" href="')
    if i < 0:
        return ""
    j = s.find('"', i + 22)
    return html.unescape(s[i + 22:j])


def acortar(url: str, titulo: str) -> str:
    for largo in range(5, 13):
        codigo = codigo_para(url, largo)
        if codigo in RESERVADOS:
            continue
        actual = destino_actual(codigo)
        if actual is None or actual == url:
            break
    else:
        raise RuntimeError("no se encontró código libre para " + url)
    os.makedirs(os.path.join(REPO, codigo), exist_ok=True)
    with open(os.path.join(REPO, codigo, "index.html"), "w", encoding="utf-8") as f:
        f.write(PAGE.format(
            titulo=html.escape(titulo or "Radar Tech · HUB UAI"),
            url=html.escape(url, quote=True),
            url_js=json.dumps(url),
            base=BASE,
            codigo=codigo,
        ))
    return f"{BASE}/{codigo}"


def main():
    items = json.load(open(sys.argv[1], encoding="utf-8"))
    res = []
    for it in items:
        url = it["url"].strip()
        if not url.startswith(("http://", "https://")):
            raise SystemExit("URL inválida: " + url)
        res.append({"url": url, "corto": acortar(url, it.get("titulo", ""))})
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
