#!/usr/bin/env python3
"""Robot de «Noticias de economía».

Lee los canales RSS que cada medio publica para lectores de noticias y escribe
noticias/noticias.json con el titular, una breve cita del adelanto que el propio
medio incluye en su canal, el nombre del medio y el enlace a la noticia real.
Nunca copia artículos completos ni fotos.

La economía va primero: cada noticia se marca como económica (con su tema) o no
(con un tema general), y queda en «nacionales» (Perú) o «internacionales».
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
ARC = "/arc/outboundfeeds/rss/category/%s/?outputType=xml"
# (id, nombre visible, canal RSS, ámbito de partida, ¿es un canal solo de economía?)
# Ámbito «peru»: medio peruano, lo que no sea de la sección internacional es nacional.
# Los canales de economía van primero; en los generales se reconoce lo económico por las palabras.
FUENTES = [
    ("gestion", "Gestión", "https://gestion.pe" + ARC % "economia", "peru", True),
    ("comercio", "El Comercio", "https://elcomercio.pe" + ARC % "economia", "peru", True),
    ("andina", "Agencia Andina", "https://andina.pe/agencia/rss?id=2", "peru", True),
    ("euronews", "Euronews", "https://es.euronews.com/rss?level=theme&name=business", "int", True),
    ("onu", "Noticias ONU", ONU + "topic/economic-development/feed/rss.xml", "int", False),
    ("andina", "Agencia Andina", "https://andina.pe/agencia/rss", "peru", False),
    ("andina", "Agencia Andina", "https://andina.pe/agencia/rss?id=6", "peru", False),
    ("rpp", "RPP", "https://rpp.pe/rss", "peru", False),
    ("comercio", "El Comercio", "https://elcomercio.pe/arc/outboundfeeds/rss/?outputType=xml", "peru", False),
    ("gestion", "Gestión", "https://gestion.pe" + ARC % "mundo", "peru", False),
    ("onu", "Noticias ONU", ONU + "all/rss.xml", "int", False),
    ("euronews", "Euronews", "https://es.euronews.com/rss", "int", False),
    ("gv", "Global Voices", "https://es.globalvoices.org/feed/", "int", False),
]

# Cuánto tiempo se queda una noticia (2 días salvo estas), y máximo por medio y en total
EDAD_MAXIMA = {"onu": timedelta(days=12), "gv": timedelta(days=14), "euronews": timedelta(days=6)}
EDAD_NORMAL = timedelta(hours=48)
MAX_POR_MEDIO = {True: 40, False: 15}  # económicas y demás, por medio
MAX_TOTAL = 450
LARGO_BREVE = 180

ACTIVAS = {f[0] for f in FUENTES}

PERU = r"\b(peru|peruan\w*|lima|callao|cusco|arequipa|piura|trujillo|chiclayo|loreto|puno|junin|ancash|tacna|senamhi|sunat|reniec|onpe|jne|mtc|minsa|minedu|bcrp)\b"
EXTRANJERO = r"\b(eeuu|ee\.?\s?uu\.?|estados unidos|trump|rusia|ucrania|china|gaza|israel|iran|europa|union europea|espana|francia|alemania|reino unido|mexico|argentina|brasil|chile|colombia|venezuela|ecuador|bolivia|cuba|japon|india|africa|siria|libano|papa)\b"

TEMAS = [  # temas económicos: el primero que coincide gana
    ("precios", r"\b(inflacion|ipc|precios?|canasta|alza de|sube el|baja el|costo de vida|tarifas?|combustibles?|gasolina|balon de gas)\b"),
    ("gobierno", r"\b(mef|sunat|impuestos?|tributari\w*|igv|presupuesto|deficit|fiscal(es)? de la nacion|politica (fiscal|monetaria)|ministr[oa] de economia|subsidios?|bono fen|proinversion|obras? public\w*|gasto public\w*|regulacion)\b"),
    ("finanzas", r"\b(dolar|euro|tipo de cambio|bcrp?|bcr|banco central|reserva federal|fed|bce|tasas? de interes|tasa de referencia|bancos?|bancari\w*|bolsas?|acciones|bonos?|creditos?|hipoteca\w*|deuda|finanzas|financier\w*|inversionistas|mercados? (financier\w*|cambiari\w*|bursatil\w*|de valores)|bitcoin|cripto\w*|fmi|afp|cajas? municipal\w*)\b"),
    ("empleo", r"\b(empleos?|desempleo|trabajador\w*|laboral\w*|sueldos?|salari\w*|remuneracion\w*|cts|gratificacion\w*|planilla|huelga|despidos?|jubila\w*|pensiones?|onp|feriados?|sunafil)\b"),
    ("comercio", r"\b(export\w*|import\w*|aranceles?|arancelari\w*|comercio (exterior|internacional|mundial)|tlc|libre comercio|aduanas?|puertos?|chancay|agroexport\w*)\b"),
    ("sectores", r"\b(miner\w*|cobre|oro|litio|petroleo|gas natural|energia|electric\w*|hidrocarburos|agro\w*|agricola\w*|agrari\w*|pesca\w*|anchoveta|construccion|inmobiliari\w*|turismo|manufactura|industria\w*)\b"),
    ("empresas", r"\b(empresas?|empresari\w*|negocios?|compania\w*|marcas?|ventas|consumo|consumidor\w*|emprend\w*|franquicia\w*|supermercados?|retail|aerolineas?|inversion\w*)\b"),
]
# Palabras que bastan para que una noticia de un canal general cuente como economía
ECONOMIA = r"\b(economi\w*|inflacion|pbi|pib|dolar|tipo de cambio|banco central|bcrp|reserva federal|fmi|banco mundial|cepal|aranceles?|export\w*|import\w*|inversion\w*|empleo|desempleo|salario\w*|sueldo\w*|pobreza|impuestos?|sunat|mef|deuda|presupuesto|petroleo|cobre|mineria|bolsas?|mercados? (financier\w*|de valores|bursatil\w*)|recesion|tasas? de interes|comercio (exterior|internacional|mundial)|tlc|subsidios?)\b"


GENERALES = [  # temas de lo que no es economía
    ("deportes", r"\b(futbol|seleccion peruana|mundial de clubes|liga [a-z0-9]+|champions|tenis|voley|olimpic\w*|alianza lima|universitario de deportes|sporting cristal|real madrid|barcelona fc|messi|formula 1|nba|boxeo|gol(es)?)\b"),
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
    ("politica", r"/(politica)/"),
]
DIRECCION_ECONOMICA = r"/(economia|negocios|finanzas-personales|mercados|business|g-de-gestion)/"
INTERNACIONAL_POR_DIRECCION = r"/(mundo|internacional|ligas-internacionales|futbol-mundial)/"


def sin_tildes(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower()) if unicodedata.category(c) != "Mn")


def tema_economico(titular, breve):
    # El tema sale primero del titular; la breve solo decide si el titular no basta
    for texto in (sin_tildes(titular), sin_tildes(breve)):
        for tema, patron in TEMAS:
            if re.search(patron, texto):
                return tema
    return "otros"


def tema_general(url, texto):
    for tema, patron in TEMAS_POR_DIRECCION:
        if re.search(patron, url):
            return tema
    limpio = sin_tildes(texto)
    for tema, patron in GENERALES:
        if re.search(patron, limpio):
            return tema
    return "otros"


def es_economia(url, texto):
    if re.search(r"/(futbol|deportes?|deporte-total|famosos|cine|tv|entretenimiento)/", url):
        return False
    return bool(re.search(DIRECCION_ECONOMICA, url) or re.search(ECONOMIA, sin_tildes(texto)))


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


def leer_rss(contenido, fuente, nombre, partida, solo_economia):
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
        if not titular or not url.startswith("https://") or titular.startswith("Últimas noticias |"):
            continue
        breve = breve_de(item.findtext("description"), titular)
        texto = titular + " " + breve
        economica = solo_economia or es_economia(url, texto)
        n = {"f": fuente, "m": nombre, "t": titular, "u": url, "d": iso(fecha),
             "e": economica, "c": tema_economico(titular, breve) if economica else tema_general(url, texto),
             "g": ambito_de(partida, url, titular if partida == "int" else texto)}
        if breve:
            n["r"] = breve
        salida.append(n)
    return salida


def juntar(nuevas, anteriores, ahora):
    """Une lo nuevo con lo guardado, sin repetidos ni noticias vencidas."""
    vistas, titulos, por_medio, salida = set(), set(), {}, []
    unicas = {}
    for n in nuevas + anteriores:  # ante la misma dirección manda el primero: lo nuevo y de economía
        unicas.setdefault(n["u"], n)
    for n in sorted(unicas.values(), key=lambda x: x["d"], reverse=True):
        clave_titulo = re.sub(r"\W+", "", sin_tildes(n["t"]))
        if n["u"] in vistas or clave_titulo in titulos:
            continue
        if n["f"] not in ACTIVAS or ahora - de_iso(n["d"]) > EDAD_MAXIMA.get(n["f"], EDAD_NORMAL):
            continue
        cupo = (n["m"], n.get("e", False))
        if por_medio.get(cupo, 0) >= MAX_POR_MEDIO[cupo[1]]:
            continue
        vistas.add(n["u"])
        titulos.add(clave_titulo)
        por_medio[cupo] = por_medio.get(cupo, 0) + 1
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

    for fuente, nombre, url, partida, solo_economia in FUENTES:
        intentar(fuente, url, lambda: leer_rss(descargar(url), fuente, nombre, partida, solo_economia))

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
