"""Contenido de las guías «Economía peruana en simple».

Reglas:
- Texto con palabras propias, nada copiado. Toda cifra sale de los datos (D) y se
  calcula al generar, así el texto nunca queda viejo ni contradice al gráfico.
- Las frases que dependen de un dato (sube, baja, dentro o fuera de la meta) se
  eligen con condiciones, para que sigan siendo ciertas cuando cambien los datos.
- "publicar" = día (hora de Lima) en que la guía sale sola. Ritmo: martes y viernes.
- "necesita" = series que deben existir; si falta una, la guía espera.
"""
from graficos import barras, linea, mes_txt, num, ym_mas

GLOSARIO_PDF = ("BCRP, Glosario de términos económicos (definiciones redactadas aquí con palabras propias)",
                "https://www.bcrp.gob.pe/docs/Publicaciones/Glosario/Glosario-BCRP.pdf")
ANDINA_METAS = ("Andina: el BCRP y su esquema de metas de inflación (desde 2002; rango de 1 % a 3 %)",
                "https://andina.pe/agencia/noticia-bcr-peru-acumulo-27-anos-seguidos-inflacion-un-digito-974574.aspx")


# ---------- utilidades ----------
def puntos(s, desde=None):
    """[(mes, valor)] sin vacíos, opcionalmente desde un mes."""
    out = []
    for i, v in enumerate(s["v"]):
        if v is None:
            continue
        ym = ym_mas(s["x0"], i)
        if desde and ym < desde:
            continue
        out.append((ym, v))
    return out


def recorte(s, desde):
    """Serie mes a mes que empieza en 'desde' (o en su primer dato)."""
    if desde <= s["x0"]:
        return s["x0"], list(s["v"])
    k = (int(desde[:4]) - int(s["x0"][:4])) * 12 + int(desde[5:7]) - int(s["x0"][5:7])
    return desde, list(s["v"][k:])


def valor_en(s, ym):
    k = (int(ym[:4]) - int(s["x0"][:4])) * 12 + int(ym[5:7]) - int(s["x0"][5:7])
    return s["v"][k] if 0 <= k < len(s["v"]) else None


def pct(v, dec=1):
    return num(v, dec) + " %"


def card(titulo, *parrafos):
    return '<section class="card">\n<h2>%s</h2>\n%s\n</section>' % (titulo, "\n".join(
        p if p.startswith("<") else "<p>%s</p>" % p for p in parrafos))


def acumulada(var, desde, hasta):
    """Variación acumulada (%) a partir de variaciones mensuales (%), de 'desde' (excluido) a 'hasta'."""
    f = 1.0
    for ym, v in puntos(var, ym_mas(desde, 1)):
        if ym > hasta:
            break
        f *= 1 + v / 100
    return (f - 1) * 100


def indice_desde(var, base):
    """Índice = 100 en 'base' a partir de variaciones mensuales; None antes de la base."""
    x0, vals = recorte(var, base)
    out, f = [], 100.0
    for i, v in enumerate(vals):
        if i == 0:
            out.append(100.0)
            continue
        if v is None:
            out.append(None)
            continue
        f *= 1 + v / 100
        out.append(f)
    return x0, out


# ---------- 1. Inflación ----------
def inflacion(D):
    s = D["series"]["inflacion12"]
    ym, v = puntos(s)[-1]
    ym_mes, v_mes = puntos(D["series"]["inflacion_mes"])[-1]
    hace12 = valor_en(s, ym_mas(ym, -12))
    p03 = puntos(s, "2003-01")
    maximo = max(p03, key=lambda p: p[1])
    dentro = [p for p in puntos(s, "2007-01") if 1 <= p[1] <= 3]
    total07 = len(puntos(s, "2007-01"))
    dic92 = valor_en(s, "1992-12")
    if v > 3:
        estado = "Está <strong>por encima</strong> del rango meta del BCRP, que va de 1 % a 3 %."
    elif v < 1:
        estado = "Está <strong>por debajo</strong> del rango meta del BCRP, que va de 1 % a 3 %."
    else:
        estado = "Está <strong>dentro</strong> del rango meta del BCRP, que va de 1 % a 3 %."
    if hace12 is not None:
        cambio = ("Hace un año, en %s, era %s." % (mes_txt(ym_mas(ym, -12), True), pct(hace12, 2)))
    else:
        cambio = ""
    x0, vals = recorte(s, "2003-01")
    graf = linea("Inflación de los últimos 12 meses en Lima Metropolitana (%)",
                 [{"nombre": "Inflación a 12 meses", "clase": "s1", "v": vals}], x0, unidad="%", dec=2,
                 banda=(1, 3, "2007-01", "Rango meta: 1 % a 3 %"), cero=True,
                 nota="La franja verde es el rango meta del BCRP desde 2007. Cálculo propio con el índice de precios al consumidor de Lima (BCRP, serie PN38705PM).")
    cien = 100 / (1 + v / 100)
    secciones = [
        card("Qué es la inflación",
             "La inflación es la subida <strong>general</strong> de los precios. No basta con que suba el limón o el pasaje: "
             "hay inflación cuando sube el costo de casi todo lo que compra una familia. Por eso se mide con una canasta grande, "
             "con cientos de productos y servicios, desde el arroz y el menú hasta el alquiler y las pensiones del colegio.",
             "En el Perú, el INEI anota cada mes los precios de esa canasta en Lima Metropolitana y arma el "
             "<a href=\"../glosario/ipc.html\">índice de precios al consumidor (IPC)</a>. Si el índice sube 5 % en un año, "
             "quiere decir que, en promedio, la misma canasta cuesta 5 % más que doce meses antes."),
        card("Cómo va hoy",
             "En %s, la inflación de los últimos 12 meses en Lima fue de <strong>%s</strong>. %s %s"
             % (mes_txt(ym, True), pct(v, 2), estado, cambio),
             "Solo en el mes de %s, los precios variaron %s frente al mes anterior. Un mes aislado puede saltar por algo puntual "
             "(una mala cosecha, el precio del petróleo, una fiesta), por eso los economistas miran sobre todo la cifra de 12 meses."
             % (mes_txt(ym_mes, True), pct(v_mes, 2)),
             graf),
        card("Treinta años en un gráfico",
             "Hoy cuesta imaginarlo, pero a inicios de los noventa el Perú salía de una hiperinflación. Todavía en diciembre de 1992 "
             "los precios subían %s en un año, según el mismo índice del BCRP. Desde 2002, el Banco Central trabaja con "
             "<a href=\"../glosario/meta-de-inflacion.html\">metas de inflación</a>: anuncia qué inflación busca y usa sus herramientas "
             "para llegar a ella." % pct(dic92, 1),
             "Desde 2007 la meta es 2 %% al año, con un margen de un punto hacia arriba o hacia abajo (de 1 %% a 3 %%). Desde enero de 2007, "
             "la inflación de 12 meses estuvo dentro de ese rango en %d de %d meses, es decir, %s del tiempo. El pico más alto desde 2003 "
             "fue %s, en %s." % (len(dentro), total07, pct(len(dentro) / total07 * 100, 0), pct(maximo[1], 2), mes_txt(maximo[0], True))),
        card("Por qué la meta no es cero",
             "Podría parecer que lo ideal es que los precios nunca suban, pero una inflación de cero es peligrosa: con muy poco margen, "
             "un golpe a la economía puede llevar a la <a href=\"../glosario/deflacion.html\">deflación</a>, cuando la gente aplaza sus compras "
             "esperando precios más bajos y las ventas y el empleo se frenan. Además, los índices de precios suelen sobrestimar un poco la subida real "
             "del costo de vida, porque no recogen del todo las mejoras de calidad.",
             "Una inflación baja y estable, alrededor de 2 %, deja planear: los negocios pueden fijar precios, los bancos prestar a plazos "
             "largos en soles y las familias ahorrar sin ver que su dinero se derrite."),
        card("Qué significa para tu bolsillo",
             "Con una inflación de %s, lo que hace un año comprabas con S/ 100 hoy cuesta, en promedio, S/ %s. Visto al revés, "
             "tus 100 soles de hoy rinden como S/ %s de hace un año." % (pct(v, 2), num(100 + v, 2), num(cien, 2)),
             "Por eso importa que un sueldo o un ahorro crezcan <em>más</em> que la inflación: si tu depósito paga 3 %% al año y la inflación es "
             "%s, en la práctica tu dinero %s. A esa diferencia se le llama "
             "<a href=\"../glosario/tasa-de-interes-real.html\">tasa de interés real</a>."
             % (pct(v, 2), "pierde poder de compra" if v > 3 else "apenas gana poder de compra" if v < 3 else "queda igual")),
    ]
    return {
        "corto": "La inflación es cuánto suben, en promedio, los precios de lo que compra una familia. En %s fue de %s en los "
                 "últimos 12 meses en Lima. El BCRP busca que se quede entre 1 %% y 3 %% al año." % (mes_txt(ym, True), pct(v, 2)),
        "secciones": secciones,
        "recuerda": [
            "Que la inflación baje no significa que los precios bajen: significa que suben más despacio.",
            "La cifra que más se mira es la de 12 meses; la de un solo mes puede saltar por algo pasajero.",
            "Tu ahorro y tu sueldo ganan poder de compra solo si crecen más que la inflación.",
        ],
        "fuentes": [D["fuentes"]["ipc"], ANDINA_METAS, GLOSARIO_PDF],
    }


# ---------- 2. Dólar ----------
def dolar(D):
    s = D["series"]["tc"]
    ym, v = puntos(s)[-1]
    todo = puntos(s)
    maximo = max(todo, key=lambda p: p[1])
    minimo = min(todo, key=lambda p: p[1])
    hace12 = valor_en(s, ym_mas(ym, -12))
    var12 = (v / hace12 - 1) * 100 if hace12 else None
    p10 = puntos(s, ym_mas(ym, -120))
    alto10 = max(p10, key=lambda p: p[1])
    bajo10 = min(p10, key=lambda p: p[1])
    diario = D.get("cifras", {}).get("tc")
    if var12 is None:
        frase12 = ""
    elif abs(var12) < 1:
        frase12 = "Frente a hace un año (S/ %s), casi no cambió." % num(hace12, 3)
    elif var12 > 0:
        frase12 = "Frente a hace un año (S/ %s), el dólar está %s más caro: el sol se <strong>depreció</strong>." % (num(hace12, 3), pct(var12, 1))
    else:
        frase12 = "Frente a hace un año (S/ %s), el dólar está %s más barato: el sol se <strong>apreció</strong>." % (num(hace12, 3), pct(-var12, 1))
    graf = linea("Tipo de cambio promedio de cada mes (soles por dólar)",
                 [{"nombre": "Soles por dólar", "clase": "s1", "v": s["v"]}], s["x0"], unidad="", dec=3,
                 nota="Promedio mensual del tipo de cambio bancario (BCRP, serie PN01210PM).")
    hoy = ""
    if diario:
        hoy = (" El último dato diario disponible, del %s, fue S/ %s por dólar (venta)." %
               (fecha_txt(diario["fecha"]), num(diario["valor"], 3)))
    secciones = [
        card("Qué es el tipo de cambio",
             "El <a href=\"../glosario/tipo-de-cambio.html\">tipo de cambio</a> es el precio del dólar expresado en soles. Si está en 3.50, "
             "necesitas S/ 3.50 para comprar un dólar. Como cualquier precio, sale del encuentro entre quienes quieren dólares "
             "(para importar, pagar deudas o ahorrar) y quienes los ofrecen (exportadores, turistas, inversionistas que traen dinero).",
             "Cuando el dólar sube decimos que el sol se <a href=\"../glosario/depreciacion-y-apreciacion.html\">deprecia</a> (vale menos); "
             "cuando baja, que se aprecia."),
        card("Cómo va hoy",
             "En %s, el dólar costó en promedio <strong>S/ %s</strong>. %s%s" % (mes_txt(ym, True), num(v, 3), frase12, hoy),
             graf,
             "En los últimos diez años, el promedio mensual más alto fue S/ %s (%s) y el más bajo, S/ %s (%s). En toda la serie, "
             "que empieza en enero de 1995, el máximo fue S/ %s en %s y el mínimo, S/ %s en %s." % (
                 num(alto10[1], 3), mes_txt(alto10[0], True), num(bajo10[1], 3), mes_txt(bajo10[0], True),
                 num(maximo[1], 3), mes_txt(maximo[0], True), num(minimo[1], 3), mes_txt(minimo[0], True))),
        card("Qué hace subir o bajar al dólar",
             "<ul><li><strong>Los dólares que entran por exportaciones.</strong> El Perú vende al mundo cobre, oro, frutas y otros productos. "
             "Cuando sus precios suben, entran más dólares y el sol tiende a fortalecerse.</li>"
             "<li><strong>Las tasas de interés de afuera.</strong> Si en Estados Unidos las tasas suben, a los inversionistas les conviene "
             "llevar su dinero allá y salen dólares del país.</li>"
             "<li><strong>La confianza.</strong> En épocas de incertidumbre, dentro o fuera del país, empresas y familias compran dólares para "
             "protegerse, y eso empuja su precio hacia arriba.</li>"
             "<li><strong>El Banco Central.</strong> El precio del dólar lo pone el mercado, pero el BCRP puede comprar o vender dólares, o usar otros "
             "instrumentos, para evitar saltos bruscos. A eso se le llama <a href=\"../glosario/intervencion-cambiaria.html\">intervención cambiaria</a>; "
             "no busca fijar un precio, sino suavizar los movimientos.</li></ul>"),
        card("Cómo te afecta",
             "Si el dólar sube, se encarece lo importado (celulares, autos, medicinas, combustibles y parte de los alimentos), y una parte "
             "de esa subida llega a los precios en general: es el <a href=\"../glosario/efecto-traspaso.html\">efecto traspaso</a>. "
             "También pesa más una deuda en dólares si ganas en soles: una cuota de US$ 100 cuesta S/ 350 con el dólar a 3.50, "
             "pero S/ 380 si llega a 3.80.",
             "Si el dólar baja, ganan quienes importan o deben en dólares, y pierden un poco quienes reciben ingresos en dólares, como "
             "los exportadores o las familias que reciben remesas del exterior."),
    ]
    return {
        "corto": "El tipo de cambio es el precio del dólar en soles. En %s el dólar costó en promedio S/ %s. Sube o baja según "
                 "cuántos dólares entran y salen del país, y el BCRP interviene para evitar saltos bruscos." % (mes_txt(ym, True), num(v, 3)),
        "secciones": secciones,
        "recuerda": [
            "Nadie puede adivinar con seguridad el precio del dólar de mañana: desconfía de quien lo prometa.",
            "La regla más prudente es endeudarte en la misma moneda en la que ganas.",
            "Para cambiar, compara el precio de compra y de venta: la diferencia es la ganancia de quien te cambia.",
        ],
        "fuentes": [D["fuentes"]["tc"]] + ([(diario["fuente"] + ": " + diario["oficial"], diario["enlace"])] if diario else []) + [GLOSARIO_PDF],
    }


def fecha_txt(iso):
    from graficos import MESES_L
    return "%d de %s de %s" % (int(iso[8:10]), MESES_L[int(iso[5:7]) - 1], iso[:4])


# ---------- 3. ¿Qué subió más? ----------
RUBROS = [("PN01383PM", None), ("PN01302PM", None), ("PN01309PM", None), ("PN01310PM", None),
          ("PN01311PM", None), ("PN01305PM", None), ("PN01303PM", None), ("PN01304PM", None),
          ("PN01298PM", None), ("PN01299PM", None), ("PN01306PM", None)]


def subio_mas(D):
    tot = D["series"]["rubro:PN01271PM"]
    ym = puntos(tot)[-1][0]
    base = "2019-12"
    filas, filas12 = [], []
    for cod, _ in RUBROS:
        r = D["series"].get("rubro:" + cod)
        if not r or puntos(r)[-1][0] != ym:
            continue
        filas.append((r["nombre"], acumulada(r, base, ym)))
        filas12.append((r["nombre"], acumulada(r, ym_mas(ym, -12), ym)))
    filas.sort(key=lambda x: -x[1])
    filas12.sort(key=lambda x: -x[1])
    total = acumulada(tot, base, ym)
    total12 = acumulada(tot, ym_mas(ym, -12), ym)
    arriba = filas[0]
    abajo = filas[-1]
    mas_que_total = [n for n, x in filas if x > total]
    series = []
    for nombre, cod, clase in (("Todo el IPC", "PN01271PM", "s1"), ("Alimentos y bebidas", "PN01383PM", "s2"),
                               ("Comidas fuera del hogar", "PN01302PM", "s3")):
        x0, vals = indice_desde(D["series"]["rubro:" + cod], base)
        series.append({"nombre": nombre, "clase": clase, "v": vals})
    graf = linea("Cuánto subieron los precios desde diciembre de 2019 (índice: dic. 2019 = 100)", series, base,
                 unidad="", dec=1, nota="Cálculo propio: se encadenan las variaciones mensuales del IPC de Lima publicadas por el BCRP. "
                 "Un valor de 130 quiere decir que eso cuesta 30 % más que en diciembre de 2019.")
    PROM = "Todo el IPC (promedio)"
    barras1 = barras("Subida acumulada de precios por rubro, de diciembre de 2019 a %s" % mes_txt(ym),
                     sorted(filas + [(PROM, total)], key=lambda x: -x[1]), destacar=[PROM],
                     nota="La barra gris es el promedio de toda la canasta. Cálculo propio con series del BCRP.")
    barras2 = barras("Subida de precios en los últimos 12 meses (a %s)" % mes_txt(ym),
                     sorted(filas12 + [(PROM, total12)], key=lambda x: -x[1]), destacar=[PROM],
                     nota="La barra gris es el promedio de toda la canasta. Cálculo propio con series del BCRP.")
    secciones = [
        card("Una misma inflación, muchas subidas distintas",
             "Cuando se anuncia la inflación, se da un solo número. Pero ese número es un promedio: dentro de la canasta hay cosas que "
             "subieron mucho, otras poco y algunas que hasta bajaron. Por eso es común sentir que «todo está más caro» aunque la "
             "inflación oficial parezca baja: depende de en qué gasta cada familia.",
             "El BCRP publica cómo varían cada mes los precios de los principales rubros del IPC de Lima. Con esas cifras, aquí "
             "calculamos cuánto subió cada rubro desde diciembre de 2019, el último mes antes de la pandemia."),
        card("Desde antes de la pandemia",
             "De diciembre de 2019 a %s, el IPC completo subió <strong>%s</strong>. El rubro que más subió fue "
             "<strong>«%s»</strong> (%s) y el que menos, «%s» (%s). %d de los %d rubros que mostramos subieron más que el promedio."
             % (mes_txt(ym, True), pct(total, 1), arriba[0], pct(arriba[1], 1), abajo[0], pct(abajo[1], 1),
                len(mas_que_total), len(filas)),
             barras1),
        card("Comer en casa y comer fuera",
             "La comida pesa mucho en el presupuesto de las familias, sobre todo en las de menores ingresos, que gastan en ella una parte "
             "mayor de lo que ganan. El gráfico compara cómo evolucionaron los alimentos que se compran para el hogar, las comidas fuera "
             "(menú, pollería, restaurante) y el IPC completo.",
             graf),
        card("En el último año",
             "En los últimos 12 meses, hasta %s, el rubro que más subió fue «%s» (%s) y el que menos, «%s» (%s)."
             % (mes_txt(ym, True), filas12[0][0], pct(filas12[0][1], 1), filas12[-1][0], pct(filas12[-1][1], 1)),
             barras2),
        card("Cómo usar esta información",
             "Si quieres saber cuánto subió <em>tu</em> costo de vida, mira los rubros en los que más gastas. Una familia que paga alquiler "
             "y se mueve en transporte público vive la inflación distinto que una que tiene casa propia y gasta sobre todo en comida.",
             "Para comparar precios de otros años al mes exacto, usa la <a href=\"../inflacion/\">calculadora de inflación</a>; "
             "y para ver cada rubro mes a mes, la sección de <a href=\"../precios/\">precios del Perú y del mundo</a>."),
    ]
    return {
        "corto": "La inflación es un promedio: dentro de ella, unos precios suben mucho más que otros. De diciembre de 2019 a %s, "
                 "el IPC de Lima subió %s, pero el rubro «%s» subió %s." % (mes_txt(ym, True), pct(total, 1), arriba[0], pct(arriba[1], 1)),
        "secciones": secciones,
        "recuerda": [
            "El número de la inflación es un promedio ponderado: cada rubro pesa según cuánto gastan en él las familias de Lima.",
            "Que un rubro haya subido menos que el promedio no quiere decir que haya bajado.",
            "Los alimentos de precio volátil (verduras, frutas, pollo, pescado) pueden subir y bajar fuerte en pocos meses.",
        ],
        "fuentes": [D["fuentes"]["rubro:" + c] for c in ["PN01271PM"] + [c for c, _ in RUBROS] if "rubro:" + c in D["fuentes"]],
    }



# ---------- utilidades para las guías en cola ----------
def extremos(s, desde=None):
    p = puntos(s, desde)
    return max(p, key=lambda x: x[1]), min(p, key=lambda x: x[1])


def fuente_cifra(D, clave):
    c = D.get("cifras", {}).get(clave)
    return [(c["fuente"] + ": " + c["oficial"], c["enlace"])] if c else []


def promedio_12(s):
    p = puntos(s)[-12:]
    return sum(v for _, v in p) / len(p)


# ---------- 4. Tasa de referencia ----------
def tasa_ref(D):
    s = D["series"]["tasa_ref"]
    ym, v = puntos(s)[-1]
    inf = D["series"]["inflacion12"]
    ym_i, v_i = puntos(inf)[-1]
    alto, bajo = extremos(s)
    hace12 = valor_en(s, ym_mas(ym, -12))
    cambios = 0
    previo = None
    for m, x in puntos(s, ym_mas(ym, -12)):
        if previo is not None and abs(x - previo) > 1e-9:
            cambios += 1
        previo = x
    real = v - v_i
    x0 = s["x0"]
    _, vi = recorte(inf, x0)
    graf = linea("Tasa de referencia del BCRP e inflación a 12 meses (%)",
                 [{"nombre": "Tasa de referencia", "clase": "s1", "v": s["v"]},
                  {"nombre": "Inflación a 12 meses", "clase": "s2", "v": vi[:len(s["v"])]}], x0, unidad="%", dec=2, cero=True,
                 nota="Tasa: último dato de cada mes (BCRP, serie PD12301MD). Inflación: cálculo propio con el IPC de Lima (BCRP, serie PN38705PM).")
    if hace12 is None or abs(v - hace12) < 1e-9:
        frase = "Es la misma tasa que hace un año."
    elif v > hace12:
        frase = "Hace un año estaba en %s, así que hoy está más alta." % pct(hace12, 2)
    else:
        frase = "Hace un año estaba en %s, así que hoy está más baja." % pct(hace12, 2)
    secciones = [
        card("Qué es",
             "La <a href=\"../glosario/tasa-de-referencia.html\">tasa de referencia</a> es la tasa de interés que el Banco Central de Reserva "
             "del Perú (BCRP) fija como guía para los préstamos de un día entre bancos. No es la tasa que te cobra tu banco, pero es el punto "
             "de partida: cuando el BCRP la mueve, poco a poco se mueven también las tasas de los créditos y de los depósitos.",
             "El Directorio del BCRP la revisa una vez al mes, en fechas que anuncia con anticipación, y publica un comunicado que explica su decisión."),
        card("Cómo va hoy",
             "A %s, la tasa de referencia está en <strong>%s</strong>. %s En los últimos doce meses, el BCRP la cambió %d %s."
             % (mes_txt(ym, True), pct(v, 2), frase, cambios, "vez" if cambios == 1 else "veces"),
             graf,
             "Desde %s, la tasa más alta fue %s (%s) y la más baja, %s (%s)."
             % (mes_txt(x0, True), pct(alto[1], 2), mes_txt(alto[0], True), pct(bajo[1], 2), mes_txt(bajo[0], True))),
        card("Por qué sube o baja",
             "La tarea principal del BCRP es cuidar que la inflación se quede entre 1 % y 3 % al año. La tasa de referencia es su herramienta "
             "principal para eso:",
             "<ul><li><strong>Si la inflación amenaza con pasarse de la meta</strong>, el BCRP sube la tasa. Los créditos se encarecen, la gente "
             "y las empresas piden menos préstamos y gastan menos, y eso le quita presión a los precios.</li>"
             "<li><strong>Si la economía está débil y la inflación baja</strong>, el BCRP baja la tasa. Los créditos se abaratan, se anima el gasto "
             "y la inversión, y la economía se reactiva.</li></ul>",
             "Como las decisiones tardan varios meses en sentirse, el BCRP no mira solo la inflación de hoy sino la que espera para los "
             "próximos meses; por eso las <a href=\"../glosario/expectativas.html\">expectativas</a> pesan tanto."),
        card("La tasa real",
             "Una forma sencilla de saber si la tasa «aprieta» o «afloja» es restarle la inflación. A %s la tasa es %s y la inflación de 12 meses "
             "(%s) es %s, así que la tasa real calculada de esta manera es de %s. %s"
             % (mes_txt(ym, True), pct(v, 2), mes_txt(ym_i, True), pct(v_i, 2), pct(real, 2),
                "Cuando es negativa, prestar en soles rinde menos que la subida de los precios, y eso tiende a impulsar el gasto."
                if real < 0 else "Cuando es positiva, ahorrar en soles le gana a la subida de los precios, y eso tiende a frenar el gasto."),
             "Los economistas suelen usar la inflación esperada en vez de la pasada, pero la idea es la misma: lo que importa es la "
             "<a href=\"../glosario/tasa-de-interes-real.html\">tasa de interés real</a>."),
        card("Cómo llega a tu bolsillo",
             "Cuando la tasa de referencia sube, con el tiempo suben las tasas de tarjetas, préstamos personales, créditos vehiculares e hipotecarios "
             "nuevos, y también lo que pagan los depósitos a plazo. Cuando baja, ocurre lo contrario. Los créditos que ya tienes a tasa fija no "
             "cambian: el efecto se ve en los créditos nuevos."),
    ]
    return {
        "corto": "La tasa de referencia es la tasa de interés que fija el BCRP para guiar a todas las demás. A %s está en %s. "
                 "El BCRP la sube para frenar la inflación y la baja para animar la economía." % (mes_txt(ym, True), pct(v, 2)),
        "secciones": secciones,
        "recuerda": [
            "No es la tasa que te cobra tu banco, pero la empuja hacia arriba o hacia abajo.",
            "Sus efectos tardan meses en llegar a los precios.",
            "Los créditos que ya tienes a tasa fija no cambian cuando el BCRP mueve la tasa.",
        ],
        "fuentes": [D["fuentes"]["tasa_ref"], D["fuentes"]["ipc"]] + fuente_cifra(D, "tasa_ref") + [GLOSARIO_PDF],
    }


# ---------- 5. Reservas internacionales ----------
def reservas(D):
    s = D["series"]["rin"]
    ym, v = puntos(s)[-1]
    alto, bajo = extremos(s)
    hace10 = valor_en(s, ym_mas(ym, -120))
    tc = D.get("cifras", {}).get("tc")
    graf = linea("Reservas internacionales netas del Perú (millones de dólares)",
                 [{"nombre": "Reservas internacionales netas", "clase": "s1", "v": s["v"]}], s["x0"], unidad="", dec=0, cero=True,
                 nota="Último dato de cada mes (BCRP, serie %s)." % D["fuentes"]["rin"][0].split("serie ")[1].split(":")[0])
    secciones = [
        card("Qué son",
             "Las <a href=\"../glosario/reservas-internacionales.html\">reservas internacionales netas</a> (RIN) son los dólares y otros activos "
             "seguros del exterior (como oro, bonos de otros países y depósitos en bancos extranjeros) que tiene el BCRP. Son, en pocas palabras, "
             "el ahorro en moneda extranjera del país."),
        card("Cuánto tiene el Perú",
             "A %s, las reservas internacionales netas sumaban <strong>US$ %s millones</strong>, es decir, unos US$ %s mil millones.%s"
             % (mes_txt(ym, True), num(v, 0), num(v / 1000, 1),
                (" Hace diez años, en %s, eran US$ %s millones." % (mes_txt(ym_mas(ym, -120), True), num(hace10, 0))) if hace10 else ""),
             graf,
             ("Es el nivel más alto desde %s, cuando empieza esta serie." % mes_txt(s["x0"], True)) if alto[0] == ym else
             "El nivel más alto de la serie fue US$ %s millones, en %s." % (num(alto[1], 0), mes_txt(alto[0], True))),
        card("Para qué sirven",
             "<ul><li><strong>Para calmar al dólar.</strong> Si el dólar sube de golpe, el BCRP puede vender parte de sus dólares para evitar "
             "saltos bruscos (<a href=\"../glosario/intervencion-cambiaria.html\">intervención cambiaria</a>).</li>"
             "<li><strong>Como seguro ante crisis.</strong> Si de pronto salen capitales del país o caen los precios de lo que exportamos, "
             "las reservas permiten seguir pagando compromisos en dólares sin que la economía se paralice.</li>"
             "<li><strong>Para dar confianza.</strong> Un país con reservas altas es visto como más seguro, y eso ayuda a que pague tasas "
             "de interés más bajas cuando se endeuda.</li></ul>",
             "En el Perú importan especialmente porque una parte de los créditos y depósitos todavía está en dólares "
             "(<a href=\"../glosario/dolarizacion.html\">dolarización</a>): si el dólar saltara sin control, muchas familias y empresas "
             "con deudas en dólares tendrían problemas."),
        card("Lo que no son",
             "Las reservas no son una «caja» que el Gobierno pueda gastar en obras o en bonos: pertenecen al BCRP, que es autónomo, y "
             "su papel es respaldar la estabilidad de la moneda. Tampoco son todo ganancia: una parte corresponde a depósitos en dólares "
             "que los bancos y el sector público mantienen en el BCRP."),
    ]
    return {
        "corto": "Las reservas internacionales son el ahorro en dólares y otros activos seguros que guarda el BCRP. A %s sumaban unos "
                 "US$ %s mil millones y sirven para calmar al dólar y proteger al país en una crisis." % (mes_txt(ym, True), num(v / 1000, 1)),
        "secciones": secciones,
        "recuerda": [
            "Las reservas son del BCRP, no del Gobierno: no se usan para gasto público.",
            "Sirven como seguro: lo ideal es no tener que usarlas en grande.",
            "Pesan más en países con muchos créditos en dólares, como el Perú.",
        ],
        "fuentes": [D["fuentes"]["rin"]] + fuente_cifra(D, "rin") + [GLOSARIO_PDF],
    }


# ---------- 6. Crecimiento del PBI ----------
def pbi(D):
    s = D["series"]["pbi"]
    ym, v = puntos(s)[-1]
    prom = promedio_12(s)
    alto, bajo = extremos(s)
    negativos = sum(1 for _, x in puntos(s)[-12:] if x < 0)
    graf = linea("Crecimiento de la producción nacional frente al mismo mes del año anterior (%)",
                 [{"nombre": "Variación a 12 meses", "clase": "s1", "v": s["v"]}], s["x0"], unidad="%", dec=1, cero=True,
                 nota="BCRP, serie PN01728AM (con datos del INEI). La línea oscura marca el cero: debajo, la economía produjo menos que un año antes.")
    secciones = [
        card("Qué es el PBI",
             "El <a href=\"../glosario/pbi.html\">producto bruto interno (PBI)</a> es el valor de todo lo que se produce en el país en un periodo: "
             "minerales, cosechas, edificios, ropa, servicios de transporte, comercio, salud, todo. Cuando el PBI crece, en general hay más "
             "ventas, más empleo y más ingresos."),
        card("Cómo va hoy",
             "En %s, la producción nacional fue <strong>%s</strong> %s que en el mismo mes del año anterior. En promedio, en los últimos doce "
             "meses publicados, cada mes produjo %s %s que un año antes%s."
             % (mes_txt(ym, True), pct(abs(v), 1), "mayor" if v >= 0 else "menor", pct(abs(prom), 1), "más" if prom >= 0 else "menos",
                (" (en %d de esos meses la variación fue negativa)" % negativos) if negativos else ""),
             graf,
             ("La caída más fuerte de la serie fue de %s, en %s%s. " % (
                 pct(bajo[1], 1), mes_txt(bajo[0], True),
                 ", cuando la cuarentena por la pandemia paralizó gran parte de la economía" if "2020-03" <= bajo[0] <= "2020-12" else ""))
             + ("El salto más alto, %s en %s, fue sobre todo un rebote: se comparaba con meses en los que casi todo estaba cerrado."
                % (pct(alto[1], 1), mes_txt(alto[0], True)) if "2021-03" <= alto[0] <= "2021-12" else
                "El salto más alto fue %s, en %s." % (pct(alto[1], 1), mes_txt(alto[0], True)))),
        card("Cómo leer este dato",
             "El INEI publica la producción de cada mes con unas seis semanas de retraso, y la compara con el mismo mes del año anterior para "
             "que no influyan las temporadas (en algunos meses siempre se pesca o se cosecha más). Un solo mes puede moverse por algo puntual, "
             "como una huelga, un fenómeno climático o una fiesta: por eso conviene mirar varios meses seguidos.",
             "Cuando la producción cae durante un tiempo prolongado se habla de <a href=\"../glosario/recesion.html\">recesión</a>."),
        card("Crecer no es lo mismo que estar mejor",
             "El PBI mide cuánto se produce, no cómo se reparte. Para saber si a una persona promedio le va mejor hay que mirar el "
             "<a href=\"../glosario/pbi-per-capita.html\">PBI por habitante</a>, y para saber si a la mayoría le llega, también el empleo, "
             "los sueldos y la pobreza. Aun así, sin crecimiento es muy difícil que mejoren esos otros indicadores."),
    ]
    return {
        "corto": "El PBI mide todo lo que produce el país. En %s, la producción fue %s %s que un año antes. "
                 "Aquí explicamos cómo leer este dato y qué dice el gráfico desde 2004." % (mes_txt(ym, True), pct(abs(v), 1), "mayor" if v >= 0 else "menor"),
        "secciones": secciones,
        "recuerda": [
            "El dato mensual se compara con el mismo mes del año anterior, no con el mes previo.",
            "Un mes aislado puede engañar: mira la tendencia de varios meses.",
            "Más PBI no garantiza que a todos les vaya mejor, pero ayuda.",
        ],
        "fuentes": [D["fuentes"]["pbi"], GLOSARIO_PDF],
    }


# ---------- 7. Desempleo en Lima ----------
def desempleo(D):
    s = D["series"]["desempleo"]
    ym, v = puntos(s)[-1]
    alto, bajo = extremos(s)
    hace12 = valor_en(s, ym_mas(ym, -12))
    pre = valor_en(s, "2019-12")
    graf = linea("Tasa de desempleo en Lima Metropolitana (%)",
                 [{"nombre": "Tasa de desempleo", "clase": "s1", "v": s["v"]}], s["x0"], unidad="%", dec=1, cero=True,
                 nota="Promedio móvil de tres meses (BCRP, serie PN38063GM, con datos de la encuesta de empleo del INEI).")
    secciones = [
        card("Qué mide",
             "La <a href=\"../glosario/tasa-de-desempleo.html\">tasa de desempleo</a> es el porcentaje de personas que buscan trabajo activamente "
             "y no lo encuentran, dentro de la <a href=\"../glosario/pea.html\">población económicamente activa (PEA)</a>: quienes trabajan más "
             "quienes buscan trabajo. Quien no busca (por ejemplo, porque estudia o se cansó de buscar) no cuenta como desempleado.",
             "En Lima Metropolitana, el INEI la calcula cada mes con una encuesta a hogares. Para que el dato no salte demasiado, se publica "
             "como promedio de tres meses."),
        card("Cómo va hoy",
             "En el trimestre que termina en %s, la tasa de desempleo en Lima fue de <strong>%s</strong>.%s%s"
             % (mes_txt(ym, True), pct(v, 1),
                (" Un año antes era %s." % pct(hace12, 1)) if hace12 is not None else "",
                (" Antes de la pandemia, en diciembre de 2019, era %s." % pct(pre, 1)) if pre is not None else ""),
             graf,
             "El punto más alto de la serie fue %s, en %s, durante la pandemia." % (pct(alto[1], 1), mes_txt(alto[0], True))
             if alto[0] >= "2020-03" and alto[0] <= "2021-12" else
             "El punto más alto de la serie fue %s, en %s." % (pct(alto[1], 1), mes_txt(alto[0], True))),
        card("Poco desempleo no siempre es buen empleo",
             "La tasa de desempleo puede verse baja aunque falte trabajo de calidad, porque en el Perú muchas personas no pueden darse el lujo de no "
             "trabajar: si no encuentran un empleo formal, se las arreglan con trabajos por su cuenta, a veces de pocas horas o con poco ingreso.",
             "Por eso, además del desempleo, conviene mirar el <a href=\"../glosario/subempleo.html\">subempleo</a> y la "
             "<a href=\"../glosario/informalidad.html\">informalidad</a>, que muestran cuántos trabajan sin beneficios o ganan menos de lo necesario."),
    ]
    return {
        "corto": "La tasa de desempleo dice qué parte de quienes buscan trabajo no lo encuentra. En Lima fue de %s en el trimestre que "
                 "termina en %s. Pero un desempleo bajo no siempre significa empleo de calidad." % (pct(v, 1), mes_txt(ym, True)),
        "secciones": secciones,
        "recuerda": [
            "Solo cuenta como desempleado quien busca trabajo y no lo encuentra.",
            "El dato de Lima es un promedio de tres meses.",
            "Para ver la calidad del empleo, mira también el subempleo y la informalidad.",
        ],
        "fuentes": [D["fuentes"]["desempleo"], GLOSARIO_PDF],
    }


# ---------- 8. Cobre ----------
def cobre(D):
    s = D["series"]["cobre"]
    ym, v = puntos(s)[-1]
    alto, bajo = extremos(s, "2005-01")
    hace12 = valor_en(s, ym_mas(ym, -12))
    var12 = (v / hace12 - 1) * 100 if hace12 else None
    # La serie del BCRP viene en centavos de dólar por libra
    graf = linea("Precio del cobre en Londres (centavos de dólar por libra)",
                 [{"nombre": "Cobre", "clase": "s1", "v": s["v"]}], s["x0"], unidad="", dec=0, cero=True,
                 nota="Promedio de cada mes (BCRP, serie %s)." % D["fuentes"]["cobre"][0].split("serie ")[1].split(":")[0])
    secciones = [
        card("Por qué el cobre importa tanto",
             "El Perú es uno de los mayores productores de cobre del mundo y el cobre es uno de los productos que más vende al exterior. "
             "Por eso, lo que pasa con su precio en el mercado internacional se siente aquí: cuando sube, entran más dólares, las mineras "
             "pagan más impuestos y crece el <a href=\"../glosario/canon.html\">canon</a> que reciben las regiones productoras.",
             "Al revés, cuando el precio cae, entran menos dólares y se recauda menos. Por eso los economistas siguen de cerca los "
             "<a href=\"../glosario/terminos-de-intercambio.html\">términos de intercambio</a>: la relación entre los precios de lo que el "
             "Perú vende y de lo que compra."),
        card("Cómo va hoy",
             "En %s, el cobre se vendió en promedio a <strong>%s centavos de dólar por libra</strong> (unos US$ %s por libra).%s"
             % (mes_txt(ym, True), num(v, 0), num(v / 100, 2),
                ("" if var12 is None else " Frente a un año antes está %s %s." % (pct(abs(var12), 1), "más caro" if var12 >= 0 else "más barato"))),
             graf,
             ("Es el promedio mensual más alto desde 2005. " if alto[0] == ym else
              "Desde 2005, el promedio mensual más alto fue %s centavos (%s). " % (num(alto[1], 0), mes_txt(alto[0], True)))
             + "El más bajo de ese periodo fue %s centavos (%s)." % (num(bajo[1], 0), mes_txt(bajo[0], True))),
        card("Qué mueve su precio",
             "El cobre se usa en cables, motores, construcción y aparatos electrónicos, así que su precio sube cuando la economía mundial crece "
             "y baja cuando se enfría. Pesa mucho lo que pasa en China, el mayor comprador del mundo. También influyen la oferta (huelgas, "
             "minas nuevas o que cierran) y, en los últimos años, la demanda para autos eléctricos y redes de energía."),
        card("Cómo te afecta",
             "Un cobre caro suele traer más dólares al país, lo que tiende a abaratar el dólar, y más recursos para el Estado y las regiones. "
             "Un cobre barato hace lo contrario. Por eso el precio de un metal que casi nadie compra directamente termina influyendo en el "
             "<a href=\"precio-del-dolar-en-el-peru.html\">precio del dólar</a> y en el presupuesto público."),
    ]
    return {
        "corto": "El cobre es clave para la economía peruana: cuando su precio sube, entran más dólares y más impuestos. En %s costó en "
                 "promedio %s centavos de dólar por libra en Londres." % (mes_txt(ym, True), num(v, 0)),
        "secciones": secciones,
        "recuerda": [
            "El precio del cobre lo fija el mercado mundial, no el Perú.",
            "Un cobre caro suele fortalecer al sol; uno barato, debilitarlo.",
            "El canon minero que reciben las regiones depende de las ganancias de las mineras, y por eso del precio de los metales.",
        ],
        "fuentes": [D["fuentes"]["cobre"]] + fuente_cifra(D, "cobre") + [GLOSARIO_PDF],
    }


# ---------- 9. Riesgo país ----------
def riesgo(D):
    s = D["series"]["embig"]
    ym, v = puntos(s)[-1]
    alto, bajo = extremos(s)
    hace12 = valor_en(s, ym_mas(ym, -12))
    graf = linea("Riesgo país del Perú: diferencial EMBIG (puntos básicos)",
                 [{"nombre": "Riesgo país (EMBIG Perú)", "clase": "s1", "v": s["v"]}], s["x0"], unidad="", dec=0, cero=True,
                 nota="Promedio de cada mes (BCRP, serie PN01129XM). 100 puntos básicos = 1 punto porcentual.")
    secciones = [
        card("Qué es",
             "El <a href=\"../glosario/riesgo-pais.html\">riesgo país</a> mide cuánto más interés le piden los inversionistas al Perú, comparado "
             "con Estados Unidos, por prestarle dinero. Se calcula con los bonos del Gobierno peruano en dólares: si rinden 1.5 puntos más que "
             "los bonos del Tesoro de Estados Unidos, el riesgo país es de 150 <a href=\"../glosario/puntos-basicos.html\">puntos básicos</a>.",
             "El indicador más usado es el EMBIG, que elabora el banco JP Morgan y publica el BCRP."),
        card("Cómo va hoy",
             "En %s, el riesgo país del Perú fue de <strong>%s puntos básicos</strong>, en promedio.%s"
             % (mes_txt(ym, True), num(v, 0), (" Un año antes era %s." % num(hace12, 0)) if hace12 is not None else ""),
             graf,
             "Desde %s, el punto más alto fue %s puntos básicos (%s) y el más bajo, %s (%s)."
             % (mes_txt(s["x0"], True), num(alto[1], 0), mes_txt(alto[0], True), num(bajo[1], 0), mes_txt(bajo[0], True))),
        card("Por qué sube o baja",
             "Sube cuando los inversionistas ven más peligro de que el país tenga problemas para pagar o de que su economía se complique: "
             "crisis mundiales, caídas fuertes de los precios de los metales, ruido político o cuentas fiscales que empeoran. Baja cuando "
             "la confianza mejora. Las crisis globales suelen subir el riesgo país de todos los países emergentes a la vez."),
        card("Cómo te afecta",
             "Un riesgo país bajo abarata el crédito para el Gobierno y para las grandes empresas que se financian afuera, y con el tiempo "
             "eso se refleja en las tasas de interés dentro del país. Un riesgo país alto hace lo contrario y puede espantar inversiones. "
             "Las <a href=\"../glosario/calificacion-de-riesgo.html\">calificaciones de riesgo</a> y el "
             "<a href=\"../glosario/grado-de-inversion.html\">grado de inversión</a> miden algo parecido, pero con la opinión de agencias especializadas."),
    ]
    return {
        "corto": "El riesgo país mide cuánto más interés piden los inversionistas para prestarle al Perú que a Estados Unidos. "
                 "En %s fue de %s puntos básicos (unos %s puntos porcentuales)." % (mes_txt(ym, True), num(v, 0), num(v / 100, 2)),
        "secciones": secciones,
        "recuerda": [
            "100 puntos básicos equivalen a 1 punto porcentual de interés extra.",
            "Las crisis mundiales suben el riesgo país de todos los emergentes, no solo del Perú.",
            "Un riesgo país bajo ayuda a que el crédito sea más barato.",
        ],
        "fuentes": [D["fuentes"]["embig"], GLOSARIO_PDF],
    }


# ---------- 10. Tasas de los bancos ----------
def tasas(D):
    a = D["series"]["tamn"]
    p = D["series"]["tipmn"]
    ym, va = puntos(a)[-1]
    ymp, vp = puntos(p)[-1]
    x0 = max(a["x0"], p["x0"])
    _, av = recorte(a, x0)
    _, pv = recorte(p, x0)
    graf = linea("Tasas promedio de los bancos en soles (% efectivo anual)",
                 [{"nombre": "Préstamos (TAMN)", "clase": "s1", "v": av}, {"nombre": "Depósitos (TIPMN)", "clase": "s2", "v": pv}],
                 x0, unidad="%", dec=2, cero=True, nota="BCRP, series PN07807NM y PN07816NM. Promedios de todo el sistema bancario.")
    secciones = [
        card("Dos tasas muy distintas",
             "Los bancos ganan sobre todo con la diferencia entre lo que cobran por prestar y lo que pagan por los depósitos. El BCRP publica "
             "cada mes dos promedios de todo el sistema: la <strong>TAMN</strong>, tasa activa promedio en soles (lo que cobran por los préstamos), "
             "y la <strong>TIPMN</strong>, tasa pasiva promedio (lo que pagan por los depósitos).",
             "En %s, la TAMN fue <strong>%s</strong> y la TIPMN, <strong>%s</strong>. La diferencia es de %s puntos."
             % (mes_txt(ym, True), pct(va, 2), pct(vp, 2), num(va - vp, 2)),
             graf),
        card("Por qué tanta diferencia",
             "La TAMN es un promedio de muchos tipos de crédito, desde préstamos baratos a grandes empresas hasta tarjetas de crédito y "
             "microcréditos con tasas muy altas. La TIPMN incluye cuentas de ahorro que casi no pagan nada y depósitos a plazo que pagan más. "
             "Además, el banco debe cubrir el riesgo de que algunos no paguen, sus costos de operación y el "
             "<a href=\"../glosario/encaje-bancario.html\">encaje</a>, y obtener una ganancia.",
             "Por eso estos promedios sirven para ver tendencias, pero no para saber cuánto te cobrarán a ti: eso depende del tipo de "
             "crédito, del plazo y de tu historial."),
        card("Qué mirar antes de pedir o ahorrar",
             "<ul><li>Para un préstamo, compara la <a href=\"../glosario/tcea.html\">TCEA</a>, que incluye comisiones y seguros, no solo la "
             "<a href=\"../glosario/tea.html\">TEA</a>.</li>"
             "<li>Para un depósito, compara la <a href=\"../glosario/trea.html\">TREA</a>, que descuenta comisiones.</li>"
             "<li>Revisa que la entidad esté supervisada por la SBS y, si es un depósito, que esté cubierta por el Fondo de Seguro de Depósitos.</li></ul>"),
    ]
    return {
        "corto": "Los bancos cobran mucho más por prestar que lo que pagan por los depósitos. En %s, la tasa promedio de los préstamos en "
                 "soles fue %s y la de los depósitos, %s." % (mes_txt(ym, True), pct(va, 2), pct(vp, 2)),
        "secciones": secciones,
        "recuerda": [
            "La TAMN y la TIPMN son promedios: tu tasa real depende del producto y de tu historial.",
            "Para comparar préstamos usa la TCEA; para comparar depósitos, la TREA.",
            "Las tasas del sistema siguen, con retraso, a la tasa de referencia del BCRP.",
        ],
        "fuentes": [D["fuentes"]["tamn"], D["fuentes"]["tipmn"], GLOSARIO_PDF],
    }



# ---------- 11. Sueldo mínimo real ----------
# Historia de la remuneración mínima vital (RMV) desde 2012. El último tramo se lee de
# glosario/cifras.json (robot de El Peruano), así un aumento nuevo entra solo.
RMV_HISTORIA = [
    ("2012-06", 750, "Decreto Supremo N.° 007-2012-TR"),
    ("2016-05", 850, "Decreto Supremo N.° 005-2016-TR"),
    ("2018-04", 930, "Decreto Supremo N.° 004-2018-TR"),
    ("2022-05", 1025, "Decreto Supremo N.° 003-2022-TR"),
    ("2025-01", 1130, "aumento oficializado en diciembre de 2024"),
]
FUENTES_RMV = [
    ("Gestión: evolución del sueldo mínimo en el Perú (montos y decretos de 2010 a 2018)",
     "https://gestion.pe/economia/sueldo-minimo-cual-es-el-salario-minimo-en-peru-evolucion-en-los-ultimos-20-anos-remuneracion-minima-vital-rmmn-noticia/"),
    ("Gob.pe (MTPE): el Gobierno aumentó el sueldo mínimo a S/ 1025",
     "https://www.gob.pe/institucion/mtpe/noticias/597306-gobierno-aumento-el-sueldo-minimo-a-s-1-025"),
    ("El Peruano: la remuneración mínima vital sube a S/ 1130 a partir del 1 de enero de 2025",
     "https://elperuano.pe/noticia/260831-remuneracion-minima-vital-sube-a-1130-soles-a-partir-del-1-enero-de-2025"),
]


def _rmv_tramos(D):
    tramos = list(RMV_HISTORIA)
    c = D.get("cifras", {}).get("rmv")
    if c and c.get("fecha"):
        ym = c["fecha"][:7]
        if ym > tramos[-1][0] and c["valor"] != tramos[-1][1]:
            tramos.append((ym, c["valor"], c.get("fuente", "")))
    return tramos


def rmv_real(D):
    ipc = D["series"]["ipc"]
    ym, base = puntos(ipc)[-1]
    tramos = _rmv_tramos(D)
    x0 = tramos[0][0]
    _, idx = recorte(ipc, x0)
    nominal, real = [], []
    for i, p in enumerate(idx):
        m = ym_mas(x0, i)
        if m > ym:
            break
        monto = [t[1] for t in tramos if t[0] <= m][-1]
        nominal.append(monto)
        real.append(monto * base / p if p else None)
    vigente = tramos[-1]
    if vigente[0] > ym:  # el aumento rige después del último IPC: aún no entra al gráfico
        vigente_txt = ("El último aumento, a S/ %s, rige desde %s; el gráfico llega hasta el último mes con precios publicados (%s)."
                       % (num(vigente[1], 0), mes_txt(vigente[0], True), mes_txt(ym, True)))
    else:
        vigente_txt = ""
    # Poder de compra de cada tramo: al empezar y justo antes del siguiente aumento (en soles de hoy)
    filas = []
    for k, (ini, monto, _) in enumerate(tramos):
        fin = ym_mas(tramos[k + 1][0], -1) if k + 1 < len(tramos) else ym
        if ini > ym:
            continue
        p_ini = valor_en(ipc, ini)
        p_fin = valor_en(ipc, min(fin, ym))
        filas.append((ini, monto, monto * base / p_ini, monto * base / p_fin, min(fin, ym)))
    tabla = ('<div class="g-tabla"><table><thead><tr><th scope="col">Desde</th><th scope="col">Sueldo mínimo</th>'
             '<th scope="col">Al empezar, en soles de %s</th><th scope="col">Al final del tramo (o hoy), en soles de %s</th></tr></thead><tbody>%s</tbody></table></div>'
             % (mes_txt(ym), mes_txt(ym), "".join(
                 "<tr><th scope=\"row\">%s</th><td>S/ %s</td><td>S/ %s</td><td>S/ %s</td></tr>"
                 % (mes_txt(a), num(m, 0), num(r0, 0), num(r1, 0)) for a, m, r0, r1, _ in filas)))
    perdidas = [(a, (1 - r1 / r0) * 100) for a, m, r0, r1, _ in filas[:-1]]
    peor = max(perdidas, key=lambda x: x[1]) if perdidas else None
    inicio_real = filas[0][2]
    hoy_real = real[-1]
    cambio = (hoy_real / inicio_real - 1) * 100
    graf = linea("Sueldo mínimo en soles de cada mes y en soles de %s" % mes_txt(ym, True),
                 [{"nombre": "En soles de cada mes (nominal)", "clase": "s2", "v": nominal},
                  {"nombre": "En soles de %s (real)" % mes_txt(ym), "clase": "s1", "v": real}], x0, unidad="", dec=0,
                 nota="Cálculo propio: el sueldo mínimo de cada mes se lleva a precios de %s con el índice de precios al consumidor de Lima "
                      "(BCRP, serie PN38705PM). Montos y fechas de los decretos supremos que fijaron la remuneración mínima vital." % mes_txt(ym, True))
    secciones = [
        card("Qué es el sueldo mínimo",
             "La <a href=\"../glosario/remuneracion-minima-vital.html\">remuneración mínima vital</a> (RMV) es lo menos que se le puede pagar "
             "a un trabajador formal del sector privado por una jornada completa. La fija el Gobierno por decreto supremo, normalmente después de "
             "escuchar a empresas y sindicatos en el Consejo Nacional de Trabajo. No se reajusta sola: sube solo cuando sale un decreto nuevo.",
             "Además de ser un piso para el sueldo, la RMV sirve de base para otros pagos, como la asignación familiar (10 % de la RMV). "
             "Por eso cada aumento se siente en muchas planillas a la vez."),
        card("Lo que dice el sueldo y lo que realmente compra",
             "Entre un aumento y otro el monto se queda quieto, pero los precios siguen subiendo. La "
             "<a href=\"../glosario/inflacion.html\">inflación</a> se va comiendo el sueldo mes a mes hasta que llega el siguiente decreto. "
             "Para ver ese efecto, en el gráfico llevamos cada sueldo mínimo a soles de %s: así se compara lo que cada monto permitía comprar."
             % mes_txt(ym, True),
             graf,
             "Los S/ %s de %s equivalían a unos <strong>S/ %s de hoy</strong>. En %s, el sueldo mínimo vale S/ %s de hoy, %s. %s"
             % (num(filas[0][1], 0), mes_txt(filas[0][0], True), num(inicio_real, 0), mes_txt(ym, True), num(hoy_real, 0),
                ("es decir, %s más poder de compra que en %s" % (pct(cambio, 1), mes_txt(filas[0][0], True))) if cambio > 0.5 else
                ("es decir, %s menos poder de compra que en %s" % (pct(-cambio, 1), mes_txt(filas[0][0], True))) if cambio < -0.5 else
                "casi lo mismo que entonces", vigente_txt)),
        card("Cada aumento, tramo por tramo",
             "La tabla muestra cuánto compraba cada sueldo mínimo apenas entró en vigencia y cuánto compraba el último mes antes del siguiente "
             "aumento, todo en soles de %s." % mes_txt(ym, True),
             tabla,
             ("El tramo que más poder de compra perdió antes de su reajuste fue el que empezó en %s: se desgastó %s mientras esperaba el siguiente decreto."
              % (mes_txt(peor[0], True), pct(peor[1], 1))) if peor else ""),
        card("Por qué no se sube todos los años",
             "Un sueldo mínimo más alto mejora el ingreso de quienes ya tienen un empleo formal, pero si sube mucho más rápido que la productividad "
             "puede empujar a algunos negocios pequeños a contratar menos o a hacerlo de manera informal. En el Perú, donde la mayoría de "
             "trabajadores es <a href=\"../glosario/informalidad.html\">informal</a>, la RMV no alcanza a todos: muchos ganan menos que ese monto.",
             "Por eso el debate suele girar en torno a dos cifras: cuánto subieron los precios desde el último aumento y cuánto creció la "
             "productividad. La primera, la puedes calcular tú mismo con la <a href=\"../inflacion/\">calculadora de inflación</a>."),
    ]
    return {
        "corto": "El sueldo mínimo no cambia hasta que sale un decreto, pero los precios suben todos los meses. Llevado a precios de %s, "
                 "el sueldo mínimo de %s equivalía a S/ %s y el de hoy vale S/ %s." % (mes_txt(ym, True), mes_txt(filas[0][0], True),
                                                                                   num(inicio_real, 0), num(hoy_real, 0)),
        "secciones": secciones,
        "recuerda": [
            "Un monto en soles de otro año no se compara directo con uno de hoy: primero hay que ajustarlo por inflación.",
            "Entre un aumento y otro, el sueldo mínimo pierde poder de compra poco a poco.",
            "La RMV es un piso para el empleo formal; muchos trabajadores informales ganan menos.",
        ],
        "fuentes": [D["fuentes"]["ipc"]] + FUENTES_RMV + ([(D["cifras"]["rmv"]["fuente"], D["cifras"]["rmv"]["enlace"])] if D.get("cifras", {}).get("rmv") else []),
    }


# ---------- 12. ¿Tu ahorro le gana a la inflación? ----------
def real_de(i, pi):
    return ((1 + i / 100) / (1 + pi / 100) - 1) * 100


def ahorro_real(D):
    p = D["series"]["tipmn"]
    inf = D["series"]["inflacion12"]
    x0 = "2003-01"
    _, pv = recorte(p, x0)
    _, iv = recorte(inf, x0)
    n = min(len(pv), len(iv))
    rv = [real_de(a, b) if a is not None and b is not None else None for a, b in zip(pv[:n], iv[:n])]
    ultimo_i = max(i for i in range(n) if rv[i] is not None)
    ym = ym_mas(x0, ultimo_i)
    vp, vi, vr = pv[ultimo_i], iv[ultimo_i], rv[ultimo_i]
    positivos = sum(1 for x in rv if x is not None and x > 0)
    total = sum(1 for x in rv if x is not None)
    peor = min(((ym_mas(x0, i), x) for i, x in enumerate(rv) if x is not None), key=lambda t: t[1])
    tref = D.get("cifras", {}).get("tasa_ref")
    graf = linea("Lo que pagan los depósitos en soles frente a la inflación (%)",
                 [{"nombre": "Tasa pasiva promedio (TIPMN)", "clase": "s1", "v": pv[:n]},
                  {"nombre": "Inflación a 12 meses", "clase": "s2", "v": iv[:n]},
                  {"nombre": "Tasa real del ahorro", "clase": "s3", "v": rv}], x0, unidad="%", dec=2, cero=True,
                 nota="TIPMN: BCRP, serie PN07816NM. Inflación: cálculo propio con el IPC de Lima (BCRP, serie PN38705PM). "
                      "Tasa real: (1 + tasa) / (1 + inflación) − 1.")
    s1000 = 1000 * (1 + vp / 100)
    s1000r = 1000 * (1 + vr / 100)
    secciones = [
        card("La pregunta de fondo",
             "Guardar dinero en el banco da tranquilidad, pero la pregunta que importa es otra: ¿lo que te pagan de interés alcanza para "
             "compensar la subida de los precios? Si no alcanza, tu saldo crece en soles pero compra menos cosas. A la diferencia entre "
             "lo que te pagan y la inflación se le llama <a href=\"../glosario/tasa-de-interes-real.html\">tasa de interés real</a>.",
             "Para verlo con datos oficiales usamos la <strong>TIPMN</strong>, el promedio de lo que pagan los bancos por los depósitos en soles "
             "(BCRP), y la comparamos con la inflación de los últimos 12 meses en Lima."),
        card("Cómo va hoy",
             "En %s, los depósitos en soles pagaron en promedio <strong>%s</strong> al año y la inflación de 12 meses fue <strong>%s</strong>. "
             "La tasa real promedio fue, entonces, <strong>%s</strong>." % (mes_txt(ym, True), pct(vp, 2), pct(vi, 2), pct(vr, 2)),
             graf,
             "En pocas palabras: si dejabas S/ 1000 un año a la tasa promedio, terminabas con S/ %s, pero esos soles compraban lo mismo "
             "que S/ %s del año anterior. %s"
             % (num(s1000, 2), num(s1000r, 2),
                "Tu ahorro le ganó a la inflación." if vr > 0 else "Tu ahorro perdió frente a la inflación."),
             "Desde enero de 2003, la tasa real promedio de los depósitos fue positiva en %d de %d meses. El peor momento fue %s, con %s."
             % (positivos, total, mes_txt(peor[0], True), pct(peor[1], 2))),
        card("Por qué el promedio engaña un poco",
             "La TIPMN mezcla cuentas de ahorro que casi no pagan con depósitos a plazo que pagan bastante más. Por eso el promedio sale bajo. "
             "Un <a href=\"../glosario/deposito-a-plazo.html\">depósito a plazo</a> o una cuenta de alto rendimiento en una entidad supervisada "
             "por la SBS puede pagar varias veces el promedio, a cambio de no tocar el dinero un tiempo.",
             ("Como referencia, la tasa del Banco Central está en %s (%s). Los depósitos a plazo suelen moverse cerca de esa tasa."
              % (pct(tref["valor"], 2), fecha_txt(tref["fecha"]))) if tref else ""),
        card("Qué puedes hacer",
             "<ul><li>Compara la <a href=\"../glosario/trea.html\">TREA</a> de varias entidades: es la tasa que de verdad ganas, ya con comisiones.</li>"
             "<li>Revisa que la entidad esté cubierta por el <a href=\"../glosario/fondo-de-seguro-de-depositos.html\">Fondo de Seguro de Depósitos</a>.</li>"
             "<li>Ten a la mano un <a href=\"../glosario/fondo-de-emergencia.html\">fondo de emergencia</a> líquido y el resto, si puedes, a plazo.</li>"
             "<li>Haz la cuenta con el <a href=\"../prestamos/\">simulador de ahorro</a>, que calcula cuánto juntas con una meta mensual.</li></ul>"),
    ]
    return {
        "corto": "Ahorrar solo conviene de verdad si lo que te pagan supera la inflación. En %s, los depósitos en soles pagaron en promedio %s "
                 "y la inflación fue %s: la tasa real fue %s." % (mes_txt(ym, True), pct(vp, 2), pct(vi, 2), pct(vr, 2)),
        "secciones": secciones,
        "recuerda": [
            "Tasa real = lo que te pagan descontando la subida de los precios.",
            "El promedio de los bancos (TIPMN) es bajo porque incluye cuentas que casi no pagan; un depósito a plazo suele pagar más.",
            "Compara la TREA y verifica que la entidad esté supervisada por la SBS.",
        ],
        "fuentes": [D["fuentes"]["tipmn"], D["fuentes"]["ipc"], GLOSARIO_PDF],
    }


# ---------- 13. El año en cifras ----------
def _en_dic(s, anio):
    return valor_en(s, "%d-12" % anio)


def anio_en_cifras(D):
    S = D["series"]
    ym, v_inf = puntos(S["inflacion12"])[-1]
    anio = int(ym[:4])
    filas = []
    # Inflación
    inf_ant = _en_dic(S["inflacion12"], anio - 1)
    # Dólar
    ym_tc, tc = puntos(S["tc"])[-1]
    tc_ant = _en_dic(S["tc"], anio - 1)
    # Tasa de referencia
    ym_tr, tr = puntos(S["tasa_ref"])[-1]
    tr_ant = _en_dic(S["tasa_ref"], anio - 1)
    # PBI: promedio de las variaciones interanuales del año
    pb = [x for m, x in puntos(S["pbi"], "%d-01" % anio) if m.startswith(str(anio))]
    ym_pb = puntos(S["pbi"])[-1][0]
    pb_ant = [x for m, x in puntos(S["pbi"], "%d-01" % (anio - 1)) if m.startswith(str(anio - 1))]
    # Desempleo
    ym_de, de = puntos(S["desempleo"])[-1]
    de_ant = valor_en(S["desempleo"], ym_mas(ym_de, -12))
    # Cobre
    ym_cu, cu = puntos(S["cobre"])[-1]
    cu_ant = _en_dic(S["cobre"], anio - 1)
    # Riesgo país
    ym_rp, rp = puntos(S["embig"])[-1]
    rp_ant = _en_dic(S["embig"], anio - 1)

    def flecha(a, b):
        if b is None or abs(a - b) < 1e-9:
            return "="
        return "▲" if a > b else "▼"

    def fila(nombre, enlace, mes, hoy, antes, fmt, nota):
        filas.append("<tr><th scope=\"row\"><a href=\"%s\">%s</a></th><td>%s<br><small>%s</small></td><td>%s</td><td aria-label=\"%s\">%s</td></tr>"
                     % (enlace, nombre, fmt(hoy), mes_txt(mes), fmt(antes) if antes is not None else "—",
                        "sube" if flecha(hoy, antes) == "▲" else "baja" if flecha(hoy, antes) == "▼" else "igual", flecha(hoy, antes)))

    fila("Inflación a 12 meses (Lima)", "inflacion-en-el-peru.html", ym, v_inf, inf_ant, lambda x: pct(x, 2), "")
    fila("Dólar (promedio del mes)", "precio-del-dolar-en-el-peru.html", ym_tc, tc, tc_ant, lambda x: "S/ " + num(x, 3), "")
    fila("Tasa de referencia del BCRP", "tasa-de-referencia-del-bcrp.html", ym_tr, tr, tr_ant, lambda x: pct(x, 2), "")
    fila("Desempleo en Lima", "desempleo-en-lima.html", ym_de, de, de_ant, lambda x: pct(x, 1), "")
    fila("Cobre (centavos de US$ por libra)", "precio-del-cobre-y-el-peru.html", ym_cu, cu, cu_ant, lambda x: num(x, 0), "")
    fila("Riesgo país (puntos básicos)", "riesgo-pais-del-peru.html", ym_rp, rp, rp_ant, lambda x: num(x, 0), "")
    tabla = ('<div class="g-tabla"><table><thead><tr><th scope="col">Indicador</th><th scope="col">Último dato</th>'
             '<th scope="col">Diciembre de %d</th><th scope="col">Cambio</th></tr></thead><tbody>%s</tbody></table></div>'
             '<p class="g-nota">El desempleo se compara con el mismo mes del año anterior, porque cambia según la temporada. Datos del BCRP.</p>'
             % (anio - 1, "".join(filas)))
    pb_txt = ""
    if pb:
        prom = sum(pb) / len(pb)
        pb_txt = ("De enero a %s, la producción creció en promedio <strong>%s</strong> frente a los mismos meses del año anterior%s."
                  % (mes_txt(ym_pb, True), pct(prom, 1),
                     (" (en %d el promedio fue %s)" % (anio - 1, pct(sum(pb_ant) / len(pb_ant), 1))) if len(pb_ant) == 12 else ""))
    x0 = "%d-01" % (anio - 1)
    _, inf_v = recorte(S["inflacion12"], x0)
    _, tr_v = recorte(S["tasa_ref"], x0)
    graf = linea("Inflación y tasa de referencia en %d y %d (%%)" % (anio - 1, anio),
                 [{"nombre": "Inflación a 12 meses", "clase": "s2", "v": inf_v[:24]},
                  {"nombre": "Tasa de referencia", "clase": "s1", "v": tr_v[:24]}], x0, unidad="%", dec=2, cero=True,
                 banda=(1, 3, x0, "Rango meta: 1 % a 3 %"),
                 nota="BCRP: IPC de Lima (serie PN38705PM, cálculo propio) y tasa de referencia (serie PD12301MD, último dato de cada mes).")
    if v_inf > 3:
        lectura_inf = ("Con el último dato del año, la inflación está <strong>por encima</strong> del rango meta del BCRP (1 % a 3 %), así que la pregunta para "
                       "el próximo año es si el Banco Central tendrá que subir su tasa para frenarla.")
    elif v_inf < 1:
        lectura_inf = "Con el último dato del año, la inflación está <strong>por debajo</strong> del rango meta del BCRP, lo que abre espacio para tasas más bajas."
    else:
        lectura_inf = "Con el último dato del año, la inflación está <strong>dentro</strong> del rango meta del BCRP."
    secciones = [
        card("El año en una tabla",
             "Diciembre es buen momento para mirar el año completo. Juntamos en un solo lugar los indicadores que seguimos en estas guías, "
             "con su último dato publicado y con el de diciembre del año pasado para comparar. Cada nombre te lleva a la guía que lo explica.",
             tabla),
        card("Precios y tasas",
             "En %s, la inflación de 12 meses fue %s, frente a %s en diciembre de %d. %s"
             % (mes_txt(ym, True), pct(v_inf, 2), pct(inf_ant, 2) if inf_ant is not None else "—", anio - 1, lectura_inf),
             graf,
             "La tasa de referencia, la herramienta principal del BCRP, pasó de %s a %s. Recuerda que sus cambios tardan varios meses en sentirse "
             "en los precios." % (pct(tr_ant, 2) if tr_ant is not None else "—", pct(tr, 2))),
        card("Producción y empleo",
             pb_txt,
             "En Lima, la tasa de desempleo (promedio móvil de tres meses) fue %s en %s, frente a %s un año antes. Un desempleo más bajo es buena "
             "noticia, pero no dice nada sobre la calidad del empleo: la <a href=\"../glosario/informalidad.html\">informalidad</a> sigue siendo alta."
             % (pct(de, 1), mes_txt(ym_de, True), pct(de_ant, 1) if de_ant is not None else "—")),
        card("El mundo y el Perú",
             "El cobre, el principal producto de exportación del país, cotizó %s centavos de dólar por libra en %s (%s en diciembre de %d). "
             "Un cobre caro trae más dólares y más impuestos; uno barato, lo contrario. El "
             "<a href=\"../glosario/riesgo-pais.html\">riesgo país</a> del Perú, que mide cuánto más le cobran al país por prestarle frente a "
             "los Estados Unidos, estuvo en %s puntos básicos en %s."
             % (num(cu, 0), mes_txt(ym_cu, True), num(cu_ant, 0) if cu_ant is not None else "—", anio - 1, num(rp, 0), mes_txt(ym_rp, True))),
        card("Cómo usar este resumen",
             "Estos números cambian cada mes y esta página se actualiza sola con los datos del BCRP. Si quieres entender alguno a fondo, abre su "
             "guía; si una palabra no te queda clara, búscala en el <a href=\"../glosario/\">glosario económico</a>."),
    ]
    return {
        "corto": "Un repaso del año con los datos oficiales del BCRP: inflación, dólar, tasa de referencia, producción, empleo, cobre y "
                 "riesgo país, comparados con diciembre de %d. La inflación de 12 meses llegó a %s en %s." % (anio - 1, pct(v_inf, 2), mes_txt(ym, True)),
        "secciones": secciones,
        "recuerda": [
            "Comparar con diciembre del año anterior muestra cómo cambió cada indicador en el año.",
            "Los datos mensuales tienen un rezago: el PBI y el desempleo se publican semanas después de que termina el mes.",
            "Esta página se rehace sola cada vez que el BCRP publica datos nuevos.",
        ],
        "fuentes": [D["fuentes"][k] for k in ("ipc", "tc", "tasa_ref", "pbi", "desempleo", "cobre", "embig") if k in D["fuentes"]],
    }


# ---------- utilidades para las guías de enero ----------
def var12_de(var):
    """Serie de variación a 12 meses (%) a partir de variaciones mensuales (%)."""
    out = []
    for i in range(len(var["v"])):
        if i < 12 or any(x is None for x in var["v"][i - 11:i + 1]):
            out.append(None)
            continue
        f = 1.0
        for x in var["v"][i - 11:i + 1]:
            f *= 1 + x / 100
        out.append((f - 1) * 100)
    return {"x0": var["x0"], "v": out}


def cambio12(s, ym):
    a, b = valor_en(s, ym), valor_en(s, ym_mas(ym, -12))
    return (a / b - 1) * 100 if a is not None and b else None


def frase_cambio(c, sube="más caro", baja="más barato"):
    if c is None:
        return ""
    if abs(c) < 1:
        return "casi igual que hace un año"
    return "%s %s que hace un año" % (pct(abs(c), 1), sube if c > 0 else baja)


def en_indice(s, base):
    """Índice = 100 en 'base' para una serie de niveles (precios)."""
    x0, vals = recorte(s, base)
    b = vals[0]
    return x0, [(v / b * 100) if (v is not None and b) else None for v in vals]


def ultimo_comun(*series):
    """Último mes con dato en todas las series."""
    ym = min(puntos(s)[-1][0] for s in series)
    while any(valor_en(s, ym) is None for s in series):
        ym = ym_mas(ym, -1)
    return ym


# ---------- 14. Petróleo y combustibles ----------
def petroleo(D):
    br = D["series"]["mundo:crude-oil-brent"]
    tc = D["series"]["tc"]
    comb = D["series"]["rubro:PN01309PM"]
    ym = puntos(br)[-1][0]
    v = valor_en(br, ym)
    c12 = cambio12(br, ym)
    alto, bajo = extremos(br, "2010-01")
    # Brent en soles = US$ × tipo de cambio del mes
    x0 = "2019-12"
    _, brv = recorte(br, x0)
    _, tcv = recorte(tc, x0)
    sol = [a * b if a is not None and b is not None else None for a, b in zip(brv, tcv)]
    b0 = sol[0]
    sol_idx = [x / b0 * 100 if x is not None else None for x in sol]
    _, comb_idx = indice_desde(comb, x0)
    ymc = puntos(comb)[-1][0]
    comb12 = acumulada(comb, ym_mas(ymc, -12), ymc)
    comb_acum = acumulada(comb, x0, ymc)
    ym_sol = max(i for i, x in enumerate(sol_idx) if x is not None)
    graf1 = linea("Precio del petróleo Brent (US$ por barril, promedio de cada mes)",
                  [{"nombre": "Petróleo Brent", "clase": "s1", "v": recorte(br, "2005-01")[1]}], "2005-01", unidad="", dec=1,
                  nota="Banco Mundial, Commodity Price Data (Pink Sheet).")
    n = min(len(sol_idx), len(comb_idx))
    graf2 = linea("Petróleo en soles y combustibles en Lima (índice: dic. 2019 = 100)",
                  [{"nombre": "Petróleo Brent en soles", "clase": "s1", "v": sol_idx[:n]},
                   {"nombre": "Combustibles en el IPC de Lima", "clase": "s2", "v": comb_idx[:n]}], x0, unidad="", dec=1,
                  nota="Cálculo propio: Brent (Banco Mundial) por el tipo de cambio promedio del mes (BCRP, serie PN01210PM); "
                       "combustibles: variaciones mensuales del IPC de Lima encadenadas (BCRP, serie PN01309PM).")
    secciones = [
        card("Por qué el Perú mira el precio del petróleo",
             "El Perú produce algo de petróleo y gas, pero compra en el exterior buena parte del crudo y del diésel que consume. Por eso el precio "
             "internacional del petróleo llega, tarde o temprano, a los grifos, a los pasajes y al costo de transportar casi todo lo que se vende.",
             "El precio que más se usa como referencia es el del <strong>Brent</strong>, un petróleo del mar del Norte que sirve de guía para "
             "buena parte del mercado mundial. Se cotiza en dólares por barril (un barril son unos 159 litros)."),
        card("Cómo va hoy",
             "En %s, el Brent costó en promedio <strong>US$ %s por barril</strong>, %s. Desde 2010, el promedio mensual más alto fue "
             "US$ %s (%s) y el más bajo, US$ %s (%s)."
             % (mes_txt(ym, True), num(v, 1), frase_cambio(c12), num(alto[1], 1), mes_txt(alto[0], True), num(bajo[1], 1), mes_txt(bajo[0], True)),
             graf1),
        card("Del barril al grifo",
             "Para un importador peruano no basta con mirar el precio en dólares: también importa cuántos soles cuesta cada dólar. Por eso en el "
             "segundo gráfico convertimos el Brent a soles y lo comparamos con el rubro <strong>combustibles</strong> del IPC de Lima, que recoge "
             "gasolina, diésel, gas y otros.",
             graf2,
             "De diciembre de 2019 a %s, los combustibles en Lima subieron %s en total, y %s en los últimos 12 meses. Al mismo mes, el petróleo en "
             "soles estaba en %s (dic. 2019 = 100). Los combustibles no copian al crudo mes a mes: en el precio final también pesan los "
             "impuestos, el transporte, los márgenes de los grifos y, a veces, mecanismos del Estado para suavizar las subidas, así que "
             "suben y bajan con retraso y más suave."
             % (mes_txt(ymc, True), pct(comb_acum, 1), pct(comb12, 1), num(sol_idx[ym_sol], 1))),
        card("Qué mueve el precio del petróleo",
             "<ul><li><strong>La economía mundial:</strong> cuando China, Estados Unidos o Europa crecen, usan más energía y el petróleo sube.</li>"
             "<li><strong>La producción:</strong> los recortes o aumentos de los grandes productores cambian la oferta de un mes a otro.</li>"
             "<li><strong>Guerras y tensiones:</strong> el miedo a que se corte el suministro sube el precio, aunque el corte no llegue a pasar.</li>"
             "<li><strong>El dólar:</strong> como se cotiza en dólares, un dólar fuerte en el mundo suele abaratarlo un poco.</li></ul>",
             "Es un buen ejemplo de <a href=\"../glosario/choques-de-oferta-y-demanda.html\">choque de oferta</a>: algo que pasa lejos y que no "
             "controla el Banco Central puede subir la inflación del Perú en pocos meses."),
    ]
    return {
        "corto": "El precio del petróleo se decide en el mundo, pero llega a los grifos del Perú. En %s, el barril de Brent costó US$ %s, %s; "
                 "los combustibles en Lima subieron %s en los últimos 12 meses." % (mes_txt(ym, True), num(v, 1), frase_cambio(c12), pct(comb12, 1)),
        "secciones": secciones,
        "recuerda": [
            "El Brent es el precio de referencia del petróleo en el mundo; se cotiza en dólares por barril.",
            "En el precio del grifo pesan también el tipo de cambio, los impuestos y los márgenes, por eso no copia al crudo mes a mes.",
            "Una subida fuerte del petróleo puede subir la inflación aunque la economía peruana no cambie.",
        ],
        "fuentes": [D["fuentes"]["mundo"], D["fuentes"]["tc"], D["fuentes"]["rubro:PN01309PM"], GLOSARIO_PDF],
    }


# ---------- 15. Trigo, maíz y aceite ----------
GRANOS = [("wheat-us-hrw", "Trigo", "pan, fideos y galletas"), ("maize", "Maíz amarillo", "alimento de pollos y cerdos"),
          ("soybean-oil", "Aceite de soya", "aceite de cocina"), ("rice-thai-5", "Arroz", "referencia mundial del arroz")]


def granos(D):
    S = D["series"]
    ali = S["rubro:PN01383PM"]
    ym = ultimo_comun(*[S["mundo:" + k] for k, _, _ in GRANOS])
    base = "2019-12"
    filas12, filas_ac, series = [], [], []
    for k, nombre, uso in GRANOS:
        s = S["mundo:" + k]
        filas12.append((nombre, cambio12(s, ym)))
        filas_ac.append((nombre, (valor_en(s, ym) / valor_en(s, base) - 1) * 100))
    for (k, nombre, _), clase in zip(GRANOS[:3], ("s1", "s3", "s4")):
        _, vals = en_indice(S["mundo:" + k], base)
        series.append({"nombre": nombre + " (US$)", "clase": clase, "v": vals})
    _, ali_idx = indice_desde(ali, base)
    series.append({"nombre": "Alimentos y bebidas en Lima", "clase": "s2", "v": ali_idx})
    n = min(len(s["v"]) for s in series)
    for s in series:
        s["v"] = s["v"][:n]
    graf = linea("Granos en el mundo y alimentos en Lima (índice: dic. 2019 = 100)", series, base, unidad="", dec=1,
                 nota="Cálculo propio. Granos: precios en dólares del Banco Mundial (Pink Sheet). Alimentos y bebidas: variaciones mensuales "
                      "del IPC de Lima encadenadas (BCRP, serie PN01383PM).")
    filas12.sort(key=lambda x: -x[1])
    filas_ac.sort(key=lambda x: -x[1])
    yma = puntos(ali)[-1][0]
    ali_ac = acumulada(ali, base, yma)
    sube = [n_ for n_, x in filas12 if x > 1]
    baja = [n_ for n_, x in filas12 if x < -1]
    if sube and baja:
        resumen = "En el último año subieron %s y bajaron %s." % (", ".join(sube), ", ".join(baja))
    elif sube:
        resumen = "En el último año subieron todos los que tienen un cambio claro: %s." % ", ".join(sube)
    elif baja:
        resumen = "En el último año bajaron %s." % ", ".join(baja)
    else:
        resumen = "En el último año casi no cambiaron."
    secciones = [
        card("Lo que comemos también se compra afuera",
             "Una parte importante de lo que llega a la mesa peruana depende de precios que se fijan en el mundo. El Perú compra en el exterior "
             "la mayor parte del <strong>trigo</strong> con el que se hacen el pan y los fideos, buena parte del <strong>maíz amarillo</strong> que "
             "comen los pollos de granja y el <strong>aceite de soya</strong> de muchas cocinas.",
             "Por eso, cuando una sequía en otro continente o un conflicto entre países productores sube el precio de los granos, el efecto llega "
             "meses después al pan, al pollo y al aceite. A esto se le llama <a href=\"../glosario/inflacion-importada.html\">inflación importada</a>."),
        card("Cómo van hoy",
             "Comparamos el precio en dólares de cada producto en %s con el del mismo mes del año anterior. %s"
             % (mes_txt(ym, True), resumen),
             barras("Cambio del precio internacional en los últimos 12 meses (a %s, en dólares)" % mes_txt(ym), filas12,
                    nota="Banco Mundial, Commodity Price Data (Pink Sheet). Cálculo propio."),
             barras("Cambio desde diciembre de 2019 (a %s, en dólares)" % mes_txt(ym), filas_ac,
                    nota="Banco Mundial, Commodity Price Data (Pink Sheet). Cálculo propio.")),
        card("Del puerto al mercado",
             "El gráfico pone juntos los precios mundiales de los granos y el rubro <strong>alimentos y bebidas</strong> del IPC de Lima, todos "
             "con diciembre de 2019 igual a 100. De diciembre de 2019 a %s, los alimentos y bebidas subieron %s en Lima."
             % (mes_txt(yma, True), pct(ali_ac, 1)),
             graf,
             "Los alimentos en Lima no siguen a los granos uno a uno: el grano es solo una parte del costo final, junto con el transporte, "
             "la mano de obra, los alquileres de los puestos y el margen de cada comerciante. Además, cuando los granos bajan, los precios en el "
             "mercado suelen bajar más lento de lo que subieron."),
        card("Qué puedes hacer con esto",
             "Si ves que los granos suben fuerte en el mundo, es probable que el pan, los fideos, el aceite o el pollo suban en los meses siguientes. "
             "Para ver cómo van los precios en Lima mes a mes, usa la sección de <a href=\"../precios/\">precios del Perú y del mundo</a>, donde "
             "también están otros 70 productos internacionales."),
    ]
    return {
        "corto": "El pan, los fideos, el pollo y el aceite dependen de granos que el Perú compra en el mundo. Aquí ves cómo van el trigo, el maíz, "
                 "el aceite de soya y el arroz (datos a %s) y cómo se compara con los alimentos en Lima." % mes_txt(ym, True),
        "secciones": secciones,
        "recuerda": [
            "El trigo, el maíz amarillo y el aceite de soya que usa el Perú vienen en gran parte del exterior.",
            "Los precios mundiales llegan al mercado con meses de retraso y mezclados con otros costos.",
            "La inflación importada es la que entra al país por los precios de lo que compramos afuera.",
        ],
        "fuentes": [D["fuentes"]["mundo"], D["fuentes"]["rubro:PN01383PM"], GLOSARIO_PDF],
    }


# ---------- 16. Oro y plata ----------
def oro_plata(D):
    au = D["series"]["mundo:gold"]
    ag = D["series"]["mundo:silver"]
    ym = ultimo_comun(au, ag)
    vau, vag = valor_en(au, ym), valor_en(ag, ym)
    c_au, c_ag = cambio12(au, ym), cambio12(ag, ym)
    alto_au = max(puntos(au), key=lambda p: p[1])
    alto_ag = max(puntos(ag), key=lambda p: p[1])
    au05 = valor_en(au, "2005-01")
    graf = linea("Precio del oro (US$ por onza troy, promedio de cada mes)",
                 [{"nombre": "Oro", "clase": "s1", "v": recorte(au, "2000-01")[1]}], "2000-01", unidad="", dec=0,
                 nota="Banco Mundial, Commodity Price Data (Pink Sheet).")
    graf2 = linea("Precio de la plata (US$ por onza troy, promedio de cada mes)",
                  [{"nombre": "Plata", "clase": "s2", "v": recorte(ag, "2000-01")[1]}], "2000-01", unidad="", dec=1,
                  nota="Banco Mundial, Commodity Price Data (Pink Sheet).")
    record = alto_au[0] >= ym_mas(ym, -2)
    secciones = [
        card("El Perú, país de oro y plata",
             "Después del cobre, el oro es uno de los productos que más dólares le deja al Perú por exportaciones, y el país está entre los "
             "grandes productores de plata del mundo. Cuando estos metales suben, entran más dólares, las mineras pagan más impuestos y crece el "
             "<a href=\"../glosario/canon.html\">canon</a> que reciben las regiones donde se extraen.",
             "Ambos se cotizan en dólares por <strong>onza troy</strong>, una medida usada para metales preciosos que equivale a unos 31 gramos."),
        card("El oro hoy",
             "En %s, la onza de oro costó en promedio <strong>US$ %s</strong>, %s. %s En enero de 2005 costaba US$ %s."
             % (mes_txt(ym, True), num(vau, 0), frase_cambio(c_au),
                ("Está muy cerca de su máximo histórico mensual, que fue US$ %s en %s." % (num(alto_au[1], 0), mes_txt(alto_au[0], True)))
                if record else ("Su máximo mensual fue US$ %s, en %s." % (num(alto_au[1], 0), mes_txt(alto_au[0], True))),
                num(au05, 0)),
             graf),
        card("La plata hoy",
             "En %s, la onza de plata costó en promedio <strong>US$ %s</strong>, %s. Su máximo mensual de la serie fue US$ %s, en %s. "
             "La plata se mueve parecido al oro, pero con saltos más grandes, porque además de joya y reserva de valor se usa mucho en la "
             "industria: paneles solares, electrónica y aparatos médicos."
             % (mes_txt(ym, True), num(vag, 1), frase_cambio(c_ag), num(alto_ag[1], 1), mes_txt(alto_ag[0], True)),
             graf2),
        card("Por qué sube o baja el oro",
             "<ul><li><strong>Miedo e incertidumbre:</strong> en épocas de crisis o guerras, muchos inversionistas compran oro para proteger su dinero; "
             "por eso se le llama activo «refugio».</li>"
             "<li><strong>Tasas de interés:</strong> el oro no paga intereses. Cuando las tasas en Estados Unidos suben, guardar oro resulta menos "
             "atractivo que un bono; cuando bajan, ocurre lo contrario.</li>"
             "<li><strong>Bancos centrales:</strong> varios bancos centrales compran oro para sus reservas, y eso sostiene la demanda.</li>"
             "<li><strong>El dólar:</strong> un dólar débil en el mundo suele ir junto con un oro más caro.</li></ul>",
             "Un oro caro es buena noticia para la balanza comercial del Perú, pero también tiene un lado malo: hace más rentable la minería ilegal, "
             "que daña ríos y bosques y no paga impuestos."),
    ]
    return {
        "corto": "El oro y la plata son de los productos que más dólares le dejan al Perú. En %s, la onza de oro costó US$ %s (%s) y la de plata, "
                 "US$ %s." % (mes_txt(ym, True), num(vau, 0), frase_cambio(c_au), num(vag, 1)),
        "secciones": secciones,
        "recuerda": [
            "El oro y la plata se cotizan en dólares por onza troy (unos 31 gramos).",
            "El oro suele subir en tiempos de miedo y cuando bajan las tasas de interés en Estados Unidos.",
            "Metales caros traen más dólares, impuestos y canon, pero también impulsan la minería ilegal.",
        ],
        "fuentes": [D["fuentes"]["mundo"], GLOSARIO_PDF],
    }


# ---------- 17. Servicios que no bajan ----------
SERV = [("PN01305PM", "s1"), ("PN01303PM", "s2"), ("PN01304PM", "s3")]
BIENES = [("PN01298PM", None), ("PN01299PM", None)]


def servicios(D):
    S = D["series"]
    tot = S["rubro:PN01271PM"]
    ym = puntos(tot)[-1][0]
    base = "2009-12"
    filas = []
    for cod, _ in SERV + [("PN01306PM", None)] + BIENES:
        r = S.get("rubro:" + cod)
        if r and puntos(r)[-1][0] == ym:
            filas.append((r["nombre"], acumulada(r, base, ym)))
    total = acumulada(tot, base, ym)
    PROM = "Todo el IPC (promedio)"
    filas.sort(key=lambda x: -x[1])
    bar = barras("Subida acumulada de precios, de diciembre de 2009 a %s" % mes_txt(ym),
                 sorted(filas + [(PROM, total)], key=lambda x: -x[1]), destacar=[PROM],
                 nota="Cálculo propio con las variaciones mensuales del IPC de Lima (BCRP).")
    # meses en que bajó cada rubro en los últimos 10 años
    desde = ym_mas(ym, -119)
    bajas = []
    for cod, _ in SERV + BIENES:
        r = S["rubro:" + cod]
        p = puntos(r, desde)
        bajas.append((r["nombre"], sum(1 for _, x in p if x < 0), len(p)))
    tabla = ('<div class="g-tabla"><table><thead><tr><th scope="col">Rubro</th><th scope="col">Meses en que bajó</th>'
             '<th scope="col">De un total de</th></tr></thead><tbody>%s</tbody></table></div>'
             '<p class="g-nota">Últimos 10 años, hasta %s. Cálculo propio con series del BCRP.</p>'
             % ("".join("<tr><th scope=\"row\">%s</th><td>%d</td><td>%d</td></tr>" % b for b in bajas), mes_txt(ym)))
    series = []
    for cod, clase in SERV:
        _, vals = indice_desde(S["rubro:" + cod], base)
        series.append({"nombre": S["rubro:" + cod]["nombre"], "clase": clase, "v": vals})
    _, rv = indice_desde(S["rubro:PN01298PM"], base)
    series.append({"nombre": S["rubro:PN01298PM"]["nombre"], "clase": "s4", "v": rv})
    graf = linea("Servicios y bienes desde diciembre de 2009 (índice: dic. 2009 = 100)", series, base, unidad="", dec=1,
                 nota="Cálculo propio: se encadenan las variaciones mensuales del IPC de Lima publicadas por el BCRP.")
    arriba, abajo = filas[0], filas[-1]
    pocas = [b[0] for b in bajas if b[1] <= 6]
    muchas = [b for b in bajas if b[1] > 6]
    serv_n = pocas or [S["rubro:" + c]["nombre"] for c, _ in SERV]
    secciones = [
        card("Dos tipos de precios",
             "Dentro de la canasta del IPC hay <strong>bienes</strong>, como la ropa, los zapatos o un televisor, y <strong>servicios</strong>, "
             "como el alquiler, la pensión del colegio o la consulta médica. Sus precios se comportan muy distinto, y entender por qué ayuda a "
             "planificar los gastos de la familia.",
             "Para verlo, calculamos cuánto subió cada rubro en los últimos años con las cifras mensuales del IPC de Lima que publica el BCRP."),
        card("Lo que más subió",
             "De diciembre de 2009 a %s, todo el IPC subió %s. El rubro que más subió fue «%s» (%s) y el que menos, «%s» (%s)."
             % (mes_txt(ym, True), pct(total, 1), arriba[0], pct(arriba[1], 1), abajo[0], pct(abajo[1], 1)),
             bar, graf),
        card("Los que casi nunca bajan",
             "La tabla cuenta en cuántos meses de los últimos diez años bajó el precio de cada rubro. %s bajaron muy pocas veces: suben un poco "
             "casi todos los meses, o de golpe una vez al año, como las pensiones en marzo. %s"
             % (" y ".join("«%s»" % x for x in serv_n), " ".join(
                 "«%s» bajó en %d de %d meses%s." % (b[0], b[1], b[2], ": el alquiler depende mucho de cuántas viviendas hay disponibles y "
                 "de la demanda de cada zona" if "lquiler" in b[0] else "") for b in muchas)),
             tabla),
        card("Por qué pasa",
             "La ropa, los electrodomésticos y otros bienes se pueden traer de otros países; si aquí suben mucho, entra competencia de afuera. "
             "Además, las fábricas producen cada vez más con menos costo. Son <a href=\"../glosario/bienes-transables-y-no-transables.html\">bienes "
             "transables</a>.",
             "Un servicio, en cambio, se produce aquí y casi siempre con el trabajo de personas: un profesor no puede dar clase a muchos más alumnos "
             "cada año, ni un médico atender el doble de pacientes. Cuando los sueldos del país suben, esos servicios se encarecen aunque nadie "
             "haga nada distinto. Por eso, a lo largo de los años, la educación y la salud pesan cada vez más en el presupuesto."),
        card("Qué hacer con esta información",
             "Al planificar gastos a varios años, como la educación de un hijo o un alquiler, conviene suponer que esos precios subirán más que la "
             "inflación promedio. Para comparar montos de distintos años usa la <a href=\"../inflacion/\">calculadora de inflación</a>, y para "
             "ver todos los rubros mes a mes, <a href=\"../precios/\">precios del Perú y del mundo</a>."),
    ]
    return {
        "corto": "Los bienes como la ropa o los electrodomésticos suben despacio y a veces bajan; servicios como la educación y la salud "
                 "casi nunca bajan. De diciembre de 2009 a %s, el IPC de Lima subió %s, pero «%s» subió %s."
                 % (mes_txt(ym, True), pct(total, 1), arriba[0], pct(arriba[1], 1)),
        "secciones": secciones,
        "recuerda": [
            "Los servicios hechos por personas, como la educación, suelen subir más que el promedio a lo largo de los años.",
            "Los bienes que se pueden importar tienen la competencia de afuera, y eso frena sus precios.",
            "Para planificar gastos de varios años, no basta con la inflación promedio: mira el rubro que te toca.",
        ],
        "fuentes": [D["fuentes"]["rubro:" + c] for c in ["PN01271PM"] + [c for c, _ in SERV + [("PN01306PM", None)] + BIENES]
                    if "rubro:" + c in D["fuentes"]],
    }


# ---------- 18. Inflación importada y dólar ----------
def importada(D):
    S = D["series"]
    imp = S["rubro:PN01317PM"]
    tc = S["tc"]
    x0 = "2003-01"
    imp12 = var12_de(imp)
    _, iv = recorte(imp12, x0)
    tc12 = [cambio12(tc, ym_mas(x0, i)) for i in range(len(iv))]
    _, totv = recorte(S["inflacion12"], x0)
    n = min(len(iv), len(totv))
    ym = ym_mas(x0, max(i for i in range(n) if iv[i] is not None and tc12[i] is not None))
    k = (int(ym[:4]) - 2003) * 12 + int(ym[5:7]) - 1
    graf = linea("Precios de productos importados y precio del dólar: cambio en 12 meses (%)",
                 [{"nombre": "Productos importados (IPC)", "clase": "s1", "v": iv[:n]},
                  {"nombre": "Dólar (tipo de cambio)", "clase": "s2", "v": tc12[:n]},
                  {"nombre": "Todo el IPC", "clase": "s3", "v": totv[:n]}], x0, unidad="%", dec=1, cero=True,
                 nota="Cálculo propio con series del BCRP: IPC de productos importados (PN01317PM), tipo de cambio (PN01210PM) e IPC de Lima (PN38705PM).")
    # ¿en cuántos años el signo coincidió?
    mismos = tot = 0
    for i in range(0, n, 12):
        if iv[i] is not None and tc12[i] is not None and abs(tc12[i]) > 3:
            tot += 1
            mismos += (iv[i] > 0) == (tc12[i] > 0)
    secciones = [
        card("Qué es la inflación importada",
             "Una parte de lo que compramos viene de afuera o se hace con insumos importados: autos, celulares, medicinas, repuestos, trigo. "
             "Sus precios en soles dependen de dos cosas: lo que cuestan en el mundo y cuántos soles hay que pagar por cada dólar. Cuando suben, "
             "empujan la inflación del país aunque aquí nada haya cambiado. A eso se le llama "
             "<a href=\"../glosario/inflacion-importada.html\">inflación importada</a>.",
             "El BCRP publica un índice del IPC que agrupa los productos importados. Lo comparamos con el cambio del dólar en el mismo periodo."),
        card("Cómo va hoy",
             "En los 12 meses hasta %s, los productos importados del IPC variaron <strong>%s</strong>, el dólar %s y todo el IPC %s."
             % (mes_txt(ym, True), pct(iv[k], 1), pct(tc12[k], 1), pct(totv[k], 2) if totv[k] is not None else "—"),
             graf),
        card("¿Se mueven juntos?",
             "Tomando un dato por año desde 2003, en los años en que el dólar se movió más de 3 %%, los precios de los importados se movieron en la "
             "misma dirección en %d de %d casos. %s" % (mismos, tot,
                 "La relación es clara: cuando el dólar sube fuerte, los importados suelen encarecerse." if tot and mismos / tot >= 0.7 else
                 "La relación existe, pero no es automática: a veces los precios en el mundo bajan al mismo tiempo que el dólar sube, y "
                 "una cosa compensa a la otra. Por eso conviene mirar las dos."),
             "A cuánto de la subida del dólar pasa a los precios se le llama <a href=\"../glosario/efecto-traspaso.html\">efecto traspaso</a>. En el "
             "Perú es menor que hace treinta años, porque la inflación es más baja y la gente confía más en el sol; pero sigue existiendo, y es "
             "una de las razones por las que el BCRP vigila de cerca el tipo de cambio."),
        card("Qué significa para ti",
             "Si piensas comprar algo importado y caro, como un auto, un electrodoméstico o una computadora, el tipo de cambio pesa mucho en el "
             "precio final. Para seguir el dólar mes a mes, lee la guía del <a href=\"precio-del-dolar-en-el-peru.html\">precio del dólar</a>."),
    ]
    return {
        "corto": "Cuando el dólar sube, lo que viene de afuera se encarece en soles. En los 12 meses hasta %s, los productos importados del IPC "
                 "variaron %s y el dólar %s." % (mes_txt(ym, True), pct(iv[k], 1), pct(tc12[k], 1)),
        "secciones": secciones,
        "recuerda": [
            "La inflación importada entra por los precios mundiales y por el tipo de cambio.",
            "El efecto traspaso es la parte de la subida del dólar que llega a los precios.",
            "Un dólar estable ayuda a que la inflación se quede en la meta.",
        ],
        "fuentes": [D["fuentes"]["rubro:PN01317PM"], D["fuentes"]["tc"], D["fuentes"]["ipc"], GLOSARIO_PDF],
    }


# ---------- 19. Precios al por mayor ----------
def por_mayor(D):
    S = D["series"]
    may = S["rubro:PN01286PM"]
    x0 = "2003-01"
    m12 = var12_de(may)
    _, mv = recorte(m12, x0)
    _, cv = recorte(S["inflacion12"], x0)
    n = min(len(mv), len(cv))
    k = max(i for i in range(n) if mv[i] is not None and cv[i] is not None)
    ym = ym_mas(x0, k)
    graf = linea("Precios al por mayor y precios al consumidor: cambio en 12 meses (%)",
                 [{"nombre": "Al por mayor", "clase": "s1", "v": mv[:n]}, {"nombre": "Al consumidor (IPC de Lima)", "clase": "s2", "v": cv[:n]}],
                 x0, unidad="%", dec=1, cero=True,
                 nota="Cálculo propio con series del BCRP: índice de precios al por mayor (PN01286PM) e IPC de Lima (PN38705PM).")
    pares = [(mv[i], cv[i]) for i in range(n) if mv[i] is not None and cv[i] is not None]
    rango_m = max(p[0] for p in pares) - min(p[0] for p in pares)
    rango_c = max(p[1] for p in pares) - min(p[1] for p in pares)
    arriba = mv[k] > cv[k]
    secciones = [
        card("Dos termómetros de precios",
             "El índice de precios al consumidor (IPC) mide lo que pagan las familias en el mercado, la tienda o el colegio. El "
             "<a href=\"../glosario/precios-al-por-mayor.html\">índice de precios al por mayor</a> mide otra cosa: lo que pagan los negocios cuando "
             "compran en grandes cantidades a productores e importadores, como insumos, materiales, combustibles o productos para revender.",
             "Como los negocios trasladan una parte de sus costos a sus clientes, lo que pasa al por mayor suele dar pistas de lo que vendrá en "
             "las tiendas."),
        card("Cómo va hoy",
             "En los 12 meses hasta %s, los precios al por mayor variaron <strong>%s</strong> y los precios al consumidor <strong>%s</strong>. "
             "%s" % (mes_txt(ym, True), pct(mv[k], 1), pct(cv[k], 2),
                     "Hoy los precios al por mayor suben más rápido: si eso sigue, los negocios podrían trasladar parte de esos costos a sus precios."
                     if arriba else "Hoy los precios al por mayor suben más lento que los del consumidor, lo que quita presión a las tiendas."),
             graf),
        card("Por qué al por mayor se mueve más",
             "Desde 2003, la inflación al por mayor se movió en un rango de %s puntos, frente a %s puntos de la inflación al consumidor. La razón "
             "es que al por mayor pesan mucho los productos cuyo precio se decide en el mundo, como el petróleo, los metales y los granos, que "
             "suben y bajan fuerte. En el precio al consumidor, en cambio, pesan más los servicios, los alquileres y los sueldos, que cambian despacio."
             % (num(rango_m, 1), num(rango_c, 1))),
        card("Cómo usarlo",
             "Ningún índice adivina el futuro, pero si ves que los precios al por mayor suben fuerte varios meses seguidos, es razonable esperar "
             "que algunos precios en las tiendas suban después. Para entender el lado del consumidor, lee la guía de la "
             "<a href=\"inflacion-en-el-peru.html\">inflación en el Perú</a> y la de <a href=\"que-subio-mas-de-precio.html\">qué subió más</a>."),
    ]
    return {
        "corto": "Los precios al por mayor son los que pagan los negocios al comprar en grande, y suelen adelantar lo que pasa en las tiendas. "
                 "En los 12 meses hasta %s variaron %s, frente a %s de los precios al consumidor." % (mes_txt(ym, True), pct(mv[k], 1), pct(cv[k], 2)),
        "secciones": secciones,
        "recuerda": [
            "Precios al por mayor: lo que pagan los negocios. IPC: lo que pagan las familias.",
            "Los precios al por mayor se mueven más porque pesan mucho los productos con precio internacional.",
            "Una subida larga al por mayor suele llegar, en parte, a las tiendas.",
        ],
        "fuentes": [D["fuentes"]["rubro:PN01286PM"], D["fuentes"]["ipc"], GLOSARIO_PDF],
    }

GUIAS = [
    {"slug": "inflacion-en-el-peru", "publicar": "2026-11-23", "emoji": "🎈", "tema": "Precios", "minutos": 5,
     "titulo": "La inflación en el Perú: qué es, cómo va y por qué la meta es 2 %",
     "descripcion": "Qué es la inflación, cómo se mide en el Perú, cómo va hoy y por qué el BCRP busca que esté entre 1 % y 3 %. Con un gráfico de 2003 a hoy hecho con datos oficiales.",
     "necesita": ["inflacion12", "inflacion_mes"], "cuerpo": inflacion,
     "herramienta": ("../inflacion/", "Calcula cuánto valen hoy tus soles de otro año →"),
     "glosario": [("inflacion", "Inflación"), ("ipc", "IPC"), ("meta-de-inflacion", "Meta de inflación"),
                  ("inflacion-subyacente", "Inflación subyacente"), ("poder-adquisitivo", "Poder adquisitivo"),
                  ("deflacion", "Deflación"), ("bcrp", "BCRP")]},
    {"slug": "precio-del-dolar-en-el-peru", "publicar": "2026-11-23", "emoji": "💵", "tema": "Dólar", "minutos": 5,
     "titulo": "El precio del dólar en el Perú: por qué sube y por qué baja",
     "descripcion": "Qué es el tipo de cambio, cuánto cuesta hoy el dólar, qué lo hace subir o bajar y cómo te afecta. Con un gráfico desde 1995 hecho con datos del BCRP.",
     "necesita": ["tc"], "cuerpo": dolar,
     "glosario": [("tipo-de-cambio", "Tipo de cambio"), ("depreciacion-y-apreciacion", "Depreciación y apreciación"),
                  ("intervencion-cambiaria", "Intervención cambiaria"), ("efecto-traspaso", "Efecto traspaso"),
                  ("dolarizacion", "Dolarización"), ("tipo-de-cambio-informal", "Tipo de cambio informal")]},
    {"slug": "que-subio-mas-de-precio", "publicar": "2026-11-23", "emoji": "🛒", "tema": "Precios", "minutos": 4,
     "titulo": "¿Qué subió más de precio en Lima desde la pandemia?",
     "descripcion": "Comida, comer fuera, transporte, alquiler, educación y más: cuánto subió cada rubro del IPC de Lima desde diciembre de 2019 y en el último año, con gráficos propios.",
     "necesita": ["rubro:PN01271PM", "rubro:PN01383PM", "rubro:PN01302PM"], "cuerpo": subio_mas,
     "herramienta": ("../precios/", "Mira los precios de cada rubro mes a mes →"),
     "glosario": [("ipc", "IPC"), ("canasta-de-consumo", "Canasta de consumo"), ("inflacion", "Inflación"),
                  ("poder-adquisitivo", "Poder adquisitivo"), ("valor-nominal-y-real", "Valor nominal y real")]},
    {"slug": "tasa-de-referencia-del-bcrp", "publicar": "2026-11-27", "emoji": "🏦", "tema": "Banco Central", "minutos": 5,
     "titulo": "La tasa de referencia del BCRP: qué es y cómo llega a tu bolsillo",
     "descripcion": "Qué es la tasa de referencia del Banco Central, cómo va hoy, por qué sube o baja y cómo afecta a tus créditos y ahorros. Con un gráfico desde 2003.",
     "necesita": ["tasa_ref", "inflacion12"], "cuerpo": tasa_ref,
     "glosario": [("tasa-de-referencia", "Tasa de referencia"), ("politica-monetaria", "Política monetaria"),
                  ("tasa-de-interes-interbancaria", "Tasa interbancaria"), ("tasa-de-interes-real", "Tasa de interés real"),
                  ("expectativas", "Expectativas"), ("bcrp", "BCRP")]},
    {"slug": "reservas-internacionales-del-peru", "publicar": "2026-12-01", "emoji": "🛟", "tema": "Banco Central", "minutos": 4,
     "titulo": "Las reservas internacionales del Perú: el colchón de dólares del país",
     "descripcion": "Qué son las reservas internacionales netas, cuánto tiene el Perú, para qué sirven y para qué no. Con un gráfico hecho con datos del BCRP.",
     "necesita": ["rin"], "cuerpo": reservas,
     "glosario": [("reservas-internacionales", "Reservas internacionales"), ("intervencion-cambiaria", "Intervención cambiaria"),
                  ("dolarizacion", "Dolarización"), ("balanza-de-pagos", "Balanza de pagos"), ("bcrp", "BCRP")]},
    {"slug": "crecimiento-de-la-economia-peruana", "publicar": "2026-12-04", "emoji": "📈", "tema": "Producción", "minutos": 4,
     "titulo": "¿Cuánto crece la economía peruana? El PBI explicado mes a mes",
     "descripcion": "Qué es el PBI, cuánto creció la producción del Perú en el último mes y en el último año, y cómo leer el dato sin confundirse. Con un gráfico desde 2004.",
     "necesita": ["pbi"], "cuerpo": pbi,
     "glosario": [("pbi", "PBI"), ("crecimiento-economico", "Crecimiento económico"), ("recesion", "Recesión"),
                  ("ciclo-economico", "Ciclo económico"), ("pbi-per-capita", "PBI per cápita")]},
    {"slug": "desempleo-en-lima", "publicar": "2026-12-08", "emoji": "💼", "tema": "Empleo", "minutos": 4,
     "titulo": "El desempleo en Lima: qué mide y qué no te dice",
     "descripcion": "Qué es la tasa de desempleo, cómo va en Lima Metropolitana y por qué un desempleo bajo no siempre significa buen empleo. Con un gráfico propio.",
     "necesita": ["desempleo"], "cuerpo": desempleo,
     "glosario": [("tasa-de-desempleo", "Tasa de desempleo"), ("pea", "PEA"), ("subempleo", "Subempleo"),
                  ("informalidad", "Informalidad"), ("empleo-formal-e-informal", "Empleo formal e informal")]},
    {"slug": "precio-del-cobre-y-el-peru", "publicar": "2026-12-11", "emoji": "⛏️", "tema": "Comercio exterior", "minutos": 4,
     "titulo": "El precio del cobre y por qué mueve la economía peruana",
     "descripcion": "Por qué el cobre es tan importante para el Perú, cuánto cuesta hoy, qué mueve su precio y cómo llega al dólar y al presupuesto. Con un gráfico propio.",
     "necesita": ["cobre"], "cuerpo": cobre,
     "glosario": [("terminos-de-intercambio", "Términos de intercambio"), ("canon", "Canon"), ("materias-primas", "Materias primas"),
                  ("exportaciones-tradicionales-y-no-tradicionales", "Exportaciones tradicionales y no tradicionales")]},
    {"slug": "riesgo-pais-del-peru", "publicar": "2026-12-15", "emoji": "🌡️", "tema": "Finanzas", "minutos": 4,
     "titulo": "El riesgo país del Perú: qué es y por qué te importa",
     "descripcion": "Qué es el riesgo país (EMBIG), cómo va el del Perú, qué lo hace subir o bajar y cómo afecta al crédito. Con un gráfico hecho con datos del BCRP.",
     "necesita": ["embig"], "cuerpo": riesgo,
     "glosario": [("riesgo-pais", "Riesgo país"), ("puntos-basicos", "Puntos básicos"), ("bono-soberano", "Bono soberano"),
                  ("grado-de-inversion", "Grado de inversión"), ("calificacion-de-riesgo", "Calificación de riesgo")]},
    {"slug": "tasas-de-interes-de-los-bancos", "publicar": "2026-12-18", "emoji": "💳", "tema": "Finanzas", "minutos": 4,
     "titulo": "¿Por qué los bancos cobran tanto y pagan tan poco? Las tasas en soles",
     "descripcion": "Cuánto cobran en promedio los bancos por prestar y cuánto pagan por los depósitos en soles, por qué hay tanta diferencia y qué mirar antes de decidir.",
     "necesita": ["tamn", "tipmn"], "cuerpo": tasas,
     "herramienta": ("../prestamos/", "Simula tu préstamo o tu ahorro →"),
     "glosario": [("tasa-de-interes-activa-y-pasiva", "Tasa activa y pasiva"), ("tea", "TEA"), ("tcea", "TCEA"), ("trea", "TREA"),
                  ("encaje-bancario", "Encaje bancario")]},
    {"slug": "sueldo-minimo-y-poder-de-compra", "publicar": "2026-12-20", "emoji": "🧾", "tema": "Empleo", "minutos": 5,
     "titulo": "El sueldo mínimo y lo que realmente compra: de 2012 a hoy",
     "descripcion": "Cuánto compraba el sueldo mínimo de cada año en soles de hoy, cuánto pierde entre un aumento y otro y por qué no se sube todos los años. Con gráfico y tabla propios.",
     "necesita": ["ipc"], "cuerpo": rmv_real,
     "herramienta": ("../sueldo/", "Calcula tu sueldo neto →"),
     "glosario": [("remuneracion-minima-vital", "Remuneración mínima vital"), ("poder-adquisitivo", "Poder adquisitivo"),
                  ("valor-nominal-y-real", "Valor nominal y real"), ("inflacion", "Inflación"), ("informalidad", "Informalidad")]},
    {"slug": "tu-ahorro-le-gana-a-la-inflacion", "publicar": "2026-12-22", "emoji": "🐷", "tema": "Finanzas", "minutos": 4,
     "titulo": "¿Tu ahorro le gana a la inflación? La tasa real de los depósitos en soles",
     "descripcion": "Cuánto pagan en promedio los depósitos en soles, cuánto suben los precios y si el ahorro gana o pierde poder de compra. Con un gráfico propio desde 2003.",
     "necesita": ["tipmn", "inflacion12"], "cuerpo": ahorro_real,
     "herramienta": ("../prestamos/", "Simula tu ahorro con meta →"),
     "glosario": [("tasa-de-interes-real", "Tasa de interés real"), ("deposito-a-plazo", "Depósito a plazo"), ("trea", "TREA"),
                  ("interes-compuesto", "Interés compuesto"), ("fondo-de-seguro-de-depositos", "Fondo de Seguro de Depósitos")]},
    {"slug": "la-economia-peruana-en-2026", "publicar": "2026-12-29", "emoji": "🗓️", "tema": "Resumen", "minutos": 5,
     "titulo": "La economía peruana en 2026: el año en siete indicadores",
     "descripcion": "Resumen del año con datos del BCRP: inflación, dólar, tasa de referencia, crecimiento, desempleo, cobre y riesgo país, comparados con 2025.",
     "necesita": ["inflacion12", "tc", "tasa_ref", "pbi", "desempleo", "cobre", "embig"], "cuerpo": anio_en_cifras,
     "glosario": [("inflacion", "Inflación"), ("tipo-de-cambio", "Tipo de cambio"), ("pbi", "PBI"), ("tasa-de-desempleo", "Tasa de desempleo"),
                  ("riesgo-pais", "Riesgo país")]},
    {"slug": "petroleo-y-combustibles-en-el-peru", "publicar": "2027-01-05", "emoji": "🛢️", "tema": "Precios", "minutos": 4,
     "titulo": "Del barril al grifo: el petróleo y los combustibles en el Perú",
     "descripcion": "Cuánto cuesta el petróleo en el mundo, cómo llega a los grifos de Lima y qué mueve su precio. Con gráficos propios del Brent en dólares y en soles.",
     "necesita": ["mundo:crude-oil-brent", "tc", "rubro:PN01309PM"], "cuerpo": petroleo,
     "glosario": [("choques-de-oferta-y-demanda", "Choques de oferta"), ("inflacion-importada", "Inflación importada"),
                  ("materias-primas", "Materias primas"), ("tipo-de-cambio", "Tipo de cambio")]},
    {"slug": "trigo-maiz-y-aceite", "publicar": "2027-01-08", "emoji": "🌾", "tema": "Precios", "minutos": 4,
     "titulo": "Trigo, maíz y aceite: los precios del mundo que llegan a tu mesa",
     "descripcion": "Cómo van los precios mundiales del trigo, el maíz, el aceite de soya y el arroz, y cómo se comparan con los alimentos en Lima. Con gráficos propios.",
     "necesita": ["mundo:wheat-us-hrw", "mundo:maize", "mundo:soybean-oil", "mundo:rice-thai-5", "rubro:PN01383PM"], "cuerpo": granos,
     "herramienta": ("../precios/", "Ver todos los precios del mundo →"),
     "glosario": [("inflacion-importada", "Inflación importada"), ("materias-primas", "Materias primas"),
                  ("exportaciones-e-importaciones", "Exportaciones e importaciones"), ("canasta-de-consumo", "Canasta de consumo")]},
    {"slug": "oro-y-plata-y-el-peru", "publicar": "2027-01-12", "emoji": "🥇", "tema": "Comercio exterior", "minutos": 4,
     "titulo": "El oro y la plata: cuánto valen y por qué le importan al Perú",
     "descripcion": "El precio del oro y de la plata hoy, sus máximos, qué los hace subir o bajar y qué significan para el Perú. Con gráficos desde 2000.",
     "necesita": ["mundo:gold", "mundo:silver"], "cuerpo": oro_plata,
     "glosario": [("canon", "Canon"), ("materias-primas", "Materias primas"), ("balanza-comercial", "Balanza comercial"),
                  ("exportaciones-tradicionales-y-no-tradicionales", "Exportaciones tradicionales")]},
    {"slug": "educacion-y-salud-precios-que-no-bajan", "publicar": "2027-01-15", "emoji": "🏫", "tema": "Precios", "minutos": 5,
     "titulo": "Educación y salud: los precios que casi nunca bajan",
     "descripcion": "Por qué servicios como la educación y la salud suben más que los bienes, cuánto subió cada rubro desde 2009 y en cuántos meses bajaron. Con datos del IPC de Lima.",
     "necesita": ["rubro:PN01271PM", "rubro:PN01305PM", "rubro:PN01303PM", "rubro:PN01304PM", "rubro:PN01298PM", "rubro:PN01299PM"],
     "cuerpo": servicios,
     "herramienta": ("../inflacion/", "Calcula cuánto valen hoy tus soles de otro año →"),
     "glosario": [("bienes-transables-y-no-transables", "Bienes transables y no transables"), ("costo-de-vida", "Costo de vida"),
                  ("ipc", "IPC"), ("inflacion-subyacente", "Inflación subyacente")]},
    {"slug": "inflacion-importada-y-dolar", "publicar": "2027-01-19", "emoji": "📦", "tema": "Dólar", "minutos": 4,
     "titulo": "Cuando el dólar sube, ¿suben los precios? La inflación importada",
     "descripcion": "Cómo el tipo de cambio llega a los precios de lo importado, cómo va hoy y qué es el efecto traspaso. Con un gráfico propio desde 2003.",
     "necesita": ["rubro:PN01317PM", "tc", "inflacion12"], "cuerpo": importada,
     "glosario": [("inflacion-importada", "Inflación importada"), ("efecto-traspaso", "Efecto traspaso"), ("tipo-de-cambio", "Tipo de cambio"),
                  ("dolarizacion", "Dolarización")]},
    {"slug": "precios-al-por-mayor", "publicar": "2027-01-22", "emoji": "🏭", "tema": "Precios", "minutos": 4,
     "titulo": "Precios al por mayor: la pista de lo que viene en las tiendas",
     "descripcion": "Qué son los precios al por mayor, cómo van frente a los precios al consumidor y por qué se mueven más. Con un gráfico propio desde 2003.",
     "necesita": ["rubro:PN01286PM", "inflacion12"], "cuerpo": por_mayor,
     "glosario": [("precios-al-por-mayor", "Precios al por mayor"), ("ipc", "IPC"), ("inflacion", "Inflación"), ("materias-primas", "Materias primas")]},
]
