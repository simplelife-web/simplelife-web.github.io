#!/usr/bin/env python3
"""Robot de «Noticias del mundo».

Lee los canales RSS que cada medio publica para lectores de noticias y escribe
noticias/noticias.json con el titular, una breve cita del adelanto que el propio
medio incluye en su canal, el nombre del medio y el enlace a la noticia real.
Nunca copia artículos completos ni fotos.

Las noticias quedan en «nacionales» (Perú) o «internacionales».
Para sumar o quitar medios, edita FUENTES.
"""
import gzip
import html
import json
import re
import sys
import time
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

SALIDA = Path(__file__).resolve().parents[2] / "noticias" / "noticias.json"
AGENTE = "SimplelifeNoticias/1.0 (+https://simplelife-web.github.io/noticias/)"

ONU = "https://news.un.org/feed/subscribe/es/news/"
# (id, nombre visible, canal RSS, ámbito de partida, tema fijo o None)
# Ámbito «peru»: medio peruano, lo que no sea de la sección internacional es nacional.
FUENTES = [
    ("andina", "Agencia Andina", "https://andina.pe/agencia/rss", "peru", None),
    ("rpp", "RPP", "https://rpp.pe/rss", "peru", None),
    ("comercio", "El Comercio", "https://elcomercio.pe/arc/outboundfeeds/rss/?outputType=xml", "peru", None),
    ("gestion", "Gestión", "https://gestion.pe/arc/outboundfeeds/rss/?outputType=xml", "peru", None),
    ("onu", "Noticias ONU", ONU + "topic/economic-development/feed/rss.xml", "int", "economia"),
    ("onu", "Noticias ONU", ONU + "topic/climate-change/feed/rss.xml", "int", "ambiente"),
    ("onu", "Noticias ONU", ONU + "topic/health/feed/rss.xml", "int", "salud"),
    ("onu", "Noticias ONU", ONU + "all/rss.xml", "int", None),
    ("euronews", "Euronews", "https://es.euronews.com/rss", "int", None),
    ("gv", "Global Voices", "https://es.globalvoices.org/feed/", "int", None),
]

# Cuánto tiempo se queda una noticia (2 días salvo estas), y máximo por medio y en total
EDAD_MAXIMA = {"onu": timedelta(days=4), "gv": timedelta(days=10)}
EDAD_NORMAL = timedelta(hours=48)
MAX_POR_MEDIO = 40
MAX_TOTAL = 320
LARGO_BREVE = 180

ACTIVAS = {f[0] for f in FUENTES}

PERU = r"\b(peru|peruan\w*|lima|callao|cusco|arequipa|piura|trujillo|chiclayo|loreto|puno|junin|ancash|tacna|senamhi|sunat|reniec|onpe|jne|mtc|minsa|minedu|bcrp)\b"
EXTRANJERO = r"\b(eeuu|ee\.?\s?uu\.?|estados unidos|trump|rusia|ucrania|china|gaza|israel|iran|europa|union europea|espana|francia|alemania|reino unido|mexico|argentina|brasil|chile|colombia|venezuela|ecuador|bolivia|cuba|japon|india|africa|siria|libano|papa)\b"

TEMAS = [  # el primero que coincide gana
    ("deportes", r"\b(futbol|seleccion peruana|mundial de clubes|liga [a-z0-9]+|champions|tenis|voley|olimpic\w*|alianza lima|universitario de deportes|sporting cristal|real madrid|barcelona fc|messi|formula 1|nba|boxeo|gol(es)?)\b"),
    ("economia", r"\b(economi\w*|inflacion|dolar|euro|pbi|pib|bcr\w*|banco central|reserva federal|fed|mercados?|bolsas?|acciones|inversion\w*|export\w*|import\w*|arancel\w*|impuesto\w*|sunat|sueldo|salario\w*|empleo|desempleo|pobreza|deuda|fmi|banco mundial|cepal|petroleo|cobre|oro|precios?|comercio|empresas?|afp|credito\w*|tasa de interes)\b"),
    ("salud", r"\b(salud|hospital\w*|vacuna\w*|virus|dengue|covid|gripe|cancer|medic\w*|enfermedad\w*|oms|epidemi\w*|brote)\b"),
    ("ambiente", r"\b(clima\w*|ambient\w*|sismos?|temblor(es)?|terremotos?|aludes?|huaicos?|volcan\w*|lluvias?|inundacion\w*|huracan(es)?|incendio\w* forestal\w*|sequia|amazonia|glaciar\w*|contaminacion|biodiversidad|volcan)\b"),
    ("tecnologia", r"\b(tecnolog\w*|inteligencia artificial|ia|cientific\w*|ciencia|nasa|espacial|satelite|google|apple|microsoft|meta|openai|internet|robot\w*|ciberataque\w*|celular\w*)\b"),
    ("cultura", r"\b(cine|pelicula\w*|serie|musica|concierto\w*|cantante|artista\w*|libro\w*|museo\w*|festival|premio nobel|netflix|actor|actriz)\b"),
    ("politica", r"\b(gobierno|president\w*|elecci\w*|congreso|parlamento|ministr\w*|guerra|ataque\w*|bombarde\w*|militar\w*|misil(es)?|protesta\w*|tribunal|justicia|fiscal\w*|juez|onu|otan|ue|diploma\w*|migra\w*|refugiad\w*|derechos humanos|trump|putin|ucrania|gaza|israel|rusia|china)\b"),
]


# La sección del medio (en la dirección de la noticia) manda sobre las palabras del titular
TEMAS_POR_DIRECCION = [
    ("deportes", r"/(futbol|deportes?|deporte-total|voley|tenis|polideportivo)/"),
    ("tecnologia", r"/(tecnologia|ciencia|tecnologia-ciencia)/"),
    ("cultura", r"/(cine|luces|musica|entretenimiento|cultura|tv|famosos|eldominical)/"),
    ("economia", r"/(economia|negocios|finanzas-personales|mercados)/"),
    ("politica", r"/(politica)/"),
]
INTERNACIONAL_POR_DIRECCION = r"/(mundo|internacional|ligas-internacionales|futbol-mundial)/"


def sin_tildes(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower()) if unicodedata.category(c) != "Mn")


def tema_de(texto, url=""):
    for tema, patron in TEMAS_POR_DIRECCION:
        if re.search(patron, url):
            return tema
    limpio = sin_tildes(texto)
    for tema, patron in TEMAS:
        if re.search(patron, limpio):
            return tema
    return "otros"


def ambito_de(partida, url, texto):
    """«nac» (Perú) o «int» (internacional)."""
    limpio = sin_tildes(texto)
    if partida == "int":  # en un medio de fuera, solo es nacional si el titular habla del Perú
        return "nac" if re.search(r"\b(peru|peruan\w*)\b", limpio) else "int"
    if re.search(INTERNACIONAL_POR_DIRECCION, url):
        return "int"
    if re.search(EXTRANJERO, limpio) and not re.search(PERU, limpio):
        return "int"
    return "nac"


def limpiar(texto):
    texto = re.sub(r"<[^>]+>", " ", html.unescape(texto or ""))
    return re.sub(r"\s+", " ", html.unescape(texto)).strip()


def cortar(texto, maximo=LARGO_BREVE):
    if len(texto) <= maximo:
        return texto
    return texto[:maximo].rsplit(" ", 1)[0].rstrip(",;:.") + "…"


def iso(fecha):
    return fecha.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def de_iso(texto):
    return datetime.strptime(texto, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def descargar(url, intentos=3, espera=6):
    for i in range(intentos):
        try:
            pedido = urllib.request.Request(url, headers={"User-Agent": AGENTE})
            with urllib.request.urlopen(pedido, timeout=40) as r:
                datos = r.read()
            # Algunos canales llegan comprimidos aunque no se pida
            return gzip.decompress(datos) if datos[:2] == b"\x1f\x8b" else datos
        except Exception:
            if i == intentos - 1:
                raise
            time.sleep(espera * (i + 1))


def breve_de(texto, titular):
    """El comienzo del adelanto que el medio pone en su canal (se muestra entre comillas)."""
    texto = limpiar(texto)
    texto = re.sub(r"\s*(La entrada .*|Leer más.*|Seguir leyendo.*|\[…\]|\[\.\.\.\])$", "", texto)
    if len(texto) < 30 or sin_tildes(texto) == sin_tildes(titular):
        return ""
    return cortar(texto)


def leer_rss(contenido, fuente, nombre, partida, tema):
    salida = []
    for item in ET.fromstring(contenido.lstrip()).iter("item"):
        titular = limpiar(item.findtext("title")).lstrip("◉●•▶► ")
        url = (item.findtext("link") or "").strip()
        guia = (item.findtext("guid") or "").strip()
        if fuente == "onu" and guia.startswith("https://news.un.org/"):
            url = guia
        try:
            fecha = parsedate_to_datetime(item.findtext("pubDate") or "")
            if fecha.tzinfo is None:
                fecha = fecha.replace(tzinfo=timezone.utc)
        except (TypeError, ValueError):
            continue
        if not titular or not url.startswith("https://"):
            continue
        breve = breve_de(item.findtext("description"), titular)
        texto = titular + " " + breve
        n = {"f": fuente, "m": nombre, "t": titular, "u": url, "d": iso(fecha),
             "c": tema or tema_de(texto, url),
             "g": ambito_de(partida, url, titular if partida == "int" else texto)}
        if breve:
            n["r"] = breve
        salida.append(n)
    return salida


def juntar(nuevas, anteriores, ahora):
    """Une lo nuevo con lo guardado, sin repetidos ni noticias vencidas."""
    vistas, titulos, por_medio, salida = set(), set(), {}, []
    # Las nuevas primero: si la misma dirección ya estaba, manda la versión nueva (salvo el tema fijo)
    temas_fijos = {n["u"]: n["c"] for n in nuevas if n["c"] != "otros"}
    for n in sorted(nuevas + anteriores, key=lambda x: x["d"], reverse=True):
        clave_titulo = re.sub(r"\W+", "", sin_tildes(n["t"]))
        if n["u"] in vistas or clave_titulo in titulos:
            continue
        if n["f"] not in ACTIVAS or ahora - de_iso(n["d"]) > EDAD_MAXIMA.get(n["f"], EDAD_NORMAL):
            continue
        if por_medio.get(n["m"], 0) >= MAX_POR_MEDIO:
            continue
        vistas.add(n["u"])
        titulos.add(clave_titulo)
        por_medio[n["m"]] = por_medio.get(n["m"], 0) + 1
        if n["c"] == "otros":
            n["c"] = temas_fijos.get(n["u"], "otros")
        salida.append(n)
    return salida[:MAX_TOTAL]


def main():
    ahora = datetime.now(timezone.utc)
    try:
        previo = json.loads(SALIDA.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        previo = {}
    estado = {k: dict(v) for k, v in previo.get("fuentes", {}).items()}
    nuevas, bien = [], {}

    def intentar(fuente, etiqueta, leer):
        try:
            lote = leer()
            if not lote:
                raise ValueError("respondió sin noticias")
            nuevas.extend(lote)
            bien[fuente] = True
            print(f"OK    {etiqueta}: {len(lote)}")
        except Exception as error:  # una fuente caída no debe tumbar a las demás
            bien.setdefault(fuente, False)
            print(f"FALLA {etiqueta}: {error}")

    for fuente, nombre, url, partida, tema in FUENTES:
        intentar(fuente, url, lambda: leer_rss(descargar(url), fuente, nombre, partida, tema))

    for fuente, ok in bien.items():
        dato = estado.setdefault(fuente, {})
        dato["ok"] = ok
        if ok:
            dato["ultima"] = iso(ahora)

    noticias = juntar(nuevas, previo.get("noticias", []), ahora)
    if not nuevas:
        print("Ninguna fuente respondió; no se cambia nada.")
        return 1
    SALIDA.write_text(json.dumps({"actualizado": iso(ahora), "fuentes": estado, "noticias": noticias},
                                 ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Guardadas {len(noticias)} noticias.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
