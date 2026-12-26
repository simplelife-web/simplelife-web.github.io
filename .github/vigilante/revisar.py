"""Vigilante de los robots de Simplelife.

Un robot puede terminar "en verde" y aun así dejar datos viejos (la fuente cambió, no
respondió o dejó de publicar). Este script mira las fechas de lo que está publicado y
avisa si algo se atrasó. Termina con error y escribe el informe en vigilante.md.

Uso: python3 .github/vigilante/revisar.py   (Python 3.9 o más, sin instalar nada)
"""
import json
import os
import re
import sys
from datetime import date, datetime, timedelta, timezone

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
HOY = datetime.now(timezone(timedelta(hours=-5))).date()  # Lima
problemas = []


def leer(ruta):
    with open(os.path.join(RAIZ, ruta), encoding="utf-8") as f:
        return json.load(f)


def dias(robot, que, fecha, maximo):
    """La fecha 'AAAA-MM-DD' no puede tener más de 'maximo' días."""
    n = (HOY - date.fromisoformat(fecha[:10])).days
    if n > maximo:
        problemas.append(f"**{robot}**: {que} no se actualiza desde el {fecha[:10]} (hace {n} días).")


def meses(robot, que, mes, maximo):
    """El último mes con dato 'AAAA-MM' no puede estar más de 'maximo' meses atrás."""
    n = (HOY.year * 12 + HOY.month) - (int(mes[:4]) * 12 + int(mes[5:7]))
    if n > maximo:
        problemas.append(f"**{robot}**: {que} llega solo hasta {mes} ({n} meses atrás).")


def ultimo_mes(serie):
    """Último mes con dato de una serie {'desde': 'AAAA-MM', 'valores': [...]}."""
    v = serie["valores"]
    i = max(i for i, x in enumerate(v) if x is not None)
    n = int(serie["desde"][:4]) * 12 + int(serie["desde"][5:7]) - 1 + i
    return f"{n // 12}-{n % 12 + 1:02d}"


def cifras():
    r = "Cifras del glosario"
    d = leer("glosario/cifras.json")
    c = d["cifras"]
    dias(r, "la revisión", d["revisado"], 2)
    for clave, maximo in (("tc", 8), ("tasa_ref", 8), ("interbancaria", 8), ("rin", 10), ("cobre", 12), ("oro", 12)):
        dias(r, c[clave]["nombre"], c[clave]["fecha"], maximo)
    for clave, maximo in (("inflacion12", 2), ("inflacion_mes", 2), ("subyacente", 2), ("tamn", 2),
                          ("tipmn", 2), ("desempleo", 2), ("pbi", 3)):
        meses(r, c[clave]["nombre"], c[clave]["fecha"], maximo)
    # El riesgo país (EMBIG) no se vigila: el propio BCRP dejó de publicarlo después de set. 2026.
    if int(c["uit"]["fecha"]) != HOY.year and not (HOY.month == 1 and HOY.day <= 7):
        problemas.append(f"**{r}**: la UIT mostrada es la de {c['uit']['fecha']}, no la de {HOY.year}.")


def inflacion():
    d = leer("inflacion/ipc.json")
    dias("Inflación", "la revisión", d["revisado"], 3)
    meses("Inflación", "el IPC de Lima", d["hasta"], 1 if HOY.day >= 5 else 2)


def precios():
    r = "Precios"
    rev = leer("precios/revisado.json")
    dias(r, "la revisión", rev["revisado"], 3)
    if rev.get("fallaron"):
        problemas.append(f"**{r}**: en la última revisión fallaron: {', '.join(rev['fallaron'])}.")
    meses(r, "los precios del Perú", leer("precios/peru.json")["hasta"], 2)
    mundo = leer("precios/mundo.json")
    meses(r, "las materias primas (Banco Mundial)", max(ultimo_mes(p) for p in mundo["productos"]), 2)
    meses(r, "el índice de alimentos (FAO)", ultimo_mes(mundo["fao"]["series"][0]), 2)


def sueldo():
    d = leer("sueldo/afp.json")
    dias("Sueldo (AFP)", "la lectura de la SBS", d["revisado"], 5)
    meses("Sueldo (AFP)", "la tabla de comisiones", d["mes"], 1)


def eventos():
    d = leer("quehagohoy/eventos.json")
    dias("¿Qué hago hoy?", "la lista de eventos", d["actualizado"], 4)
    if len(d["eventos"]) < 30:
        problemas.append(f"**¿Qué hago hoy?**: solo quedan {len(d['eventos'])} eventos.")


def noticias():
    d = leer("noticias/noticias.json")
    dias("Noticias", "la lista", d["actualizado"], 1)
    for fuente, dato in d["fuentes"].items():
        ultima = dato.get("ultima")
        if not dato["ok"] and (not ultima or (HOY - date.fromisoformat(ultima[:10])).days >= 2):
            problemas.append(f"**Noticias**: la fuente «{fuente}» lleva días sin responder.")


def guias():
    dias("Guías", "los datos del BCRP", leer("guias/datos.json")["revisado"], 10)
    with open(os.path.join(RAIZ, ".github/guias/contenido.py"), encoding="utf-8") as f:
        lista = re.findall(r'"slug": "([^"]+)", "publicar": "(\d{4}-\d\d-\d\d)"', f.read())
    for slug, fecha in lista:
        if (HOY - date.fromisoformat(fecha)).days >= 2 and not os.path.exists(os.path.join(RAIZ, "guias", slug + ".html")):
            problemas.append(f"**Guías**: «{slug}» debía publicarse el {fecha} y no salió.")


for nombre, revisar in (("Cifras del glosario", cifras), ("Inflación", inflacion), ("Precios", precios),
                        ("Sueldo (AFP)", sueldo), ("¿Qué hago hoy?", eventos), ("Guías", guias),
                        ("Noticias", noticias)):
    try:
        revisar()
    except Exception as e:  # noqa: BLE001
        problemas.append(f"**{nombre}**: no se pudo revisar ({type(e).__name__}: {e}).")

if problemas:
    informe = f"Revisión del {HOY.isoformat()}:\n\n" + "\n".join(f"- {p}" for p in problemas) + "\n"
    with open("vigilante.md", "w", encoding="utf-8") as f:
        f.write(informe)
    print(informe)
    sys.exit(1)
print(f"{HOY.isoformat()}: todos los datos publicados están al día.")
