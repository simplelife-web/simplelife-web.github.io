"""Arma ayuda-indice.json: lo que el ayudante de Simplelife sabe del sitio.

Lee las páginas publicadas (trámites, guías y glosario) y suma una ficha por
cada herramienta. No usa librerías externas. Lanzar desde la raíz del sitio:
    python3 .github/ayuda/generar.py
"""
import glob
import html
import json
import os
import re

SALIDA = "ayuda-indice.json"

# Herramientas y páginas fijas. Si agregas una herramienta, súmala aquí.
# (youtube/ no está porque se mantiene oculta mientras AdSense revisa el sitio.)
HERRAMIENTAS = [
    ("transcriptor/", "Transcriptor de audio a texto",
     "Convierte audios y videos en texto, gratis y sin límite de duración. Tu archivo no se sube a internet.",
     "Cómo usarlo: entra al Transcriptor, elige tu archivo de audio o video (mp3, wav, m4a, mp4, ogg de WhatsApp y otros), "
     "elige el idioma, pulsa el botón para transcribir y al terminar copia o descarga el texto o los subtítulos. "
     "La primera vez descarga el modelo de voz y por eso tarda un poco más. En una computadora va más rápido que en un celular. "
     "También tiene la pestaña Dictado y escritura para dictar con el micrófono.",
     "transcribir transcripcion audio video voz texto whatsapp grabacion clase reunion entrevista subtitulos dictado dictar microfono escribir"),
    ("tramites/", "Trámite fácil Perú",
     "Guías paso a paso de trámites del Perú: qué necesitas, cuánto cuesta y el enlace oficial.",
     "Hay guías de DNI y actas, impuestos (SUNAT, RUC), brevete y papeletas, autos y propiedades (SUNARP), pasaporte, "
     "antecedentes, familia, trabajo, salud, ayudas del Estado, pensiones, estudios, consumidor, elecciones y municipalidad.",
     "tramite tramites requisitos costo reniec sunat mtc sunarp migraciones"),
    ("quehagohoy/", "¿Qué hago hoy? Planes gratis en Lima",
     "Mapa de planes gratis o económicos en Lima: museos, parques, talleres, conciertos y eventos.",
     "Elige tu distrito (o permite tu ubicación) y verás lugares y eventos en el mapa, con filtro por precio y el enlace oficial de cada uno. "
     "Los eventos se actualizan cada mañana. El primer domingo del mes muchos museos son gratis.",
     "planes salir pasear lima museo parque concierto evento taller fin de semana aburrido divertirme"),
    ("inflacion/", "Calculadora de inflación del Perú",
     "Calcula cuánto valen hoy tus soles de un año pasado, con el IPC de Lima del BCRP y el INEI.",
     "Escribe el monto, el mes y año de partida y el de llegada; muestra el valor equivalente y la inflación de cada año desde 1992.",
     "inflacion calculadora cuanto valia soles antes poder de compra ipc actualizar monto"),
    ("sueldo/", "Calculadora de sueldo neto",
     "Calcula cuánto recibes de verdad: descuento de AFP u ONP, impuesto a la renta de quinta, gratificación y CTS.",
     "Escribe tu sueldo bruto y elige AFP u ONP; muestra lo que te descuentan y lo que recibes cada mes y en julio y diciembre.",
     "sueldo salario neto bruto liquido planilla afp onp quinta categoria gratificacion cts descuento cuanto recibo"),
    ("prestamos/", "Simulador de préstamos y ahorro",
     "Calcula la cuota de un préstamo con la TEA, su cronograma y TCEA, y cuánto crece tu ahorro o depósito a plazo.",
     "Escribe el monto, la tasa (TEA) y el plazo; verás la cuota, el cronograma de pagos y el costo total. También simula ahorro con una meta.",
     "prestamo credito cuota interes tea tcea cronograma ahorro deposito plazo fijo banco"),
    ("precios/", "Precios del Perú y del mundo",
     "Gráficos de inflación por rubro en Lima, tipo de cambio y precios mundiales del cobre, oro, petróleo, trigo, café y más.",
     "Elige el producto o el rubro y mira cómo ha cambiado su precio. Los datos vienen del BCRP, INEI, Banco Mundial, FAO y FMI.",
     "precios grafico cuanto subio dolar cobre oro petroleo gasolina alimentos cafe trigo"),
    ("noticias/", "Noticias, con la economía primero",
     "Noticias del Perú y del mundo con la economía primero, las cifras oficiales del día, enlace a cada medio y los conceptos explicados.",
     "Elige Nacionales o Internacionales, filtra por tema o usa el buscador, y toca «Leer en…» para ver la noticia completa en la página del medio. Se actualizan cada 3 horas.",
     "noticias noticia economicas economia hoy actualidad nacionales internacionales mundo peru periodico que esta pasando"),
    ("guias/", "Economía peruana en simple (guías)",
     "Guías cortas sobre la economía del Perú con datos oficiales y gráficos.",
     "Explican inflación, dólar, sueldo mínimo, tasas de interés, PBI, desempleo, cobre, riesgo país, reservas y más.",
     "guias economia peru explicacion"),
    ("glosario/", "Glosario económico explicado en simple",
     "Más de 500 conceptos de economía y finanzas con palabras sencillas, ejemplos del Perú y fórmulas.",
     "Usa el buscador del glosario para encontrar una palabra, por ejemplo inflación, PBI, TCEA, CTS o UIT.",
     "glosario definicion concepto que es significa palabra"),
    ("acerca.html", "Acerca de Simplelife",
     "Qué es Simplelife y quién está detrás.",
     "Simplelife es un sitio de herramientas gratuitas, sin registro, hecho en el Perú por Jhonel, estudiante de Economía de la USIL.",
     "quien eres que es simplelife autor creador gratis"),
    ("contacto.html", "Contacto",
     "Cómo escribir a Simplelife para consultar, sugerir una herramienta o reportar un error.",
     "Correo: simplelifecontacto899@gmail.com",
     "contacto correo escribir error sugerencia reportar ayuda persona"),
    ("privacidad.html", "Política de privacidad",
     "Qué datos se usan cuando visitas Simplelife.",
     "No hace falta registrarse y no se venden datos. La transcripción se hace dentro de tu navegador.",
     "privacidad datos cookies seguridad"),
]


def limpio(trozo):
    """Quita etiquetas y deja el texto corrido."""
    trozo = re.sub(r"<(script|style|svg|nav|figure|button|details|math)\b.*?</\1>", " ", trozo, flags=re.S)
    trozo = re.sub(r'<p class="(rev|fecha|ent|miga|nota|acciones)".*?</p>', " ", trozo, flags=re.S)
    trozo = re.sub(r'<div class="(botones|ecuacion|calculo)">.*?</div>', " ", trozo, flags=re.S)
    trozo = re.sub(r'<div class="dato"><span>(.*?)</span>', r"\1: ", trozo, flags=re.S)
    trozo = re.sub(r"</(h[1-6]|p|li|div|dt|dd|strong)>", r"\g<0> ", trozo)
    trozo = re.sub(r"</(h[1-6]|li|dt)>", ". ", trozo)
    trozo = re.sub(r"<[^>]+>", "", trozo)
    trozo = html.unescape(trozo)
    trozo = re.sub(r"\s+", " ", trozo).strip()
    return re.sub(r"\s+([.,;:])", r"\1", trozo).replace("..", ".").replace("?.", "?").replace(":.", ":")


def cortar(texto, tope):
    if len(texto) <= tope:
        return texto
    corte = texto[:tope]
    punto = corte.rfind(". ")
    return corte[:punto + 1] if punto > tope * 0.6 else corte.rsplit(" ", 1)[0] + "…"


def busca(patron, texto):
    m = re.search(patron, texto, re.S)
    return m.group(1) if m else ""


def paginas(carpeta):
    for ruta in sorted(glob.glob(carpeta + "/*.html")):
        nombre = os.path.basename(ruta)
        if nombre == "index.html" or nombre.startswith("seccion-"):
            continue
        with open(ruta, encoding="utf-8") as f:
            texto = f.read()
        titulo = limpio(re.sub(r"<span aria-hidden.*?</span>", "", busca(r"<h1[^>]*>(.*?)</h1>", texto)))
        if titulo:
            yield ruta.replace(os.sep, "/"), titulo, texto


def tramites():
    for ruta, titulo, texto in paginas("tramites"):
        lead = limpio(busca(r'<p class="lead">(.*?)</p>', texto))
        cuerpo = busca(r"<article>(.*?)</article>", texto)
        cuerpo = re.sub(r"<h1.*?</h1>|<p class=\"lead\">.*?</p>", " ", cuerpo, flags=re.S)
        entidad = limpio(busca(r'<p class="ent">(.*?)</p>', texto))
        yield {"u": ruta, "s": "Trámite", "t": titulo, "d": lead,
               "x": cortar(limpio(cuerpo), 1500), "k": entidad}


def guias():
    for ruta, titulo, texto in paginas("guias"):
        lead = limpio(busca(r'<p class="lead">(.*?)</p>', texto))
        cuerpo = " ".join(re.findall(r'<section class="card[^"]*">(.*?)</section>', texto, re.S))
        yield {"u": ruta, "s": "Guía", "t": titulo, "d": lead.replace("En corto: ", ""),
               "x": cortar(limpio(cuerpo), 1500), "k": ""}


def glosario():
    for ruta, titulo, texto in paginas("glosario"):
        frase = limpio(busca(r'<p class="lead">(.*?)</p>', texto)).replace("En una frase: ", "")
        simple = busca(r"<h2>Explicado en simple</h2>(.*?)</section>", texto)
        otros = re.findall(r"<dt[^>]*>(.*?)</dt>", texto, re.S)
        yield {"u": ruta, "s": "Glosario", "t": titulo, "d": frase,
               "x": cortar(limpio(simple), 450),
               "k": cortar("; ".join(limpio(o) for o in otros), 300)}


def main():
    fichas = [{"u": u, "s": "Herramienta", "t": t, "d": d, "x": x, "k": k}
              for u, t, d, x, k in HERRAMIENTAS]
    fichas += list(tramites()) + list(guias()) + list(glosario())
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(fichas, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    cuenta = {}
    for ficha in fichas:
        cuenta[ficha["s"]] = cuenta.get(ficha["s"], 0) + 1
    print(cuenta, f"{os.path.getsize(SALIDA) // 1024} KB")


if __name__ == "__main__":
    main()
