/*
  Ayudante de Simplelife: el botón «¿Te ayudo?» que aparece en todas las páginas.
  Lo carga nav.js. Funciona en dos pasos:
    1. Busca la respuesta dentro del propio sitio (ayuda-indice.json y
       glosario/cifras.json). Es gratis, no tiene límite y no envía nada fuera.
    2. Con el «Modo IA» activado, además le pide a la IA de Cloudflare
       (.github/ayuda/worker.js) que redacte la respuesta con esas páginas.
       Si la IA no contesta, se muestra lo encontrado en el paso 1.
*/
(function () {
  if (window.__slAyudante || !window.fetch || !document.documentElement.attachShadow) return;
  var yo = document.currentScript;
  if (!yo) return;
  window.__slAyudante = true;

  var BASE = new URL('./', yo.src);
  // Dirección del Worker del Modo IA. Vacía = el Modo IA no se muestra.
  var SERVIDOR = 'https://simplelife-ayuda.jhonel-salvador14.workers.dev/';
  var CLAVE = 'simplelife-ayuda';
  var ESPERA_IA = 20000;

  /* ------------------------------------------------------------------ Buscador */

  var VACIAS = {};
  ('a al algo como con cual cuales cuando cuanto cuanta cuantos de del desde donde el ella en es esa ese eso esta estan este esto ' +
   'fue ha hay la las le les lo los me mi mis muy no nos o para pero por porque puedo que quien quiero se ser si sin sobre son su sus ' +
   'te tengo tiene tu un una uno unos y ya yo u e hacer hago hace necesito quisiera saber ver dime decir explica explicame ayuda ayudame ' +
   'favor hola buenas buenos dias tardes noches gracias pagina web sitio simplelife hoy ahora actual actualmente vale cuesta sale valor ' +
   'significa definicion concepto sirve se puede debo tramite tramites').split(' ').forEach(function (p) { VACIAS[p] = 1; });

  // Palabras que la gente usa → palabras que usa el sitio
  var SINONIMOS = {
    brevete: 'licencia conducir', carne: 'carne', plata: 'dinero', chamba: 'trabajo empleo', chambear: 'trabajo empleo',
    dolar: 'tipo cambio', dolares: 'tipo cambio', renuevo: 'renovar', renovacion: 'renovar', saco: 'sacar', obtener: 'sacar',
    transcribir: 'transcriptor audio', transcripcion: 'transcriptor audio', pasaje: 'transporte', banco: 'banco',
    rmv: 'remuneracion minima vital sueldo minimo', empleo: 'desempleo trabajo', jubilacion: 'pension', jubilarme: 'pension',
    whatsapp: 'audio transcriptor', pbi: 'pbi producto bruto interno', creditos: 'prestamo', credito: 'prestamo',
    carro: 'vehiculo auto', moto: 'vehiculo', multa: 'multa papeleta', papeleta: 'papeleta multa', pasear: 'planes lima',
    aburrido: 'planes lima', aburrida: 'planes lima'
  };

  function plano(t) {
    return String(t).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9ñ]+/g, ' ').trim();
  }
  function raiz(p) {
    while (p.length > 4 && (p.charAt(p.length - 1) === 's' || p.charAt(p.length - 1) === 'e')) p = p.slice(0, -1);
    return p;
  }
  function palabras(t) { return plano(t).split(' ').filter(Boolean).map(raiz); }

  function terminos(pregunta) {
    var vistos = {}, lista = [];
    plano(pregunta).split(' ').forEach(function (p) {
      if (!p || VACIAS[p] || (p.length < 2 && !/\d/.test(p))) return;
      var grupo = [raiz(p)];
      if (SINONIMOS[p]) palabras(SINONIMOS[p]).forEach(function (s) { if (grupo.indexOf(s) < 0) grupo.push(s); });
      if (!vistos[grupo[0]]) { vistos[grupo[0]] = 1; lista.push(grupo); }
    });
    return lista;
  }

  var PLAN = /\b(que hago|que hacer|aburrid|planes|pasear)/;
  var indice = null, cifras = null, carga = null;

  function cargar() {
    if (carga) return carga;
    function json(ruta) {
      return fetch(new URL(ruta, BASE).href, { cache: 'no-cache' }).then(function (r) {
        if (!r.ok) throw new Error(r.status);
        return r.json();
      });
    }
    carga = Promise.all([
      json('ayuda-indice.json').then(function (lista) {
        indice = lista.map(function (f) {
          return { f: f, titulo: palabras(f.t), clave: palabras(f.k || ''), resumen: palabras(f.d), cuerpo: palabras(f.x || '') };
        });
      }),
      json('glosario/cifras.json').then(function (d) { cifras = d; }).catch(function () {})
    ]).catch(function (e) { carga = null; throw e; });
    return carga;
  }

  function parecido(palabra, lista) {
    var mejor = 0;
    for (var i = 0; i < lista.length; i++) {
      var x = lista[i];
      if (x === palabra) return 1;
      if (palabra.length >= 5 && x.length >= 5 && (x.indexOf(palabra) === 0 || palabra.indexOf(x) === 0)) mejor = 0.6;
    }
    return mejor;
  }

  function buscar(pregunta) {
    if (!indice) return [];
    var q = terminos(pregunta), crudo = plano(pregunta);
    var esConcepto = /\b(que es|que son|que significa|definicion|concepto)\b/.test(crudo);
    var esTramite = /\b(saco|sacar|renuevo|renovar|tramit|requisitos|inscrib|duplicado|certificado)/.test(crudo);
    var esPlan = PLAN.test(crudo);
    var esAutor = /\b(quien(es)? (hizo|creo|esta detras|eres)|que es simplelife)\b/.test(crudo);
    if (!q.length && !esPlan && !esAutor) return [];

    // Las palabras que aparecen en pocas fichas pesan más
    var pesos = q.map(function (grupo) {
      var n = 0;
      indice.forEach(function (d) {
        if (grupo.some(function (p) { return parecido(p, d.titulo) || parecido(p, d.clave) || parecido(p, d.resumen) || parecido(p, d.cuerpo); })) n++;
      });
      return Math.log(1 + indice.length / (1 + n));
    });
    var total = pesos.reduce(function (a, b) { return a + b; }, 0) || 1;

    return indice.map(function (d) {
      var suma = 0, cubierto = 0, enTitulo = 0;
      q.forEach(function (grupo, i) {
        var mejor = 0;
        grupo.forEach(function (p, j) {
          var t = parecido(p, d.titulo);
          var v = Math.max(t * 6, parecido(p, d.clave) * 3, parecido(p, d.resumen) * 2.5, parecido(p, d.cuerpo)) * (j ? 0.7 : 1);
          if (v > mejor) mejor = v;
          if (t && !j) enTitulo++;
        });
        if (mejor) { suma += mejor * pesos[i]; cubierto += pesos[i]; }
      });
      var nota = suma * Math.pow(cubierto / total, 1.5);
      // Título que coincide casi completo con lo preguntado
      var propias = d.titulo.filter(function (p) { return !VACIAS[p]; }).length || 1;
      nota *= 1 + Math.min(1, enTitulo / propias);
      if (d.f.s === 'Herramienta') nota *= 1.15;
      if (d.f.s === 'Glosario' && esConcepto) nota *= 1.6;
      if (d.f.s === 'Trámite' && esTramite) nota *= 1.4;
      if (d.f.u === 'quehagohoy/' && esPlan) nota += 100;
      if (d.f.u === 'acerca.html' && esAutor) nota += 100;
      return { f: d.f, nota: nota };
    }).filter(function (r) { return r.nota > 2; })
      .sort(function (a, b) { return b.nota - a.nota; })
      .slice(0, 6);
  }

  /* ------------------------------------------------- Cifras oficiales al día */

  var MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'setiembre', 'octubre', 'noviembre', 'diciembre'];
  // [cifra de cifras.json, palabras que la piden, página donde se explica]
  var DISPARADORES = [
    ['tc', /\b(dolar|dolares|tipo de cambio)\b/, 'glosario/tipo-de-cambio.html', 'guias/precio-del-dolar-en-el-peru.html'],
    ['rmv', /\b(sueldo minimo|salario minimo|remuneracion minima|rmv)\b/, 'glosario/remuneracion-minima-vital.html', 'guias/sueldo-minimo-y-poder-de-compra.html'],
    ['uit', /\buit\b/, 'glosario/uit.html'],
    ['inflacion12', /\binflacion\b/, 'inflacion/', 'guias/inflacion-en-el-peru.html'],
    ['tasa_ref', /\btasa de referencia\b/, 'glosario/tasa-de-referencia.html', 'guias/tasa-de-referencia-del-bcrp.html'],
    ['pbi', /\b(pbi|crecimiento economico)\b/, 'glosario/pbi.html', 'guias/crecimiento-de-la-economia-peruana.html'],
    ['desempleo', /\bdesempleo\b/, 'guias/desempleo-en-lima.html'],
    ['rin', /\b(reservas internacionales|rin)\b/, 'guias/reservas-internacionales-del-peru.html'],
    ['cobre', /\bcobre\b/, 'guias/precio-del-cobre-y-el-peru.html', 'precios/'],
    ['oro', /\boro\b/, 'precios/'],
    ['embig', /\b(riesgo pais|embig)\b/, 'guias/riesgo-pais-del-peru.html']
  ];

  function numero(v, d) {
    return Number(v).toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d }).replace(/,/g, ' ');
  }
  function fechaTexto(f) {
    var p = String(f).split('-');
    if (p.length === 3) return Number(p[2]) + ' de ' + MESES[p[1] - 1] + ' de ' + p[0];
    if (p.length === 2) return MESES[p[1] - 1] + ' de ' + p[0];
    return 'año ' + p[0];
  }
  function cifraTexto(c) {
    var v = c.valor, t;
    switch (c.formato) {
      case 'tc': t = 'S/ ' + Number(v).toFixed(3) + ' por dólar'; break;
      case 'pct2': t = numero(v, 2) + ' %'; break;
      case 'pct1': t = numero(v, 1) + ' %'; break;
      case 'millones': t = 'US$ ' + numero(v, 0) + ' millones'; break;
      case 'cobre': t = 'US$ ' + numero(v / 100, 2) + ' por libra'; break;
      case 'oro': t = 'US$ ' + numero(v, 0) + ' por onza troy'; break;
      case 'entero': t = numero(v, 0) + ' puntos básicos'; break;
      default: t = 'S/ ' + numero(v, 0) + (c.unidad ? ' ' + c.unidad : '');
    }
    var cuando = c.desde ? 'vigente desde el ' : String(c.fecha).length === 10 ? 'dato del ' : 'dato de ';
    return c.nombre + ': ' + t + ' (' + cuando + fechaTexto(c.fecha) + ', ' + c.fuente + ').';
  }
  function pedidas(pregunta) {
    var crudo = plano(pregunta);
    return DISPARADORES.filter(function (d) { return d[1].test(crudo); }).slice(0, 3);
  }
  function cifrasDe(pregunta) {
    if (!cifras) return [];
    return pedidas(pregunta).filter(function (d) { return cifras.cifras[d[0]]; })
      .map(function (d) { return cifraTexto(cifras.cifras[d[0]]); });
  }
  // Si preguntan por una cifra, su página va primero entre los resultados
  function conPaginasDeCifra(pregunta, resultados) {
    var urls = [];
    pedidas(pregunta).forEach(function (d) { urls = urls.concat(d.slice(2)); });
    if (!urls.length) return resultados;
    var tope = resultados.length ? resultados[0].nota : 10;
    var primero = [];
    urls.forEach(function (u) {
      indice.forEach(function (d) { if (d.f.u === u) primero.push({ f: d.f, nota: tope }); });
    });
    return primero.concat(resultados.filter(function (r) { return urls.indexOf(r.f.u) < 0; }));
  }

  /* -------------------------------------------------------------- Respuestas */

  function enlacesDe(resultados) {
    if (!resultados.length) return [];
    var tope = resultados[0].nota;
    return resultados.filter(function (r) { return r.nota >= tope * 0.45; }).slice(0, 3)
      .map(function (r) { return { u: r.f.u, t: r.f.t, s: r.f.s }; });
  }

  function respuestaLocal(pregunta, resultados) {
    var crudo = plano(pregunta);
    if (/^(hola|buenas|buenos dias|buenas tardes|buenas noches|que tal)( .{0,12})?$/.test(crudo)) {
      return { texto: '¡Hola! Pregúntame por un trámite, una palabra de economía o cómo usar cualquier herramienta.', enlaces: [] };
    }
    if (/^(muchas )?gracias\b.{0,20}$/.test(crudo)) return { texto: '¡De nada! Aquí estoy si necesitas algo más.', enlaces: [] };

    var datos = cifrasDe(pregunta);
    if (datos.length && !/\b(que es|que significa|como)\b/.test(crudo)) {
      return { texto: datos.join('\n'), enlaces: enlacesDe(resultados) };
    }
    if (!resultados.length) {
      return {
        texto: 'No encontré eso en Simplelife. Prueba con otras palabras (por ejemplo «renovar DNI» o «qué es la inflación»).',
        enlaces: [{ u: 'contacto.html', t: 'Escríbenos', s: 'Contacto' }]
      };
    }
    var f = resultados[0].f, partes = [f.d];
    var costo = /Cuánto cuesta: (.{1,90}?)(?= Quién| Lo que| Cómo| Paso|$)/.exec(f.x || '');
    if (costo) partes.push('Cuánto cuesta: ' + costo[1].trim());
    if (f.s === 'Herramienta' && f.x) partes.push(f.x);
    return { texto: partes.join('\n\n'), enlaces: enlacesDe(resultados) };
  }

  function preguntarIA(pregunta, resultados, historial) {
    var corte = window.AbortController ? new AbortController() : null;
    var reloj = setTimeout(function () { if (corte) corte.abort(); }, ESPERA_IA);
    return fetch(SERVIDOR, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      signal: corte ? corte.signal : undefined,
      body: JSON.stringify({
        pregunta: pregunta,
        paginas: resultados.slice(0, 4).map(function (r) { return r.f.u; }),
        actual: location.pathname.replace(BASE.pathname, '').replace(/index\.html$/, ''),
        historial: historial
      })
    }).then(function (r) {
      if (!r.ok) throw new Error(r.status);
      return r.json();
    }).then(function (d) {
      if (!d.respuesta) throw new Error('vacía');
      return String(d.respuesta).replace(/\*\*/g, '').replace(/^#+\s*/gm, '').trim();
    }).finally(function () { clearTimeout(reloj); });
  }

  /* ----------------------------------------------------------------- Pantalla */

  var estado = { abierto: false, ia: true, mensajes: [] };
  try {
    var guardado = JSON.parse(sessionStorage.getItem(CLAVE));
    if (guardado) { estado.abierto = !!guardado.abierto; estado.mensajes = guardado.mensajes || []; }
    estado.ia = localStorage.getItem(CLAVE + '-ia') !== 'no';
  } catch (e) {}
  function guardar() {
    try {
      sessionStorage.setItem(CLAVE, JSON.stringify({ abierto: estado.abierto, mensajes: estado.mensajes.slice(-20) }));
      localStorage.setItem(CLAVE + '-ia', estado.ia ? 'si' : 'no');
    } catch (e) {}
  }

  var CSS =
    ':host{all:initial}' +
    '*{box-sizing:border-box;margin:0;padding:0}' +
    '.c{--bg:#fff;--fondo:#f6f5f1;--texto:#1d1d1b;--gris:#5e5c56;--linea:#dedbd2;--verde:#1f6f5c;--suave:#e7f1ed;--sobre:#fff;' +
    'font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--texto)}' +
    '@media (prefers-color-scheme:dark){.c{--bg:#1e1f1d;--fondo:#151614;--texto:#ecebe6;--gris:#a3a19a;--linea:#34352f;--verde:#4fb596;--suave:#1f2d28;--sobre:#0d1a15}}' +
    'button{font:inherit;color:inherit;cursor:pointer;border:0;background:none}' +
    'button:focus-visible,a:focus-visible,input:focus-visible{outline:3px solid var(--verde);outline-offset:2px}' +
    '.abrir{position:fixed;right:16px;bottom:calc(16px + env(safe-area-inset-bottom));z-index:2147483000;display:flex;align-items:center;gap:8px;' +
    'padding:8px 16px 8px 8px;border-radius:99px;background:var(--verde);color:var(--sobre);font-weight:700;box-shadow:0 6px 20px rgba(0,0,0,.25)}' +
    '.abrir span.i{display:grid;place-items:center;width:34px;height:34px;border-radius:50%;background:#fff}' +
    '.abrir img{width:28px;height:28px}' +
    '.abrir[hidden],.panel[hidden]{display:none}' +
    '.panel{position:fixed;right:16px;bottom:calc(16px + env(safe-area-inset-bottom));z-index:2147483001;display:flex;flex-direction:column;' +
    'width:min(390px,calc(100vw - 32px));height:min(600px,calc(100vh - 32px));height:min(600px,calc(100dvh - 32px));background:var(--bg);border:1px solid var(--linea);border-radius:18px;overflow:hidden;box-shadow:0 14px 44px rgba(0,0,0,.28)}' +
    '@media (max-width:520px){.panel{right:0;bottom:0;width:100vw;height:85vh;height:85dvh;border-radius:18px 18px 0 0;border-width:1px 0 0}}' +
    '.cab{display:flex;align-items:center;gap:10px;padding:10px 8px 10px 14px;border-bottom:1px solid var(--linea)}' +
    '.cab img{width:32px;height:32px}.cab h2{font-size:16px;line-height:1.2;flex:1}.cab small{display:block;font-size:12px;font-weight:400;color:var(--gris)}' +
    '.cab button{min-width:40px;height:40px;border-radius:10px;color:var(--gris);font-size:13px}.cab button.x{font-size:22px}.cab button:hover{background:var(--suave)}' +
    '.log{flex:1;overflow-y:auto;padding:14px;background:var(--fondo);display:flex;flex-direction:column;gap:10px;overscroll-behavior:contain}' +
    '.m{max-width:88%;padding:9px 13px;border-radius:16px;white-space:pre-line;overflow-wrap:anywhere}' +
    '.yo{align-self:flex-end;background:var(--verde);color:var(--sobre);border-bottom-right-radius:5px}' +
    '.el{align-self:flex-start;background:var(--bg);border:1px solid var(--linea);border-bottom-left-radius:5px}' +
    '.nota{display:block;margin-top:6px;font-size:12px;color:var(--gris)}' +
    '.enl{display:flex;flex-direction:column;gap:6px;margin-top:8px;white-space:normal}' +
    '.enl a{display:block;padding:7px 10px;border-radius:10px;background:var(--suave);color:var(--texto);text-decoration:none;font-weight:600;font-size:14px;line-height:1.35}' +
    '.enl a small{display:block;font-weight:400;font-size:11.5px;color:var(--verde)}' +
    '.sug{display:flex;flex-wrap:wrap;gap:6px}' +
    '.sug button{padding:7px 12px;border-radius:99px;border:1px solid var(--linea);background:var(--bg);font-size:13.5px;text-align:left}' +
    '.sug button:hover{border-color:var(--verde)}' +
    'form{display:flex;gap:8px;padding:10px 12px 6px}' +
    'input[type=text]{flex:1;min-width:0;font:16px/1.3 system-ui,sans-serif;color:var(--texto);background:var(--fondo);border:1px solid var(--linea);border-radius:99px;padding:10px 14px}' +
    '.enviar{width:44px;height:44px;border-radius:50%;background:var(--verde);color:var(--sobre);font-size:18px;flex:0 0 auto}' +
    '.pie{display:flex;gap:8px;align-items:center;padding:0 14px 10px;font-size:11.5px;line-height:1.35;color:var(--gris)}' +
    '.pie label[hidden]{display:none}.pie label{display:flex;gap:5px;align-items:center;font-weight:700;white-space:nowrap;cursor:pointer}.pie input{accent-color:var(--verde);width:15px;height:15px}' +
    '.pie a{color:var(--verde)}' +
    '@media print{.abrir,.panel{display:none!important}}';

  var SUGERENCIAS = {
    '': ['¿Cómo paso un audio a texto?', '¿Cómo renuevo mi DNI?', '¿A cuánto está el dólar?', '¿Qué hago hoy en Lima?'],
    transcriptor: ['¿Cómo lo uso?', '¿Sirve para audios de WhatsApp?', '¿Se sube mi archivo a internet?'],
    tramites: ['¿Cómo renuevo mi DNI?', '¿Cómo saco mi RUC?', '¿Cómo saco mi brevete?'],
    quehagohoy: ['¿Cómo uso el mapa?', '¿Qué museos son gratis?'],
    inflacion: ['¿Qué es la inflación?', '¿Cómo uso la calculadora?'],
    sueldo: ['¿Cuál es el sueldo mínimo?', '¿Qué me descuentan del sueldo?', '¿Qué es la CTS?'],
    prestamos: ['¿Qué es la TCEA?', '¿Cómo calculo mi cuota?'],
    precios: ['¿A cuánto está el dólar?', '¿Cuánto es la inflación?'],
    guias: ['¿Por qué sube el dólar?', '¿Qué es la tasa de referencia?'],
    glosario: ['¿Qué es el PBI?', '¿Qué es la UIT y cuánto vale?', '¿Qué es la TEA?']
  };

  function el(tag, clase, texto) {
    var e = document.createElement(tag);
    if (clase) e.className = clase;
    if (texto) e.textContent = texto;
    return e;
  }

  var anfitrion = document.createElement('div');
  anfitrion.id = 'sl-ayudante';
  var raizSombra = anfitrion.attachShadow({ mode: 'open' });
  var estilo = el('style', '', CSS);
  var caja = el('div', 'c');
  var logo = new URL('logo.svg', BASE).href;

  var abrir = el('button', 'abrir');
  abrir.type = 'button';
  abrir.setAttribute('aria-label', 'Abrir el ayudante de Simplelife');
  abrir.innerHTML = '<span class="i"><img alt="" width="28" height="28"></span>¿Te ayudo?';
  abrir.querySelector('img').src = logo;

  var panel = el('section', 'panel');
  panel.hidden = true;
  panel.setAttribute('role', 'dialog');
  panel.setAttribute('aria-label', 'Ayudante de Simplelife');
  panel.innerHTML =
    '<div class="cab"><img alt=""><h2>Ayudante<small>Te ayudo a encontrar lo que buscas</small></h2>' +
    '<button type="button" class="borrar">Borrar</button><button type="button" class="x" aria-label="Cerrar">×</button></div>' +
    '<div class="log" role="log" aria-live="polite"></div>' +
    '<form><input type="text" maxlength="500" placeholder="Escribe tu pregunta" aria-label="Escribe tu pregunta" autocomplete="off" enterkeyhint="send">' +
    '<button type="submit" class="enviar" aria-label="Enviar">➤</button></form>' +
    '<div class="pie"><label><input type="checkbox"> Modo IA</label><span></span></div>';
  panel.querySelector('.cab img').src = logo;

  var log = panel.querySelector('.log');
  var forma = panel.querySelector('form');
  var campo = panel.querySelector('input[type=text]');
  var interruptor = panel.querySelector('input[type=checkbox]');
  var aviso = panel.querySelector('.pie span');
  var ocupado = false;

  function textoAviso() {
    aviso.textContent = '';
    aviso.appendChild(document.createTextNode(SERVIDOR && estado.ia
      ? 'Tu pregunta se envía a una IA de Cloudflare. Puede equivocarse; no escribas datos personales. '
      : 'Solo busca en este sitio; no se envía nada fuera. '));
    var a = el('a', '', 'Privacidad');
    a.href = new URL('privacidad.html', BASE).href;
    aviso.appendChild(a);
  }

  function burbuja(m) {
    var b = el('div', 'm ' + (m.rol === 'yo' ? 'yo' : 'el'), m.texto);
    if (m.nota) b.appendChild(el('span', 'nota', m.nota));
    if (m.enlaces && m.enlaces.length) {
      var lista = el('div', 'enl');
      m.enlaces.forEach(function (x) {
        var a = el('a');
        a.href = new URL(x.u, BASE).href;
        a.appendChild(el('small', '', x.s));
        a.appendChild(document.createTextNode(x.t + ' →'));
        lista.appendChild(a);
      });
      b.appendChild(lista);
    }
    return b;
  }

  function pintar() {
    log.textContent = '';
    log.appendChild(burbuja({ rol: 'el', texto: '¡Hola! Soy el ayudante de Simplelife. Pregúntame por un trámite, una palabra de economía o cómo usar una herramienta.' }));
    estado.mensajes.forEach(function (m) { log.appendChild(burbuja(m)); });
    if (!estado.mensajes.length) {
      var seccion = location.pathname.replace(BASE.pathname, '').split('/')[0];
      var sug = el('div', 'sug');
      (SUGERENCIAS[seccion] || SUGERENCIAS['']).forEach(function (s) {
        var b = el('button', '', s);
        b.type = 'button';
        b.onclick = function () { enviar(s); };
        sug.appendChild(b);
      });
      log.appendChild(sug);
    }
    log.scrollTop = log.scrollHeight;
  }

  function agregar(m) {
    estado.mensajes.push(m);
    guardar();
    var sug = log.querySelector('.sug');
    if (sug) sug.remove();
    var b = burbuja(m);
    log.appendChild(b);
    // La respuesta se muestra desde su primera línea
    log.scrollTop = m.rol === 'yo' ? log.scrollHeight : b.offsetTop - log.offsetTop - 60;
  }

  function enviar(pregunta) {
    pregunta = pregunta.trim();
    if (!pregunta || ocupado) return;
    ocupado = true;
    var historial = estado.mensajes.slice(-4).map(function (m) { return { rol: m.rol, texto: m.texto.slice(0, 400) }; });
    agregar({ rol: 'yo', texto: pregunta });
    campo.value = '';
    var espera = el('div', 'm el', 'Buscando…');
    log.appendChild(espera);
    log.scrollTop = log.scrollHeight;

    function fin(m) {
      espera.remove();
      ocupado = false;
      agregar(m);
    }

    cargar().then(function () {
      var esDefinicion = /\b(que es|que significa)\b/.test(plano(pregunta));
      var resultados = buscar(pregunta);
      // Preguntas cortas de seguimiento («¿y cuánto cuesta?»): suma la pregunta anterior
      var antes = historial.filter(function (m) { return m.rol === 'yo'; }).pop();
      var sigue = /^\s*¿?\s*y\b/i.test(pregunta) || (!terminos(pregunta).length && !PLAN.test(plano(pregunta)) && /\b(cuanto|cuesta|donde|como|requisitos|demora)\b/.test(plano(pregunta)));
      if (antes && sigue) resultados = buscar(antes.texto + ' ' + pregunta);
      if (!esDefinicion) resultados = conPaginasDeCifra(pregunta, resultados);
      var local = respuestaLocal(pregunta, resultados);
      var saludo = /^(hola|buenas|buenos|muchas gracias|gracias)\b.{0,15}$/.test(plano(pregunta));
      if (!SERVIDOR || !estado.ia || saludo) return fin({ rol: 'el', texto: local.texto, enlaces: local.enlaces });
      espera.textContent = 'Pensando…';
      return preguntarIA(pregunta, resultados, historial).then(function (texto) {
        fin({ rol: 'el', texto: texto, enlaces: enlacesDe(resultados) });
      }, function () {
        fin({ rol: 'el', texto: local.texto, enlaces: local.enlaces, nota: 'La IA no respondió ahora; esto es lo que encontré en el sitio.' });
      });
    }).catch(function () {
      fin({ rol: 'el', texto: 'No pude cargar la información. Revisa tu internet e inténtalo otra vez.' });
    });
  }

  function mostrar(si, enfocar) {
    estado.abierto = si;
    guardar();
    panel.hidden = !si;
    abrir.hidden = si;
    if (si) {
      cargar().catch(function () {});
      pintar();
      // En el celular no se abre el teclado solo, para que se lean las sugerencias
      if (enfocar && !window.matchMedia('(pointer: coarse)').matches) campo.focus();
    } else if (enfocar) {
      abrir.focus();
    }
  }

  abrir.onclick = function () { mostrar(true, true); };
  panel.querySelector('.x').onclick = function () { mostrar(false, true); };
  panel.querySelector('.borrar').onclick = function () { estado.mensajes = []; guardar(); pintar(); };
  forma.onsubmit = function (e) { e.preventDefault(); enviar(campo.value); };
  interruptor.checked = estado.ia;
  if (!SERVIDOR) interruptor.parentNode.hidden = true;
  interruptor.onchange = function () { estado.ia = interruptor.checked; guardar(); textoAviso(); };
  panel.addEventListener('keydown', function (e) { if (e.key === 'Escape') mostrar(false, true); });
  // Que los atajos de la página (por ejemplo, del transcriptor) no se activen al escribir aquí
  ['keydown', 'keyup', 'keypress'].forEach(function (t) { panel.addEventListener(t, function (e) { e.stopPropagation(); }); });

  textoAviso();
  caja.appendChild(abrir);
  caja.appendChild(panel);
  raizSombra.appendChild(estilo);
  raizSombra.appendChild(caja);

  function montar() {
    document.body.appendChild(anfitrion);
    // Deja sitio al final de la página para que el botón no tape el pie
    var hueco = document.createElement('style');
    hueco.textContent = 'body{padding-bottom:72px}@media print{body{padding-bottom:0}#sl-ayudante{display:none}}';
    document.head.appendChild(hueco);
    // En el celular, al pasar a otra página la ventana queda cerrada para dejar ver el contenido
    if (estado.abierto && !window.matchMedia('(max-width: 520px)').matches) mostrar(true, false);
  }
  if (document.body) montar();
  else document.addEventListener('DOMContentLoaded', montar);
})();
